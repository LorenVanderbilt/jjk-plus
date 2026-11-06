# Lessons from Blue's Journey Plus

What the Blue's Journey hack (`../blues-journey-plus`, Sept-Oct 2026, ~110 patches) taught about the Neo Geo,
MAME and how to work. Addresses marked *(BJ)* are Blue's Journey's - Puzzled's own will differ; everything else is
the hardware / tooling and carries over. See also `docs/neogeo_dev_notes.md` (community notes: sprite budget,
wrap, sticky bit, interrupts).

**Superseded for hardware / tools by `../neogeo-notes/findings.md`** (shared by all the Neo Geo projects, kept
current - 2026-11-05). Two things below turned out wrong there: palette writes are *not* fine at any time (only in
the vblank, or they streak on real hardware), and MAME 0.289's write taps do catch palette RAM.

## The hardware, as it mattered
- **68000 program ROM** (`021-p1.p1`): stored byte-swapped in the file (hackbuild swaps it). The header's vectors:
  0x64 = vblank handler (Puzzled: 0x12C6). Free space = the 0xFF tail (Puzzled: 0x3051E-0x7FFFF).
- **Work RAM** 0x100000-0x10FFFF. The BIOS's area is near the top (0x10FD80+): `0x10FD96` P1 buttons now /
  `0x10FD97` new presses (active-high; bits 0-3 up/down/left/right, 4-7 A/B/C/D), `0x10FD9C`/`9D` P2,
  `0x10FDAE` BIOS user mode (0 init, 1 title/demo, 2 game). Look for spare RAM (never written) before using any.
- **VRAM** through the LSPC: write the address to `0x3C0000`, data to `0x3C0002` (auto-increments by the modulo at
  `0x3C0004`); reading `0x3C0002` after setting the address reads VRAM back. Never touch VRAM from an interrupt while
  the main code might be mid-write (the address register is shared) - do it in the main loop after the vblank wait.
  - SCB1 (0x0000-0x6FFF): 64 words per sprite = 32 tiles x (tile word, attribute word). Attribute: palette (high
    byte), tile number bits 16-19 (bits 4-7), auto-animation (bits 2-3: 4 / 8 frames), v/h flip (bits 1/0).
  - SCB2 0x8000+ shrink, SCB3 0x8200+ y / sticky (bit 6) / height, SCB4 0x8400+ x. 380 sprites; **96 per scanline**
    (the highest-numbered drop first); higher sprite numbers draw on top. Sticky chains = a wide object or a
    background layer of 16-px strips.
  - Tile numbers above the C ROMs' size wrap (masked) - a map's "0xF1144" draws tile 0x1144.
- **Palettes** at `0x400000 + n*32` (16 colours a palette, colour 0 transparent; `0x401FFE` = the backdrop colour).
  Palette writes are cheap and can be done any time - the basis of most "animation without tiles" tricks.
  MAME write taps miss palette RAM (poll it instead). A colour word: dark bit 15, then R/G/B low bits 14/13/12, then
  4-bit R, G, B.
- **The LSPC's tile auto-animation clock** (REG_LSPCMODE `0x3C0006`, high byte = frames per step - 1) is one for the
  whole screen; games set it (BJ had a per-stage table). Auto-animated tiles move all at once in 4 / 8 steps.
