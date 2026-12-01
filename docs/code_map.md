# Puzzled / Joy Joy Kid - code map

What the groundwork (2026-10-25) found in the original program ROM (`021-p1.p1`, addresses as the 68000 sees them)
and work RAM. Found with headless MAME + Lua (write / read taps, RAM dumps, input injection) and the disassembly
(`m68k-neogeo-elf-objdump -D -b binary -m m68k` of the byte-swapped p1). "fp" = the player area being processed
(A6): P1 0x100600, P2 0x100910.

## Frame structure
- Entry (vector 0x122 / BIOS USER): 0x1000 dispatches on the BIOS user request 0x10FDAE.
- Init 0x115C: backdrop 0x401FFE = 0, BIOS FIX_CLEAR (0xC004C2), clears VRAM / RAM 0x100100-0x10F2FF.
- **Main loop 0x1222**: waits at **0x1226-0x122C** for 0x100544 (set by the vblank), sets 0x100549 (busy), runs
  **0x174A** (the top mode dispatch), clears 0x100549. -> regress.lua VBLANK_WAIT = {0x1226, 0x122C}.
- **Vblank 0x12C6**: frame counter **0x100545** (+1 a frame). If the main loop is still busy (0x100549) it only
  reads inputs (0x144E). Otherwise: per player (P1 then P2) 0x1588 (grid -> VRAM for dirty rows), 0x95B2, 0x1556;
  the 18 objects (0x10E000, 0x80 bytes each, active if word +0 != 0, run by 0x14FA); the sprite update list
  (0x100100); a second VRAM list (0x100500, not yet decoded); the fix-layer text queue (0x100304, pointer at 0x100300); inputs.
- **Faults**: bus / address / illegal go to the BIOS (0xC00402...); divide-by-zero, CHK, TRAPV, line A/F spin at
  **0x346** (`bra.s *`). -> regress.lua FAULT = {0x346, 0x347}.
- Top mode **0x100546** (dispatch at 0x175A): 0 = attract (0x6F98), 1 = game start (0x6D46), 2 = 0x176A,
  3 = playing (0x179E).

## Attract loop (mode 0) - goal 3
State byte **0x1006F0**, jump table at **0x7018** (20 steps). Seen order (export): 0-1 setup (step 0 loads all 256
palettes from ROM 0x2E51E), **2 = story** (~27 s), **3 = title: region check at 0x723E**, 18-19 = Puzzled logo,
9 = title shown, 14-16 = high scores, back to 0. Japan: 3 -> 4..8 (the "Joy... Joy Joy Kid" build-up) -> 9.
P1/P2 Start anywhere in the loop starts a game (mode 1).

## Players
Each player area is 0x310 bytes (P1 0x100600-0x10090F, P2 0x100910-0x100C1F):
- +0x00-0x0F the falling piece as a 4x4 cell pattern; +0x10-0x2F per-row "redraw" flags; +0x30-0x33 full rows.
- +0x3C x, +0x3E y (pixels), +0x40 fall speed (max 0x700), +0x44 current speed, +0x48 timer.
- +0x68 buttons held, +0x69 new presses, +0x6A presses with auto-repeat (vblank 0x144E from BIOS 0x10FD96/97,
  P2 0x10FD9C/9D). Bits: 0 up, 1 down, 2 left, 3 right, 4 A, 5 B, 6 C, 7 D.
- +0x6C the player's state (sub-mode), +0x6E piece type (0-6), +0x6F rotation (0-3), +0x73 next piece type,
  +0x76 row-clear timer, +0x88 count of cells that fell.
- **+0x100-0x29F the well grid**: 16 bytes a row (2 wall columns, 12 playable, 2 wall), 26 rows, then floor.
  Cells: 0 empty, 1 wall / unbreakable, 1-7 piece colours (the piece type + 1), 0x08+ obstacles (0x13 red bricks,
  0x11, 0x14-0x19 other colours), 0x20/0x21 = cells being cleared.
- **+0x306 level number 0-119**, +0x307 stage (level / 10, minus 6 for the second 60), +0x308 floor (level % 10),
  +0x309 ?, +0x30A playing flag.

## Gameplay code - goals 5, 11
- Piece control ~0x2D00-0x2FE2: soft drop if Down alone is held (0x2DCC); **A rotates** (0x2DF0: rotation + 1,
  sound 0xD7, collision test 0x302E, nudges +-8 px if blocked, else undo); B: the L-BALL (below); left /
  right from +0x6A (0x2EA4, +-8 px). Landing 0x2F92 -> **0x3066 locks the piece into the grid**.
