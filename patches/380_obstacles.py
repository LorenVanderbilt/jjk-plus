NAME = "obstacles"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS's obstacles and plain blocks redrawn for the 10 px well"

# The user (2026-11-04): the levels' other blocks - the gold block (cell 0x08, and 0x09 / 0x0A as it cracks), the
# brown plain block (0x11), the steel block (0x12), ... - redrawn at 10 x 10 (art/obstacles/CELL_10px(_N).png, from
# tools/export_obstacles.py), as patch 150 did the coloured blocks: each picture becomes a 16 x 16 tile the 10 px
# shrink shows exactly. Only the cells whose pictures differ from the plain shrink of the original are changed.
# An animated cell (the table's last byte 8: the hardware steps through 8 tiles in a row, the low 3 bits of the tile
# number) gets its 8 frames on 8 new tiles in a row, starting on a multiple of 8.
# Where: patch 150's copy of the cell table (P1's well in 1 PLAYER PLUS); the original game keeps its tiles.
# More colours (the user's): the brown block's palette 0x10 and the gold blocks' 0x26 have empty slots (the same on
# every stage) - the new shades go in them, written each frame from the set-up list while P1 is on a floor
# (sub-modes FLOOR_SUBS: the level load to the bonus count).
NEW_COLOURS = {                 # palette -> {slot: colour word}
    0x10: {7: 0x2532, 8: 0x7642, 9: 0x2853, 10: 0x4A85, 11: 0x3C96, 12: 0x4EDA},
    0x26: {9: 0x4430, 10: 0x4651, 11: 0x4873, 12: 0x6A95, 13: 0x6CB7, 14: 0x6DC8},
}
FLOOR_SUBS = (8, 15)
# The steel block's red light (cell 0x12 with an object on it - the user: by the electric poles): an object sprite,
# tile 0x151, drawn full size - a whole 8 x 8 steel block with the light, in the tile's top-left corner, laid over
# the cell (in 1 PLAYER PLUS an 8 x 8 box on a 10 x 10 block). In 1 PLAYER PLUS its sprite gets a tile with the
# user's 10 x 10 picture in that corner instead. Every few seconds the light fades out and back in: tiles 0x158 down
# to 0x152 (0x152 / 0x156 a bit dimmer than 0x151, 0x153 / 0x157 dimmer still, 0x154 / 0x158 the dimmest) - their
# pictures are marker_152 / 153 / 154_10px.png (made from marker_151's with the original's dimmer reds).
MARKER, MARKER_FRAMES, MARKER_ART = 0x151, 8, "art/obstacles/marker_%X_10px.png"
OBJECTS = 0x1356                # jsr <patch 370's hook> (each object's sprite to the video chip; a5 = its record)
# The electricity between the poles (cells 0x0F / 0x10 - the user: electric poles): an object 4 tiles wide, 1 tall,
# frames 0xE8 / 0xEC / 0xF0 (palette 0x28), drawn full size - each with its own 8 x 8 poles at x 8 and 48 (the
# original's spacing) and the arc between. In 1 PLAYER PLUS the grid's poles are 10 px, 50 px apart (strip x 10 and
# 60 - the right one past the strip's 64 px), so the user saw the small poles flicker beside theirs. In 1 PLAYER
# PLUS the strip moves ZAP_SHIFT px right and its frames are art/obstacles/zap_plus_N.png: the arc and the glow on
# the pole tops only (the poles are the grid's own; zap_plus_guide.png shows where they stand).
ZAP_FRAMES, ZAP_ART, ZAP_SHIFT = (0xE8, 0xEC, 0xF0), "art/obstacles/zap_plus_%d.png", 6
ART = "art/obstacles/%02X_10px%s.png"
CELLS = [0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x10, 0x11, 0x12, 0x1A, 0x1B]
TABLE = 0xA380                  # the original cell table: tile, palette, animation (0 or 8) a cell
LIST = 0x136A                   # jsr <patch 340's list hook>
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
P1_SUB = 0x10066C


