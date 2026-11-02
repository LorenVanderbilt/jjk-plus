NAME = "big-blocks-prototype"
DESCRIPTION = "PROTOTYPE (AES 1 PLAYER PLUS): 10 px blocks - a bigger well, to try the feel"

# A rough prototype to feel a bigger well in play (TODO 5's "10 px blocks" upgrade) - not the finished thing:
# the blocks, the falling piece and the balloon's place drawn at 10 px a cell instead of 8 (the well 120 x 200 px,
# 20 rows visible), centred. The stone frame (with its NEXT window) is hidden - its opening is 8 px cells wide -
# and NEXT goes to the right-hand panel; the brick wall behind stays (128 px wide). Effects and other objects in
# the well may sit oddly; the screens between floors are left as in step 2.
ENABLED = True
CELL = 10                       # pixels a block (the original 8)
GRID_X = 160 - 6 * CELL         # the well's left edge (centred)
TOP_ROW_Y = 12                  # where the first visible row (row 6) goes on screen
NEXT_X, NEXT_Y = 240, 136       # the NEXT piece (half size, 4 x 8 px) in the right-hand lower panel

# How: the game draws the blocks from 16 px art shrunk to 8 px (SCB2 0x077F) - here shrunk to CELL px instead
# (0x099F for 10: width CELL, height CELL / 16 of 256). Hooked on top of patch 110 (same places):
#  * the set-up list (after 110's moves): the blocks' chain (0x012-0x01D, 0x077F, 12 wide) and the falling piece's
#    (0x03E-0x041) get the new shrink, the blocks' chain the new x / y; the stone frame's own rows
#    (0x12D, full size) are blanked while P1 is in a floor (sub-modes 5-15) - its brick curtain stays (STONE below).
#  * the object runner's x (0x1542) and y (0x154E): P1's objects (0x10E000-0x10E47F) during a floor (sub-modes
#    8-14) are placed on the CELL px grid (x, y scaled from the 8 px one around the well's corner); NEXT (0x10E080)
#    goes to NEXT_X / NEXT_Y.
LIST = 0x136A                   # jsr <patch 110's list hook>
RUNNER_X = 0x1542               # jsr <patch 110's runner hook>
RUNNER_Y = 0x154E               # move.w 4(a5),2(a4)
SCROLL = 0x1570                 # ori.w #33,d0 ; move.w d0,2(a4)  (the well's scroll: a chain's y)
P1_AREA = 0x100600
PLUS = 0x10C036                 # patch 100's flag
P1_SUB = 0x10066C
ORIG_GRID_X = 24                # the blocks' x in the original layout (objects are placed relative to it)
ORIG_FIRST_ROW = 0              # the grid's row 0 at screen y 0 in the original (8 px rows)
PANEL_SPRITE = 0x00A            # P2's wall sprites (0x00A-0x00D: unused - P2 can't play): the right-hand panel
PANEL_MOVED = 0x10C03B          # spare RAM: the panel's art is drawn on PANEL_SPRITE (cleared between floors)
RIGHT_PANEL_X = 228

# Layout A (the user's pick, 2026-10-31): a frame built for the 10 px well from the original's art - its stone side
# columns (8 px) at x 92-99 / 220-227, its decorated band across the top (12 of its 16 rows, y 0-11) and its ledge
# along the bottom (y 212-223) - with the side panels and pillars 4 px further out to make room (patch 110 places
# them at 16 / 32 / 224 / 288; here 12 / 28 / 228 / 292), and the stage's wall picture stretched to fill the well
# (its edge tiles repeated outwards: the picture is 96 x 160, the well 120 x 200).
FRAME_SPRITE = 0x159            # 9 never-used sprites (0x159-0x161), x 92 onwards: the new frame
FRAME_X = 92
FRAME_PALETTE = 0x60            # the stone frame's palette (the same on every stage)
FRAME_SHOWN = 0x10C03C          # spare RAM: 1 while the new frame is up (hidden again once off a floor)
LINTEL_ROWS = (2, 14)           # which 12 rows of the 16 px top band show
WALL = 0x002                    # P1's wall chain: 8 sprites at x 96, its picture in sprites 0x003-0x008, rows 3-12
PANEL_NUDGE = {0x134: (16, 12), 0x135: (224, 228), 0x13B: (288, 292), 0x13C: (32, 28)}   # set-up entry: x from, to

# The wall pictures, editable: art/well_walls/stageN.png (120 x 200, the well's opening, in the stage's palette -
# tools/export_well_walls.py makes them). A stage with no picture there gets the stretch above, worked out live.
# The game draws P1's wall from picture 20 + 2 x stage (0-5) at sprite 0x003 (0x8E7C / 0x8EBA; the odd ones are P2's).
PICTURES = 0x1BB0A              # the picture table (long pointers): columns - 1, rows - 1, then (tile, attr) a column
WALL_PICTURE = 20
STAGES = 6
STAGE = 0x100907                # P1's stage, 0-5 (the player's +775)
WALL_ART = "art/well_walls/stage%d.png"
WALL_AT = (4, 12)

