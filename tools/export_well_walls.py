"""Write art/well_walls/stage1.png ... stage6.png: the wall behind each stage's well in 1 PLAYER PLUS's 10 px layout
(patches/130_big_blocks_prototype.py), as indexed PNGs in the stage's palette - the starting point for editing.
Each is the well's opening, 120 x 200: the original picture (96 x 160) with its edge tiles repeated outwards, the
way the game shows it until it's redrawn. Leaves existing files alone unless --force (they may hold your edits).
Also writes ref_stageN_original.png beside them: the untouched 96 x 160 picture, for reference (not read back),
and ref_stageN_centred.png: it centred in an empty 120 x 200 window.
--preview instead writes art/well_walls/preview.png: all six (edited) walls side by side, at 2x.

    python3 tools/export_well_walls.py [--force | --preview]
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


def path(stage):
    return os.path.join(ROOT, bb.WALL_ART % (stage + 1))


def preview():
    rows = [[] for _ in range(400)]
    for stage in range(bb.STAGES):
        pal = bb.wall_palette(stage)
        art = read_indices(path(stage), pal)
        for y in range(400):
            line = [pal[v] if v else (0, 0, 0) for v in art[y // 2] for _ in (0, 1)]
            rows[y] += line + [(40, 40, 40)] * 8
    out = os.path.join(ROOT, "art", "well_walls", "preview.png")
    write_rgb(out, rows)
    print("wrote", os.path.relpath(out, ROOT))


def main():
    if "--preview" in sys.argv:
        return preview()
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        rom = h.Rom(h.swap_pairs(z.read(h.P1_NAME)), b"", {n: z.read(n) for n in h.C_NAMES})
    os.makedirs(os.path.dirname(path(0)), exist_ok=True)
    x, y = bb.WALL_AT
    for stage in range(bb.STAGES):
        # the untouched original picture (96 x 160: sprites 1-6, rows 3-12), for reference - always rewritten
        px = bb.wall_pixels(rom, stage)
        ref = os.path.join(ROOT, "art", "well_walls", "ref_stage%d_original.png" % (stage + 1))
        write_indexed(ref, [row[16:112] for row in px[48:208]], bb.wall_palette(stage))
        print("wrote", os.path.relpath(ref, ROOT))
        # ...and the same, centred in an empty (see-through) 120 x 200 window, the new size
        centred = [[0] * 120 for _ in range(20)] + [[0] * 12 + row[16:112] + [0] * 12 for row in px[48:208]] + \
                  [[0] * 120 for _ in range(20)]
        ref = os.path.join(ROOT, "art", "well_walls", "ref_stage%d_centred.png" % (stage + 1))
        write_indexed(ref, centred, bb.wall_palette(stage))
        print("wrote", os.path.relpath(ref, ROOT))
        if os.path.exists(path(stage)) and "--force" not in sys.argv:
            print("kept", os.path.relpath(path(stage), ROOT), "(already there - --force to overwrite)")
            continue
        px = bb.wall_pixels(rom, stage)
        write_indexed(path(stage), [row[x:x + 120] for row in px[y:y + 200]], bb.wall_palette(stage))
        print("wrote", os.path.relpath(path(stage), ROOT))


if __name__ == "__main__":
    main()
