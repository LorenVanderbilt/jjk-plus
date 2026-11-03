NAME = "ghost"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - a ghost piece: a pulsing outline where the falling piece would land"

# The user's pick (2026-11-02, from mock-ups): an outline round the whole piece's shape, at the spot it would land,
# in the piece's colour, slowly pulsing; hidden once the piece is down there.
# How, each frame while P1 plays (sub-mode 12) and the piece is up: the landing row is found as the hard drop does
# (the shape at +0..+15 against the grid at +0x100, from the piece's row down while it fits); the outline is drawn on
# a 4-sprite chain like the piece's own (0x03E, 10 px cells: shrink 0x099F), at the piece's x and that row - its
# cells' tiles chosen by type and rotation (an edge on each side with no block of the piece next to it). Its colour
# is palette GHOST_PALETTE's colour 1, set each frame from the piece's type and the frame counter.
PULSE_FRAMES = 64              # frames for one pulse, dim -> bright -> dim (60 a second) - rounded down to 64, 128
                                # or 256 (so 100 runs as 64: about a second)
DIM = 35                        # the dimmest point, % of the piece's colour
COLOUR_INDEX = 3                # which colour of the piece's falling palette (0x11-0x16, 0x51) to pulse

LIST = 0x136A                   # jsr <patch 170's list hook>
PLUS = 0x10C036
P1_AREA, P1_SUB = 0x100600, 0x10066C
PLAYING = 12
GHOST = 0x02E                   # 4 sprites never used in a floor (checked over the PLUS clips), above the well's
                                # blocks, below the falling piece
PIECE = 0x03E                   # the falling piece's chain
GHOST_PALETTE = 0xF0            # never written in any clip (0xBB-0xFF all free)
GHOST_ON = 0x10C04C             # spare RAM: 1 while the ghost is up
PHASE = 0x10C04D                # spare RAM: frames since the ghost came up (its pulse starts at its brightest)
SHAPES = 0xA000
FALLING = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x51]
TOP = 12 - 6 * 10               # screen y of the grid's row 0 (patch 130: row 6 at y 12, 10 px rows)
KEEP_ROWS = [0, 1, 2, 4, 6, 8, 9, 10, 12, 14]   # what the 10 px shrink keeps of a tile
KEEP_COLUMNS = [0, 2, 3, 4, 6, 8, 9, 10, 12, 14]


def edge_tile(top, bottom, left, right):
    """A cell's outline: the sides given, 1 px, as the 10 px shrink shows them (displayed rows / columns 0 and 9)."""
    px = [[0] * 16 for _ in range(16)]
    for x in range(16):
        if top:
            px[0][x] = 1
        if bottom:
            px[14][x] = px[15][x] = 1
    for y in range(16):
        if left:
            px[y][0] = 1
        if right:
            px[y][14] = px[y][15] = 1
    return px