- **B fires the L-BALL** (lightning ball) during play (0x1FDC: when the meter +0x304 >> 2 is non-zero; sound
  (n - 12) then 0xF3; +0x81 = 1). The balloon's escape: when its y (object +0x0E) <= 32, +0x75 = 1 (0x3AB0);
  sub-mode 12 then goes to 13 (0x2022).
- **Piece states** (+0x6D, dispatcher 0x2AE2, table 0x2AEE): 0 set up (0x2B0A), 1 spawn (0x2BFC: next -> current,
  x 48, y 16), 2 falling (0x2D60), 3 row clear (0x3176), 4 0x327C, 5 cells settling (0x32A8), 6 0x335A.
- **Piece shapes at 0xA000**: 16 bytes (4x4) per (type x 4 + rotation); 7 types (I, T, L, J, S, Z, O), cell value =
  type + 1. Rotating the other way = rotation - 1. Next piece +0x73 -> current +0x6E (0x2C62); the attract demo uses
  scripted pieces (0xB25A).
- Piece sprite 0x310C: tile **0x91** = a block, 0x80 = empty, palette by type from the table at 0x3168.
- Row clear 0x3174: 23-frame timer +0x76, sound 0xD9, 0x3202 turns full rows' cells into "clearing" values via the
  table at 0xA408, 0x323A empties them.
- **Gravity 0x32A8 - the "everything collapses" rule**: every other frame, bottom-up over 22 rows x 12 columns, a
  piece cell (value 1-7) with an empty cell below drops one row; obstacles (0x08+) stay. Infinite Mode replaces this
  with Tetris row shifting.
- Collision 0x302E (piece 4x4 vs grid at x/8, y/8).

## Levels - goals 6, 10
- **Layouts at 0xCB0A**: 120 levels x 512 bytes (32 rows x 16, the grid's own format, copied raw by 0x1E96). Level
  59 spells "LAST"; levels 60-119 are a second pass (new layouts) over the same 6 stages' looks.
- Level number +0x306; stage / floor derived at 0x2614 and 0x82E6. 60 -> a special scene (0x2642), 120 -> the
  ending (0x2662 -> 0x907C).
- **Player sub-modes** (+0x6C, dispatcher 0x19EA, table 0x19F6): 3-4 the character select (0x1B24 / 0x1BB0; Up /
  Down swaps, A or a 320-frame timer confirms), 8 the level load (0x1E74), 12 playing (0x1FCA), 13 floor cleared
  (0x2066: level + 1), 15 the bonus count (0x2168; floor +0x308 = 9 -> 16, else 25 = next floor), 16 the stage-end
  scene (0x5C0A).
- **The kid** +0x309: 0 Rad (boy), 1 Am (girl). Chosen at the start; the game swaps kids at level 60 (0x613C).
- **Stage-end scenes** (sub-mode 16) use the well area: a god's dialogue (scene state +0x7A), then the tower map and
  the next stage's brick-collapse intro. Each follows a script picked by stage (+0x307), + 6 for Am, 12 at level
  120: English table 0x2C73A (Japanese 0x2B52A), words 0x01nn = the god says line nn, 0x00nn = the kid says line nn,
  0x8000 = the god's **test**, 0xC000 = a special part (stage 6, the ending), 0x4000 = the end. Tests (a
  platforming climb against a 50-count timer): stage 3 and 5 for each kid - Rad: Mars (after level 29), Jupiter
  (49); Am: Uranus (89), Pluto (109).
- The game-start how-to-play is game mode 1 (0x6D46: skipped by A or BIOS byte 0x10FD8B); its per-player setup
  0x7A3A resets the floor byte (0x7A6E).
  How it runs (found 2026-11-28): P2's area (fp 0x100910) runs the caption side - its step +0xFA (table 0x6DC4:
  0x6DD4 set-up, 0x6E7E first demo, 0x6EC6 second, 0x6F3E end), a timer +0xEE (0x400 frames, then 0x180), captions
  via 0x8F24 (story entries 7-10) at timer 0x280 / 0x380; it starts objects (slots 0x100638 + 0x100 each: type in
  +0x1F, on in +0x1E) - types 14, 15, 17, 16, 19 for the first demo, 14, 15, 17, 19, 18 for the second (the stick,
  the buttons, the kids). P1 (fp 0x100600) plays the demo with +0xF8 = 3 (first) / 4 (second: 0x1006F8 = 4,
  0x10064E = 0x1200): its well from 0xB29A + 512 x (mode - 1), its pieces from 0xB25A[mode - 1][+0xF9], and its
  presses from a script (0x7AD0, each frame): table 0x7B3A[mode - 1] (mode 3: 0x80C2, mode 4: 0x8162), entries
  (frame word, directions byte, buttons byte) - when the frame count +0xEA reaches an entry's frame, +0x69 (presses)
  = its buttons byte and +0x68 / +0x6A = its directions & 2 / & 12, for that frame only. The 1P Plus controls read
  +0x69 too (bit 0 Up, 4 A, 5 B, 6 C, 7 D - patch 100), so a script can press them all.

