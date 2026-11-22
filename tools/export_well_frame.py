"""Write art/well_frame/: 1 PLAYER PLUS's well frame and the HUD's gold boxes, as indexed PNGs for editing -
patches/440_well_frame_art.py reads them back:
    top.png, bottom.png (136 x 16)        the frame's band across the top / ledge along the bottom (patch 130's frame)
    wall_left.png, wall_right.png (8 x 192)   its side columns between them (y 16-207)
    panel_left.png (64 x 224)             the two boxes on the left (NEXT, HOLD - the score panel picture)
    panel_right.png (64 x 224)            the tall box on the right (SCORE, STAGE, LIGHTNING - patch 170's)
    pillar_left.png, pillar_right.png (16 x 224)   the gray pillars at the screen's edges (with the dark strip beside each)
The frame's in its palette (0x60), the boxes in theirs (0xA0), the pillars in theirs (0x72). For reference (not read back, always rewritten):
    ref_frame.png                  the whole Plus frame (136 x 224) as the game builds it from the original's tiles
    ref_original_frame.png         the original game's stone frame (picture 0, 128 x 224 - its NEXT window and all)
    ref_original_panel.png         the original game's gold score panel (picture 48, 64 x 224)
    ref_original_screen.png        the original game in play (a frame of the save boy_1-1)
Leaves the files to edit alone if they're there, unless --force (they may hold your edits).

    python3 tools/export_well_frame.py [--force]
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import write_indexed  # noqa: E402

spec = importlib.util.spec_from_file_location("p440", os.path.join(ROOT, "patches", "440_well_frame_art.py"))
p440 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p440)
ART = os.path.join(ROOT, "art", "well_frame")


def screen():
    """A snapshot of the original game in play (ORIGINAL GAME's layout), from the save boy_1-1."""
    out = os.path.join(ROOT, "build", "well_frame")
    os.makedirs(out, exist_ok=True)
    lua = os.path.join(out, "snap.lua")
    with open(lua, "w") as f:
        f.write("local n = 0\nSUB = emu.add_machine_frame_notifier(function()\n  n = n + 1\n"
                "  if n == 60 then manager.machine.video:snapshot(); manager.machine:exit() end\nend)\n")
    for old in os.listdir(out):
        if old.endswith(".png"):
            os.remove(os.path.join(out, old))
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    subprocess.run(["mame", "aes", "-hash", "build/aes", "-rompath", "build/aes", "-cart", "joyjoy", "-state", "boy_1-1",
                    "-window", "-video", "none", "-sound", "none", "-nothrottle", "-skip_gameinfo", "-noautosave",
                    "-cfg_directory", os.path.join(out, "cfg"), "-nvram_directory", os.path.join(out, "nvram"),
                    "-snapshot_directory", out, "-snapname", "screen", "-autoboot_script", lua],
                   cwd=ROOT, env=env, capture_output=True)
    shot = os.path.join(out, "screen.png")
    if os.path.exists(shot):
        shutil.copy(shot, os.path.join(ART, "ref_original_screen.png"))


def main():
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        rom = h.Rom(h.swap_pairs(z.read(h.P1_NAME)), b"", {n: z.read(n) for n in h.C_NAMES})
    f = p440.p130.frame_pixels(rom)
    frame_pal = p440.p130.wall_palette(0)    # palette 0x60: the frame's (the first wall palette)
    os.makedirs(ART, exist_ok=True)
    write_indexed(os.path.join(ART, "ref_frame.png"), f, frame_pal)
    pictures = {name: ([line[x:x + w] for line in f[y:y + h]], frame_pal)
                for name, (x, y, w, h) in p440.FRAME_PARTS.items()}
    pictures["panel_left"] = (p440.left_panel(rom)[0], p440.panel_palette())
    pictures["panel_right"] = (p440.p170.tall_frame(rom)[0], p440.panel_palette())
    p2, _ = p440.picture(rom, p440.P2_PICTURE)
    for name, (_, col) in p440.PILLARS.items():
        pictures[name] = ([line[16 * col:16 * col + 16] for line in p2], p440.pillar_palette())
    write_indexed(os.path.join(ART, "ref_original_frame.png"), p440.picture(rom, p440.p130.STONE_PICTURE)[0], frame_pal)
    write_indexed(os.path.join(ART, "ref_original_panel.png"), p440.picture(rom, p440.p170.PANEL_PICTURE)[0],
                  p440.panel_palette())
    screen()
    for name, (px, pal) in pictures.items():
        path = os.path.join(ART, name + ".png")
        if os.path.exists(path) and "--force" not in sys.argv:
            print("%s: already there (--force to redo)" % os.path.relpath(path, ROOT))
            continue
        write_indexed(path, px, pal)
        print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
