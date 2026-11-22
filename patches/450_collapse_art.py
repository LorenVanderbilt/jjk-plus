NAME = "collapse-art"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the brick wall's collapse from the user's pictures (wider, smoother)"

# The user (2026-11-21): the brick wall that collapses before each floor is the original's width (its blocks peek out
# at the bigger well's sides), and choppy - their pick: they redraw it, wider, with in-betweens. From art/collapse/
# (tools/export_collapse.py writes the originals), when it's there:
#  * collapse_01.png - the standing wall; every other picture (in name order) - the collapse, 192 x 224 each.
# The game draws its pictures 2 (the wall) and 3-11 (the collapse, a new one every 8 frames - one held 16) into the
# collapse's sprites (0x8EBA, every frame while it's up - from the main loop, the vblank done), patch 210 moving
# them to DEBRIS. In 1 PLAYER PLUS that call draws the user's instead: the wall for picture 2 (the collapse's clock
# reset), and for 3-11 the collapse picture due by the clock (one more each call) - all of them spread evenly over
# WINDOW frames. Squares the same as an original tile keep it; the rest are new tiles.
# And the fade before it (the user, 2026-11-21): the tower map fades out (P1 sub-mode 7) and the wall fades in (8)
# under the fix layer's dither tiles over columns 12-26 (x 96-215) - the original's well, all of it, but not the
# bigger well's outer 4 px each side and its last 8 (x 92-95, 216-227). As patch 430 does in a god's scene: column 27
# copies 26 while it shows a fade tile, and columns 11 and 28 get 430's half copies (drawn only on their inner half).
WINDOW = 80                     # frames the collapse takes (the original's: from its picture 3 to the floor)
FADE_SUBS = (6, 8)              # P1's sub-modes, first to last: the map (where a god's scene's last fade leaves
                                # 430's copies behind - cleared here), the map fading out, the wall fading in
FADE_COLUMN = 26
FADE_TILES = (0x400, 0x407)     # the dither, darkest first (0x407: clear)
HALF_LEFT, HALF_RIGHT = 11, 28
FRAME_WORK = 0x126A             # jsr <an earlier patch's> (the main loop: the frame's game work)
P1_SUB = 0x10066C
ART = "art/collapse"
PICTURES = range(2, 12)         # the game's: the wall, then the collapse
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
PICTURE = 0x8EBA                # jmp <patch 210's> (pictures: d0 = which, d1 = its first sprite's tiles in VRAM)
DRAW = 0x8EC0                   # (a0 = the table: d0 the picture in it)
OLD_DEBRIS, DEBRIS = 0x141, 0x166   # the collapse's sprites: the game's, patch 210's
CLOCK = 0x10C08E                # spare RAM (word): calls since the collapse's first picture
BLANK = (0x00FF, 0x0000)        # the original's see-through square

import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from png_tiles import read_indices  # noqa: E402

spec = importlib.util.spec_from_file_location("p130", os.path.join(ROOT, "patches", "130_big_blocks_prototype.py"))
p130 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p130)
spec = importlib.util.spec_from_file_location("p170", os.path.join(ROOT, "patches", "170_hud.py"))
p170 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p170)
palette = lambda: p130.wall_palette(0)  # palette 0x60 (set at power-on)


def picture_words(rom, n):
    a = rom.u32(p170.PICTURES + 4 * n)
    cols, rows = rom.u16(a) + 1, rom.u16(a + 2) + 1
    return cols, rows, [[(rom.u16(a + 4 + 4 * (c * rows + r)), rom.u16(a + 6 + 4 * (c * rows + r)))
                         for r in range(rows)] for c in range(cols)]


def picture(rom, n):
    """The game's picture n (no flips in these) as colour indices."""
    cols, rows, words = picture_words(rom, n)
    px = [[0] * (16 * cols) for _ in range(16 * rows)]
    for c in range(cols):
        for r in range(rows):
            t, a = words[c][r]
            for y, line in enumerate(rom.sprite_tile(t | ((a >> 4) & 15) << 16)):
                px[16 * r + y][16 * c:16 * c + 16] = line
    return px


