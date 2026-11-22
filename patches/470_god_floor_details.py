NAME = "god-floor-details"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the user's painting inside the gods' pictures (not only their edges)"

# The user (2026-11-21): a crack painted on Uranus's second pillar didn't show, nor the inner few pixels of the edge
# bricks repainted on Jupiter (and copied to every god). Patch 430 swaps only each layer's edge columns (sprites 0 and
# 7 of the chain, and the 4 px beyond); inside them the game's own tiles stay. Here the inside columns (1-6) get the
# same treatment: each 16 px square of art/god_floors/<god>_<scene|test>_<back|front>.png that differs from the game's
# tile there (each layout row's "cols", tools/export_god_floors.py --columns) gets a new tile, swapped in by the
# column, the chain's row and the tile the game has put there - only in that god's scene / test (P1 sub-mode 16, 1
# PLAYER PLUS). A tile painted the same way in every row it's in (in that column) is swapped in every row (the tests
# scroll: the wall's rows come round again); one painted in some rows only (the crack - the four pillars share their
# tiles) only in those rows.
ART = "art/god_floors"
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
P1_SUB = 0x10066C
GOD = 16                        # P1's sub-mode: a god's scene / test
STAGE, KID = 0x100907, 0x100909   # P1's stage (0-5) and kid (0 Rad, 1 Am): the god = stage + 6 for Am
FRAME_WORK = 0x126A             # jsr <an earlier patch's> (the main loop: the frame's game work)
ANY_ROW = 0xFFFF
# Speed (patch 430's lesson): each square's tile as last seen is kept; only a square whose tile has changed (the game
# drew a new row, or the scene just began) is looked up - most frames, one read per square.
CACHE = 0x10C900                # spare RAM: up to MAX_COLUMNS x 32 tile words (0xFFFF: unknown)
CACHE_OK = 0x10C095             # spare RAM: 1 while CACHE is good (cleared outside sub-mode 16)
MAX_COLUMNS = 8

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from png_tiles import neo_to_rgb, read_rgba  # noqa: E402


def painted(rom):
    """{god: {sprite: [(row or ANY_ROW, tile, attr, new pixels)]}} - the squares inside the edges the user painted."""
    found = {}
    folder = os.path.join(ROOT, ART)
    for layout in sorted(n for n in os.listdir(folder) if n.endswith("_layout.json")):
        lay = json.load(open(os.path.join(folder, layout)))
        seen = {}                       # (sprite, tile, attr) -> {row: pixels (None: as the game's)}
        for name in sorted(k for k, v in lay.items() if isinstance(v, dict) and "rows" in v):
            if "cols" not in lay[name]["rows"][0]:
                print("  %s: no \"cols\" in its layout (tools/export_god_floors.py --columns) - skipped" % name)
                continue
            pic = read_rgba(os.path.join(folder, name + ".png"))
            chain = int(lay[name]["chain"], 16)
            pals = {int(k, 16): [neo_to_rgb(int(w, 16)) for w in v.split()] for k, v in lay[name]["palettes"].items()}
            for i, row in enumerate(lay[name]["rows"]):
                r = row.get("chain_row", i)
                for c in range(1, 7):
                    tile, attr = (int(v, 16) for v in row["cols"][c].split(":"))
                    px = rom.sprite_tile(tile | ((attr >> 4) & 15) << 16)
                    pal = pals[attr >> 8]
                    sq = [pic[i * 16 + yy][4 + 16 * c:20 + 16 * c] for yy in range(16)]
                    if attr & 1:
                        sq = [line[::-1] for line in sq]
                    if attr & 2:
                        sq = sq[::-1]
                    idx = lambda p: 0 if p[1] == 0 else min(range(1, 16), key=lambda k: sum(
                        (p[0][j] - pal[k][j]) ** 2 for j in range(3)))
                    new = [[idx(p) for p in line] for line in sq]
                    same = all(((px[y][x] == 0) == (sq[y][x][1] == 0)) and
                               (px[y][x] == 0 or tuple(sq[y][x][0]) == pal[px[y][x]]) for y in range(16) for x in range(16))
                    if not same and not any(any(line) for line in px):
                        print("  %s: row %d column %d is painted over an empty tile - not shown yet" % (name, i, c))
                        continue
                    if not same and attr & 0x0C:
                        # the console animates this tile itself (its number's low bits run through 4 or 8 tiles -
                        # the candles' flames): one painted tile in its place would cycle through its neighbours
                        print("  %s: row %d column %d is an animated tile (a flame) - left as it was" % (name, i, c))
                        continue
                    seen.setdefault((chain + c, tile, attr), {})[r] = None if same else new
        per = found.setdefault(lay["god"], {})
        for (sprite, tile, attr), rows in seen.items():
            versions = {json.dumps(v) for v in rows.values()}
            if all(v is not None for v in rows.values()) and len(versions) == 1:
                per.setdefault(sprite, []).append((ANY_ROW, tile, attr, next(iter(rows.values()))))
            else:
                for r, v in sorted(rows.items()):
                    if v is not None:
                        per.setdefault(sprite, []).append((r, tile, attr, v))
    return found


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    found = painted(rom)
    # per god: its columns - the column's first SCB1 word, how many entries - 1, then each entry's 5 words: the row
    # (ANY_ROW: any), the game's tile and attributes, the new tile and attributes (the same palette and flips)
    src, gods, n = "", [], 0
    for god in range(12):
        cols = found.get(god, {})
        if not cols:
            gods.append("0")
            continue
        gods.append("g%d" % god)
        src += "g%d: .word %d\n" % (god, len(cols) - 1)
        for sprite, entries in sorted(cols.items()):
            src += "    .word 0x%04X, %d\n" % (sprite * 64, len(entries) - 1)
            for row, tile, attr, px in entries:
                new = rom.add_sprite_tile(px, why="god floors: a square painted inside the edges", share=True)
                src += "    .word 0x%04X, 0x%04X, 0x%04X, 0x%04X, 0x%04X\n" % (
                    row, tile, attr, new & 0xFFFF, (attr & 0xFF0F) | (new >> 16) << 4)
                n += 1
    print("  god floors: %d painted squares inside the edges" % n)
    if not n:
        return

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    assert max(len(c) for c in found.values()) <= MAX_COLUMNS
    work = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    cmp.b #{GOD},0x{P1_SUB:X}
    beq.w 10f
    clr.b 0x{CACHE_OK:X}
    bra.w 9f