# The well's bottom half (2026-11-01: the bottom row was cut 4 px short). One sprite can't show more than 256 lines
# of its own column: shrunk to 10 px, its 32 rows want 320, so the last 4 lines of row 25 (and everything after)
# came out as a repeat of row 6. So while P1 plays a floor, the well is split in two: rows 0-15 stay on the blocks'
# chain (now 160 lines tall), rows 16-31 go to P2's blocks' chain (0x022-0x02D, unused - P2 can't play), placed
# 160 lines lower. The game's grid drawing (0x1588, rows by dirty flag) writes rows 16-31 there too; on splitting
# (whenever the blocks' chain has the CELL px shrink) they're copied across once.
HALF = 0x022                    # rows 16-31's chain: 12 sprites

# Between floors the original covers the well with a brick curtain (a window in it for CLEAR BONUS): rows 14-31 of
# the stone frame's chain (0x12D-0x134, 128 px), which scrolls down with the well. So that chain stays up here,
# its own rows 0-13 (picture 0, the 8 px stone frame) blanked while P1 is in a floor and drawn back after.
STONE = 0x12D
STONE_PICTURE = 0
GRID_ROWS = 0x1588              # lea 0xA380,a0  (the grid -> VRAM, per player: a6 its area, d4 its sprite x 64)
GRID_CELL = 0x1620              # a block's two words written (modulo 1, tile, modulo 63, attr: on to the next column)
SPLIT = 0x10C03D                # spare RAM: 1 while the well is split
GRID_Y = 0x10C03E               # spare RAM (word): the blocks' chain's SCB3 while split               # where the well's opening sits in the wall's 8 x 14 tiles (x 96, y 0)
WALL_PALETTES = [               # palettes 0x60-0x65 (set at power-on, never changed): colour 0 is see-through
    "0000 6322 2433 6544 1765 2976 7A98 6CBA 5EEC 7FFF 7452 0674 7785 09A7 7AB8 7013",
    "0000 1320 2421 1531 2632 2743 0000 0000 0000 0000 0000 0000 0000 0000 0000 7013",
    "0000 1321 5332 1543 6655 5875 0000 0000 0000 0000 0000 0000 0000 0000 0000 7013",
    "0000 3021 0032 7032 4043 3243 4254 3354 6334 6445 6556 6667 6778 1888 7AAB 7013",
    "0000 07AF 77AF 58BF 19CF 79DF 1BEF 1CFF 7DFF 3FFF 0000 0000 0000 0000 0000 7013",
    "0000 4A94 2B94 5BA4 2CA5 4CB6 3DB6 4DC7 6DC8 5DD9 0000 0000 0000 0000 0000 7013",
]


def wall_tiles(rom, stage):
    """The stage's wall as the game draws it, stretched: [sprite 0-7][row 0-13] = (tile, attr) - its picture's
    nearest tile (sprites 1-6, rows 3-12) where it has none (the same rule as the live stretch below)."""
    a = rom.u32(PICTURES + 4 * (WALL_PICTURE + 2 * stage))
    rows = rom.u16(a + 2) + 1
    pic = lambda c, r: (rom.u16(a + 4 + 4 * (c * rows + r)), rom.u16(a + 6 + 4 * (c * rows + r)))
    return [[pic(min(max(k - 1, 0), 5) + 1, min(max(r, 3), 12)) for r in range(14)] for k in range(8)]


def wall_pixels(rom, stage):
    """The stretched wall as colour indices, 128 x 224."""
    out = [[0] * 128 for _ in range(224)]
    for k, column in enumerate(wall_tiles(rom, stage)):
        for r, (tile, _) in enumerate(column):
            for y, row in enumerate(rom.sprite_tile(tile)):
                out[16 * r + y][16 * k:16 * k + 16] = row
    return out


def neo_rgb(word):
    return tuple((((word >> shift) & 15) << 1 | (word >> low) & 1) * 255 // 31
                 for shift, low in ((8, 14), (4, 13), (0, 12)))


def wall_palette(stage):
    return [neo_rgb(int(w, 16)) for w in WALL_PALETTES[stage].split()]


def frame_pixels(rom):
    """The new frame as colour indices, 136 x 224 (x 92-227), from the original frame's tiles (0x820-0x877)."""
    t = rom.sprite_tile
    cols = lambda n, a, b: [row[a:b] for row in t(n)]
    hcat = lambda *parts: [sum((p[y] for p in parts), []) for y in range(16)]
    w, h = 136, 224
    f = [[0] * w for _ in range(h)]

    def put(block, x, y, rows=(0, 16)):
        for yy in range(*rows):
            for xx, v in enumerate(block[yy]):
                if v != 15:                     # (the navy beside the columns: left out, the panels butt up now)
                    f[y + yy - rows[0]][x + xx] = v
    # the top band: its end caps, and the middle stretched by 12 px each side of the centre medallion
    put(hcat(cols(0x820, 8, 16), t(0x821), cols(0x822, 0, 12), t(0x822), t(0x823),
             t(0x824), t(0x825), cols(0x825, 4, 16), t(0x826), cols(0x827, 0, 8)), 0, 0, LINTEL_ROWS)
    # the columns (left: the right half of 0x830.., right: the left half of 0x837..), 200 px from y 12
    y = 12
    for n, rows in [(0x830, 16), (0x840, 16), (0x850, 16), (0x840, 16), (0x840, 16), (0x860, 16), (0x840, 16),
                    (0x840, 16), (0x860, 16), (0x840, 16), (0x850, 16), (0x840, 8), (0x870, 16)]:
        put(cols(n, 8, 16), 0, y, (0, rows))
        put(cols(n + 7, 0, 8), w - 8, y, (0, rows))
        y += rows
    # the ledge: its caps and the repeating middle, the top 12 rows
    put(hcat(cols(0x831, 8, 16), *[t(0x832)] * 7, cols(0x832, 0, 8), cols(0x833, 0, 8)), 0, 212, (0, 12))
    return f