def fade_halves(rom):
    """Patch 430's half copies of the dither tiles (found by their pixels): right halves (for column 11), left (28)."""
    def px(n):
        at = n * 32
        return [[(rom.fix[at + rom.FIX_COLUMN_BYTE[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)]
                for y in range(8)]
    tiles = {}
    for n in range(len(rom.fix) // 32 - 1, 0x407, -1):   # (the last of any copies: 430's)
        tiles.setdefault(tuple(map(tuple, px(n))), n)
    halves = ([], [])
    for n in range(*FADE_TILES):
        p = px(n)
        halves[0].append(tiles[tuple(tuple([0] * 4 + r[4:]) for r in p)])
        halves[1].append(tiles[tuple(tuple(r[:4] + [0] * 4) for r in p)])
    return [h + [0xFF] for h in halves]


def fade_cover(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    halfl, halfr = (", ".join("0x%04X" % v for v in h) for h in fade_halves(rom))
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    work = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    cmp.b #{FADE_SUBS[0]},0x{P1_SUB:X}
    blo.w 9f
    cmp.b #{FADE_SUBS[1]},0x{P1_SUB:X}
    bhi.w 9f
    movem.l %d0-%d5/%a0/%a4,-(%sp)
    lea 0x3C0000,%a4
    move.w #0x{0x7000 + FADE_COLUMN * 32:X},%d5
    moveq #31,%d4
10: move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w %d5,(%a4)
    nop
    nop
    move.w 2(%a4),%d0
    move.w %d0,%d1
    and.w #0x0FFF,%d1
    cmp.w #0x{FADE_TILES[0]:X},%d1
    blo.w 12f
    cmp.w #0x{FADE_TILES[1]:X},%d1
    bhi.w 12f
    move.w %d5,%d1                     | column 27 copies 26...
    add.w #32,%d1
    move.w %d1,(%a4)
    move.w %d0,2(%a4)
    move.w %d0,%d1                     | ...and columns 11 and 28 its half copies
    and.w #0x0FFF,%d1
    sub.w #0x{FADE_TILES[0]:X},%d1
    add.w %d1,%d1
    move.w %d0,%d2
    and.w #0xF000,%d2
    move.w %d2,%d3
    lea halfl,%a0
    or.w (%a0,%d1.w),%d2
    lea halfr,%a0
    or.w (%a0,%d1.w),%d3
    move.w %d5,%d1
    sub.w #{(FADE_COLUMN - HALF_LEFT) * 32},%d1
    move.w %d1,(%a4)
    move.w %d2,2(%a4)
    nop
    add.w #{(HALF_RIGHT - HALF_LEFT) * 32},%d1
    move.w %d1,(%a4)
    move.w %d3,2(%a4)
12: move.w (%sp)+,%sr
    addq.w #1,%d5
    dbf %d4,10b
    movem.l (%sp)+,%d0-%d5/%a0/%a4
9:  rts
    .even
halfl: .word {halfl}
halfr: .word {halfr}
""", why="the fade into a floor (1P Plus): its cover as wide as the well")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: the floor fade's cover (1P Plus)")


def apply(rom):
    jmp = lambda a: bytes.fromhex("4EF9") + a.to_bytes(4, "big")
    fade_cover(rom)
    folder = os.path.join(ROOT, ART)
    names = sorted(n for n in os.listdir(folder) if n.startswith("collapse_") and n.endswith(".png")) \
        if os.path.isdir(folder) else []
    if len(names) < 2:
        return
    cols, rows, _ = picture_words(rom, PICTURES[0])
    known = {}
    for n in PICTURES:
        for column in picture_words(rom, n)[2]:
            for t, a in column:
                if (t, a) != BLANK:
                    known.setdefault(bytes(v for line in rom.sprite_tile(t | ((a >> 4) & 15) << 16) for v in line),
                                     (t, a))
    tables = []
    for name in names:
        px = read_indices(os.path.join(folder, name), palette())
        assert len(px) == 16 * rows and all(len(line) == 16 * cols for line in px), \
            "%s/%s: should be %d x %d" % (ART, name, 16 * cols, 16 * rows)
        words = [cols - 1, rows - 1]
        for c in range(cols):
            for r in range(rows):
                sq = [line[16 * c:16 * c + 16] for line in px[16 * r:16 * r + 16]]
                k = bytes(v for line in sq for v in line)
                if not any(k):
                    words += BLANK
                elif k in known:
                    words += known[k]
                else:
                    t = rom.add_sprite_tile(sq, why="the collapse: the user's art (%s)" % name, share=True)
                    known[k] = (t & 0xFFFF, 0x6000 | (t >> 16) << 4)
                    words += known[k]
        tables.append(", ".join("0x%04X" % w for w in words))
    m = len(names) - 1                              # the collapse's pictures
    assert rom.u16(PICTURE) == 0x4EF9
    old = rom.u32(PICTURE + 2)
    hook = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    cmp.w #0x{OLD_DEBRIS * 64:X},%d1
    bne.w 9f
    cmp.w #{PICTURES[0]},%d0
    blo.w 9f
    cmp.w #{PICTURES[-1]},%d0
    bhi.w 9f
    cmp.w #{PICTURES[0]},%d0
    bne.s 2f
    clr.w 0x{CLOCK:X}                  | the wall: the collapse's clock reset
    moveq #0,%d0
    bra.s 4f
2:  moveq #0,%d0                       | the collapse: the picture due
    move.w 0x{CLOCK:X},%d0
    addq.w #1,0x{CLOCK:X}
    mulu #{m},%d0
    divu #{WINDOW},%d0
    and.l #0xFFFF,%d0
    cmp.w #{m - 1},%d0
    bls.s 3f
    moveq #{m - 1},%d0
3:  addq.w #1,%d0
4:  add.w #0x{(DEBRIS - OLD_DEBRIS) * 64:X},%d1   | (patch 210's sprites)
    lea pictures,%a0
    jmp 0x{DRAW:X}
9:  jmp 0x{old:X}
    .even
pictures: .long {", ".join("p%d" % i for i in range(len(names)))}
""" + "".join("p%d: .word %s\n" % (i, t) for i, t in enumerate(tables)),
        why="the collapse (1P Plus): the user's pictures, spread over its time")
    rom.write(PICTURE, jmp(hook), expect=jmp(old), why="pictures: the collapse from the user's art (1P Plus)")
