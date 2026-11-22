#!/usr/bin/env python3
"""Write art/ending/: the ending's scene pictures 20 px wider each side, for the user to paint the sides (1 PLAYER PLUS:
the well is 136 px between the panels, the ending's pictures 96). Plays the `ending` save headless to the ending's own
part (P1 sub-mode 26) for each picture's colours at a moment it's on screen (tools/ending_palettes.lua), then writes

    <name>.png         the picture, 136 px wide: the original in the middle (x 20-115), the 20 px each side empty
                       (see-through) - paint them. Frames of an animation are <name>_1.png, <name>_2.png, ...

Colours: each 16 px square uses one palette (the picture's own; the PNGs are RGBA, read back by the nearest colour of
that square's palette), so paint with the colours already in the square - or from the same picture nearby. Files
already there are left alone (they may hold the user's painting) unless --force.

    python3 tools/export_ending.py [--force]
"""
import argparse
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import neo_to_rgb, write_rgba  # noqa: E402

ART = os.path.join(ROOT, "art", "ending")
OUT = os.path.join(ROOT, "build", "ending")
SAVE = "ending"
PICTURES_TABLE = 0x1BB0A
SIDE = 20                       # px added each side (96 -> 136)
# name, the game's picture(s), frames after sub-mode 26 starts when its colours are taken (refs: other moments)
PICTURES = [
    ("doorway", [104], 300, []),
    ("sky", [105], 900, []),
    ("hills", [120], 900, []),
    ("dust", list(range(111, 120)), 900, []),
    ("sky_tall", [122], 2400, []),
    ("desert", [69], 4100, []),       # (one tall picture, night sky at the top to the desert: it scrolls down)
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    os.makedirs(ART, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    z = zipfile.ZipFile(os.path.join(ROOT, "roms", "joyjoy.zip"))
    rom = h.Rom(h.swap_pairs(z.read("021-p1.p1")),
                sprites={n: z.read(n) for n in h.C_NAMES})

    moments = sorted({t for _, _, t, _ in PICTURES} | {t for _, _, _, refs in PICTURES for _, t in refs})
    pal_file = os.path.join(OUT, "palettes.txt")
    env = dict(os.environ, PAL_AT=" ".join(map(str, moments)), PAL_OUT=pal_file)
    build = os.path.join(ROOT, "build", "aes")
    subprocess.run(["mame", "aes", "-hash", build, "-rompath", build, "-cart", "joyjoy", "-state", SAVE,
                    "-window", "-video", "none", "-sound", "none", "-nothrottle", "-skip_gameinfo", "-noautosave",
                    "-autoboot_script", os.path.join(HERE, "ending_palettes.lua")],
                   cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    palettes = {}
    for line in open(pal_file):
        w = line.split()
        palettes[int(w[1])] = [int(v, 16) for v in w[2:]]
    missing = [t for t in moments if t not in palettes]
    assert not missing, "no colours for frames %s (did the save reach the ending?)" % missing

    def render(n, pal):
        p = rom.u32(PICTURES_TABLE + 4 * n)
        cols, rows = rom.u16(p) + 1, rom.u16(p + 2) + 1
        img = [[((0, 0, 0), 0)] * (16 * cols + 2 * SIDE) for _ in range(16 * rows)]
        for c in range(cols):
            for r in range(rows):
                a = p + 4 + 4 * (c * rows + r)
                t, at = rom.u16(a), rom.u16(a + 2)
                px = rom.sprite_tile(t | (at >> 4 & 15) << 16)
                for y in range(16):
                    for x in range(16):
                        v = px[15 - y if at & 2 else y][15 - x if at & 1 else x]
                        if v:
                            img[16 * r + y][SIDE + 16 * c + x] = (neo_to_rgb(pal[(at >> 8) * 16 + v]), 255)
        return img

    wrote = 0
    for name, numbers, at, refs in PICTURES:
        for k, n in enumerate(numbers):
            stem = name if len(numbers) == 1 else "%s_%d" % (name, k + 1)
            path = os.path.join(ART, stem + ".png")
            if os.path.exists(path) and not args.force:
                print("kept", os.path.relpath(path, ROOT), "(--force to rewrite)")
            else:
                write_rgba(path, render(n, palettes[at]))
                wrote += 1
            for ref, t in refs:
                write_rgba(os.path.join(ART, "ref_%s_%s.png" % (stem, ref)), render(n, palettes[t]))
    print("wrote %d picture(s) to art/ending/" % wrote)


if __name__ == "__main__":
    main()
