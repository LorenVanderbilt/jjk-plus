#!/usr/bin/env python3
"""Write art/god_floors/: each god's scene (and test) pictures, 12 px wider each side, for the user to paint the sides
(patches/430_god_floor_edges.py reads them back). For every god in GODS: plays its save in MAME (headless) to sub-mode
16 and dumps the two picture chains (tools/god_floors_dump.lua), then writes

    <god>_scene_back.png, <god>_scene_front.png   the scene's two layers (back: sky / room, front: what's in front)
    <god>_test_front.png (and _test_back)          a test's layers, for the gods with one
    ref_<god>_scene.png, ref_<god>_test.png         the screen as the game shows it, for reference (not read back)
    <god>_layout.json                               which tile is at each row's edges, the colours, the god's number
                                                    (--columns adds every column's tiles, the pictures left alone)

Each layer picture is 136 x 224 (the 128 px picture with 4 px each side), see-through where the layer has nothing;
the original's dark edge strip (8 px inside each edge tile) is cleared - paint the 12 px each side. A god's files that
are already there are left alone (they may hold the user's painting) unless --force; --only NAME does one god.

    python3 tools/export_god_floors.py [--force] [--only mercury]
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hackbuild as h  # noqa: E402
from png_tiles import neo_to_rgb, read_rgba, write_rgba  # noqa: E402

ART = os.path.join(ROOT, "art", "god_floors")
OUT = os.path.join(ROOT, "build", "god_floors")
# name, save (sta/aes/), has a test. The god's number is read from the game (the stage + 6 for Am).
GODS = [
    ("mercury", "mercury", False), ("moon", "moon", False), ("mars", "mars", True),
    ("venus_sister", "venus_sister", False), ("jupiter", "jupiter", True), ("sun_halfway", "boy_stage6_end", False),
    ("saturn", "saturn", False), ("venus", "venus", False), ("uranus", "uranus", True), ("neptune", "neptune", False),
    ("pluto", "pluto", True), ("sun_ending", "ending", False)]
SCENE_AT, TEST_AT = 120, 1000   # frames after sub-mode 16 starts: the scene up; the test under way
ROWS, MARGIN, EDGE = 14, 4, 8   # rows on screen, the margin each side, the dark strip inside each edge tile


def dump(save):
    """The chains, palettes and god at each dump point: [{"god", "chains": {head: (scb3, scb4, cols)}, "pal"}]."""
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, save + ".txt")
    for n in os.listdir(OUT):                               # (MAME numbers snapshots after any already there)
        if n.startswith(save + "_") and n.endswith(".png"):
            os.remove(os.path.join(OUT, n))
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", GOD_OUT=out,
               GOD_AT="%d %d" % (SCENE_AT, TEST_AT))
    subprocess.run(["mame", "aes", "-hash", "build/aes", "-rompath", "build/aes", "-cart", "joyjoy", "-state", save,
                    "-window", "-video", "none", "-sound", "none", "-nothrottle", "-skip_gameinfo", "-noautosave",
                    "-cfg_directory", os.path.join(OUT, "cfg"), "-nvram_directory", os.path.join(OUT, "nvram"),
                    "-snapshot_directory", OUT, "-snapname", save + "_%i",
                    "-autoboot_script", os.path.join(HERE, "god_floors_dump.lua")],
                   cwd=ROOT, env=env, capture_output=True)
    frames, cur, chain = [], None, None
    for line in open(out):
        w = line.split()
        if w[0] == "frame":
            cur = {"god": int(w[5]), "chains": {}}
            frames.append(cur)
        elif w[0] == "chain":
            chain = cur["chains"][w[1]] = (int(w[3], 16), int(w[5], 16), [])
        elif w[0] == "col":
            chain[2].append([tuple(int(v, 16) for v in c.split(":")) for c in w[2:]])
        elif w[0] == "pal":
            cur["pal"] = [int(v, 16) for v in w[1:]]
    return frames


def layer(rom, frame, head):
    """The layer as it's on screen: (rows of ((r, g, b), alpha), the layout's rows, its palettes) - None if empty."""
    scb3, _, cols = frame["chains"][head]
    y = (496 - (scb3 >> 7)) & 511
    pal = frame["pal"]
    pic = [[((0, 0, 0), 0)] * (128 + 2 * MARGIN) for _ in range(ROWS * 16)]
    rows, used = [], set()
    for i in range(ROWS):
        r = ((i * 16 - y) // 16) % 32                       # the chain's row at screen row i
        for c in range(8):
            t, a = cols[c][r]
            px = rom.sprite_tile(t | ((a >> 4) & 15) << 16)
            if a & 1:
                px = [line[::-1] for line in px]
            if a & 2:
                px = px[::-1]
            for yy, line in enumerate(px):
                for xx, v in enumerate(line):
                    if v:
                        pic[i * 16 + yy][MARGIN + c * 16 + xx] = (neo_to_rgb(pal[(a >> 8) * 16 + v]), 255)
        word = lambda c: "%04X:%04X" % cols[c][r]
        rows.append({"chain_row": r, "left": word(0), "right": word(7), "left_in": word(1), "right_in": word(6)})
        for c in (0, 1, 6, 7):
            used.add(cols[c][r][1] >> 8)
    if not any(a for line in pic for _, a in line):
        return None
    # the dark strip inside the edge tiles: the commonest colour there, cleared where it is
    for xs in (range(MARGIN, MARGIN + EDGE), range(128 + MARGIN - EDGE, 128 + MARGIN)):
        seen = collections.Counter(pic[yy][x][0] for yy in range(len(pic)) for x in xs if pic[yy][x][1])
        if seen:
            colour, n = seen.most_common(1)[0]
            if n >= 0.7 * sum(seen.values()):
                for yy in range(len(pic)):
                    for x in xs:
                        if pic[yy][x][1] and pic[yy][x][0] == colour:
                            pic[yy][x] = ((0, 0, 0), 0)
    palettes = {"%02X" % p: " ".join("%04X" % w for w in pal[p * 16:p * 16 + 16]) for p in sorted(used)}
    return pic, rows, palettes


def ref(save, n, frame, path):
    """The game's screen at that dump, cropped to the picture and its 4 px each side."""
    x = frame["chains"]["002"][1] >> 7
    shot = read_rgba(os.path.join(OUT, "%s_%04d.png" % (save, n)))
    write_rgba(path, [line[x - MARGIN:x + 128 + MARGIN] for line in shot])


