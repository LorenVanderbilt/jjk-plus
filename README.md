# Joy Joy Kid Plus

A fan update of **Puzzled / Joy Joy Kid** (SNK, 1990), the Neo Geo's falling-block puzzle game where you clear the
way for a balloon to float to the top of the well. It keeps the untouched original and adds **1 PLAYER PLUS**, a new
way to play the story with modern controls on a bigger, redrawn screen, plus a title menu, a new translation and many
quality of life fixes. It plays on the Neo Geo **home console (AES)** and on an **arcade MVS**, on real hardware or in
an emulator.

**Status: Beta 1.** Get it from the [itch.io page](https://powerwindows.itch.io/joy-joy-kid-plus). Feedback welcome:
open an issue here, or leave a comment on the itch.io page.

## What's changed

**1 PLAYER PLUS**
- The full game that ditches the original's split screen in favor of a redesigned, larger, better 1 player experience.
- A bigger well with redrawn blocks, centred on the screen, with an updated HUD.
- Rotate both ways (A / B), hold a piece (C), hard drop (Up), and the LIGHTNING BALL on D.
- An in-game pause menu that includes RESUME, GHOST ON / OFF, RESTART, QUIT.
- A ghost piece shows where the falling piece will land (switch it off in the pause menu).
- The next three pieces shown, a lock delay that gives you more time to move the fallen piece, and smoother animations.
- Its own redesigned character select set in the story's world, its own how-to-play, and the gods' scenes and the
  ending redrawn for the new layout, with the gods' dialogue retranslated.

**In every mode**
- The Japanese **Joy Joy Kid** title + logo for every region, shaded, with "Plus" floating up under it.
- Boots straight to the title (the story plays if you wait); a button skips the logo's build-up.
- A title menu: ORIGINAL GAME, 1 PLAYER PLUS and OPTIONS (difficulty, and a sound test with the music, voices and
  sound effects).
- The opening story retranslated. The original game keeps SNK's English everywhere else.
- High-score names with 4 letters; the name entry has more time, digits, and B to go back a letter.

**Works on both AES and arcade MVS**
- AES: press Start to jump in!
- MVS: insert a coin (or set the machine to free play) and press Start for the title menu. Each game uses a credit,
  and continuing or a second player joining in uses one too, as in the original.

**Tested so far:** a BackBit Platinum cart on a CMVS, MAME, the Analogue Pocket and RetroArch (FinalBurn Neo).
Reports from the other systems are very welcome.



## Playing it

You need your own copy of the original game: the MAME ROM set **joyjoy**. Nothing here contains game data.

**The easy way:** the [web patcher](https://lorenvanderbilt.github.io/neogeo-patcher/?game=jjkplus). Drop in your
`joyjoy.zip` (or a Darksoft-style `joyjoy` folder), pick what you play on (RetroArch, MAME, BackBit Platinum, MiSTer,
Analogue Pocket) and download a ready zip with a README that says where each file goes and which settings to use.
The patching happens in your browser: nothing is uploaded.

**Offline or by hand:** the patch kit on the [itch.io page](https://powerwindows.itch.io/joy-joy-kid-plus) has the
same patcher as one file that works offline, plus an xdelta patch per file, the original files' checksums and the
same per-system steps. The patches change these files of the set; check yours match before patching:

| File | Size | CRC32 | SHA-1 |
|---|---|---|---|
| 021-p1.p1 | 524288 | 39c3478f | 06ebe54c9c4e14c5c31e770013d58b7162359ecc |
| 021-s1.s1 | 131072 | 6956d778 | e3757776d60dc07d8e07c9ca61b223b14732f860 |
| 021-m1.m1 | 262144 | 5a4be5e8 | 552f025ce0d51c25f42e1a81cf0d08376ca5475d |
| 021-c1.c1 | 524288 | 509250ec | d6ddb16d8222088f153a85a905bcb99541a5f2cf |
| 021-c2.c2 | 524288 | 09ed5258 | 6bf50cd10236e29146b49e714a0e0ebcfe30a682 |

Play it as the Neo Geo **AES** (home console) or **MVS** (arcade). For MAME, put the patcher's `jjkplus` folder
inside your MAME folder (the one with your `roms` folder, which holds the BIOS files neogeo.zip and aes.zip) and
double-click one of its launchers: `Play home console AES` or `Play arcade MVS` (`.bat` on Windows, `.command` on a
Mac). Or run the same thing yourself from the MAME folder:

```
mame aes -hash jjkplus -rompath "jjkplus;roms" -cart jjkplus
mame ng_mv4f -hash jjkplus -rompath "jjkplus;roms" -cart1 jjkplus
```

`-hash jjkplus` is needed because the Plus graphics files are bigger than the original's, and MAME refuses them
without it. Plain `mame joyjoy` still plays your original game.

## Building it yourself

The hack is a set of patches (`patches/*.py`) applied to the original ROM set, which you supply.

- Put the original `joyjoy.zip` (MAME set) in `roms/`, with `neogeo.zip` (BIOS) and `aes.zip` (ngdevkit's open AES
  BIOS, from any ngdevkit example's `build/rom/`).
- `./run.sh` builds `build/` and plays it in MAME as the AES (`./run.sh --mvs` for an arcade MVS).
- `python3 tools/hackbuild.py --release` makes a release build (the debugging tools left out);
  `python3 tools/release.py` makes the release files (the web patcher's data, the patch kit, ready packages) in
  `dist/`.
- `python3 tools/regress.py` replays every save and recorded test clip and compares the screens with a baseline.
- Needs Python 3, MAME, xdelta3 (for releases) and ngdevkit's `m68k-neogeo-elf` toolchain.

---

Puzzled / Joy Joy Kid (c) 1990 SNK. Joy Joy Kid Plus is an unofficial fan project by Loren Vanderbilt III, not
affiliated with or endorsed by SNK.
