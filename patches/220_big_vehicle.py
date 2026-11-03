NAME = "big-vehicle"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the kids' balloon / airship in the well drawn 24 x 24"

# The user (2026-11-02): the balloon / airship in the well was too small for the bigger well; their pick, 24 x 24,
# redrawn by them in art/balloon/*_24.png (tools/export_balloon.py).
# The game draws it as object 2's sprite (record 0x10E100, sprite 0x046): one 16 x 16 tile - 0x93 (Am's balloon,
# palette 0x22) or 0x94 / 0x95 (Rad's airship, palette 0x23, taking turns) - its (tile, attr) list at record + 0x20
# (columns - 1, rows - 1, then (tile, attr) column by column), sent to the video chip in the vblank by 0x14FA.
# In a 1 PLAYER PLUS game, each time the game puts one of those tiles there, the list becomes 2 x 2 tiles of the new
# art (the attr kept, so the flashes still flash); the picture is moved up / left so it's centred where the small
# one was, and the sprite beside it (0x047, the object's own) is chained on. The original game keeps the small one.
# The balloon's colour 12 (a brown nothing used) becomes the user's dark blue while 1 PLAYER PLUS draws it.
OFFSET_X = 4                    # pixels the 24 x 24 picture goes left of the small one's corner (4 = centred)
OFFSET_Y = 4                    # pixels it goes up (4 = centred)
ART = "art/balloon/%s_24.png"
# Its hitbox's sides (the user, 2026-11-02: overlapping the blocks less). In the game's units - a block is 8 - from
# its x: the original's 5 and 10 (6 wide); 4 and 11 is a whole block, the most that still fits up one-block gaps (it
# goes up and down by one point in the middle, 8, and only turns round when a side's inside a block). In 1 PLAYER PLUS.
SIDE_LEFT = 4
SIDE_RIGHT = 11

OBJECTS = 0x1356                # jsr 0x14FA (each object's sprite to the video chip; a5 = its record, a4 = 0x3C0000)
SPRITE_OUT = 0x14FA
RECORD = 0x10E100               # object 2's
OLD_TILES = [0x93, 0x94, 0x95]  # export_balloon.VEHICLES' order
PLUS = 0x10C036
BIG = 0x10C050                  # spare RAM: 1 while the big vehicle is drawn
COLOUR_12 = 0x400000 + 0x22 * 32 + 12 * 2   # palette RAM: the balloon's colour 12
OLD_COLOUR_12 = 0x3951


