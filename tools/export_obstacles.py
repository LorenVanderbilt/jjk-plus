"""Write art/obstacles/: the well's other blocks (the levels' obstacles and plain blocks), for redrawing.
Like tools/export_blocks.py: the game draws each from a 16 x 16 tile, shrunk on screen to 10 x 10 in 1 PLAYER PLUS's
bigger well, so the size to draw at is 10 x 10. Each grid cell value has a tile and palette (the table at 0xA380);
some are animated by the hardware - 8 tiles in a row, one after another (the table's last byte: 8).
  CELL_10px.png      - to edit: as the bigger well shows it, 10 x 10 (left alone if there, unless --force);
  CELL_10px_N.png      an animated one's frames 0-7 (opening one in LibreSprite offers to load them all as frames)
  CELL_16px(_N).png  - reference: the tile as stored, 16 x 16
  preview.png        - all of them at 4x: 16 x 16, the original's 8 x 8, your 10 x 10; how many levels use each

    python3 tools/export_obstacles.py [--force]
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import read_indices, write_indexed  # noqa: E402
from export_blocks import KEEP_8, KEEP_10, KEEP_10_ROWS, palette, shrink  # noqa: E402

TABLE = 0xA380
LEVELS = 0xCB0A                 # 120 levels x 512 bytes (32 rows x 16)
CELLS = [0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x10, 0x11, 0x12, 0x1A, 0x1B]


def main():
    from PIL import Image, ImageDraw
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        p1 = h.swap_pairs(z.read(h.P1_NAME))
        rom = h.Rom(p1, b"", {n: z.read(n) for n in h.C_NAMES})
    out = os.path.join(ROOT, "art", "obstacles")
    os.makedirs(out, exist_ok=True)
    used = {}
    for lv in range(120):
        grid = p1[LEVELS + 512 * lv:LEVELS + 512 * lv + 512]
        for v in {grid[16 * r + c] for r in range(32) for c in range(2, 14)}:
            used.setdefault(v, set()).add(lv)

    K, GAP = 4, 8
    rows = []
    for cell in CELLS:
        t = int.from_bytes(p1[TABLE + 4 * cell:TABLE + 4 * cell + 2], "big")
        pal, anim = p1[TABLE + 4 * cell + 2], p1[TABLE + 4 * cell + 3]
        colours = palette(pal)
        frames = []
        for f in range(anim or 1):
            tile = rom.sprite_tile(t + f)
            # (an animation's frame number last - LibreSprite / Aseprite then open its frames as one animation)
            name = lambda size: "%02X_%dpx" % (cell, size) + ("_%d" % f if anim else "")
            write_indexed(os.path.join(out, name(16) + ".png"), tile, colours)
            path = os.path.join(out, name(10) + ".png")
            if os.path.exists(path) and "--force" not in sys.argv:
                print("kept", os.path.relpath(path, ROOT), "(already there - --force to overwrite)")
            else:
                write_indexed(path, shrink(tile, KEEP_10_ROWS, KEEP_10), colours)
            frames.append((tile, shrink(tile, KEEP_8, KEEP_8), read_indices(path, colours)))
        rows.append((cell, t, pal, anim, colours, frames))

    W = 220 + 8 * (16 * K + GAP)
    H = len(rows) * (34 * K + 3 * GAP + 16) + GAP
    img = Image.new("RGB", (W, H), (20, 20, 20))
    draw = ImageDraw.Draw(img)

    def put(px, colours, x, y):
        for j, row in enumerate(px):
            for i, v in enumerate(row):
                draw.rectangle([x + i * K, y + j * K, x + i * K + K - 1, y + j * K + K - 1],
                               fill=colours[v] if v else (48, 48, 48))
    y = GAP
    for cell, t, pal, anim, colours, frames in rows:
        n = len(used.get(cell, ()))
        draw.text((8, y), "cell 0x%02X" % cell, fill=(255, 220, 120))
        draw.text((8, y + 14), "tile 0x%X, palette 0x%X" % (t, pal), fill=(200, 200, 200))
        draw.text((8, y + 28), ("%d frames (animated)" % anim) if anim else "still", fill=(200, 200, 200))
        draw.text((8, y + 42), ("in %d levels" % n) if n else "not in any level's start", fill=(140, 220, 140) if n
                  else (150, 150, 150))
        draw.text((140, y), "16 x 16\n(stored)", fill=(120, 120, 120))
        draw.text((140, y + 16 * K + GAP), "8 x 8\n(original)", fill=(120, 120, 120))
        draw.text((140, y + 24 * K + 2 * GAP), "10 x 10\n(Plus:\nto edit)", fill=(120, 120, 120))
        for f, (big, eight, ten) in enumerate(frames):
            x = 220 + f * (16 * K + GAP)
            put(big, colours, x, y)
            put(eight, colours, x, y + 16 * K + GAP)
            put(ten, colours, x, y + 24 * K + 2 * GAP)
        y += 34 * K + 3 * GAP + 16
    img.save(os.path.join(out, "preview.png"))
    print("wrote art/obstacles/ (CELL_10px.png to edit; _16 and preview.png for reference)")


if __name__ == "__main__":
    main()
