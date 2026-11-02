"""Write art/blocks/: the well's blocks, for redrawing.
The game draws every block from a 16 x 16 tile, shrunk on screen: to 8 x 8 in the original (it keeps every other row
and column) and to 10 x 10 in 1 PLAYER PLUS's bigger well (rows 0 1 2 4 6 8 9 10 12 14, columns 0 2 3 4 6 8 9 10 12
14 - read from the hardware's shrink table and checked against the screen). So the size to draw at is 10 x 10:
each 10 x 10 picture becomes a 16 x 16 tile that shows exactly it.
The seven coloured blocks (one per piece: I T L J S Z O) are all tile 0x91, coloured by palette: a darker one once
landed (0x17-0x1C, 0x52) and a brighter one while falling (0x11-0x16, 0x51), colour for colour. The coloured blocks
the levels start with (cells 0x13-0x19) are tile 0xFC in the same landed palettes - level_X, X the piece of that
colour.
  block_X_10.png  - to edit: as the bigger well shows it, 10 x 10, in the landed palette (left alone if there,
                    unless --force: it may hold your edits)
  block_X_8.png   - reference: as the original shows it, 8 x 8
  block_X_16.png  - reference: the tile as stored, 16 x 16
  falling_X.png   - reference: the 10 x 10 picture in the falling palette
  level_X_10.png, level_X_8.png, level_X_16.png - the levels' coloured blocks, the same way
  preview.png     - all of them at 4x (the 10 x 10 ones from your files), and the well's other blocks for reference

    python3 tools/export_blocks.py [--force]
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import read_indices, write_indexed, write_rgb  # noqa: E402

KEEP_10 = [0, 2, 3, 4, 6, 8, 9, 10, 12, 14]      # columns the 10 px shrink keeps
KEEP_10_ROWS = [0, 1, 2, 4, 6, 8, 9, 10, 12, 14]
KEEP_8 = list(range(0, 16, 2))
BLOCK = 0x91
LEVEL_BLOCK = 0xFC
PIECES = "ITLJSZO"
LANDED = [0x17, 0x18, 0x19, 0x1A, 0x1B, 0x1C, 0x52]
FALLING = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x51]
# the palettes as the game loads them (palette RAM during a floor)
PALETTES = {
    0x10: "0000 4974 4B96 6CA7 5DC8 6FEC 7FFF 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x11: "0000 1A32 1C32 6D35 6F88 5FBA 7FFF 17B9 17EC 6047 5369 068B 79AD 5BCF 0000 0000",
    0x12: "0000 5A2A 0D3D 2F4F 5F8F 5FBF 7FFF 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x13: "0000 2C41 2E62 7F83 4FB5 4FD8 7FFF 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x14: "0000 403C 325D 438F 35BF 18EF 7FFF 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x15: "0000 2C70 7D91 0EB3 5FD4 5FE5 7FFF 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x16: "0000 2590 67A1 59C3 5CE4 1DF5 7FFF 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x17: "0000 0700 3900 5A21 2C33 6C66 1DA9 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x18: "0000 0705 5807 4909 4A3A 0B6B 5BAB 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x19: "0000 4700 2920 4A40 1C61 7C72 3D93 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x1A: "0000 1015 2027 1048 205A 606B 768B 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x1B: "0000 2940 1A61 3B70 7B81 3C92 1DB4 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x1C: "0000 4040 2150 3371 7582 7693 19B4 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x1E: "0000 0777 0999 7AAA 0CCC 7DDD 7FFF 0600 2800 6900 5B10 2D11 6F33 6F88 5FBA 0000",
    0x25: "0000 0225 0448 677A 6AAC 7CCD 7FFF 7000 7800 3A11 0C33 7D44 7E88 5FDC 6A10 0400",
    0x26: "0000 4320 5540 4762 6984 6BA6 6ED9 4FFB 7FFF 0000 0000 0000 0000 0000 0000 0000",
    0x27: "0000 7000 0223 633A 066C 177D 699F 1DDF 7FFF 0888 0BBB 0DDD 7EEE 4E92 7FC2 7FF9",
    0x28: "0000 7000 0335 7446 7668 099B 7BBD 7DDF 7FFF 4F71 7F94 4FC5 5FFB 000E 7CCF 0000",
    0x51: "0000 01BB 44DD 46EE 3AFF 7BFF 7FFF 0000 0000 0000 0000 0000 0000 0000 0000 0000",
    0x52: "0000 1056 3068 7079 348A 369B 76AC 0000 0000 0000 0000 0000 0000 0000 0000 0000",
}
# the well's other blocks (grid cell value -> tile, palette: the table at 0xA380), for reference
OTHERS = [(0x08, 0xB0, 0x26), (0x09, 0xB8, 0x26), (0x0A, 0xC0, 0x26), (0x0B, 0x9F, 0x25), (0x0C, 0x96, 0x25),
          (0x0D, 0xD0, 0x27), (0x0E, 0x3C8, 0x27), (0x0F, 0xAE, 0x28), (0x10, 0xAF, 0x28), (0x11, 0x90, 0x10),
          (0x12, 0x150, 0x1E), (0x1A, 0xD8, 0x27), (0x1B, 0x3D8, 0x27)]


def neo_rgb(word):
    return tuple((((word >> shift) & 15) << 1 | (word >> low) & 1) * 255 // 31
                 for shift, low in ((8, 14), (4, 13), (0, 12)))


def palette(n):
    return [neo_rgb(int(w, 16)) for w in PALETTES[n].split()]


def shrink(tile, rows, cols):
    return [[tile[r][c] for c in cols] for r in rows]


def scaled(px, pal, k):
    return [[(pal[v] if v else (48, 48, 48)) for v in row for _ in range(k)] for row in px for _ in range(k)]


def sheet_band(sheet, band):
    height = max(len(c) for c in band)
    for y in range(height):
        sheet.append(sum(((c[y] if y < len(c) else [(20, 20, 20)] * 64) + [(20, 20, 20)] * 8 for c in band), []))


def main():
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        rom = h.Rom(h.swap_pairs(z.read(h.P1_NAME)), b"", {n: z.read(n) for n in h.C_NAMES})
    out = os.path.join(ROOT, "art", "blocks")
    os.makedirs(out, exist_ok=True)
    sheet, band = [], []                             # preview rows of RGB; a band of columns, one per colour
    for kind, number in (("block", BLOCK), ("level", LEVEL_BLOCK)):
        tile = rom.sprite_tile(number)
        for i, p in enumerate(PIECES):
            land, fall = palette(LANDED[i]), palette(FALLING[i])
            write_indexed(os.path.join(out, "%s_%s_16.png" % (kind, p)), tile, land)
            write_indexed(os.path.join(out, "%s_%s_8.png" % (kind, p)), shrink(tile, KEEP_8, KEEP_8), land)
            path = os.path.join(out, "%s_%s_10.png" % (kind, p))
            if os.path.exists(path) and "--force" not in sys.argv:
                print("kept", os.path.relpath(path, ROOT), "(already there - --force to overwrite)")
            else:
                write_indexed(path, shrink(tile, KEEP_10_ROWS, KEEP_10), land)
            ten = read_indices(path, land)
            pics = [scaled(tile, land, 4), scaled(shrink(tile, KEEP_8, KEEP_8), land, 4), scaled(ten, land, 4)]
            if kind == "block":                  # (the falling piece: its brighter twin)
                write_indexed(os.path.join(out, "falling_%s.png" % p), ten, fall)
                pics.append(scaled(ten, fall, 4))
            col = []
            for pic in pics:
                col += [row + [(20, 20, 20)] * (64 - len(row)) for row in pic] + [[(20, 20, 20)] * 64] * 8
            band.append(col)
        sheet_band(sheet, band)
        sheet += [[(80, 0, 80)] * len(sheet[0])] * 4
        band = []
    width = len(sheet[0])
    # the other blocks: 16 x 16 at 2x, then 10 x 10 at 2x
    row_px = []
    for _, t, pal in OTHERS:
        px, colours = rom.sprite_tile(t), palette(pal)
        a, b = scaled(px, colours, 2), scaled(shrink(px, KEEP_10_ROWS, KEEP_10), colours, 2)
        pic = [a[y] + [(20, 20, 20)] * 4 + (b[y] if y < len(b) else [(20, 20, 20)] * 20) for y in range(32)]
        row_px.append(pic)
    per = len(row_px[0][0]) + 8
    for y in range(32):
        line = sum((pic[y] + [(20, 20, 20)] * 8 for pic in row_px), [])
        sheet.append((line + [(20, 20, 20)] * width)[:width] if len(line) < width else line[:width])
    write_rgb(os.path.join(out, "preview.png"), sheet)
    print("wrote art/blocks/ (block_X_10.png to edit; _8, _16, falling_X and preview.png for reference)")


if __name__ == "__main__":
    main()