10: movem.l %d0-%d7/%a0-%a4,-(%sp)
    lea 0x{CACHE:X},%a3
    tst.b 0x{CACHE_OK:X}
    bne.w 1f
    move.b #1,0x{CACHE_OK:X}
    move.w #{MAX_COLUMNS * 32 - 1},%d0
11: move.w #0xFFFF,(%a3)+
    dbf %d0,11b
    lea 0x{CACHE:X},%a3
1:  moveq #0,%d0                       | which god: the stage (+ 6 for Am)
    move.b 0x{STAGE:X},%d0
    tst.b 0x{KID:X}
    beq.w 1f
    addq.w #6,%d0
1:  cmp.w #11,%d0
    bhi.w 8f
    add.w %d0,%d0
    add.w %d0,%d0
    lea gods,%a0
    move.l (%a0,%d0.w),%d0
    beq.w 8f
    move.l %d0,%a1
    lea 0x3C0000,%a4
    move.w (%a1)+,%d7                  | columns - 1
2:  move.w (%a1)+,%d5                  | the column's SCB1 (row 0)
    move.w (%a1)+,%d6                  | entries - 1
    moveq #0,%d4                       | each of its 32 rows
3:  move.w %d4,%d1
    add.w %d1,%d1
    add.w %d5,%d1
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w %d1,(%a4)
    nop
    nop
    move.w 2(%a4),%d2                  | the tile
    move.w (%sp)+,%sr
    cmp.w (%a3),%d2                    | as last seen: nothing to do
    beq.w 7f
    move.w %d2,(%a3)
    move.l %a1,%a2
    move.w %d6,%d0
4:  cmp.w 2(%a2),%d2                   | an entry with the game's tile here...
    bne.w 6f
    cmp.w (%a2),%d4                    | ...for this row (or any)...
    beq.w 5f
    cmp.w #0x{ANY_ROW:X},(%a2)
    bne.w 6f
5:  addq.w #1,%d1                      | ...and its attributes: the painted one instead
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d1,(%a4)
    nop
    nop
    move.w 2(%a4),%d3
    move.w (%sp)+,%sr
    subq.w #1,%d1
    cmp.w 4(%a2),%d3
    bne.w 6f
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d1,(%a4)
    move.w 6(%a2),2(%a4)
    nop
    move.w 8(%a2),2(%a4)
    move.w (%sp)+,%sr
    move.w 6(%a2),(%a3)                | (seen as the painted one from now on)
    bra.w 7f
6:  lea 10(%a2),%a2
    dbf %d0,4b
7:  addq.l #2,%a3
    addq.w #1,%d4
    cmp.w #32,%d4
    blo.w 3b
    move.w %d6,%d0                     | the next column
    addq.w #1,%d0
    mulu #10,%d0
    add.w %d0,%a1
    dbf %d7,2b
8:  movem.l (%sp)+,%d0-%d7/%a0-%a4
9:  rts
    .even
gods: .long {", ".join(gods)}
""" + src, why="god floors (1P Plus): the user's painting inside the pictures' edges")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: god floors' inside squares (1P Plus)")
