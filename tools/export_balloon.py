"""Write art/balloon/: the kids' vehicles in the well, for redrawing bigger in 1 PLAYER PLUS.
In the well the game draws the vehicle from one 16 x 16 tile (object 0x10E100's sprite): Am's balloon, tile 0x93
(palette 0x22), and Rad's airship, tiles 0x94 / 0x95 (palette 0x23) taking turns. A flash (attr 0x0200) is the same
tile in another palette - no art of its own. The user's pick (2026-11-02): 24 x 24 in the bigger well (the original's
16 is two 8 px cells; two of the bigger well's cells are 20).
  balloon_24.png, airship_1_24.png, airship_2_24.png - to edit: 24 x 24, in the vehicle's palette (blown up 1.5x
                    from the original as a start; left alone if there, unless --force: they may hold your edits)
  balloon_16.png, airship_1_16.png, airship_2_16.png - reference: the original tiles
  preview.png     - all of them at 4x (the 24 x 24 ones from your files)

    python3 tools/export_balloon.py [--force]
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import read_indices, write_indexed, write_rgb  # noqa: E402

SIZE = 24
VEHICLES = [("balloon", 0x93, 0x22), ("airship_1", 0x94, 0x23), ("airship_2", 0x95, 0x23)]
# the palettes as the game loads them (palette RAM during a floor) - but 0x22's colour 12 (a brown, 3951, unused: only
# the balloon draws in palette 0x22) is the user's dark blue in 1 PLAYER PLUS (2026-11-02, for its shading; patch 220)
PALETTES = {
    0x22: "0000 6C79 5D9A 5EAC 2FBE 7FCF 5FFF 027C 638E 65AF 17DF 5BFF 205A 0B83 2FA4 4DC3",
    0x23: "0000 6B82 6DA4 5EC4 6FD8 6FFB 7FFD 7333 5D10 6F61 100F 0666 7777 7999 7BBB 7FFF",
}


def neo_rgb(word):
    return tuple((((word >> shift) & 15) << 1 | (word >> low) & 1) * 255 // 31
                 for shift, low in ((8, 14), (4, 13), (0, 12)))


def palette(n):
    return [neo_rgb(int(w, 16)) for w in PALETTES[n].split()]


def blown_up(px, size):
    n = len(px)
    return [[px[y * n // size][x * n // size] for x in range(size)] for y in range(size)]


def scaled(px, pal, k):
    return [[(pal[v] if v else (48, 48, 48)) for v in row for _ in range(k)] for row in px for _ in range(k)]


def main():
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        rom = h.Rom(h.swap_pairs(z.read(h.P1_NAME)), b"", {n: z.read(n) for n in h.C_NAMES})
    out = os.path.join(ROOT, "art", "balloon")
    os.makedirs(out, exist_ok=True)
    columns = []
    for name, tile, pal in VEHICLES:
        px, colours = rom.sprite_tile(tile), palette(pal)
        write_indexed(os.path.join(out, "%s_16.png" % name), px, colours)
        path = os.path.join(out, "%s_%d.png" % (name, SIZE))
        if os.path.exists(path) and "--force" not in sys.argv:
            print("kept", os.path.relpath(path, ROOT), "(already there - --force to overwrite)")
        else:
            write_indexed(path, blown_up(px, SIZE), colours)
        big = read_indices(path, colours)
        a, b = scaled(px, colours, 4), scaled(big, colours, 4)
        columns.append([(a[y] if y < len(a) else [(20, 20, 20)] * 64) + [(20, 20, 20)] * 8 + b[y]
                        for y in range(len(b))])
    sheet = []
    for y in range(len(columns[0])):
        sheet.append(sum((c[y] + [(20, 20, 20)] * 16 for c in columns), []))
    write_rgb(os.path.join(out, "preview.png"), sheet)
    print("wrote art/balloon/ (*_%d.png to edit; *_16.png and preview.png for reference)" % SIZE)


if __name__ == "__main__":
    main()
