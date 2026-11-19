NAME = "god-floor-edges"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the gods' scenes and tests fill the middle (the user's wider art)"

# The user (2026-11-18): in 1 PLAYER PLUS the gods' scenes and tests (P1 sub-mode 16) show the original's 128 px
# picture - 112 px of art with an 8 px dark blue strip in its edge tiles - in the 136 px between the panels (x 92-227),
# leaving dark gaps at the sides. Instead of walls, the user paints the pictures 12 px wider on each side
# (art/god_floors/*.png - tools: the layer pictures 136 x 224, see art/god_floors/README). First: the god of Mars.
# The pictures are two chains of 8 sprites (16 px tiles, 32 rows, scrolling): the back (0x002-0x009) and the front
# (0x012-0x019). Their edge columns' tiles (in each row, whichever the game has put there) are swapped for copies with
# the painted strip (the dark blue painted over), and the last 4 px of the strip go on a 1-sprite column beside each
# edge (x 80 / 224, only 4 px of it drawn), following the chain's height and scroll. Each kind of edge tile gets one
# strip (the game repeats its tiles), taken from the row where the most is painted; a tile with nothing painted stays
# as it was. An empty (see-through) edge tile is everywhere a layer has nothing, so its strips go by row, in the colours
# of the tile beside it (the user's fourth pillar on the left sits on one). The swap runs in the main loop (interrupts off around each VRAM access), the columns are placed through
# the sprite set-up list; both only in sub-mode 16 of a 1 PLAYER PLUS game.
ART = "art/god_floors"
# Every <god>_layout.json there, and the pictures it names (tools/export_god_floors.py writes them).
MARGIN_SPRITE = 0x022           # 4 sprites: the back's left / right, the front's left / right - P2's blocks' chain
                                # (P2 can't play; patch 130 borrows it as the well's lower half, only in a floor)
                                # (not 0x166+: the god's speech box is drawn there - patch 210's collapse sprites)
LEFT_X, RIGHT_X = 80, 224       # the columns' x (left: its last 4 px at 92-95; right: its first 4 at 224-227)
WELL_SHIFT = 88                 # (patch 110 moves sprites below 0x135 right by this in the set-up list: given less)
PAINT = 12                      # the painted strip's width (px) each side of the 112 px picture

SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
P1_SUB = 0x10066C
GOD = 16                        # P1's sub-mode: a god's scene / test
STAGE, KID = 0x100907, 0x100909   # P1's stage (0-5) and kid (0 Rad, 1 Am)
ACTIVE = 0x10C06E               # spare RAM: 1 while the columns are up
COVER = 0x10C06F                # spare RAM: 1 while the game's fade-in cover is up (the columns wait)
# The fade into a scene: the fix layer's dither tiles 0x400-0x406 (0x407: clear) over fix columns 12-26 (x 96-215),
# black for a moment - the original's last 8 px (dark blue) were never under it. Column 27 (x 216-223) now copies
# column 26 while it shows a cover tile (COVER: 1 while it's up - for whoever needs it).
# And the bonus screen before it is the full 136 px wide: its outer 4 px (x 92-95, 224-227) are covered too, in fix
# columns 11 and 28 - half under the panels - with copies of the dither tiles drawn only on their inner half.
FADE_COLUMN = 26
FADE_TILES = (0x400, 0x407)
HALF_LEFT, HALF_RIGHT = 11, 28
# The side panels: the new HUD (the user, 2026-11-19), as round GAME OVER's scene (patch 290): through sub-mode 16
# patch 290's copy of the sub-mode for patch 130's frame says 12 (a floor), so the frame and patch 170's HUD (which
# goes with it) stay up; the well's own checks still see 16 (NEXT / HOLD empty); the small next pieces are put away.
# The frame's stone columns, band and ledge would cover the wider pictures: hidden (its set-up list entry made 0 tall,
# after the other patches have added theirs) once the fade is black - until then the frame is the bonus screen's, which is full width (HOLD_FRAMES at most).
SUB_FRAME = 0x10C05F            # patch 290's copy of the sub-mode, for patch 130's frame
READY = 0x10C051                # patch 250's: the small next pieces shown (0: put away)
FRAME_SPRITE = 0x159            # patch 130's frame (9 sprites, a chain)
# The kid walks in from the left in front of the HUD's left frames (patch 170 draws them on 0x00E, below everything,
# for NEXT's piece): in sub-mode 16 the score panel's chain (patch 170 hides it in a floor - the same two frames, above
# the kid) is shown again, at the y the game last gave it.
# (Patch 140 also writes the frame's height itself, in the vblank before the list is written out - if the vblank runs
# past the picture's first lines, they showed the frame's top band. That write now says 0 tall too.)
CURTAIN_WRITE = "38BC8359" "39400002" "38BC585C"   # 140: move.w #<0x159's SCB3>,(a4) ; move.w d0,2(a4) ; (next)
SCORE_PANEL = 0x13D             # its set-up list entry starts 0x13C
SCORE_PANEL_Y = 0x10C048        # patch 170's: its SCB3 as the game last set it
HOLD = 0x10C070                 # spare RAM: frames left until the frame is hidden
# Speed (the user, 2026-11-19: slowdown in the god scenes once every god's table was in): each edge row's tile as
# last seen is kept, and only a row whose tile has changed is looked up and written - most frames, none.
CACHE = 0x10C600                # spare RAM: 4 columns x 32 rows of tile words (0xFFFF: unknown)
CACHE_OK = 0x10C071             # spare RAM: 1 while CACHE is good (cleared outside sub-mode 16)
HOLD_FRAMES = 40
FRAME_WORK = 0x126A             # jsr <patch 400's> (the main loop: the frame's game work)
LIST = 0x136A                   # jsr <...> (the vblank: the sprite set-up list)
SETUP_LIST = 0x100100
CHAINS = (0x002, 0x012)         # back, front
BLANK_TILE = 0x0080

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from png_tiles import neo_to_rgb, read_rgba  # noqa: E402