- **Fix layer** (`021-s1.s1`, 8x8 tiles, always on top): HUD and text. Tiles 32 bytes each, odd column layout
  (see hackbuild's FIX_COLUMN_BYTE).
- **Sprite tiles** (`021-c1/c2`, 16x16, 4 bpp in bitplane pairs - hackbuild's sprite_tile / put_sprite_tile handle it).
- **Sound**: the Z80 driver (`021-m1.m1`) takes one-byte commands; the 68k queues them (BJ: 0xA27A), the vblank hands
  one a frame. BJ's driver: 0x04-0x23 music, 0x24-0xEF effects, 0xFF stop all (SNK's own driver may differ). A
  sound test lists them (BJ's title menu has one; docs/sfx_labels.csv was the user's naming sheet).

## Tools (copied here, adapted)
- `tools/hackbuild.py` - the build (see its docstring; Alpha Denshi's frame helpers are off until Puzzled's sprite
  format is known). `rom.place_code()` assembles with the m68k-neogeo-elf toolchain (ngdevkit).
- `tools/regress.py` / `regress.lua` - every save played headless (crash / hang check, 3 snapshots) and every
  recorded clip replayed, compared with the accepted baseline; `build/regress/index.html` to look through.
  Fill in regress.lua's FAULT (the exception handlers' spin) and VBLANK_WAIT (the main loop's wait) for Puzzled.
- `tools/find_writer.py` - replays a recording under MAME's gdb stub and stops on the instruction that makes a RAM
  byte reach a value.
- `tools/png_tiles.py` - PNG read/write, Neo Geo colour conversion.
- In `../blues-journey-plus/tools/probes/`: live preview / tuning Lua scripts worth copying as templates
  (ride_grid_preview.lua pokes a ROM value live with `write_direct_u16`; boomerang_tune.lua tunes several; the give_*
  scripts put an item in hand so a save can be made with it), and tools/ice_path_editor.html (a drag-and-drop
  placement editor over a screenshot, giving the user a line to paste back).

## Headless MAME + Lua (the main way to find things)
```
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy mame aes -hash build/aes -rompath build/aes -cart joyjoy -window \
  -video none -sound none -nothrottle -skip_gameinfo -noautosave [-state NAME] -autoboot_script X.lua \
  -snapshot_directory DIR
```
- ~25-30x speed. `manager.machine.video:snapshot()` works with `-video none`. Keep the frame callback in a global
  (`SUB = emu.add_machine_frame_notifier(...)`), and **exit from the script** (`manager.machine:exit()`).
- With `-state`, never pass `-seconds_to_run` (it counts the save's own machine time - MAME quits at once); without a
  state use a huge value. Add `-window` even with `-video none`. Clear the snapshot directory each run.
- **A Lua error leaves MAME running forever** - and a straggler makes new runs print nothing:
  `pkill -9 -f "mame aes"`.
- AES inputs: `manager.machine.ioport.ports[":ctrl1:joy:JOY"].fields["P1 A"]` (P1 B/C/D, P1 Up/Down/Left/Right);
  Start/Select: `ports[":ctrl1:joy:START_SELECT"].fields["P1 Start"]`. MVS: `":AUDIO_COIN"` "Coin 1",
  `":edge:joy:START"` "1 Player Start".
- **Who writes X**: `space:install_write_tap(lo, hi, "name", function(offset, data, mask) ... end)` + read
  `cpu.state["PC"].value` and registers (A0-A6 often point at the source data / the object). Works for RAM and the
  VRAM registers (catch the tile number written to `0x3C0002`, read the source pointer). Not for palette RAM.
- **Change ROM live** (previews): `program_space:write_direct_u16(addr, value)` (a region write isn't seen by the CPU).
- Objects: BJ kept 0x80-byte object slots (code pointer at +4, frame at +8, y/x at +0/+2 as 0x4000 + px*128).
  Find Puzzled's by watching RAM while things move.
- Forcing scenes (jumping into a room by setting PC at the vblank wait) works but the user prefers making saves.

## How the work was done (the patterns that held up)
- **Every patch states its expectations** (`expect=`), so a change elsewhere fails the build instead of corrupting.
- **New code last; hook, don't grow.** Address patterns (`bytes(rom.data).find(pattern)`, asserted unique) let a
  late patch re-point an earlier patch's call without moving anything.
- **Free tiles are precious.** Prove a tile unused before reusing it: a census of VRAM tile writes through the attract
  cycle and many saves, then a poison test (fill them solid, re-run every save and clip; free only if nothing
  changes), then show the user. Reuse existing tiles with new palettes where possible.
- **Palette tricks instead of tiles**: colour cycling for motion (BJ's travel ride grid: a sweeping diagonal chain of
  squares from the grid's own tiles repainted into colour slots, 45 borrowed palettes, code stepping it), tints,
  fades, fake transparency.
- **Maps**: BJ's backgrounds were the map engine's strips fed from run-length-packed quarter-block maps - decoding
  and re-encoding them allowed new platforms and re-laid scenes as pure data. Objects came from per-stage lists
  (kind + position). Expect Puzzled to have its own formats - find them the same way.
- **Text**: find strings, rewrite in place keeping lengths (or relocate); the font's character set limits
  punctuation (BJ's had no colon).
- **Timing feel**: frame counts and speeds as named knobs; let the user tune them live, then fix them.
- **Tests**: one recorded clip per confirmed change, plus the save sweep; the regression catches knock-on effects
  (a "same size" data edit can still change other scenes that share it).
- **Saves go stale** when patch code moves; check a failing old save against its own day's build before calling it a
  bug, and remake it.

## Polish ideas that worked in Blue's Journey (candidates here too)
Title menu (NEW GAME / OPTIONS / CONTINUE) with level select, sound test with named tracks, difficulty; a pause menu
(restart level, quit to title); no timers on NPC / shop screens; a cleaner HUD; text and translation fixes; clean
screen transitions (black at once, the new screen shown whole); score pop-ups in one style; smoother animations
(faster tile-animation clock where it steps, more frames); a memory-card save (hidden for the beta until tested on
hardware); credits for the hack.