def apply(rom):
    import importlib.util
    import os
    from png_tiles import read_indices
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    load = lambda name, path: (lambda s: (s.loader.exec_module(m := importlib.util.module_from_spec(s)), m)[1])(
        importlib.util.spec_from_file_location(name, path))
    eb = load("export_blocks", os.path.join(root, "tools", "export_blocks.py"))
    tile16 = load("blocks150", os.path.join(here, "150_blocks.py")).tile16
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    # patch 150's copy of the cell table: the one its code loads (lea <copy>,a0)
    original = bytes(rom.data[TABLE + 4 * 0x08:TABLE + 4 * 0x13])
    copies = []
    at = rom.data.find(original)
    while at >= 0:
        if at != TABLE + 4 * 0x08 and rom.data.find(bytes.fromhex("41F9") + (at - 4 * 0x08).to_bytes(4, "big")) >= 0:
            copies.append(at - 4 * 0x08)
        at = rom.data.find(original, at + 1)
    assert len(copies) == 1, "patch 150's cell table: %s" % copies
    copy = copies[0]

    def run_of_8():                 # 8 free tiles in a row, the first a multiple of 8
        pool = set(rom.tile_pool)
        n = next((n for n in sorted(pool) if n % 8 == 0 and all(n + i in pool for i in range(8))), None)
        if n is None:
            return None
        for i in range(8):
            rom.tile_pool.remove(n + i)
        return n

    for cell in CELLS:
        tile, pal, anim = rom.u16(TABLE + 4 * cell), rom.data[TABLE + 4 * cell + 2], rom.data[TABLE + 4 * cell + 3]
        colours = eb.palette(pal)
        for slot, word in NEW_COLOURS.get(pal, {}).items():
            colours[slot] = eb.neo_rgb(word)
        frames = []
        for f in range(anim or 1):
            path = os.path.join(root, ART % (cell, "_%d" % f if anim else ""))
            px = read_indices(path, colours)
            if (len(px), len(px[0])) != (10, 10):
                raise SystemExit("%s: should be 10 x 10 pixels" % path)
            frames.append(px)
        plain = [eb.shrink(rom.sprite_tile(tile + f), eb.KEEP_10_ROWS, eb.KEEP_10) for f in range(len(frames))]
        if frames == plain:
            continue                # not redrawn
        if anim:
            first = run_of_8()
            if first is None:
                print("  obstacles: no 8 free tiles in a row for cell 0x%02X - left as it was" % cell)
                continue
            for f, px in enumerate(frames):
                rom.put_sprite_tile(first + f, tile16(px), "1P Plus obstacle 0x%02X, frame %d" % (cell, f))
        else:
            first = rom.add_sprite_tile(tile16(frames[0]), why="1P Plus obstacle 0x%02X" % cell)
        assert rom.u16(copy + 4 * cell) == tile
        rom.write(copy + 4 * cell, first.to_bytes(2, "big"), expect=tile.to_bytes(2, "big"),
                  why="1P Plus cell table: obstacle 0x%02X redrawn" % cell)

    # the new shades, while P1 is on a floor
    lo, hi = FLOOR_SUBS
    prev = rom.u32(LIST + 2)
    assert rom.u16(LIST) == 0x4EB9
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        f"    tst.b 0x{SYSTEM_MODE:X}\n"
        "    bne.s 9f\n"
        f"    cmp.b #{lo},0x{P1_SUB:X}\n"
        "    blo.s 9f\n"
        f"    cmp.b #{hi},0x{P1_SUB:X}\n"
        "    bhi.s 9f\n"
        + "".join(f"    move.w #0x{w:X},0x{0x400000 + pal * 32 + 2 * s:X}\n"
                  for pal, slots in NEW_COLOURS.items() for s, w in slots.items()) +
        "9:  rts\n",
        why="1P Plus obstacles: the new shades")
    rom.write(LIST, jsr(code), expect=jsr(prev), why="set-up list: the obstacles' new shades (1P Plus)")

    # the steel block's red light: its 10 x 10 pictures in full-size tiles' top-left corners
    markers = []
    for f in range(4):
        path = MARKER_ART % (MARKER + f)
        px = read_indices(os.path.join(root, path), eb.palette(rom.data[TABLE + 4 * 0x12 + 2]))
        if (len(px), len(px[0])) != (10, 10):
            raise SystemExit("%s: should be 10 x 10 pixels" % path)
        markers.append(rom.add_sprite_tile([(px[y] + [0] * 6) if y < 10 else [0] * 16 for y in range(16)],
                                           why="1P Plus: the steel block's red light, 10 x 10, frame %d" % f))
    assert rom.u16(OBJECTS) == 0x4EB9
    prev = rom.u32(OBJECTS + 2)
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        "    move.l %d0,-(%sp)\n"
        "    move.w 0x24(%a5),%d0\n"
        f"    sub.w #0x{MARKER:X},%d0\n"
        f"    cmp.w #{MARKER_FRAMES - 1},%d0\n"
        "    bhi.s 8f\n"                       # (not the light)
        "    and.w #3,%d0\n"
        "    add.w %d0,%d0\n"
        "    move.w 1f(%pc,%d0.w),%d0\n"
        "    move.l %d1,-(%sp)\n"
        "    move.w (%a5),%d1\n"                 # its sprite (the record's first word + 1): SCB1, its tile
        "    addq.w #1,%d1\n"
        "    lsl.w #6,%d1\n"
        "    move.w %d1,(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "    move.l (%sp)+,%d1\n"
        "8:  move.l (%sp)+,%d0\n"
        "9:  rts\n"
        "1:  .word " + ",".join("0x%X" % t for t in markers) + "\n",
        why="1P Plus: the steel block's red light, 10 x 10")
    rom.write(OBJECTS, jsr(code), expect=jsr(prev), why="objects' sprites: the red light at 10 x 10 (1P Plus)")

    # the electricity: its frames for the 10 px poles, the strip moved right
    zap_pal = rom.data[TABLE + 4 * 0x0F + 2]
    news = []
    for f, base in enumerate(ZAP_FRAMES):
        px = read_indices(os.path.join(root, ZAP_ART % f), eb.palette(zap_pal))
        if (len(px), len(px[0])) != (16, 64):
            raise SystemExit("%s: should be 64 x 16 pixels" % (ZAP_ART % f))
        news.append([rom.add_sprite_tile([row[16 * c:16 * c + 16] for row in px], share=True,
                                         why="1P Plus: the electricity, frame %d" % f) for c in range(4)])
    prev = rom.u32(OBJECTS + 2)
    frames = "".join(
        f"    cmp.w #0x{base:X},0x24(%a5)\n"
        f"    bne.w 2{f}f\n"
        + "".join(f"    move.w %d0,(%a4)\n    move.w #0x{t:X},2(%a4)\n    add.w #64,%d0\n" for t in news[f]) +
        "    bra.w 3f\n"
        f"2{f}:\n" for f, base in enumerate(ZAP_FRAMES))
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 9f\n"
        "    cmp.l #0x00030000,0x20(%a5)\n"      # 4 x 1
        "    bne.w 9f\n"
        "    movem.l %d0-%d1,-(%sp)\n"
        "    move.w (%a5),%d1\n"                 # its first sprite
        "    addq.w #1,%d1\n"
        "    move.w %d1,%d0\n"
        "    lsl.w #6,%d0\n" + frames +            # (not a zap frame: as it is)
        "    bra.s 8f\n"
        "3:  add.w #0x8400,%d1\n"                 # a zap frame: the strip moved right
        "    move.w %d1,(%a4)\n"
        "    move.w 2(%a4),%d0\n"
        f"    add.w #{ZAP_SHIFT << 7},%d0\n"
        "    move.w %d1,(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "8:  movem.l (%sp)+,%d0-%d1\n"
        "9:  rts\n",
        why="1P Plus: the electricity for the 10 px poles")
    rom.write(OBJECTS, jsr(code), expect=jsr(prev), why="objects' sprites: the electricity (1P Plus)")
