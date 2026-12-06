# Puzzled / Joy Joy Kid Plus - working notes for Claude

A polish hack of **Puzzled / Joy Joy Kid** (SNK, 1990; MAME `joyjoy`, NGM-021 / NGH-021) for the Neo Geo AES, built
the same way as the user's earlier project, Blue's Journey Plus (`../blues-journey-plus`). Everything learned there
is in `docs/lessons_from_blues_journey.md` (hardware, tools, techniques, gotchas) - read it before starting work, and
look at `../blues-journey-plus` (its patches, tools, TODO.md, git history) whenever a technique is mentioned there.

**Shared Neo Geo findings: `../neogeo-notes/findings.md`** - what all the user's Neo Geo projects have learned
(real hardware, flash carts, MAME, tools). Read it before starting work. When you learn something that would help
any Neo Geo project (not just this game), add it there, dated - and correct it where it's wrong. (It's its own git
repo: commit only when the user says so.)

## How the project works
- `roms/joyjoy.zip` (the original game, never modified or committed), `roms/neogeo.zip` (MVS BIOS), `roms/aes.zip`
  (ngdevkit's open AES BIOS). `tools/hackbuild.py` applies `patches/*.py` (in name order) and writes `build/roms/`
  (MVS) and `build/aes/` (AES cartridge + software list). `./run.sh` builds and plays (AES by default).
  `tools/hackbuild.py --release` makes a release build: the debugging tools left out (patches read `HACK_RELEASE`;
  patch 590's LEVEL_SELECT_IN_OPTIONS and DEBUG_PAUSE). Every other build - run.sh, regress - is a development build.
- A patch = `NAME`, `DESCRIPTION`, `apply(rom)`: `rom.write(addr, new, expect=old, why=...)` (fails loudly if the
  ROM doesn't match), `rom.place_code(asm)` (assembles into free space, 0x30600+), `rom.alloc`, tile helpers.
- Saves: `sta/aes/NAME.sta` (MAME save states, not committed). Tests: `tests/clips.txt` + `tests/clips/*.inp`,
  replayed by `python3 tools/regress.py` (crash check of every save + recorded clips, compared with a baseline).

## Standing rules (the user's - follow them)
- **Commit and push only after the user confirms.** Commit messages end with the Co-Authored-By line the session
  gives. Keep `TODO.md` up to date as work is done - but it's local for now (git-excluded via `.git/info/exclude`,
  the user's call 2026-10-25): never commit it until they say so. (The GitHub remote is being set up by the user.)
- **AES and MVS both get the new game** (the user, 2026-12-05: "these changes need to be live for the mvs mode
  too" - for home arcade setups, MVS being cheaper than AES; not real arcades). Until Beta 1 every patch was gated
  AES-only on 0x10FD82; patch 590 now points the patches' checks at "home console" on both. The MVS keeps its
  coins: no credits = attract with INSERT COIN; a credit (or BIOS free play) = PRESS START and the title menu;
  starting and continuing use a credit; no title countdown (the user's picks). Check new work on both machines.
  Anything that permanently changes the game - overwriting text or graphics, rather than adding new ones in free
  space - needs their permission first.
- **New code goes in the newest / last patch. Never grow or shrink an earlier patch's code**: it moves every later
  patch's placed code, and save states (which hold return addresses into patch code) crash. Hook an old patch's
  code from the newest patch instead (find its bytes in the ROM by pattern). Text edits must keep their lengths.
- **After the user confirms a change, set up a test**: they record `./run.sh -- -state SAVE -record NAME.inp`; copy
  it from `recordings/` to `tests/clips/` (MAME overwrites recordings), add a line to `tests/clips.txt`, run
  `python3 tools/regress.py --no-build --accept NAME`, commit after they say yes.
- **The user checks visuals.** For how something looks or moves, give them `./run.sh` commands, PNGs or GIFs
  (`open -a Safari file`) rather than long headless capture loops - they're token-conscious. Mock things up
  (Python-rendered GIFs over a screenshot, or live Lua previews) before big ROM work, and get their pick.
- **Missing saves: let the user make them** - say none exists, offer the nearest; don't build Lua room-jump hacks.
  (Saves can also be made after a give-item Lua script: Shift+F7 in MAME.)
- **Show unused art before overwriting it**; free tiles only after proving them unused (census + poison test).
- **Keep charming translation quirks** - fix real typos, but ask before "correcting" fan-favourite oddities.
- **"Secret todo" items go in `SECRET_TODO.md`** (git-excluded via `.git/info/exclude`) - never in TODO.md, commits
  or public docs.
- Use the session scratchpad for temporary files, not /tmp. Ask before fixing anything unasked-for that changes the
  game's feel; explain options plainly (the user isn't a programmer - no jargon dumps), recommend one.
- Never send the user's email anywhere.

## Working style that went well
- Find code fast with headless MAME + Lua (write taps, VRAM reads, input injection) - see the lessons doc.
- Tunable knobs at the top of each patch (with comments in plain words), and live tuning probes in
  `tools/probes/` (e.g. a Lua script that pokes ROM values with `write_direct`) so the user can feel values before
  they're fixed.
- Before a full regression, confirm the build said "Built ..." (a patch mismatch otherwise leaves the old build).
- zsh doesn't word-split `$var` - use `${=var}` (it once silently broke a whole test loop).