def apply(rom):
    if not ENABLED:
        return
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    shrink = ((CELL - 1) << 8) | (CELL * 16 - 1)
    top = TOP_ROW_Y - 6 * CELL                      # screen y of row 0
    gridy = ((496 - top) & 0x1FF) << 7

    assert rom.u16(LIST) == 0x4EB9 and rom.u16(RUNNER_X) == 0x4EB9
    list110, runner110 = rom.u32(LIST + 2), rom.u32(RUNNER_X + 2)
    assert rom.u16(runner110 + 4) == 0x4EB9
    active = rom.u32(runner110 + 6)                # patch 110's "is the screen moved now?"

    # the new frame's tiles: 9 sprites x 14 rows (blank: tile 0x80)
    f = frame_pixels(rom)
    frame_tiles = []
    for k in range(9):
        for r in range(14):
            px = [[(f[16 * r + y][16 * k + x] if 16 * k + x < 136 else 0) for x in range(16)] for y in range(16)]
            frame_tiles.append(rom.add_sprite_tile(px, why="10 px well frame", share=True)
                               if any(any(row) for row in px) else 0x80)
    table = rom.place_code("    dc.w " + ",".join("0x%X" % n for n in frame_tiles) + "\n",
                           why="10 px well frame: its tiles")

    # the edited wall pictures: each stage's 8 x 14 (tile, attr), or 0 (none: stretched live)
    import os
    from png_tiles import read_indices
    walls = []
    for stage in range(STAGES):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), WALL_ART % (stage + 1))
        if not os.path.exists(path):
            walls.append(0)
            continue
        art = read_indices(path, wall_palette(stage))
        if (len(art), len(art[0])) != (200, 120):
            raise SystemExit("%s: should be 120 x 200 pixels" % (WALL_ART % (stage + 1)))
        px = wall_pixels(rom, stage)
        for y in range(200):
            px[WALL_AT[1] + y][WALL_AT[0]:WALL_AT[0] + 120] = art[y]
        known = {}                                  # the original tiles, reused where a tile is unchanged
        for column in wall_tiles(rom, stage):
            for tile, _ in column:
                key = bytes(v for row in rom.sprite_tile(tile) for v in row)
                if any(key):
                    known.setdefault(key, tile)
        words = []
        for k in range(8):
            for r in range(14):
                tile = [row[16 * k:16 * k + 16] for row in px[16 * r:16 * r + 16]]
                key = bytes(v for row in tile for v in row)
                n = known.get(key) or (rom.add_sprite_tile(tile, why="well wall, stage %d" % (stage + 1), share=True)
                                       if any(key) else 0x80)
                words += [n, (0x60 + stage) << 8]
        walls.append(rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n",
                                    why="well wall, stage %d (art)" % (stage + 1)))
    wall_table = rom.place_code("    dc.l " + ",".join("0x%X" % w for w in walls) + "\n",
                                why="well walls: each stage's edited picture (0: none)")

    # P1 in a floor? (Z clear) - sub-modes LO..HI, with 110's screen active
    insub = lambda lo, hi: (
        "    jsr 0x%X\n    beq.w 99f\n    cmp.b #25,0x%X\n    beq.w 97f\n"     # (25: a floor's start, too)
        "    cmp.b #%d,0x%X\n    blo.w 98f\n    cmp.b #%d,0x%X\n    bhi.w 98f\n"
        "97: andi #0xFB,%%ccr\n    bra.w 99f\n98: ori #4,%%ccr\n99:\n" % (active, P1_SUB, lo, P1_SUB, hi, P1_SUB))

    # layout A: patch 110's panels and pillars 4 px further out, whenever its screen is up
    nudge = (f"    jsr 0x{active:X}\n"
             "    beq.w 19f\n"
             "    lea 0x100100,%a2\n"
             "    move.w (%a2)+,%d2\n"
             "    beq.w 19f\n"
             "11: move.w (%a2),%d0\n")
    for first, (old, new) in PANEL_NUDGE.items():
        nudge += (f"    cmp.w #0x{first:X},%d0\n"
                  "    bne.w 12f\n"
                  f"    cmp.w #0x{old << 7:X},6(%a2)\n"
                  "    bne.w 18f\n"
                  f"    move.w #0x{new << 7:X},6(%a2)\n"
                  "    bra.w 18f\n"
                  "12:\n")
    nudge += ("18: lea 10(%a2),%a2\n"
              "    sub.w #10,%d2\n"
              "    bhi.w 11b\n"
              "19:\n")

    # each frame of a floor, after the list's entries: the stone frame's own rows blanked (its chain stays up for the
    # brick curtain in its rows 14-31, which covers the well between floors), the new frame's tiles (again if the game
    # has drawn over them) and the wall stretched (when the game has drawn it afresh: its top rows are 0x00FF then)
    tiles = (
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    move.w #0x{STONE * 64:X},(%a4)\n"
        "    cmp.w #0x80,2(%a4)\n"
        "    beq.w 37f\n"
        f"    move.w #0x{STONE * 64:X},%d1\n"
        "    moveq #7,%d3\n"
        "38: move.w %d1,(%a4)\n"
        "    moveq #13,%d2\n"
        "39: move.w #0x80,2(%a4)\n"
        "    clr.w 2(%a4)\n"
        "    dbra %d2,39b\n"
        "    add.w #64,%d1\n"
        "    dbra %d3,38b\n"
        "37:\n"
        f"    move.w #0x{FRAME_SPRITE * 64:X},(%a4)\n"
        f"    cmp.w #0x{frame_tiles[0]:X},2(%a4)\n"
        "    beq.w 23f\n"
        f"    lea 0x{table:X},%a0\n"
        f"    move.w #0x{FRAME_SPRITE * 64:X},%d1\n"
        "    moveq #8,%d3\n"
        "21: move.w %d1,(%a4)\n"
        "    moveq #13,%d2\n"
        "22: move.w (%a0)+,2(%a4)\n"
        f"    move.w #0x{FRAME_PALETTE << 8:X},2(%a4)\n"
        "    dbra %d2,22b\n"
        "    add.w #64,%d1\n"
        "    dbra %d3,21b\n"
        f"23: move.w #0x{(WALL + 1) * 64:X},(%a4)\n"
        "    cmp.w #0xFF,2(%a4)\n"
        "    bne.w 29f\n"
        "    moveq #0,%d0\n"                   # an edited picture for this stage?
        f"    move.b 0x{STAGE:X},%d0\n"
        f"    cmp.w #{STAGES - 1},%d0\n"
        "    bhi.w 33f\n"
        "    lsl.w #2,%d0\n"
        f"    lea 0x{wall_table:X},%a0\n"
        "    move.l (%a0,%d0.w),%d0\n"
        "    beq.w 33f\n"
        "    movea.l %d0,%a0\n"
        f"    move.w #0x{WALL * 64:X},%d1\n"
        "    moveq #7,%d3\n"
        "34: move.w %d1,(%a4)\n"
        "    moveq #13,%d2\n"
        "35: move.w (%a0)+,2(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        "    dbra %d2,35b\n"
        "    add.w #64,%d1\n"
        "    dbra %d3,34b\n"
        "    bra.w 29f\n"
        "33: moveq #0,%d3\n"                   # no: stretched. d3: the wall's sprite 0-7
        "24: moveq #0,%d2\n"                   # d2: its row 0-13
        "25: move.w %d3,%d0\n"                 # the source: the picture's nearest tile (sprite 1-6, row 3-12)
        "    subq.w #1,%d0\n"
        "    bpl.w 26f\n"
        "    moveq #0,%d0\n"
        "26: cmp.w #5,%d0\n"
        "    ble.w 27f\n"
        "    moveq #5,%d0\n"
        "27: addq.w #1,%d0\n"
        "    move.w %d2,%d1\n"
        "    cmp.w #3,%d1\n"
        "    bge.w 28f\n"
        "    moveq #3,%d1\n"
        "28: cmp.w #12,%d1\n"
        "    ble.w 30f\n"
        "    moveq #12,%d1\n"
        "30: cmp.w %d0,%d3\n"                  # inside the picture: as it is
        "    bne.w 31f\n"
        "    cmp.w %d1,%d2\n"
        "    beq.w 32f\n"
        f"31: add.w #0x{WALL:X},%d0\n"
        "    lsl.w #6,%d0\n"
        "    add.w %d1,%d0\n"
        "    add.w %d1,%d0\n"
        "    move.w %d0,(%a4)\n"
        "    move.w 2(%a4),%d4\n"
        "    addq.w #1,%d0\n"
        "    move.w %d0,(%a4)\n"
        "    move.w 2(%a4),%d5\n"
        "    move.w %d3,%d0\n"
        f"    add.w #0x{WALL:X},%d0\n"
        "    lsl.w #6,%d0\n"
        "    add.w %d2,%d0\n"
        "    add.w %d2,%d0\n"
        "    move.w %d0,(%a4)\n"
        "    move.w %d4,2(%a4)\n"
        "    move.w %d5,2(%a4)\n"
        "32: addq.w #1,%d2\n"
        "    cmp.w #14,%d2\n"
        "    blo.w 25b\n"
        "    addq.w #1,%d3\n"
        "    cmp.w #8,%d3\n"
        "    blo.w 24b\n"
        "29:\n")

    lst = rom.place_code(
        "    jsr 0x%X\n" % list110 +
        "    tst.b 0x%X\n" % PLUS +
        "    bne.w 0f\n"
        "    rts\n"
        "0:\n"
        "    movem.l %d0-%d2/%a2,-(%sp)\n" + nudge +
        "    movem.l (%sp)+,%d0-%d2/%a2\n"
        "    movem.l %d0-%d2/%a2,-(%sp)\n" + insub(5, 25) +
        "    beq.w 9f\n"
        "    lea 0x100100,%%a2\n"
        "    move.w (%%a2)+,%%d2\n"
        "    beq.w 9f\n"
        "1:  move.w (%%a2),%%d0\n"
        "    move.w 2(%%a2),%%d1\n"
        "    cmp.w #0x11,%%d0\n"               # the blocks: 0x012-0x01D, half size
        "    bne.w 2f\n"
        "    cmp.w #0x077F,%%d1\n"
        "    bne.w 5f\n"
        "    move.w #0x%X,2(%%a2)\n"
        "    move.w #0x%X,6(%%a2)\n"
        "    andi.w #0x7F,8(%%a2)\n"
        "    ori.w #0x%X,8(%%a2)\n"
        "    bra.w 5f\n"
        "2:  cmp.w #0x3D,%%d0\n"               # the falling piece: 0x03E-0x041
        "    bne.w 3f\n"
        "    cmp.w #0x077F,%%d1\n"
        "    bne.w 5f\n"
        "    move.w #0x%X,2(%%a2)\n"
        "    bra.w 5f\n"
        "3:\n"
        "5:  lea 10(%%a2),%%a2\n"
        "    sub.w #10,%%d2\n"
        "    bhi.w 1b\n"
        "9:  movem.l (%%sp)+,%%d0-%%d2/%%a2\n" % (shrink, GRID_X << 7, gridy, shrink)
        + insub(5, 15) +
        "    bne.w 8f\n"
        "    clr.b 0x%X\n" % PANEL_MOVED +    # not in a floor: the panel's art to be drawn again next time
        f"    tst.b 0x{FRAME_SHOWN:X}\n"        # ...and the new frame hidden
        "    beq.w 9f\n"
        f"    clr.b 0x{FRAME_SHOWN:X}\n"
        "    move.l %a3,-(%sp)\n"
        "    lea 0x100100,%a3\n"
        "    move.w (%a3),-(%sp)\n"
        "    add.w #10,(%a3)\n"
        "    adda.w (%sp)+,%a3\n"
        f"    move.w #0x{FRAME_SPRITE - 1:X},2(%a3)\n"
        "    move.w #0x0FFF,4(%a3)\n"
        "    move.w #8,6(%a3)\n"
        "    clr.w 8(%a3)\n"
        "    clr.w 10(%a3)\n"
        "    move.l (%sp)+,%a3\n"
        "    movem.l %d0-%d7/%a0-%a6,-(%sp)\n"  # ...and the stone frame's own rows drawn back
        f"    moveq #{STONE_PICTURE},%d0\n"
        f"    move.w #0x{STONE * 64:X},%d1\n"
        "    jsr 0x8EBA\n"
        "    movem.l (%sp)+,%d0-%d7/%a0-%a6\n"
        "    bra.w 9f\n" +
        "8:\n"
        "    movem.l %%d0-%%d7/%%a0-%%a6,-(%%sp)\n"
        "    lea 0x100100,%%a2\n"              # each frame of a floor:
        "    move.w (%%a2),%%d0\n"
        "    lea 2(%%a2,%%d0.w),%%a3\n"
        "    move.w #0x135,(%%a3)+\n"          # patch 110's right-hand panel (0x136-0x139) hidden...
        "    move.w #0x0FFF,(%%a3)+\n"
        "    move.w #3,(%%a3)+\n"
        "    clr.w (%%a3)+\n"
        "    clr.w (%%a3)+\n"
        "    move.w #0x%X,(%%a3)+\n"           # ...drawn on P2's unused wall sprites (below NEXT's) instead
        "    move.w #0x0FFF,(%%a3)+\n"
        "    move.w #3,(%%a3)+\n"
        "    move.w #0x%X,(%%a3)+\n"
        "    move.w #0xF814,(%%a3)+\n"
        "    move.w #0x%X,(%%a3)+\n"           # the new frame: 9 sprites, 14 tiles tall, from y 0
        "    move.w #0x0FFF,(%%a3)+\n"
        "    move.w #8,(%%a3)+\n"
        "    move.w #0x%X,(%%a3)+\n"
        "    move.w #0xF80E,(%%a3)+\n"
        "    add.w #30,%%d0\n"
        "    move.w %%d0,(%%a2)\n"
        "    move.b #1,0x%X\n"
        "    tst.b 0x%X\n"
        "    bne.w 3f\n"
        "    move.b #1,0x%X\n"                 # its art, once a floor
        "    moveq #48,%%d0\n"
        "    move.w #0x%X,%%d1\n"
        "    jsr 0x8EBA\n"
        "3:\n" % (PANEL_SPRITE - 1, RIGHT_PANEL_X << 7, FRAME_SPRITE - 1, FRAME_X << 7, FRAME_SHOWN,
                  PANEL_MOVED, PANEL_MOVED, PANEL_SPRITE * 64) + tiles +
        "2:  movem.l (%sp)+,%d0-%d7/%a0-%a6\n"
        "9:  rts\n",
        why="prototype: 10 px blocks - the set-up list")
    rom.write(LIST, jsr(lst), expect=jsr(list110), why="set-up list (big blocks prototype)")

    # the well's scroll (0x1556: for up to 3 chains, SCB3 = y << 7 | 33): the blocks' chain (0x012) on the CELL grid
    scroll = rom.place_code(
        "    ori.w #33,%%d0\n"
        "    tst.b 0x%X\n" % PLUS +
        "    beq.w 9f\n"
        "    cmp.w #0x11,86(%%a6)\n"
        "    bne.w 9f\n"
        "    cmpa.l #0x%X,%%a6\n"
        "    bhs.w 9f\n" % (P1_AREA + 6) + insub(5, 15) +
        "    beq.w 9f\n"
        "    movem.l %%d1,-(%%sp)\n"
        "    move.w %%d0,%%d1\n"
        "    lsr.w #7,%%d1\n"
        "    move.w #496,%%d0\n"
        "    sub.w %%d1,%%d0\n"
        "    andi.w #0x1FF,%%d0\n"
        "    cmp.w #400,%%d0\n"
        "    blo.w 1f\n"
        "    sub.w #512,%%d0\n"
        "1:  cmp.b #11,0x%X\n"                 # while playing (11-12): on the CELL px grid
        "    blo.w 2f\n"
        "    cmp.b #12,0x%X\n"
        "    bhi.w 2f\n"
        "    muls #%d,%%d0\n"
        "    asr.w #3,%%d0\n"
        "2:  add.w #%d,%%d0\n"                 # (between floors: with the wall and the curtain, as they slide)
        "    neg.w %%d0\n"
        "    add.w #496,%%d0\n"
        "    andi.w #0x1FF,%%d0\n"
        "    lsl.w #7,%%d0\n"
        "    ori.w #33,%%d0\n"
        "    movem.l (%%sp)+,%%d1\n"
        "9:  move.w %%d0,2(%%a4)\n"
        "    rts\n" % (P1_SUB, P1_SUB, CELL, top),
        why="prototype: 10 px blocks - the well's scroll")
    rom.write(SCROLL, jsr(scroll) + bytes.fromhex("4E71"), expect=bytes.fromhex("0040002139400002"),
              why="well scroll (big blocks prototype)")

    # the runner: an object of P1's, in a floor?  (Z clear)
    isobj = rom.place_code(
        "    cmpa.l #0x10E480,%a5\n"
        "    bhs.w 98f\n" + insub(8, 14) +
        "    rts\n"
        "98: ori #4,%ccr\n"
        "    rts\n",
        why="prototype: 10 px blocks - a P1 object in a floor?")
    runx = rom.place_code(
        "    tst.b 0x%X\n" % PLUS +          # (the original game: straight on, no extra time in the vblank)
        "    beq.w 0f\n"
        "    jsr 0x%X\n"
        "    bne.w 1f\n"
        "0:\n"
        "    jmp 0x%X\n"                       # not ours: patch 110's
        "1:  cmpa.l #0x10E080,%%a5\n"
        "    bne.w 2f\n"
        "    move.w #0x%X,2(%%a4)\n"           # NEXT: in the right-hand panel
        "    rts\n"
        "2:  move.l %%d0,-(%%sp)\n"
        "    move.w 2(%%a5),%%d0\n"
        "    lsr.w #7,%%d0\n"
        "    cmp.w #448,%%d0\n"
        "    blo.w 3f\n"
        "    sub.w #512,%%d0\n"
        "3:  sub.w #%d,%%d0\n"                 # from the original grid's corner...
        "    muls #%d,%%d0\n"
        "    asr.w #3,%%d0\n"                  # ...x CELL / 8...
        "    add.w #%d,%%d0\n"                 # ...from the new one's
        "    lsl.w #7,%%d0\n"
        "    move.w %%d0,2(%%a4)\n"
        "    move.l (%%sp)+,%%d0\n"
        "    rts\n" % (isobj, runner110, NEXT_X << 7, ORIG_GRID_X, CELL, GRID_X),
        why="prototype: 10 px blocks - objects' x")
    rom.write(RUNNER_X, jsr(runx), expect=jsr(runner110), why="object x (big blocks prototype)")
    runy = rom.place_code(
        "    tst.b 0x%X\n" % PLUS +
        "    beq.w 0f\n"
        "    jsr 0x%X\n"
        "    bne.w 1f\n"
        "0:\n"
        "    move.w 4(%%a5),2(%%a4)\n"         # the original
        "    rts\n"
        "1:  movem.l %%d0-%%d1,-(%%sp)\n"
        "    cmpa.l #0x10E080,%%a5\n"
        "    bne.w 2f\n"
        "    move.w 4(%%a5),%%d0\n"            # NEXT
        "    andi.w #0x7F,%%d0\n"
        "    ori.w #0x%X,%%d0\n"
        "    bra.w 4f\n"
        "2:  move.w #496,%%d0\n"               # screen y = 496 - Y
        "    move.w 4(%%a5),-(%%sp)\n"
        "    move.w (%%sp),%%d1\n"
        "    lsr.w #7,%%d1\n"
        "    sub.w %%d1,%%d0\n"
        "    andi.w #0x1FF,%%d0\n"
        "    cmp.w #400,%%d0\n"
        "    blo.w 3f\n"
        "    sub.w #512,%%d0\n"
        "3:  sub.w #%d,%%d0\n"
        "    muls #%d,%%d0\n"
        "    asr.w #3,%%d0\n"
        "    add.w #%d,%%d0\n"                 # the new screen y
        "    neg.w %%d0\n"
        "    add.w #496,%%d0\n"
        "    andi.w #0x1FF,%%d0\n"
        "    lsl.w #7,%%d0\n"
        "    move.w (%%sp)+,%%d1\n"
        "    andi.w #0x7F,%%d1\n"              # its height bits
        "    or.w %%d1,%%d0\n"
        "4:  move.w %%d0,2(%%a4)\n"
        "    movem.l (%%sp)+,%%d0-%%d1\n"
        "    rts\n" % (isobj, ((496 - NEXT_Y) & 0x1FF) << 7, ORIG_FIRST_ROW, CELL, top),
        why="prototype: 10 px blocks - objects' y")
    rom.write(RUNNER_Y, jsr(runy), expect=bytes.fromhex("396D00040002"), why="object y (big blocks prototype)")

    # the split well. Before P1's grid is drawn each frame: split while its blocks are drawn at CELL px (their shrink),
    # joined otherwise (the tower screen and others draw full-size pictures on the same sprites)
    rows = rom.place_code(
        f"    cmpa.l #0x{P1_AREA:X},%a6\n"
        "    bne.w 9f\n"
        "    movem.l %d0-%d4/%d7,-(%sp)\n"
        "    moveq #0,%d7\n"                   # d7: split now?
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 1f\n"
        "    move.w #0x8012,(%a4)\n"
        f"    cmp.w #0x{shrink:X},2(%a4)\n"
        "    bne.w 1f\n"
        "    moveq #1,%d7\n"
        f"1:  cmp.b 0x{SPLIT:X},%d7\n"
        "    beq.w 8f\n"
        f"    move.b %d7,0x{SPLIT:X}\n"
        "    beq.w 2f\n"
        f"    move.w #0x{0x12 * 64 + 32:X},%d0\n"   # splitting: rows 16-31 copied across...
        f"    move.w #0x{HALF * 64:X},%d1\n"
        "    move.w #1,4(%a4)\n"
        "    moveq #11,%d2\n"
        "4:  moveq #31,%d3\n"
        "5:  move.w %d0,(%a4)\n"
        "    move.w 2(%a4),%d4\n"
        "    move.w %d1,(%a4)\n"
        "    move.w %d4,2(%a4)\n"
        "    addq.w #1,%d0\n"
        "    addq.w #1,%d1\n"
        "    dbra %d3,5b\n"
        "    add.w #32,%d0\n"
        "    add.w #32,%d1\n"
        "    dbra %d2,4b\n"
        "    move.w #0x8212,(%a4)\n"          # ...and the chain's y noted, 160 lines tall
        "    move.w 2(%a4),%d0\n"
        "    move.w %d0,%d1\n"
        "    andi.w #0x3F,%d1\n"
        "    beq.w 3f\n"
        "    andi.w #0xFFC0,%d0\n"
        "    ori.w #0x0A,%d0\n"
        f"3:  move.w %d0,0x{GRID_Y:X}\n"
        "    bra.w 8f\n"
        f"2:  move.w #0x{0x8200 + HALF:X},(%a4)\n"  # joining: the lower half hidden, the chain full height again
        "    clr.w 2(%a4)\n"                  # (rows 16-31 are kept in it all along - nothing to copy back)
        "    move.w #0x8212,(%a4)\n"
        "    move.w 2(%a4),%d0\n"
        "    move.w %d0,%d1\n"
        "    andi.w #0x3F,%d1\n"
        "    beq.w 8f\n"
        "    andi.w #0xFFC0,%d0\n"
        "    ori.w #33,%d0\n"
        "    move.w #0x8212,(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "8:  movem.l (%sp)+,%d0-%d4/%d7\n"
        "9:  lea 0xA380,%a0\n"
        "    rts\n",
        why="prototype: 10 px blocks - the well split in two (or joined)")
    rom.write(GRID_ROWS, jsr(rows), expect=bytes.fromhex("41F90000A380"), why="grid drawing: the split well")
    # ...each block written: to its place as before, and rows 16-31 to the lower half too while split
    cell = rom.place_code(
        "    move.l %d2,-(%sp)\n"
        "    moveq #11,%d2\n"                  # its VRAM address: column 11 - d6, row d5
        "    sub.w %d6,%d2\n"
        "    lsl.w #6,%d2\n"
        "    add.w %d5,%d2\n"
        "    add.w %d5,%d2\n"
        "    add.w %d4,%d2\n"
        "    move.w #1,4(%a4)\n"
        "    move.w %d2,(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "    move.w %d1,2(%a4)\n"
        f"    tst.b 0x{SPLIT:X}\n"
        "    beq.w 9f\n"
        "    cmp.w #16,%d5\n"
        "    blo.w 9f\n"
        "    cmp.w #0x480,%d4\n"               # P1's
        "    bne.w 9f\n"
        f"    add.w #0x{(HALF - 0x12) * 64 - 32:X},%d2\n"
        "    move.w %d2,(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "    move.w %d1,2(%a4)\n"
        "9:  move.w #63,4(%a4)\n"             # (as the original leaves it)
        "    move.l (%sp)+,%d2\n"
        "    rts\n",
        why="prototype: 10 px blocks - a block written (the split well)")
    rom.write(GRID_CELL, jsr(cell) + bytes.fromhex("600C") + bytes.fromhex("4E71") * 6,
              expect=bytes.fromhex("397C00010004" "39400002" "397C003F0004" "39410002"),
              why="grid block write: the split well")
    # the scroll: the chain 160 lines tall while split (and its y noted)
    scroll2 = rom.place_code(
        f"    jsr 0x{scroll:X}\n"
        f"    tst.b 0x{SPLIT:X}\n"
        "    beq.w 9f\n"
        "    cmp.w #0x11,86(%a6)\n"
        "    bne.w 9f\n"
        f"    cmpa.l #0x{P1_AREA + 6:X},%a6\n"
        "    bhs.w 9f\n"
        "    andi.w #0xFFC0,%d0\n"
        "    ori.w #0x0A,%d0\n"
        f"    move.w %d0,0x{GRID_Y:X}\n"
        "    move.w #0x8212,(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "9:  rts\n",
        why="prototype: 10 px blocks - the well's scroll (the split well)")
    rom.write(SCROLL, jsr(scroll2) + bytes.fromhex("4E71"), expect=jsr(scroll) + bytes.fromhex("4E71"),
              why="well scroll: the split well")
    # the set-up list, each frame while split: the blocks' chain 160 lines tall, the lower half 160 lines below it
    lst2 = rom.place_code(
        f"    jsr 0x{lst:X}\n"
        f"    tst.b 0x{SPLIT:X}\n"
        "    beq.w 9f\n"
        "    movem.l %d0-%d2/%a2/%a4,-(%sp)\n"
        "    lea 0x100100,%a2\n"
        "    move.w (%a2)+,%d2\n"
        "    beq.w 3f\n"
        "1:  cmp.w #0x11,(%a2)\n"              # the blocks' entry, if any: 160 lines tall
        "    bne.w 2f\n"
        "    move.w 8(%a2),%d0\n"
        "    move.w %d0,%d1\n"
        "    andi.w #0x3F,%d1\n"
        "    beq.w 4f\n"
        "    andi.w #0xFFC0,%d0\n"
        "    ori.w #0x0A,%d0\n"
        "    move.w %d0,8(%a2)\n"
        f"4:  move.w %d0,0x{GRID_Y:X}\n"
        "2:  lea 10(%a2),%a2\n"
        "    sub.w #10,%d2\n"
        "    bhi.w 1b\n"
        "3:  lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    move.w 0x{GRID_Y:X},%d0\n"
        "    move.w #0x8212,(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "    move.w %d0,%d1\n"
        "    andi.w #0x3F,%d1\n"
        f"    sub.w #0x{(16 * CELL) << 7:X},%d0\n"   # the lower half: 160 lines down
        "    andi.w #0xFF80,%d0\n"
        "    tst.w %d1\n"
        "    beq.w 5f\n"
        "    ori.w #0x0A,%d0\n"
        f"5:  move.w #0x{0x8000 + HALF:X},(%a4)\n"
        "    moveq #11,%d2\n"
        f"6:  move.w #0x{shrink:X},2(%a4)\n"
        "    dbra %d2,6b\n"
        f"    move.w #0x{0x8200 + HALF:X},(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        "    moveq #10,%d2\n"
        "7:  move.w #0x40,2(%a4)\n"
        "    dbra %d2,7b\n"
        f"    move.w #0x{0x8400 + HALF:X},(%a4)\n"
        f"    move.w #0x{GRID_X << 7:X},2(%a4)\n"
        "    movem.l (%sp)+,%d0-%d2/%a2/%a4\n"
        "9:  rts\n",
        why="prototype: 10 px blocks - the set-up list (the split well)")
    rom.write(LIST, jsr(lst2), expect=jsr(lst), why="set-up list: the split well")
