"""Write art/collapse/: the brick wall's collapse before each floor (the game's pictures 2-11, 12 x 14 tiles, palette
0x60), as indexed PNGs for editing - patches/450_collapse_art.py reads them back:
    collapse_01.png             the standing wall (192 x 224)
    collapse_02.png ... _10.png the wall breaking and falling
Add in-betweens by name - collapse_02b.png goes between _02 and _03 (any name sorting there will do): the build plays
every picture after the first, in name order, spread evenly over the time the original's nine take (80 frames).
For reference (not read back, always rewritten):
    guide.png                   collapse_01 with the screen round it: the well's inside (x 100-219 on screen, 36-155
                                in the picture) in green, the frame's outer edge (x 92-227, 28-163) in red - the
                                wall covers up to and including the red lines (the original's covers the frame's
                                stone columns too)
Leaves the pictures alone if they're there, unless --force (they may hold your edits).

    python3 tools/export_collapse.py [--force]
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import write_indexed, write_rgba  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "patches"))
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location("p450", os.path.join(ROOT, "patches", "450_collapse_art.py"))
p450 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p450)
ART = os.path.join(ROOT, "art", "collapse")


def main():
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        rom = h.Rom(h.swap_pairs(z.read(h.P1_NAME)), b"", {n: z.read(n) for n in h.C_NAMES})
    os.makedirs(ART, exist_ok=True)
    pal = p450.palette()
    pics = [p450.picture(rom, n) for n in p450.PICTURES]
    for i, px in enumerate(pics):
        path = os.path.join(ART, "collapse_%02d.png" % (i + 1))
        if os.path.exists(path) and "--force" not in sys.argv:
            print("%s: already there (--force to redo)" % os.path.relpath(path, ROOT))
            continue
        write_indexed(path, px, pal)
        print("wrote", os.path.relpath(path, ROOT))
    guide = [[((pal[v], 255) if v else ((24, 24, 24), 255)) for v in line] for line in pics[0]]
    for x, colour in ((36, (0, 220, 0)), (155, (0, 220, 0)), (28, (230, 0, 0)), (163, (230, 0, 0))):
        for line in guide:
            line[x] = (colour, 255)
    write_rgba(os.path.join(ART, "guide.png"), guide)


if __name__ == "__main__":
    main()