def strips(rom):
    """{(chain, side): {(row, tile): (edge pixels, margin pixels, painted, palette)}} from the user's pictures (side 0
    left, 1 right; row None = any row). An empty (see-through) edge tile is used in many rows for different things -
    its strip is taken row by row, in the colours of the tile beside it; any other tile has one strip, any row."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    found = {}
    for layout in sorted(n for n in os.listdir(os.path.join(root, ART)) if n.endswith("_layout.json")):
        lay = json.load(open(os.path.join(root, ART, layout)))
        god = lay["god"]
        for name in sorted(k for k, v in lay.items() if isinstance(v, dict) and "rows" in v):
            pic = read_rgba(os.path.join(root, ART, name + ".png"))
            chain = int(lay[name]["chain"], 16)
            pals = {int(k, 16): [neo_to_rgb(int(w, 16)) for w in v.split()] for k, v in lay[name]["palettes"].items()}
            for r, row in enumerate(lay[name]["rows"]):
                for side, key in enumerate(("left", "right")):
                    tile, attr = (int(v, 16) for v in row[key].split(":"))
                    tile |= ((attr >> 4) & 15) << 16
                    empty = not any(any(line) for line in rom.sprite_tile(tile))
                    p = (int(row[key + "_in"].split(":")[1], 16) if empty else attr) >> 8
                    pal = pals[p]
                    x0 = 4 if side == 0 else 116                  # the edge tile's 16 px in the picture
                    m0 = 0 if side == 0 else 132                  # the 4 px beyond it
                    zone = range(0, PAINT) if side == 0 else range(136 - PAINT, 136)
                    lines = pic[r * 16:r * 16 + 16]
                    painted = sum(1 for line in lines for x in zone if line[x][1])
                    if not painted:
                        continue
                    idx = lambda px: 0 if px[1] == 0 else min(range(1, 16), key=lambda i: sum(
                        (px[0][k] - pal[i][k]) ** 2 for k in range(3)))
                    edge = [[idx(line[x]) for x in range(x0, x0 + 16)] for line in lines]
                    m = [[idx(line[x]) for x in range(m0, m0 + 4)] for line in lines]
                    margin = [([0] * 12 + mm) if side == 0 else (mm + [0] * 12) for mm in m]
                    best = found.setdefault((chain, side), {})
                    k = (row.get("chain_row", r) if empty else None, tile, god if empty else None)
                    if k not in best or painted > best[k][2]:
                        if k in best and best[k][:2] != (edge, margin):
                            print("  (%s: tile %X on the %s has different strips in different rows - the fullest "
                                  "one is used)" % (name, tile, key))
                        best[k] = (edge, margin, painted, p if empty else None)
    return found


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    found = strips(rom)

    # the tables: per column, entries of 7 words - the row (0xFFFF: any), the tile, the new tile and its attributes
    # (palette - 0xFF: the row's own - and high bits), the margin's tile (0: none) and its attributes, the god
    # (0xFFFF: any; stage 0-5 + 6 for Am, as the stage-end scripts)
    tables = []
    for chain in CHAINS:
        for side in (0, 1):
            entries = []
            for (row, tile, god), (edge, margin, _, pal) in sorted(found.get((chain, side), {}).items(),
                                                                  key=lambda kv: (kv[0][0] is not None, kv[0][:2])):
                pal = 0xFF if pal is None else pal
                god = 0xFFFF if god is None else god
                new = rom.add_sprite_tile(edge, why="god floors: an edge tile, painted wider", share=True)
                mt = rom.add_sprite_tile(margin, why="god floors: the 4 px beyond an edge", share=True) \
                    if any(any(r) for r in margin) else 0
                for t in sorted({tile, new}):
                    entries.append((0xFFFF if row is None else row, t & 0xFFFF, new & 0xFFFF,
                                    pal << 8 | (new >> 16) << 4, mt & 0xFFFF, pal << 8 | (mt >> 16) << 4, god))
            # (rows first: a row's own strip wins over an any-row one)
            entries.sort(key=lambda e: e[0] == 0xFFFF)
            tables.append(entries)
    print("  god floors: %d edge strips painted" % sum(len(t) for t in found.values()))
    words = lambda e: ", ".join("0x%04X" % v for v in e)
    table_src = ""
    for i, entries in enumerate(tables):
        table_src += "t%d: .word %d\n" % (i, len(entries) - 1)
        for e in entries:
            table_src += "    .word %s\n" % words(e)

    jobs = []
    for chain in CHAINS:
        for side in (0, 1):
            jobs.append((chain + 7 * side, MARGIN_SPRITE + len(jobs)))

    # the fade's dither tiles, each in two half copies (the 0x407 slot: clear - tile 0xFF)
    def fix_px(n):
        at = n * 32
        return [[(rom.fix[at + rom.FIX_COLUMN_BYTE[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)]
                for y in range(8)]
    halves = ([], [])
    for n in range(FADE_TILES[0], FADE_TILES[1]):
        px = fix_px(n)
        halves[0].append(rom.add_fix_tile([[0] * 4 + r[4:] for r in px], why="god floors: the fade, right half"))
        halves[1].append(rom.add_fix_tile([r[:4] + [0] * 4 for r in px], why="god floors: the fade, left half"))
    halfl, halfr = (", ".join("0x%04X" % v for v in h + [0xFF]) for h in halves)

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    work = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    cmp.b #{GOD},0x{P1_SUB:X}
    beq.w 14f
    move.b #{HOLD_FRAMES},0x{HOLD:X}   | (armed for the next god)
    clr.b 0x{CACHE_OK:X}
    bra.w 9f
14: movem.l %d0-%d7/%a0-%a5,-(%sp)
    tst.b 0x{CACHE_OK:X}               | the rows' tiles as last seen: unknown at first
    bne.w 17f
    move.b #1,0x{CACHE_OK:X}
    lea 0x{CACHE:X},%a2
    move.w #127,%d0
18: move.w #0xFFFF,(%a2)+
    dbf %d0,18b
17:
    lea 0x3C0000,%a4
    moveq #0,%d7                       | (1: the fade is black this frame)
    clr.b 0x{COVER:X}                  | the fade's cover: column 27 copies 26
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
    beq.w 11f
    move.b #1,0x{COVER:X}
    cmp.w #0x{FADE_TILES[0]:X},%d1
    bne.w 11f
    moveq #1,%d7
11: move.w %d5,%d1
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
    move.b #12,0x{SUB_FRAME:X}         | the HUD stays up (patch 130 / 170: "a floor")...
    clr.b 0x{READY:X}                  | ...the small next pieces put away
    tst.b 0x{HOLD:X}                   | the wide frame held until the fade is black
    beq.w 15f
    tst.b %d7
    beq.w 16f
    clr.b 0x{HOLD:X}
    bra.w 15f
16: subq.b #1,0x{HOLD:X}
15:
    moveq #0,%d0                       | which god: the stage (+ 6 for Am)
    move.b 0x{STAGE:X},%d0
    tst.b 0x{KID:X}
    beq.w 13f
    addq.w #6,%d0
13: move.w %d0,%a1
    lea 0x{CACHE:X},%a2
    lea jobs,%a5
    moveq #3,%d7
1:  move.w (%a5)+,%d5                  | the edge column's SCB1 (row 0)
    move.w (%a5)+,%d6                  | the margin column's
    move.l (%a5)+,%a3                  | its table
    moveq #31,%d4
2:  move.w %sr,-(%sp)
    ori.w #0x0700,%sr                  | (no vblank between setting the VRAM address and using it)
    move.w #1,4(%a4)
    move.w %d5,(%a4)
    nop
    nop
    move.w 2(%a4),%d0                  | the row's tile...
    cmp.w (%a2),%d0                    | (as last frame: nothing to do)
    beq.w 6f
    move.w %d5,%d1
    addq.w #1,%d1
    move.w %d1,(%a4)
    nop
    nop
    move.w 2(%a4),%d1                  | ...and attributes
    moveq #31,%d3
    sub.w %d4,%d3                      | (the row)
    move.l %a3,%a0
    move.w (%a0)+,%d2
    bmi.w 5f
3:  cmp.w 2(%a0),%d0
    bne.w 31f
    cmp.w #0xFFFF,12(%a0)
    beq.w 32f
    cmpa.w 12(%a0),%a1                 | (this god's own)
    bne.w 31f
32: cmp.w #0xFFFF,(%a0)
    beq.w 4f
    cmp.w (%a0),%d3
    beq.w 4f
31: lea 14(%a0),%a0
    dbf %d2,3b
5:  move.w %d6,(%a4)                   | not one of ours: no margin
    move.w #0x{BLANK_TILE:X},2(%a4)
    nop
    move.w #0,2(%a4)
    bra.w 6f
4:  move.w %d1,%d3                     | (the row's palette, for attributes saying 0xFF)
    and.w #0xFF00,%d3
    cmp.w 4(%a0),%d0
    beq.w 7f
    move.w 6(%a0),%d2                  | the painted edge tile in its place
    cmp.w #0xFF00,%d2
    blo.w 41f
    and.w #0x00FF,%d2
    or.w %d3,%d2
41: move.w %d5,(%a4)
    move.w 4(%a0),2(%a4)
    nop
    move.w %d2,2(%a4)
    move.w 4(%a0),%d0                  | (what the row holds now)
7:  tst.w 8(%a0)                       | the margin
    beq.w 5b
    move.w 10(%a0),%d2
    cmp.w #0xFF00,%d2
    blo.w 42f
    and.w #0x00FF,%d2
    or.w %d3,%d2
42: nop
    move.w %d6,(%a4)
    move.w 8(%a0),2(%a4)
    nop
    move.w %d2,2(%a4)
6:  move.w %d0,(%a2)+
    move.w (%sp)+,%sr
    addq.w #2,%d5
    addq.w #2,%d6
    dbf %d4,2b
    dbf %d7,1b
    movem.l (%sp)+,%d0-%d7/%a0-%a5
9:  rts
    .even
halfl: .word {halfl}
halfr: .word {halfr}
jobs:
""" + "".join("    .word 0x%X, 0x%X\n    .long t%d\n" % (e * 64, m * 64, i) for i, (e, m) in enumerate(jobs))
        + table_src, why="god floors (1P Plus): the painted edge tiles and the 4 px beyond, each frame")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: god floors' edges (1P Plus)")

    at = rom.data.find(bytes.fromhex(CURTAIN_WRITE), 0x30600)
    assert at > 0 and rom.data.find(bytes.fromhex(CURTAIN_WRITE), at + 2) < 0, "patch 140's frame write"
    curtain = rom.place_code(f"""
    move.w #0x{0x8200 + FRAME_SPRITE:X},(%a4)
    cmp.b #{GOD},0x{P1_SUB:X}
    bne.s 1f
    tst.b 0x{HOLD:X}
    bne.s 1f
    move.w #0,2(%a4)                   | a god's scene, the fade over: the frame 0 tall
    rts
1:  move.w %d0,2(%a4)
    rts
""", why="god floors (1P Plus): patch 140's write of the frame's height - 0 in a god's scene")
    rom.write(at, jsr(curtain) + bytes.fromhex("4E71"), expect=bytes.fromhex(CURTAIN_WRITE[:16]),
              why="patch 140's frame height: through the god floors' check (1P Plus)")

    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    entry = lambda n, x, scb: (f"    move.w #0x{n - 1:X},(%a2)+\n    move.w {scb[0]},(%a2)+\n    clr.w (%a2)+\n"
                               f"    move.w #0x{((x - WELL_SHIFT) & 511) << 7:X},(%a2)+\n    move.w {scb[1]},(%a2)+\n")
    lst = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    movem.l %d0-%d4/%a0-%a2,-(%sp)
    lea 0x3C0000,%a0
    tst.b 0x{PLUS:X}
    beq.w 5f
    cmp.b #{GOD},0x{P1_SUB:X}
    bne.w 5f
    move.w #0x{0x8000 + CHAINS[0]:X},(%a0)     | the chains' shrink and height / y
    nop
    nop
    move.w 2(%a0),%d1
    move.w #0x{0x8200 + CHAINS[0]:X},(%a0)
    nop
    nop
    move.w 2(%a0),%d2
    move.w #0x{0x8000 + CHAINS[1]:X},(%a0)
    nop
    nop
    move.w 2(%a0),%d3
    move.w #0x{0x8200 + CHAINS[1]:X},(%a0)
    nop
    nop
    move.w 2(%a0),%d4
    lea 0x{SETUP_LIST:X},%a1
    move.w (%a1),%d0
    lea 2(%a1,%d0.w),%a2