def apply(rom):
    import importlib.util
    import os
    from png_tiles import read_indices, rgb_to_neo
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("export_balloon", os.path.join(os.path.dirname(here), "tools",
                                                                                  "export_balloon.py"))
    eb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(eb)
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    # the art: each 24 x 24 picture in the top left of a 32 x 32 square, as 4 tiles (left column, then right)
    table = []
    for (name, tile, pal), old in zip(eb.VEHICLES, OLD_TILES):
        assert tile == old
        path = os.path.join(os.path.dirname(here), ART % name)
        px = read_indices(path, eb.palette(pal))
        if (len(px), len(px[0])) != (24, 24):
            raise SystemExit("%s: should be 24 x 24 pixels" % (ART % name))
        square = [[px[y][x] if x < 24 and y < 24 else 0 for x in range(32)] for y in range(32)]
        for cx, cy in ((0, 0), (0, 16), (16, 0), (16, 16)):
            table.append(rom.add_sprite_tile([row[cx:cx + 16] for row in square[cy:cy + 16]],
                                             why="1P Plus big %s" % name))
    first, last = min(table), max(table)
    assert last - first == len(table) - 1
    tables = rom.place_code("".join("    .word 0x%X\n" % t for t in table), why="1P Plus big vehicle's tiles")
    new_colour = int(eb.PALETTES[0x22].split()[12], 16)

    code = rom.place_code(
        f"    cmpa.l #0x{RECORD:X},%a5\n"
        "    bne.s 0f\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    bne.s 1f\n"
        f"0:  jmp 0x{SPRITE_OUT:X}\n"
        "1:\n"
        "    movem.l %d0-%d2/%a0-%a1,-(%sp)\n"
        "    lea 0x20(%a5),%a0\n"
        "    tst.b 6(%a5)\n"                    # a new list from the game?
        "    beq.s 5f\n"
        "    tst.l (%a0)\n"                     # 1 x 1
        "    bne.s 5f\n"
        "    move.w 4(%a0),%d0\n"
        f"    sub.w #0x{OLD_TILES[0]:X},%d0\n"
        "    cmp.w #2,%d0\n"
        "    bhi.s 5f\n"
        "    tst.w %d0\n"                       # the balloon: its colour 12
        "    bne.s 2f\n"
        f"    cmp.w #0x{OLD_COLOUR_12:X},0x{COLOUR_12:X}\n"
        "    bne.s 2f\n"
        f"    move.w #0x{new_colour:X},0x{COLOUR_12:X}\n"
        "2:  lsl.w #3,%d0\n"
        f"    lea 0x{tables:X},%a1\n"
        "    adda.w %d0,%a1\n"
        "    move.w 6(%a0),%d1\n"               # its attr
        "    move.l #0x00010001,(%a0)+\n"       # 2 columns, 2 rows
        "    moveq #3,%d2\n"
        "3:  move.w (%a1)+,(%a0)+\n"
        "    move.w %d1,(%a0)+\n"
        "    dbf %d2,3b\n"
        "    clr.w (%a0)\n"
        "5:  movem.l (%sp)+,%d0-%d2/%a0-%a1\n"
        f"    jsr 0x{SPRITE_OUT:X}\n"
        # the big vehicle up: centred, 2 high, the next sprite chained on
        "    move.w (%a5),%d0\n"
        "    cmp.l #0x00010001,0x20(%a5)\n"
        "    bne.s 7f\n"
        "    move.w 0x24(%a5),%d1\n"
        f"    sub.w #0x{first:X},%d1\n"
        f"    cmp.w #{len(table) - 1},%d1\n"
        "    bhi.s 7f\n"
        # (its place as sent - patches 110 / 130 move it into the well on the way - read back and moved)
        "    add.w #0x8201,%d0\n"
        "    move.w %d0,(%a4)\n"
        "    nop\n"                             # (give the video chip a moment before reading)
        "    nop\n"
        "    move.w 2(%a4),%d1\n"
        "    and.w #0xFF80,%d1\n"
        f"    add.w #0x{(OFFSET_Y << 7) + 2:X},%d1\n"
        "    move.w %d0,(%a4)\n"
        "    move.w %d1,2(%a4)\n"
        "    addq.w #1,%d0\n"
        "    move.w %d0,(%a4)\n"
        "    move.w #0x40,2(%a4)\n"
        "    addq.w #1,%d0\n"                   # (the one after that unchained: the kid's walk leaves it chained)
        "    move.w %d0,(%a4)\n"
        "    clr.w 2(%a4)\n"
        "    add.w #0x1FE,%d0\n"                # (0x8400 + the first sprite)
        "    move.w %d0,(%a4)\n"
        "    nop\n"
        "    nop\n"
        "    move.w 2(%a4),%d1\n"
        f"    sub.w #0x{OFFSET_X << 7:X},%d1\n"
        "    move.w %d0,(%a4)\n"
        "    move.w %d1,2(%a4)\n"
        f"    move.b #1,0x{BIG:X}\n"
        "    rts\n"
        # gone: the next sprite unchained (unless the game's using it)
        f"7:  tst.b 0x{BIG:X}\n"
        "    beq.s 9f\n"
        f"    clr.b 0x{BIG:X}\n"
        "    tst.w 0x20(%a5)\n"
        "    bne.s 9f\n"
        "    add.w #0x8202,%d0\n"
        "    move.w %d0,(%a4)\n"
        "    clr.w 2(%a4)\n"
        "9:  rts\n",
        why="1P Plus: the balloon / airship in the well, 24 x 24")
    rom.write(OBJECTS, jsr(code), expect=jsr(SPRITE_OUT), why="objects' sprites: the big vehicle (1P Plus)")

    # the hitbox's sides: against the blocks (0x39C4: by the way it's going) and the falling piece (0x3916, 0x392C)
    side = lambda plus, orig: (f"    tst.b 0x{PLUS:X}\n"
                               "    beq.s 1f\n"
                               f"    {plus}\n"
                               "    rts\n"
                               f"1:  {orig}\n"
                               "    rts\n")
    nop = bytes.fromhex("4E71")
    blocks = rom.place_code(
        "    tst.w 16(%a5)\n"
        "    bmi.s 2f\n"
        + side(f"moveq #{SIDE_RIGHT},%d2", "moveq #10,%d2") +
        "2:\n"
        + side(f"moveq #{SIDE_LEFT},%d2", "moveq #5,%d2"),
        why="1P Plus: the vehicle's sides against the blocks")
    rom.write(0x39C4, jsr(blocks) + nop * 3, expect=bytes.fromhex("740A4A6D00106A0000047405"),
              why="the vehicle's sides against the blocks (1P Plus)")
    left = rom.place_code(
        "    move.w 14(%a5),%d1\n"
        "    addq.w #3,%d1\n"
        + side(f"addq.w #{SIDE_LEFT},%d0", "addq.w #5,%d0"),
        why="1P Plus: the vehicle's left side against the piece")
    rom.write(0x3916, jsr(left) + nop, expect=bytes.fromhex("322D000E5A405641"),
              why="the vehicle's left side against the piece (1P Plus)")
    right = rom.place_code(
        "    move.w 12(%a5),%d0\n"
        + side(f"add.w #{SIDE_RIGHT},%d0", "add.w #10,%d0"),
        why="1P Plus: the vehicle's right side against the piece")
    rom.write(0x392C, jsr(right) + nop, expect=bytes.fromhex("302D000C0640000A"),
              why="the vehicle's right side against the piece (1P Plus)")
