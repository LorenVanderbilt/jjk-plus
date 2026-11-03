"""Write art/meter/beads.png: 1 PLAYER PLUS's LIGHTNING meter, its 12 beads full (patch 260), for redrawing.
36 x 5, in the meter's palette (PALETTE below); the first one is the original game's L-BALL bar (4 blue, 4 yellow,
4 red beads, 3 px each). Left alone if there, unless --force (it may hold your edits).
  beads.png          - to edit (each step of the meter shows 3 more columns of it)
  beads_preview.png  - at 8x

    python3 tools/export_meter.py [--force]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from png_tiles import neo_to_rgb, read_indices, write_indexed, write_rgb  # noqa: E402

# the meter's palette (Neo Geo colour words): 1-3 blue, 4 white, 5-8 yellow, 9-12 red, 13 / 14 the blue and red
# beads' pale flash (yellow's is 5), 15 spare. The spark uses 4 5 6 7 (white, pale yellow, yellow, orange).
PALETTE = [0x0000, 0x10BF, 0x107F, 0x103B, 0x7FFF, 0x7FF9, 0x4FD0, 0x6F90, 0x2F80,
           0x5F9A, 0x5F66, 0x2E44, 0x7C20, 0x39DF, 0x6FBC, 0x0000]
WHITE, PALE, YELLOW, ORANGE = 4, 5, 6, 7
PALE_BY_BEAD = [13] * 4 + [5] * 4 + [14] * 4
# the original's bead of each colour, 3 x 5 (from its L-BALL bar)
BEAD = {"blue": ["123", "413", "213", "213", "333"], "yellow": ["567", "468", "758", "768", "888"],
        "red": ["9AB", "4AC", "B9C", "BAC", "CCC"]}
PATH = os.path.join(ROOT, "art", "meter", "beads.png")


def colours():
    return [neo_to_rgb(w) for w in PALETTE]


def main():
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    if os.path.exists(PATH) and "--force" not in sys.argv:
        print("kept", os.path.relpath(PATH, ROOT), "(already there - --force to overwrite)")
    else:
        beads = ["blue"] * 4 + ["yellow"] * 4 + ["red"] * 4
        write_indexed(PATH, [[int(BEAD[b][y][x], 16) for b in beads for x in range(3)] for y in range(5)], colours())
    px = read_indices(PATH, colours())
    pal = colours()
    write_rgb(os.path.join(ROOT, "art", "meter", "beads_preview.png"),
              [[pal[v] if v else (20, 20, 20) for v in row for _ in range(8)] for row in px for _ in range(8)])
    print("wrote art/meter/beads.png (to edit) and beads_preview.png")


if __name__ == "__main__":
    main()