## Text - goal 7
Font: a tall 8x16 font in the fix layer, top tile + bottom tile (+0x10): A-J 0xA56-0xA5F, K-Z 0xA70-0xA7F,
`,` 0xA90 `.` 0xA91 `?` 0xA92 `!` 0xA93 `'` 0xC0B, digits 0-9 0xA94-0xA9D, space 0x420 (palette 7 in the story).
Japanese characters are 16x16 (4 fix tiles). The small 8x8 font (the copyright line, palette 0): A-Z 0xA00-0xA19,
0-9 0xA1A-0xA23, `!` 0xA24 `(c)` 0xA25 `-` 0xA26 `.` 0xA27 `/` 0xA28 `?` 0xA29, an arrow 0xA2B.
Fix rows on screen: row 2 is the top visible row (y = (row - 2) x 8), row 29 the bottom.
- **Story** (0x8F24, region check 0x8F2A): Japanese table 0x2C244, English **0x2DBE4** - pointers to (VRAM addr,
  chars per line - 1, lines - 1, tile words). 13 entries (7 story captions, 4 how-to-play, 2 empty).
- **Dialogue** (typed, 0x8DD4): Japanese 0x2B64E, English **0x2C86A** - pointers to (VRAM addr, attribute, tile
  words; 1 = new line, 0 = end). 68 entries. Drawn by 0x8D84 (Japanese) / 0x8D28 (English, region check 0x8E68).