""" + entry(MARGIN_SPRITE, LEFT_X, ("%d1", "%d2")) + entry(MARGIN_SPRITE + 1, RIGHT_X, ("%d1", "%d2"))
        + entry(MARGIN_SPRITE + 2, LEFT_X, ("%d3", "%d4")) + entry(MARGIN_SPRITE + 3, RIGHT_X, ("%d3", "%d4")) + f"""
    add.w #40,(%a1)
    move.b #1,0x{ACTIVE:X}
    bra.w 8f
5:  tst.b 0x{ACTIVE:X}                 | sub-mode 16 over: the columns hidden
    beq.w 8f
    clr.b 0x{ACTIVE:X}
    move.w #1,4(%a0)
    move.w #0x{0x8200 + MARGIN_SPRITE:X},(%a0)
    move.w #0,2(%a0)
    nop
    move.w #0,2(%a0)
    nop
    move.w #0,2(%a0)
    nop
    move.w #0,2(%a0)
8:  movem.l (%sp)+,%d0-%d4/%a0-%a2
9:  jsr 0x{prev_list:X}
    tst.b 0x{SYSTEM_MODE:X}            | after the list: the frame hidden in a god's scene, once the fade is black
    bne.w 10f
    tst.b 0x{PLUS:X}
    beq.w 10f
    cmp.b #{GOD},0x{P1_SUB:X}
    bne.w 10f
    movem.l %d0-%d1/%a0-%a1,-(%sp)     | (the list is written out after this)
    move.w 0x{SCORE_PANEL_Y:X},%d1     | the score panel's frames shown, in front of the kid...
    lea 0x3C0000,%a1
    move.w #0x{0x8200 + SCORE_PANEL:X},(%a1)
    move.w %d1,2(%a1)
    tst.b 0x{HOLD:X}                   | the frame 0 tall (patch 140 also writes it directly)...
    bne.w 15f
    move.w #0x{0x8200 + FRAME_SPRITE:X},(%a1)
    move.w #0,2(%a1)
15: lea 0x{SETUP_LIST:X},%a0
    move.w (%a0)+,%d0
    beq.w 12f
11: cmp.w #0x{SCORE_PANEL - 1:X},(%a0)
    bne.w 14f
    move.w %d1,8(%a0)
14: tst.b 0x{HOLD:X}                   | ...and in the list
    bne.w 13f
    cmp.w #0x{FRAME_SPRITE - 1:X},(%a0)
    bne.w 13f
    move.w #0,8(%a0)
13: lea 10(%a0),%a0
    sub.w #10,%d0
    bhi.w 11b
12: movem.l (%sp)+,%d0-%d1/%a0-%a1
10: rts
""", why="god floors (1P Plus): the 4 px columns beside the pictures, placed each frame")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: god floors' columns (1P Plus)")
