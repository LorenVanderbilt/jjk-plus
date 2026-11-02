"""Write art/curtain/curtain.png: the brick curtain that covers the well between floors (CLEAR BONUS shows in its
window), for editing - 136 x 288 px, the width of the 10 px well's frame (x 92-227). In the game it hangs right above
that frame (patches/140_curtain.py) and slides with it, as the original's does with its stone frame: the frame slides
down and away with the curtain behind it, then the curtain slides off and the frame comes back in from the top.
This starting point is the original curtain (128 px, rows 14-31 of the stone frame's sprites 0x12D-0x134) widened
by 4 px of bricks a side. Leaves an existing curtain.png alone unless --force (it may hold your edits).
Its tiles use two palettes, so the PNG has both: colours 1-15 are palette 0x60's, 16-30 palette 0x73's (1-9 and
16-24 are the same beiges); 0 is see-through. A 16 x 16 square can't have both 0x60's own colours (10-15: the navy
edge ...) and 0x73's (25-30: the window's greens ...).
Also writes ref_curtain_original.png (the original, 128 px) and curtain_guide.png (the curtain above the frame, as
they slide, at 2x) - neither is read back.

    python3 tools/export_curtain.py [--force]
"""
import importlib.util
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import read_indices, write_indexed, write_rgb  # noqa: E402

spec = importlib.util.spec_from_file_location("big_blocks", os.path.join(ROOT, "patches", "130_big_blocks_prototype.py"))
bb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bb)

# the curtain's (tile, palette) by column (sprites 0x12D-0x134) and row (14-31), as the game leaves it in VRAM
B, W = 0x60, 0x73
CURTAIN = [
    [(0x187D, B)] * 18,
    [(0x1001, B)] * 7 + [(0x1801, W), (0x1811, W), (0x1813, W), (0x1813, W), (0x1813, W), (0x1812, W), (0x1821, W),
                         (0x1831, W)] + [(0x1001, B)] * 3,
    [(0x1002, B)] * 7 + [(0x1802, W)] + [(0xFF, W)] * 5 + [(0x1822, W), (0x1832, W), (0x1810, W)] + [(0x1002, B)] * 2,
    [(0x1003, B)] * 7 + [(0x1803, W)] + [(0xFF, W)] * 6 + [(0x1833, W), (0x1820, W)] + [(0x1003, B)] * 2,
    [(0x1004, B)] * 7 + [(0x1804, W)] + [(0xFF, W)] * 6 + [(0x1834, W), (0x1820, W)] + [(0x1004, B)] * 2,
    [(0x1005, B)] * 7 + [(0x1805, W)] + [(0xFF, W)] * 5 + [(0x1825, W), (0x1835, W), (0x1830, W)] + [(0x1005, B)] * 2,
    [(0x1006, B)] * 7 + [(0x1806, W), (0x1816, W), (0x1814, W), (0x1814, W), (0x1814, W), (0x1815, W), (0x1826, W),
                         (0x1836, W)] + [(0x1006, B)] * 3,
    [(0x187E, B)] * 18,
]
PALETTE_73 = "0000 6322 2433 6544 1765 2976 7A98 6CBA 5EEC 7FFF 1562 5685 77A6 78D7 0000 0000"


def palette():
    """31 colours: 0 see-through, 1-15 palette 0x60's 1-15, 16-30 palette 0x73's 1-15."""
    pal60 = bb.wall_palette(0)
    pal73 = [bb.neo_rgb(int(w, 16)) for w in PALETTE_73.split()]
    return [(0, 0, 0)] + pal60[1:] + pal73[1:]


def curtain_pixels(rom):
    px = [[0] * 128 for _ in range(288)]
    for k, column in enumerate(CURTAIN):
        for r, (tile, pal) in enumerate(column):
            for y, row in enumerate(rom.sprite_tile(tile)):
                for x, v in enumerate(row):
                    if v:
                        px[16 * r + y][16 * k + x] = v if pal == B else 15 + v
    return px


def widened(px):
    """The original's 128 px rows -> 136: 4 more px of bricks each side, between the navy edges and the window."""
    return [row[0:8] + row[16:20] + row[8:120] + row[108:112] + row[120:128] for row in px]


def main():
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        rom = h.Rom(h.swap_pairs(z.read(h.P1_NAME)), b"", {n: z.read(n) for n in h.C_NAMES})
    out = os.path.join(ROOT, "art", "curtain")
    os.makedirs(out, exist_ok=True)
    pal = palette()
    px = curtain_pixels(rom)
    write_indexed(os.path.join(out, "ref_curtain_original.png"), px, pal)
    path = os.path.join(out, "curtain.png")
    if os.path.exists(path) and "--force" not in sys.argv:
        print("kept art/curtain/curtain.png (already there - --force to overwrite)")
    else:
        write_indexed(path, widened(px), pal)
        print("wrote art/curtain/curtain.png")
    # the guide: the curtain (as it is now in curtain.png) above the frame, x 92-227
    cur = read_indices(path, pal)
    frame, fpal = bb.frame_pixels(rom), bb.wall_palette(0)
    rows = []
    for y in range(288 + 224):
        line = []
        for x in range(136):
            c = (40, 40, 40)
            if y < 288 and cur[y][x]:
                c = pal[cur[y][x]]
            elif y >= 288 and frame[y - 288][x]:
                c = fpal[frame[y - 288][x]]
            line += [c, c]
        rows += [line, line]
    write_rgb(os.path.join(out, "curtain_guide.png"), rows)
    print("wrote art/curtain/ref_curtain_original.png and curtain_guide.png")


if __name__ == "__main__":
    main()