- Fixed messages (STAGE / FLOOR / READY, HUD...) via 0x8E7C / 0x8EBA.
- Region checks (0x10FD83, 0 = Japan): 0x723E title logo, 0x8F2A story text, 0x8DFC / 0x8E68 dialogue, 0x8BB4
  voice table (0x8BAA: Japan E8/EB, export EE/F1), 0x7664 (attract step 12's caption: message 0x50 vs 0x44),
  0x88D0 / 0x8924 (message variants sent through the BIOS MESS_OUT 0xC004CE), 0x5E2C / 0x8620 (tables, not yet
  identified); 0x76C0 / 0x7A26 USA only.

## Sound
0x10054C = the command; **0x8BD2** queues it (ring at 0x10C800, index 0x10054A); the vblank sends one a frame.
Heard in the census runs: 00 07 18 20 23 25 26 28 29 2D-30 32-37 40-44 46 4F 60 62 64 65 D7 D9-E2 E4 E5 E8 EB EE
F1 F3 F6. Also sent by the code: 01 17 47 52 61 63 78 E7 FD FE FF. Known: 07 at boot, 7F on a reset request, 20 when
the attract loop starts, D7 rotate, D9 row clear, 18 then 40 / 41 when cells fall (0x3310), E8 / EB (Japan) and
EE / F1 (export) are per-player voices picked by the table at 0x8BAA.
- **What each command plays** (measured 2026-11-21: each alone from silence, a Lua write tap on the sound CPU's YM2610
  ports 4-7 - key-ons and ADPCM sample addresses; patches/460_sound_test.py has the lists): songs = FM (0x02,
  0x23-0x4F less 0x24 0x31 0x47 0x4B 0x4E, 0x5F = 0x02 again); 0x60-0x65 and 0x7F = SSG effects; 0x80-0x8A = one
  ADPCM-B sample each (the songs' long instrument notes), 0x8B-0xBF past that table (junk); 0xC0-0xFF = one
  ADPCM-A sample each, in address order: 0xC0-0xD6 the songs' drums / instrument hits, from 0xD7 (0x200) effects
  and voices (0xF2, 0xF7-0xFA also in songs). Voices (speech in their spectrograms): 0xE8 / 0xEB Japanese Rad / Am,
  0xEE / 0xF1 English Rad / Am (table 0x8BAA: region pair + kid). Copies: 0xE9 0xEA 0xEC 0xED 0xEF 0xF0 = 0xE4,
  0xFF = 0xFE, 0xD5 = 0xD3; 0x47 = 0xFB + 0xFC. 106 commands are silent.

## Display
- **The gray side bars**: BIOS FIX_CLEAR fills the fix layer with tile 0x20 and the game only overwrites the inner
  columns; this game's fix tile 0x20 is solid colour 2, and palette 0 colour 2 is 0x0888 (gray). Black bars = put
  blank tile 0xFF in fix columns 0 and 39 (and 1 / 38 where also gray) after each clear - no palette change.
- Palettes: all 256 loaded at once from 0x2E51E (8 KB); 112 of them are all zero in ROM (2, 12-15, 67, 75-79,
  87-95, 118-127, 147-159, 187-255) - candidates for new art, to confirm nothing writes them at run time.
- Text queue: fix words at 0x100304 (VRAM addr, count - 1, words...), sent by the vblank at 0x1420.

## Free space
How it was measured: a census of every tile number written to VRAM (Lua write tap; checked against a direct read of
sprite VRAM - they agree) over the attract loop (export, Japan BIOS, and a Japan-region read tap), random play with
continues pinned to 14 different levels, two full 1P runs through all 120 floors and the ending (export and
Japanese; each well emptied every 30 frames outside the dialogue scenes so every floor is won), and a 2P run to
floor 114. Plus RAM dumps every 60 frames in the 1P and 2P full runs.
- Program ROM: **0x3051E-0x7FFFF** (~318 KB) unused 0xFF; no code address points there (the one hit, 0x2FAAC, is
  palette data read as an instruction).
- Work RAM: **0x100C20-0x10C7FF** (~47 KB) never non-zero in any run, and no code names an address in it. Also
  0x10C900-0x10CFFF (1.8 KB).
- Sprite tiles (16x16): 4189 of 8192 drawn; **1321 blank and never drawn**. Best run: **0x1E7F-0x1FFF** (376 tiles
  in four stretches: 1E7F-1EC5, 1EC9-1F45, 1F49-1FC5, 1FC9-1FFF; the three-tile gaps hold small stray patterns,
  repeated every 0x80, never drawn - leave them). Others: 0x3A-0x7F (70), 0x81-0x8F, 0xF5A-0xF7F (38),
  0x137A-0x1398 (31), 0x13FC-0x141A (31), plus many 8-21 tile runs. 126 blank tiles ARE drawn (e.g. 0x80 = the
  piece's empty cell, 0x7, 0xFF, 0x1FF, 0x303-0x3F7 group) - never reuse those. The game never writes a tile number
  above 0x1FFF, so the AES set's sprite ROM could also be enlarged (new tiles from 0x2000) without anything old
  changing - AES-only, MVS untouched.
- Fix tiles (8x8): 1035 of 4096 drawn; **1432 blank and never drawn**: 0xD07-0xDFF, 0xE07-0xEFF, 0xF07-0xFFE (249
  each), 0x432-0x4FF (206), 0xC32-0xC93 / 0xC95-0xCFF, 0x361-0x3DF (127), 0x2FF-0x320, smaller runs.
- About 2700 non-blank sprite tiles and 1600 non-blank fix tiles were never drawn: scenes not reached (e.g. the
  gods' "tests"), the BIOS-style 8x8 font (fix 0x21-0x7A), unreached Japanese glyphs, possibly cut content (story-
  style pictures near 0x18xx-0x1Axx that differ from the ones the story shows). Show the user before touching any.
- **Sprite tiles: proven** (2026-10-26) - **1010 free tiles in tools/free_sprite_tiles.txt** (hackbuild's tile
  pool; biggest: 0x1EC9-0x1F45 and 0x1F49-0x1FC5, 125 each). The poison test: build the game with every candidate
  filled with a loud stripe pattern, play every save and clip (tools/regress.py --no-build; never --accept), look
  at what changed, find the tiles with a VRAM scan (every sprite's SCB1 entries - counting sticky / chained
  sprites, which take the chain's height, and the 4 / 8 tiles of auto-animated ones), drop them, repeat until
  nothing changes; then rebuild normally. It found blank tiles the game does show (the write census missed them):
  the title logo's sprite block corners (0x1380-0x13C4, 0x1488, 0x14B6...), the L-BALL explosion (0x280-0x370),
  the kids' continue-screen fall and splash (0x480-0x493, 0x5A0-0x5B3, 0x7A2-0x7E5) - whole stretches and their
  sprite-sheet blocks were dropped. Three rounds; the last: 1010 tiles poisoned, 64 runs, nothing changed.
- Fix tiles: not poison-tested yet (do the same before using any).

## Memory card and high scores
- **Card save** (BIOS CARD 0xC00468, card present when 0x380000 bits 4-5 are clear): one 64-byte file, game 0x21,
  sub 0, built at player +0x100 (0x8618 save, 0x869C load): a 20-byte title (0x8674 "JOY JOY KID", 0x8688 "PUZZLED")
  and 4 slots at +0x114, 4 bytes each: L-BALL meter (word), level, kid. Sub-mode 24 (0x8342) = the save screen
  after game over (SAVE TIME, YES / NO, STAGE x4 / EXIT; messages 0x40-0x4F, 0x57); sub-mode 2 (0x816A) = the load
  screen at game start (LOAD TIME; message 0x55-0x56); slot cursor +0x156 (0x857C), screen step +0x85.
- **High scores**: 0x100000, 10 entries x 16 bytes: +0 name (4 bytes, 3 used), +4 score (long), +8 level. Defaults
  0x1044 (10 bytes each), set by BIOS USER command 0 (0x1020). MVS backup RAM (header 0x10E: 0x100000, 0x100
  bytes); on AES not kept. Name entry: sub-modes 18-19 (0x233A, 0x239C; letter +0x104, position +0x105, name
  +0x100, spots table 0x244A), insert 0x2454. BEST PLAYERS rows: 0x7792 (row positions 0x783C).

## Pieces and buttons in play (used by 1 PLAYER PLUS)
- Player buttons: +0x68 held, +0x69 new presses (copied from the BIOS each vblank, 0x1448), +0x6A left / right
  with auto-repeat. Bits: 0 Up, 1 Down, 2 Left, 3 Right, 4 A, 5 B, 6 C, 7 D. In play the original reads A (rotate,
  0x2DF0), B (L-BALL, 0x1FDC), Down (fast fall, 0x2DCC), Left / Right (0x2EA4). On AES, Select pauses (0x18E2:
  +0x89, PAUSE blinks; the player's frame stops).
- The piece: type +0x6E, rotation +0x6F, next type +0x73, shape (4x4 bytes) at +0 (0x2C96, from 0xA000 + (type * 4
  + rotation) * 16), x +0x3C, y +0x3E (pixels), speed +0x40 / +0x44, sub-pixel +0x74, lock delay +0x71 (30 frames
  sliding), spawn wait +0x72. Collision 0x302E (d0 = x, d1 = y; Z clear = the row under the piece is blocked).
  Spawn 0x2BFC (its work from 0x2C0C: next -> current, a new next, x 48 / y 16, state + 1); lock 0x2F8C -> 0x3066.
- Sprites: the 18 object sprite entries at 0x10E000 (0x80 each; +0 = first sprite - 1, +2 x, +4 y, +0x20 the
  tiles; drawn by 0x14FA when +6 is set). P1 piece 0x10E000, NEXT 0x10E080; P2 0x10E480 / 0x10E500 (+0 set every
  frame, 0x1828 / 0x186C); 0x10E600-0x10E800 = P2's objects; 0x10E880 never used (1P Plus's hold). Sprite set-up
  list 0x100100 (0x2790: first - 1, SCB2, count - 1, x, y). Sprites 0x159-0x17C never drawn; P2's black panel is
  sprite 0x138 (drawn over P2's NEXT spot).
- Play-screen layout: the per-player position table 0x26DE (d0 = item -> P1 / P2 value: sprite bases of the well
  frame 0x12C / 0x134, blocks 0x11 / 0x21, wall 0x01 / 0x09; fix addresses 0x7022 / 0x7302 ...). The play screen's
  sprite chains: P1's frame 0x12D-0x134 (x 8: brick top, NEXT window, pillars, ledge), wall 0x002-0x009, blocks
  0x012-0x01D (half width), score panels 0x13D-0x140 (x 128, picture 48 at VRAM 0x4F40), P2's frame 0x135-0x13C
  (x 184), curtain 0x141-0x14C. All placed through the set-up list; objects through the runner (0x1542); text
  through the queue (0x1432); the well's fade fill writes the fix layer directly (0x27B0).