def apply(rom):
    from png_tiles import neo_to_rgb, rgb_to_neo
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    # each type x rotation: the chain's 16 tile words (column by column, as the sprites hold them)
    edges = {}
    words = []
    for n in range(28):
        cells = {(i % 4, i // 4) for i in range(16) if rom.u16(SHAPES + 16 * n + i) >> 8}
        for c in range(4):
            for r in range(4):
                if (c, r) not in cells:
                    words.append(0x80)
                    continue
                key = tuple((c + dc, r + dr) not in cells for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0)))
                if key not in edges:
                    edges[key] = rom.add_sprite_tile(edge_tile(*key), why="ghost piece outline", share=True)
                words.append(edges[key])
    shapes = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n",
                            why="ghost piece: its tiles by type and rotation")
    # each type: the pulse's colours, a triangle over PULSE_FRAMES (64 steps)
    colours = []
    for t, p in enumerate(FALLING):
        base = neo_to_rgb(PALETTE_WORDS[p][COLOUR_INDEX])
        for step in range(32):
            k = DIM + (100 - DIM) * step / 31
            colours.append(rgb_to_neo(tuple(min(255, int(v * k / 100)) for v in base)))
    pulses = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in colours) + "\n",
                            why="ghost piece: its pulse's colours by type")
    shift = max(0, (PULSE_FRAMES // 64).bit_length() - 1)   # frames a step: 2 ** shift

    fits = (                                   # Z set = the piece fits at row d2 (a0: its shape, a1: the grid)
        "    moveq #15,%d4\n"
        "    move.w %d2,%d5\n"
        "    lsl.w #4,%d5\n"
        "    add.w %d1,%d5\n"                   # d5: grid offset of the shape's row 0, column 0
        "    moveq #0,%d6\n"
        "51: tst.b (%a0,%d6.w)\n"
        "    beq.s 52f\n"
        "    move.w %d6,%d7\n"
        "    andi.w #3,%d7\n"
        "    add.w %d5,%d7\n"
        "    move.w %d6,%d3\n"
        "    lsr.w #2,%d3\n"
        "    lsl.w #4,%d3\n"
        "    add.w %d3,%d7\n"
        "    cmp.w #0x200,%d7\n"                # (past the grid's 32 rows: blocked)
        "    bhs.s 53f\n"
        "    tst.b (%a1,%d7.w)\n"
        "    bne.s 53f\n"
        "52: addq.w #1,%d6\n"
        "    dbra %d4,51b\n"
        "    moveq #0,%d3\n"                    # fits: Z set
        "    bra.s 54f\n"
        "53: moveq #1,%d3\n"                    # blocked: Z clear
        "54:\n")
    assert rom.u16(LIST) == 0x4EB9
    list170 = rom.u32(LIST + 2)
    ghost = rom.place_code(
        f"    jsr 0x{list170:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 99f\n"
        "    movem.l %d0-%d7/%a0-%a1/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    cmp.b #{PLAYING},0x{P1_SUB:X}\n"
        "    bne.w 90f\n"
        f"    move.w #0x{0x8200 + PIECE:X},(%a4)\n"   # the piece up?
        "    move.w 2(%a4),%d0\n"
        "    andi.w #0x3F,%d0\n"
        "    beq.w 90f\n"
        f"    lea 0x{P1_AREA:X},%a0\n"           # its shape (+0) and the grid (+0x100)
        f"    lea 0x{P1_AREA + 0x100:X},%a1\n"
        f"    move.w 0x{P1_AREA + 0x3C:X},%d1\n"
        "    lsr.w #3,%d1\n"                    # d1: its column
        f"    move.w 0x{P1_AREA + 0x3E:X},%d2\n"
        "    lsr.w #3,%d2\n"                    # d2: its row
        "    move.w %d2,%d0\n"                  # (d0: where it starts)
        "1:  addq.w #1,%d2\n"                   # down while it fits
        "    cmp.w #32,%d2\n"
        "    bhs.s 2f\n" + fits +
        "    tst.w %d3\n"
        "    beq.s 1b\n"
        "2:  subq.w #1,%d2\n"
        "    cmp.w %d0,%d2\n"                   # down there already: no ghost
        "    bls.w 90f\n"
        # the outline's tiles (type x 4 + rotation)
        "    moveq #0,%d0\n"
        f"    move.b 0x{P1_AREA + 0x6E:X},%d0\n"
        "    cmp.w #6,%d0\n"
        "    bhi.w 90f\n"
        "    move.w %d0,%d7\n"                  # (d7: the type, for the colour)
        "    lsl.w #2,%d0\n"
        "    moveq #3,%d3\n"
        f"    and.b 0x{P1_AREA + 0x6F:X},%d3\n"
        "    add.w %d3,%d0\n"
        "    lsl.w #5,%d0\n"                    # x 16 words
        f"    lea 0x{shapes:X},%a0\n"
        "    add.w %d0,%a0\n"
        f"    move.w #0x{GHOST * 64:X},%d0\n"
        "    moveq #3,%d3\n"
        "3:  move.w %d0,(%a4)\n"
        "    moveq #3,%d4\n"
        "4:  move.w (%a0)+,2(%a4)\n"
        f"    move.w #0x{GHOST_PALETTE << 8:X},2(%a4)\n"
        "    dbra %d4,4b\n"
        "    add.w #64,%d0\n"
        "    dbra %d3,3b\n"
        # the chain: the piece's x, the landing row's y, 4 tiles tall
        f"    move.w #0x{0x8400 + PIECE:X},(%a4)\n"
        "    move.w 2(%a4),%d0\n"
        f"    move.w #0x{0x8400 + GHOST:X},(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        f"    move.w #0x{0x8000 + GHOST:X},(%a4)\n" + "    move.w #0x099F,2(%a4)\n" * 4 +
        "    mulu #10,%d2\n"
        f"    add.w #{TOP},%d2\n"
        "    neg.w %d2\n"
        "    add.w #496,%d2\n"
        "    andi.w #0x1FF,%d2\n"
        "    lsl.w #7,%d2\n"
        "    or.w #4,%d2\n"
        f"    move.w #0x{0x8200 + GHOST:X},(%a4)\n"
        "    move.w %d2,2(%a4)\n" + "    move.w #0x40,2(%a4)\n" * 3 +
        # its colour: the type's pulse, from its brightest when the ghost came up
        f"    tst.b 0x{GHOST_ON:X}\n"
        "    bne.s 6f\n"
        f"    clr.b 0x{PHASE:X}\n"
        "6:  moveq #0,%d0\n"
        f"    move.b 0x{PHASE:X},%d0\n"
        f"    addq.b #1,0x{PHASE:X}\n"
        + (f"    lsr.w #{shift},%d0\n" if shift else "") +
        "    add.w #32,%d0\n"                   # (step 32 = the brightest)
        "    andi.w #63,%d0\n"
        "    cmp.w #32,%d0\n"
        "    blo.s 5f\n"
        "    eori.w #63,%d0\n"
        "5:  lsl.w #5,%d7\n"
        "    add.w %d7,%d0\n"
        "    add.w %d0,%d0\n"
        f"    lea 0x{pulses:X},%a0\n"
        f"    move.w (%a0,%d0.w),0x{0x400000 + GHOST_PALETTE * 32 + 2:X}\n"
        f"    move.b #1,0x{GHOST_ON:X}\n"
        "    bra.s 98f\n"
        f"90: tst.b 0x{GHOST_ON:X}\n"            # no ghost now: hidden (once - these sprites are the game's
        "    beq.s 98f\n"                       # outside a floor)
        f"    clr.b 0x{GHOST_ON:X}\n"
        f"    move.w #0x{0x8200 + GHOST:X},(%a4)\n"
        "    clr.w 2(%a4)\n"
        "98: movem.l (%sp)+,%d0-%d7/%a0-%a1/%a4\n"
        "99: rts\n",
        why="1P Plus: the ghost piece")
    rom.write(LIST, jsr(ghost), expect=jsr(list170), why="set-up list: the ghost piece")


# the pieces' falling palettes as the game loads them (palette RAM during a floor)
PALETTE_WORDS = {
    0x11: [0x0000, 0x1A32, 0x1C32, 0x6D35, 0x6F88, 0x5FBA, 0x7FFF],
    0x12: [0x0000, 0x5A2A, 0x0D3D, 0x2F4F, 0x5F8F, 0x5FBF, 0x7FFF],
    0x13: [0x0000, 0x2C41, 0x2E62, 0x7F83, 0x4FB5, 0x4FD8, 0x7FFF],
    0x14: [0x0000, 0x403C, 0x325D, 0x438F, 0x35BF, 0x18EF, 0x7FFF],
    0x15: [0x0000, 0x2C70, 0x7D91, 0x0EB3, 0x5FD4, 0x5FE5, 0x7FFF],
    0x16: [0x0000, 0x2590, 0x67A1, 0x59C3, 0x5CE4, 0x1DF5, 0x7FFF],
    0x51: [0x0000, 0x01BB, 0x44DD, 0x46EE, 0x3AFF, 0x7BFF, 0x7FFF],
}
