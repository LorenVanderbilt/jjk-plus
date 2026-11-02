NAME = "blocks"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS's coloured blocks redrawn for the 10 px well"

# The seven coloured blocks (one per piece: I T L J S Z O) are all tile 0x91 in the original, coloured by palette.
# In 1 PLAYER PLUS they're the user's art/blocks/block_X_10.png (tools/export_blocks.py): each 10 x 10 picture is
# made a 16 x 16 tile that the 10 px shrink shows exactly (rows 0 1 2 4 6 8 9 10 12 14, columns 0 2 3 4 6 8 9 10 12 14
# kept; the rows / columns in between copy the kept one before them). The original game keeps tile 0x91.
# The coloured blocks the levels start with (cells 0x13-0x19, tile 0xFC, the same palettes) the same way, from
# art/blocks/level_X_10.png.
# Where: the well's cells (the grid -> VRAM routine 0x1588 reads (tile, attr) by cell value from the table at 0xA380:
# P1 in 1 PLAYER PLUS gets a copy with cells 1-7 on the new tiles), and the falling piece / NEXT / HOLD (0x310C
# writes tile 0x91 for each block, palette 0x11-0x16 / 0x51 by type: the new tile by that palette).
GRID_ROWS = 0x1588              # jsr <patch 130's grid hook> (it ends: lea 0xA380,a0)
CELLS = 0xA380                  # cell value -> tile, attr
PIECE_TILE = 0x3146             # tst.b (a2) ; beq.w 0x3150 ; move.w #0x91,d1  (d3: the piece's palette << 8)
PLUS = 0x10C036
P1_AREA = 0x100600
PIECES = "ITLJSZO"
LANDED = [0x17, 0x18, 0x19, 0x1A, 0x1B, 0x1C, 0x52]      # cells 1-7's palettes
FALLING = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x51]     # the piece's, by type (0x3168)
ART = "art/blocks/block_%s_10.png"
LEVEL_ART = "art/blocks/level_%s_10.png"   # the levels' coloured blocks: cells 0x13-0x19, tile 0xFC
LEVEL_CELLS, LEVEL_TILE = 0x13, 0xFC
KEEP_ROWS = [0, 1, 2, 4, 6, 8, 9, 10, 12, 14]
KEEP_COLUMNS = [0, 2, 3, 4, 6, 8, 9, 10, 12, 14]


def tile16(px10):
    """A 10 x 10 picture -> the 16 x 16 tile the 10 px shrink shows as it."""
    pick = lambda keep, n: max(i for i, k in enumerate(keep) if k <= n)
    return [[px10[pick(KEEP_ROWS, y)][pick(KEEP_COLUMNS, x)] for x in range(16)] for y in range(16)]


def apply(rom):
    import importlib.util
    import os
    from png_tiles import read_indices
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("export_blocks", os.path.join(os.path.dirname(here), "tools",
                                                                                 "export_blocks.py"))
    eb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(eb)
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    def load(art, what):
        found = []
        for i, p in enumerate(PIECES):
            px = read_indices(os.path.join(os.path.dirname(here), art % p), eb.palette(LANDED[i]))
            if (len(px), len(px[0])) != (10, 10):
                raise SystemExit("%s: should be 10 x 10 pixels" % (art % p))
            found.append(rom.add_sprite_tile(tile16(px), why="1P Plus %s, %s" % (what, p), share=True))
        return found
    tiles, level_tiles = load(ART, "block"), load(LEVEL_ART, "level block")

    # the cells' table, P1's in 1 PLAYER PLUS: cells 1-7 on the new tiles
    words = [rom.u16(CELLS + 2 * i) for i in range(0x200)]
    for v in range(1, 8):
        assert words[2 * v] == 0x91 and words[2 * v + 1] == LANDED[v - 1] << 8
        words[2 * v] = tiles[v - 1]
    for i in range(7):
        v = LEVEL_CELLS + i
        assert words[2 * v] == LEVEL_TILE and words[2 * v + 1] == LANDED[i] << 8
        words[2 * v] = level_tiles[i]
    cells = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n",
                           why="1P Plus blocks: the well's cell table (cells 1-7, 0x13-0x19 redrawn)")
    assert rom.u16(GRID_ROWS) == 0x4EB9
    rows130 = rom.u32(GRID_ROWS + 2)
    rows = rom.place_code(
        f"    jsr 0x{rows130:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 9f\n"
        f"    cmpa.l #0x{P1_AREA:X},%a6\n"
        "    bne.w 9f\n"
        f"    lea 0x{cells:X},%a0\n"
        "9:  rts\n",
        why="1P Plus blocks: P1's well drawn from the new cell table")
    rom.write(GRID_ROWS, jsr(rows), expect=jsr(rows130), why="grid drawing: the redrawn blocks")

    # the falling piece (and NEXT, HOLD): the new tile by its palette
    pairs = "".join(f"    cmp.w #0x{FALLING[i] << 8:X},%d3\n    bne.s 1{i}f\n    move.w #0x{tiles[i]:X},%d1\n"
                    f"    rts\n1{i}:\n" for i in range(7))
    piece = rom.place_code(
        "    move.w #0x80,%d1\n"
        "    tst.b (%a2)\n"
        "    beq.s 9f\n"
        "    move.w #0x91,%d1\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n" + pairs +
        "9:  rts\n",
        why="1P Plus blocks: a piece's block tile")
    rom.write(PIECE_TILE, jsr(piece) + bytes.fromhex("4E714E71"), expect=bytes.fromhex("4A1267000006323C0091"),
              why="piece block tile: the redrawn blocks")
