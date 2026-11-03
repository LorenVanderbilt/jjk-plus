"""Write art/blocks/mini_X_5.png: the small blocks of 1 PLAYER PLUS's two extra NEXT pieces (patch 250), for redrawing.
Each is 5 x 5, in the piece's falling palette (as NEXT shows it); the first ones are made from your block_X_10.png
(rows / columns 0 2 5 7 9 of it). Left alone if there, unless --force (they may hold your edits).
  mini_X_5.png       - to edit
  mini_preview.png   - the seven pieces as the NEXT box shows them, at 8x

    python3 tools/export_mini_blocks.py [--force]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from png_tiles import read_indices, write_indexed, write_rgb  # noqa: E402
import export_blocks as eb  # noqa: E402

PICK = [0, 2, 5, 7, 9]
# each piece lying flat (cells: column, row) - the game's shapes, the flat rotation
FLAT = {"I": [(0, 0), (1, 0), (2, 0), (3, 0)], "T": [(0, 0), (1, 0), (2, 0), (1, 1)],
        "L": [(2, 0), (0, 1), (1, 1), (2, 1)], "J": [(0, 0), (1, 0), (2, 0), (2, 1)],
        "S": [(1, 0), (2, 0), (0, 1), (1, 1)], "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
        "O": [(0, 0), (1, 0), (0, 1), (1, 1)]}


def path(p):
    return os.path.join(ROOT, "art", "blocks", "mini_%s_5.png" % p)


def main():
    rows = [[(20, 20, 20)] * (7 * 24 * 8) for _ in range(16 * 8)]
    for i, p in enumerate(eb.PIECES):
        colours = eb.palette(eb.FALLING[i])
        if os.path.exists(path(p)) and "--force" not in sys.argv:
            print("kept", os.path.relpath(path(p), ROOT), "(already there - --force to overwrite)")
        else:
            big = read_indices(os.path.join(ROOT, "art", "blocks", "block_%s_10.png" % p), eb.palette(eb.LANDED[i]))
            write_indexed(path(p), [[big[y][x] for x in PICK] for y in PICK], colours)
        mini = read_indices(path(p), colours)
        for c, r in FLAT[p]:
            for y in range(5):
                for x in range(5):
                    if mini[y][x]:
                        for k in range(64):
                            rows[(3 + r * 5 + y) * 8 + k // 8][(i * 24 + 2 + c * 5 + x) * 8 + k % 8] = colours[mini[y][x]]
    write_rgb(os.path.join(ROOT, "art", "blocks", "mini_preview.png"), rows)
    print("wrote art/blocks/mini_X_5.png (to edit) and mini_preview.png")


if __name__ == "__main__":
    main()
