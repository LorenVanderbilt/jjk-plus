#!/usr/bin/env python3
"""The 1 PLAYER PLUS how-to-play's lesson level (patches/580_plus_how_to_play.py): the user paints the well.

    python3 tools/lesson_level.py export SNAP_EMPTY SNAP_KEY
        writes art/how_to_play/well_template.png (the empty well as the how-to-play shows it, and a key of the blocks
        beside it) and well_demo1.png / well_demo2.png (the original's two demo wells, painted the same way), from
        two screenshots of the how-to-play (an empty well, and one with every cell value in rows 8, 10, 12 - see
        the capture script in the patch's notes).
    python3 tools/lesson_level.py read FILE.png
        prints the well read back from a painted copy of the template (the grid as the game stores it).

The well: 12 columns, rows 6-25 on the screen (0-5 above it: left empty), each cell 10 x 10 px at x 28 + 10 c,
y 12 + 10 (r - 6) in the screenshot (the how-to-play's well, moved left). A painted cell is read as whichever block
in the key (or the empty well's own picture there) it's closest to, so copying a key block onto the grid is enough.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from png_tiles import read_rgba, write_rgba  # noqa: E402

ART = os.path.join(ROOT, "art", "how_to_play")
CROP = (18, 0, 140, 224)                 # the well and its frame in the screenshot (x, y, w, h)
CELL0 = (28, 12)                         # column 0, row 6's top left in the screenshot
TOP_ROW, ROWS, COLS = 6, 20, 12
# the key: the blocks a lesson can use (value -> name); the others need objects of their own (poles, markers)
KEY = [(1, "I"), (2, "T"), (3, "L"), (4, "J"), (5, "S"), (6, "Z"), (7, "O"),
       (0x08, "GOLD"), (0x11, "BROWN"), (0x12, "STEEL"), (0x13, "RED"),
       (0x14, "14"), (0x15, "15"), (0x16, "16"), (0x17, "17"), (0x18, "18"), (0x19, "19")]
KEY_X, KEY_Y, KEY_STEP = 146, 12, 12     # the key's pictures in the template (beside the well)
TEMPLATE_W = 210
KEY_ROWS = {8: range(1, 13), 10: range(13, 25), 12: range(25, 28)}   # the capture's rows of cell values


def cell(img, x, y):
    return [row[x:x + 10] for row in img[y:y + 10]]


def where(c, r):                          # a cell's top left in the template
    return CELL0[0] - CROP[0] + 10 * c, CELL0[1] - CROP[1] + 10 * (r - TOP_ROW)


def pictures_from(snap_key):
    out = {}
    for r, vals in KEY_ROWS.items():
        for c, v in enumerate(vals):
            out[v] = cell(snap_key, CELL0[0] + 10 * c, CELL0[1] + 10 * (r - TOP_ROW))
    return out


def label(img, x, y, text, font):
    for i, ch in enumerate(text):
        g = font.get(ch)
        if g:
            for yy in range(8):
                for xx in range(8):
                    if g[yy][xx]:
                        img[y + yy][x + 6 * i + xx] = ((255, 255, 255), 255)


def small_font():
    """The game's small 8 x 8 font (fix tiles: A-Z 0xA00, 0-9 0xA1A), as 0 / 1 pixels."""
    import zipfile
    s1 = zipfile.ZipFile(os.path.join(ROOT, "roms", "joyjoy.zip")).read("021-s1.s1")
    col = (16, 16, 24, 24, 0, 0, 8, 8)
    tile = lambda t: [[(s1[t * 32 + col[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)] for y in range(8)]
    font = {chr(65 + i): tile(0xA00 + i) for i in range(26)}
    font.update({str(i): tile(0xA1A + i) for i in range(10)})
    return font


def export(snap_empty, snap_key):
    empty, key = read_rgba(snap_empty), read_rgba(snap_key)
    pics = pictures_from(key)
    black = ((0, 0, 0), 255)
    base = [[black] * TEMPLATE_W for _ in range(CROP[3])]
    for y in range(CROP[3]):
        for x in range(CROP[2]):
            base[y][x] = empty[CROP[1] + y][CROP[0] + x]
    font = small_font()
    for i, (v, name) in enumerate(KEY):
        x, y = KEY_X, KEY_Y + KEY_STEP * i
        for yy, row in enumerate(pics[v]):
            for xx, p in enumerate(row):
                base[y + yy][x + xx] = p
        label(base, x + 13, y + 1, name, font)
    os.makedirs(ART, exist_ok=True)
    write_rgba(os.path.join(ART, "well_template.png"), base)

    # the original's demo wells, painted on the template
    import zipfile
    import hackbuild as h
    rom = h.Rom(h.swap_pairs(zipfile.ZipFile(os.path.join(ROOT, "roms", "joyjoy.zip")).read("021-p1.p1")))
    for n, mode in ((1, 3), (2, 4)):
        img = [list(r) for r in base]
        grid = rom.data[0xB29A + 512 * (mode - 1):0xB29A + 512 * mode]
        for r in range(TOP_ROW, TOP_ROW + ROWS):
            for c in range(COLS):
                v = grid[16 * r + 2 + c]
                if v:
                    x, y = where(c, r)
                    for yy, row in enumerate(pics[v]):
                        for xx, p in enumerate(row):
                            img[y + yy][x + xx] = p
        write_rgba(os.path.join(ART, "well_demo%d.png" % n), img)


def read(path, template=None):
    """A painted template -> the grid (512 bytes: 32 rows x 16, walls 1, rows 26-31 floor)."""
    img = read_rgba(path)
    tpl = read_rgba(template or os.path.join(ART, "well_template.png"))
    pics = {v: cell(tpl, KEY_X, KEY_Y + KEY_STEP * i) for i, (v, _) in enumerate(KEY)}
    dist = lambda a, b: sum(sum((p[0][k] - q[0][k]) ** 2 for k in range(3)) for ra, rb in zip(a, b) for p, q in zip(ra, rb))
    grid = bytearray(512)
    for r in range(32):
        for c in range(16):
            if c < 2 or c > 13 or r >= 26:
                grid[16 * r + c] = 1
    for r in range(TOP_ROW, TOP_ROW + ROWS):
        for c in range(COLS):
            x, y = where(c, r)
            here = cell(img, x, y)
            best = min([(dist(here, cell(tpl, x, y)), 0)] + [(dist(here, p), v) for v, p in pics.items()])
            grid[16 * r + 2 + c] = best[1]
    return bytes(grid)


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "read":
        g = read(sys.argv[2])
        for r in range(TOP_ROW, 26):
            print("%2d " % r + " ".join("%02X" % b if b else ".." for b in g[16 * r + 2:16 * r + 14]))