def add_columns(rom, name, save, test):
    """--columns: each layout row gets all 8 columns' tile words ("cols") and their palettes, from the dump (made
    if it isn't in build/god_floors) at the row's chain_row - the pictures are left alone (patch 470 uses these for
    the user's painting inside the edges). Prints, per picture, the squares that differ from the game's tiles."""
    layout_path = os.path.join(ART, name + "_layout.json")
    layout = json.load(open(layout_path))
    txt = os.path.join(OUT, save + ".txt")
    frames = read_dump(txt) if os.path.exists(txt) else dump(save)
    for part, n in [("scene", 0)] + ([("test", 1)] if test else []):
        for side, head in (("back", "002"), ("front", "012")):
            pname = "%s_%s_%s" % (name, part, side)
            if pname not in layout or n >= len(frames):
                continue
            _, _, cols = frames[n]["chains"][head]
            pal = frames[n]["pal"]
            entry = layout[pname]
            pic = read_rgba(os.path.join(ART, pname + ".png"))
            differ = 0
            for i, row in enumerate(entry["rows"]):
                r = row.get("chain_row", i)
                row["cols"] = ["%04X:%04X" % cols[c][r] for c in range(8)]
                for c in range(8):
                    p = cols[c][r][1] >> 8
                    entry["palettes"].setdefault("%02X" % p, " ".join("%04X" % w for w in pal[p * 16:p * 16 + 16]))
                for c in range(1, 7):
                    t, a = cols[c][r]
                    px = rom.sprite_tile(t | ((a >> 4) & 15) << 16)
                    if a & 1:
                        px = [line[::-1] for line in px]
                    if a & 2:
                        px = px[::-1]
                    x0 = MARGIN + 16 * c
                    for yy in range(16):
                        want = [((neo_to_rgb(pal[(a >> 8) * 16 + v]), 255) if v else None) for v in px[yy]]
                        got = pic[i * 16 + yy][x0:x0 + 16]
                        if any((w is None and g[1]) or (w is not None and tuple(g) != w) for w, g in zip(want, got)):
                            differ += 1
                            break
            print("  %s: %d squares inside the edges differ from the game's tiles" % (pname, differ))
    with open(layout_path, "w") as f:
        json.dump(layout, f, indent=1)


def read_dump(path):
    frames, cur, chain = [], None, None
    for line in open(path):
        w = line.split()
        if w[0] == "frame":
            cur = {"god": int(w[5]), "chains": {}}
            frames.append(cur)
        elif w[0] == "chain":
            chain = cur["chains"][w[1]] = (int(w[3], 16), int(w[5], 16), [])
        elif w[0] == "col":
            chain[2].append([tuple(int(v, 16) for v in c.split(":")) for c in w[2:]])
        elif w[0] == "pal":
            cur["pal"] = [int(v, 16) for v in w[1:]]
    return frames


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="overwrite a god's files (losing any painting in them)")
    ap.add_argument("--only", help="just this god")
    ap.add_argument("--columns", action="store_true", help="add every column's tiles to the layouts (see add_columns)")
    args = ap.parse_args()
    with zipfile.ZipFile(h.ORIG_ZIP) as z:
        rom = h.Rom(h.swap_pairs(z.read(h.P1_NAME)), b"", {n: z.read(n) for n in h.C_NAMES})
    os.makedirs(ART, exist_ok=True)
    for name, save, test in GODS:
        if args.only and name != args.only:
            continue
        if args.columns:
            add_columns(rom, name, save, test)
            continue
        layout_path = os.path.join(ART, name + "_layout.json")
        if os.path.exists(layout_path) and not args.force:
            print("%s: already there (--force to redo)" % name)
            continue
        frames = dump(save)
        if len(frames) < (2 if test else 1):
            print("%s: the save didn't reach the scene%s" % (name, " and test" if test else ""))
            continue
        layout = {"god": frames[0]["god"], "save": save}
        parts = [("scene", 0)] + ([("test", 1)] if test else [])
        for part, n in parts:
            for side, head in (("back", "002"), ("front", "012")):
                got = layer(rom, frames[n], head)
                if not got:
                    continue
                pic, rows, palettes = got
                pname = "%s_%s_%s" % (name, part, side)
                write_rgba(os.path.join(ART, pname + ".png"), pic)
                layout[pname] = {"chain": head, "rows": rows, "palettes": palettes}
            ref(save, n, frames[n], os.path.join(ART, "ref_%s_%s.png" % (name, part)))
        with open(layout_path, "w") as f:
            json.dump(layout, f, indent=1)
        print("%s (god %d): %s" % (name, layout["god"], ", ".join(k for k in layout if k not in ("god", "save"))))


if __name__ == "__main__":
    main()
