NAME = "hud"
DESCRIPTION = "PROTOTYPE (AES 1 PLAYER PLUS): the new HUD - layout F (in steps)"

# The user's layout F (2026-11-02, from mock-ups): on the left the two gold frames (NEXT above, HOLD below); on the
# right one tall frame (SCORE, STAGE and its floors, LIGHTNING and its meter, the kid).
# Step 1 - the right-hand tall frame: the panel picture (48: two 64 x 112 frames, one above the other, tiles
# 0x1300-0x1363, palette 0xA0) that patch 130 draws on P2's unused wall sprites (0x00A-0x00D, x 228) once a floor,
# joined into one: the top frame's top corners and side ornament, a third ornament at the middle (row 112), the
# bottom frame's ornament and bottom corners, plain gold side between (the inner corners gone). Its tiles are
# written over the picture's whenever they're not there yet. (The user will fine-tune this art later.)
# Step 2 - NEXT and HOLD on the left: the two pieces (objects 0x10E080 and patch 100's 0x10E880, 8 px blocks) each
# centred in a left-hand frame by its type's shape (rotation 0, from the table at 0xA000), under a label in the
# small font drawn on sprites (so it centres; the fix layer's 8 px grid can't); patch 100's HOLD text cleared.
LIST = 0x136A                   # jsr <patch 140's list hook>
RUNNER_X = 0x1542               # jsr <patch 130's runner x hook>
RUNNER_Y = 0x154E               # jsr <patch 130's runner y hook>
NEXT_ENTRY, HOLD_ENTRY = 0x10E080, 0x10E880
NEXT_TYPE = 0x100673            # P1's next piece (+0x73)
P1_SUB = 0x10066C
HELD = 0x10C037                 # patch 100's: the held piece's type + 1 (0: none)
SHAPES = 0xA000                 # 16 bytes (4 x 4, row by row) a type x 4 + rotation
LEFT_CENTRE_X = 60              # the left frames' middle
NEXT_CENTRE_Y, HOLD_CENTRE_Y = 62, 174
LABEL_DROP = 28                 # a label's top this far above its piece area's middle
LABELS = 0x162                  # never-used sprites: NEXT's label (2), HOLD's (2)
SMALL_FONT = 0xA00              # fix tiles: A-Z (the small white font, palette 0)
OLD_HOLD_LABEL = 0x7000 + 29 * 32 + 3   # patch 100's HOLD on the fix layer (row 3, columns 29-32)
FIX_BLANK = 0x2407              # what that part of the fix layer holds otherwise
# The left frames were patch 110's score panel (sprites 0x13D-0x140) - above NEXT's sprites (0x076-0x079), so it hid
# the piece. In a floor they're drawn on P2's other unused wall sprites (0x00E-0x011, below everything) instead and
# the score panel's own chain hidden (put back as the game left it after the floor, as patch 140 does the stone frame).
LEFT_PANEL = 0x00E
LEFT_PANEL_X = 28
SCORE_PANEL = 0x13D             # its set-up list entry starts 0x13C
SCORE_PANEL_Y = 0x10C048        # spare RAM (word): the score panel chain's SCB3 as the game last set it
SCORE_PANEL_HIDDEN = 0x10C04A   # spare RAM: 1 while it's hidden here
PLUS = 0x10C036
FRAME_SHOWN = 0x10C03C          # patch 130's: 1 while P1 is in a floor
PANEL_SPRITE = 0x00A            # patch 130's right-hand panel: 4 sprites, 14 rows
PANEL_PICTURE = 48
PICTURES = 0x1BB0A
# the tall frame from the panel's rows (pixels): (from, to, at) - rows from..to-1 of one frame placed at row at
PLAIN_ROW = 47                  # a row of plain gold side
TALL = [(0, 69, 0), (44, 69, 100), (44, 112, 156)]


def tall_frame(rom):
    """The tall frame's pixels (64 x 224) and its palette, from picture 48's top frame (tile rows 0-6)."""
    a = rom.u32(PICTURES + 4 * PANEL_PICTURE)
    rows = rom.u16(a + 2) + 1
    tile = lambda c, r: rom.u16(a + 4 + 4 * (c * rows + r))
    pal = rom.u16(a + 6) >> 8
    frame = [[0] * 64 for _ in range(112)]
    for c in range(4):
        for r in range(7):
            for y, row in enumerate(rom.sprite_tile(tile(c, r))):
                frame[16 * r + y][16 * c:16 * c + 16] = row
    px = [list(frame[PLAIN_ROW]) for _ in range(224)]
    for start, end, at in TALL:
        for y in range(start, end):
            px[at + y - start] = list(frame[y])
    return px, pal, [[tile(c, r) for r in range(rows)] for c in range(4)]


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    px, pal, original = tall_frame(rom)
    known = {}
    for column in original:
        for t in column:
            known.setdefault(bytes(v for row in rom.sprite_tile(t) for v in row), t)
    words = []
    for c in range(4):
        for r in range(14):
            sq = [row[16 * c:16 * c + 16] for row in px[16 * r:16 * r + 16]]
            key = bytes(v for row in sq for v in row)
            words += [known.get(key) or rom.add_sprite_tile(sq, why="HUD: the tall frame", share=True), pal << 8]
    table = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n", why="HUD: the tall frame's tiles")
    check = 2 * (0 * 14 + 7)    # column 0, row 7: the bottom frame's top corner in the picture, plain side here
    check_at = PANEL_SPRITE * 64 + 2 * 7
    assert words[check] != rom.u16(rom.u32(PICTURES + 4 * PANEL_PICTURE) + 4 + 4 * 7)

    words2 = apply_step2(rom)
    hud_floor, hud_hide, hud_up, hud_down = apply_step3(rom)
    assert rom.u16(LIST) == 0x4EB9
    list140 = rom.u32(LIST + 2)
    lst = rom.place_code(
        f"    jsr 0x{list140:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 99f\n"
        f"    tst.b 0x{FRAME_SHOWN:X}\n"
        "    beq.w 9f\n"
        "    movem.l %d1-%d3/%a0/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    move.w #0x{check_at:X},(%a4)\n"      # the tall frame there already?
        f"    cmp.w #0x{words[check]:X},2(%a4)\n"
        "    beq.w 8f\n"
        f"    lea 0x{table:X},%a0\n"
        f"    move.w #0x{PANEL_SPRITE * 64:X},%d1\n"
        "    moveq #3,%d3\n"
        "1:  move.w %d1,(%a4)\n"
        "    moveq #13,%d2\n"
        "2:  move.w (%a0)+,2(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        "    dbra %d2,2b\n"
        "    add.w #64,%d1\n"
        "    dbra %d3,1b\n"
        "8:\n" + labels_code(words2) +
        f"    tst.b 0x{HUD_ON:X}\n"
        "    bne.s 40f\n"
        f"    jsr 0x{hud_up:X}\n"
        f"40: jsr 0x{hud_floor:X}\n" +
        "    movem.l (%sp)+,%d1-%d3/%a0/%a4\n"
        "    rts\n"
        f"9:  tst.b 0x{PLUS:X}\n"                  # a floor just over: all of it put away, once (the scenes
        "    beq.w 99f\n"                         # between floors use some of these sprites themselves)
        f"    tst.b 0x{HUD_ON:X}\n"
        "    beq.w 99f\n"
        "    move.l %a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    move.w #0x{0x8200 + LABELS:X},(%a4)\n"
        "    clr.w 2(%a4)\n"
        f"    move.w #0x{0x8202 + LABELS:X},(%a4)\n"
        "    clr.w 2(%a4)\n"
        f"    move.w #0x{0x8200 + LEFT_PANEL:X},(%a4)\n"   # the left frames' copy hidden...
        "    clr.w 2(%a4)\n"
        f"    tst.b 0x{SCORE_PANEL_HIDDEN:X}\n"          # ...and the score panel back as the game left it
        "    beq.s 98f\n"
        f"    clr.b 0x{SCORE_PANEL_HIDDEN:X}\n"
        f"    move.w #0x{0x8200 + SCORE_PANEL:X},(%a4)\n"
        f"    move.w 0x{SCORE_PANEL_Y:X},2(%a4)\n"
        "98:\n"
        "    move.l (%sp)+,%a4\n"
        f"    jsr 0x{hud_hide:X}\n"
        f"    jsr 0x{hud_down:X}\n"
        "99: rts\n",
        why="HUD: the right-hand tall frame, the NEXT / HOLD labels")
    rom.write(LIST, jsr(lst), expect=jsr(list140), why="set-up list: the HUD")


def piece_offsets(rom, centre_x, centre_y):
    """For each piece type: the SCB4 x and SCB3 y (without the height) that centre its rotation-0 shape."""
    xs, ys = [], []
    for t in range(7):
        cells = [(i % 4, i // 4) for i in range(16) if rom.u16(SHAPES + 16 * 4 * t + i) >> 8]
        c0, c1 = min(c for c, _ in cells), max(c for c, _ in cells)
        r0, r1 = min(r for _, r in cells), max(r for _, r in cells)
        x = centre_x - 8 * c0 - 4 * (c1 - c0 + 1)
        y = centre_y - 8 * r0 - 4 * (r1 - r0 + 1)
        xs.append((x & 0x1FF) << 7)
        ys.append(((496 - y) & 0x1FF) << 7)
    return xs, ys


def fix_tile(rom, n):
    at, colb = n * 32, (16, 16, 24, 24, 0, 0, 8, 8)
    return [[(rom.fix_orig[at + colb[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)] for y in range(8)]


def label_tiles(rom, word):
    """A 4-letter word in the small font as two 16 x 16 sprite tiles (the letters in their top 8 rows)."""
    tiles = []
    for half in (word[:2], word[2:]):
        px = [[0] * 16 for _ in range(16)]
        for k, ch in enumerate(half):
            for y, row in enumerate(fix_tile(rom, SMALL_FONT + ord(ch) - 65)):
                px[y][8 * k:8 * k + 8] = row
        tiles.append(rom.add_sprite_tile(px, why="HUD: the %s label" % word, share=True))
    return tiles


def apply_step2(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    nx, ny = piece_offsets(rom, LEFT_CENTRE_X, NEXT_CENTRE_Y)
    hx, hy = piece_offsets(rom, LEFT_CENTRE_X, HOLD_CENTRE_Y)
    table = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in nx + ny + hx + hy) + "\n",
                           why="HUD: NEXT and HOLD's places by piece type (x, y; x, y)")
    # which piece: d0 = its type x 2 + the table's part (0: NEXT, 28: HOLD); Z set = not one of ours
    which = (
        f"    cmpa.l #0x{NEXT_ENTRY:X},%a5\n"
        "    bne.s 1f\n"
        "    moveq #0,%d0\n"
        f"    move.b 0x{NEXT_TYPE:X},%d0\n"
        "    bra.s 3f\n"
        f"1:  cmpa.l #0x{HOLD_ENTRY:X},%a5\n"
        "    bne.s 8f\n"
        "    moveq #0,%d0\n"
        f"    move.b 0x{HELD:X},%d0\n"
        "    subq.w #1,%d0\n"
        "    bpl.s 2f\n"
        "    moveq #0,%d0\n"
        "2:  add.w #14,%d0\n"
        "3:  cmp.w #20,%d0\n"                   # (a bad type: the I's place)
        "    bls.s 4f\n"
        "    moveq #0,%d0\n"
        "4:  add.w %d0,%d0\n")
    assert rom.u16(RUNNER_X) == 0x4EB9 and rom.u16(RUNNER_Y) == 0x4EB9
    runx130, runy130 = rom.u32(RUNNER_X + 2), rom.u32(RUNNER_Y + 2)
    runx = rom.place_code(
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        f"    cmp.b #8,0x{P1_SUB:X}\n"             # (only while a floor is played, 8-15: the tower screen
        "    blo.s 9f\n"                          # and the scenes use these objects too)
        f"    cmp.b #15,0x{P1_SUB:X}\n"
        "    bhi.s 9f\n"
        "    move.l %d0,-(%sp)\n"
        "    move.l %a0,-(%sp)\n" + which +
        f"    lea 0x{table:X},%a0\n"
        "    move.w (%a0,%d0.w),2(%a4)\n"
        "    move.l (%sp)+,%a0\n"
        "    move.l (%sp)+,%d0\n"
        "    rts\n"
        "8:  move.l (%sp)+,%a0\n"
        "    move.l (%sp)+,%d0\n"
        f"9:  jmp 0x{runx130:X}\n",
        why="HUD: NEXT and HOLD's x")
    rom.write(RUNNER_X, jsr(runx), expect=jsr(runx130), why="object x: the HUD")
    runy = rom.place_code(
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        f"    cmp.b #8,0x{P1_SUB:X}\n"             # (only while a floor is played, 8-15: the tower screen
        "    blo.s 9f\n"                          # and the scenes use these objects too)
        f"    cmp.b #15,0x{P1_SUB:X}\n"
        "    bhi.s 9f\n"
        "    move.l %d0,-(%sp)\n"
        "    move.l %a0,-(%sp)\n" + which +
        f"    lea 0x{table + 14:X},%a0\n"         # (the y half of each part)
        "    move.w (%a0,%d0.w),%d0\n"
        "    move.l %d1,-(%sp)\n"
        "    move.w 4(%a5),%d1\n"
        "    andi.w #0x7F,%d1\n"
        "    or.w %d1,%d0\n"
        "    move.l (%sp)+,%d1\n"
        "    move.w %d0,2(%a4)\n"
        "    move.l (%sp)+,%a0\n"
        "    move.l (%sp)+,%d0\n"
        "    rts\n"
        "8:  move.l (%sp)+,%a0\n"
        "    move.l (%sp)+,%d0\n"
        f"9:  jmp 0x{runy130:X}\n",
        why="HUD: NEXT and HOLD's y")
    rom.write(RUNNER_Y, jsr(runy), expect=jsr(runy130), why="object y: the HUD")

    # the labels (sprites, each frame of a floor) and patch 100's old HOLD text cleared
    words = []
    for word, cy in (("NEXT", NEXT_CENTRE_Y), ("HOLD", HOLD_CENTRE_Y)):
        a, b = label_tiles(rom, word)
        y = cy - LABEL_DROP
        words += [a, b, ((LEFT_CENTRE_X - 16) & 0x1FF) << 7, (((496 - y) & 0x1FF) << 7) | 1]
    return words


PANEL_FIRST_TILE = 0x1300      # picture 48's first tile


def labels_code(words):
    """Run each frame of a floor (a4 = 0x3C0000, modulo 1): the labels' sprites and tiles; the old HOLD text off."""
    code = ""
    for k in range(2):
        a, b, x, y = words[4 * k:4 * k + 4]
        s = LABELS + 2 * k
        code += (f"    move.w #0x{s * 64:X},(%a4)\n    move.w #0x{a:X},2(%a4)\n    clr.w 2(%a4)\n"
                 f"    move.w #0x{(s + 1) * 64:X},(%a4)\n    move.w #0x{b:X},2(%a4)\n    clr.w 2(%a4)\n"
                 f"    move.w #0x{0x8000 + s:X},(%a4)\n    move.w #0x0FFF,2(%a4)\n    move.w #0x0FFF,2(%a4)\n"
                 f"    move.w #0x{0x8200 + s:X},(%a4)\n    move.w #0x{y:X},2(%a4)\n    move.w #0x40,2(%a4)\n"
                 f"    move.w #0x{0x8400 + s:X},(%a4)\n    move.w #0x{x:X},2(%a4)\n")
    # the left frames on LEFT_PANEL (drawn when not there), the score panel's chain hidden
    code += (f"    move.w #0x{LEFT_PANEL * 64:X},(%a4)\n"
             f"    cmp.w #0x{PANEL_FIRST_TILE:X},2(%a4)\n"
             "    beq.w 30f\n"
             "    movem.l %d0-%d7/%a0-%a6,-(%sp)\n"
             f"    moveq #{PANEL_PICTURE},%d0\n"
             f"    move.w #0x{LEFT_PANEL * 64:X},%d1\n"
             "    jsr 0x8EBA\n"
             "    movem.l (%sp)+,%d0-%d7/%a0-%a6\n"
             "    lea 0x3C0000,%a4\n"
             "    move.w #1,4(%a4)\n"
             f"30: move.w #0x{0x8000 + LEFT_PANEL:X},(%a4)\n" + "    move.w #0x0FFF,2(%a4)\n" * 4 +
             f"    move.w #0x{0x8200 + LEFT_PANEL:X},(%a4)\n    move.w #0xF80E,2(%a4)\n" +
             "    move.w #0x40,2(%a4)\n" * 3 +
             f"    move.w #0x{0x8400 + LEFT_PANEL:X},(%a4)\n    move.w #0x{LEFT_PANEL_X << 7:X},2(%a4)\n"
             f"    tst.b 0x{SCORE_PANEL_HIDDEN:X}\n"
             "    bne.s 31f\n"
             f"    move.b #1,0x{SCORE_PANEL_HIDDEN:X}\n"
             f"    move.w #0x{0x8200 + SCORE_PANEL:X},(%a4)\n"
             f"    move.w 2(%a4),0x{SCORE_PANEL_Y:X}\n"
             f"31: move.w #0x{0x8200 + SCORE_PANEL:X},(%a4)\n"  # the game's own moves of it: in VRAM...
             "    move.w 2(%a4),%d1\n"
             "    move.w %d1,%d2\n"
             "    andi.w #0x3F,%d2\n"
             "    beq.s 32f\n"
             f"    move.w %d1,0x{SCORE_PANEL_Y:X}\n"
             "32: lea 0x100100,%a0\n"                 # ...or in the set-up list now (its entry hidden)
             "    move.w (%a0)+,%d2\n"
             "    beq.s 35f\n"
             f"33: cmp.w #0x{SCORE_PANEL - 1:X},(%a0)\n"
             "    bne.s 34f\n"
             f"    move.w 8(%a0),0x{SCORE_PANEL_Y:X}\n"
             "    andi.w #0xFF80,8(%a0)\n"
             "34: lea 10(%a0),%a0\n"
             "    sub.w #10,%d2\n"
             "    bhi.s 33b\n"
             f"35: move.w 0x{SCORE_PANEL_Y:X},%d1\n"
             "    andi.w #0xFF80,%d1\n"
             f"    move.w #0x{0x8200 + SCORE_PANEL:X},(%a4)\n"
             "    move.w %d1,2(%a4)\n")
    code += (f"    move.w #32,4(%a4)\n    move.w #0x{OLD_HOLD_LABEL:X},(%a4)\n"
             + f"    move.w #0x{FIX_BLANK:X},2(%a4)\n" * 4 + "    move.w #1,4(%a4)\n")
    return code


# Step 3 - the right-hand panel's text, on sprites (so it centres): SCORE and the score (P1 +0x300 x 10, the big
# font's orange digits, one 8 px sprite each - a doubled glyph shrunk to half), STAGE and its number, the floors as
# 10 dots (done gold, this one white, the rest dark), LIGHTNING (a small font, the big one's gradient) and its meter
# (13 steps, the meter's high byte 0-12, 3 px a step: a frame, and a fill the hardware shrinks to the width).
# While it's up the game's own panel text (the left panel's fix-layer columns, and patch 100's HOLD) is saved,
# cleared and kept off (the text queue's writes there go off screen); after the floor it's put back, and the score
# and meter printed again as they are then.
HUD = 0x110                     # never used in a floor (checked over the PLUS clips): 26 sprites from here
HUD_X = 260                     # the right-hand frame's middle
SCORE_Y, DIGITS_Y, STAGE_Y, DOTS_Y, LIGHTNING_Y, METER_Y = 24, 34, 56, 68, 82, 92
P1_SCORE, P1_METER, P1_STAGE, P1_FLOOR = 0x100900, 0x100904, 0x100907, 0x100908
BIG = {"S": 0xAD7, "C": 0xAD8, "O": 0xAD9, "R": 0xADA, "E": 0xADB, "T": 0xADC, "A": 0xADD, "G": 0xADE}
DIGIT_TILES = [0xAF8] + [0xAE7 + d for d in range(1, 9)] + [0xAF7]     # as the game's own (0x8C4E)
TEXT_PALETTE, DIGIT_PALETTE, METER_PALETTE = 0, 9, 3
GOLD, WHITE, DARK, FILL = 7, 13, 15, [12, 11, 10]                        # palette 3's colours
GRADIENT, SHADOW = [14, 13, 12, 11, 10], 15                               # palette 0's (the big font's)
TINY = {
    "L": ["#...", "#...", "#...", "#...", "####"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "G": [".###", "#...", "#.##", "#..#", ".###"],
    "H": ["#..#", "#..#", "####", "#..#", "#..#"],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
}
METER_STEPS, STEP_PX = 12, 3
QUEUE, QUEUE_END = 0x1432, 0x1448
TOP_PLAYER = 0x100547           # the player the game's print routines work for (0 = P1)
FIX_SAVE = 0x10B000             # spare RAM (never used - code map): the panel text saved while the HUD is up
HUD_DIGITS = 0x10B300           # spare RAM: the score's digits as they're worked out
HUD_ON = 0x10C04B               # spare RAM: 1 while the HUD is up
SAVED_COLUMNS = list(range(4, 12)) + list(range(29, 33))
SAVED_ROWS = range(2, 30)
LEFT_TEXT = (4, 11)             # the score panel's fix-layer columns on the 1 PLAYER PLUS screen


def sprite_tiles(rom, px, why, palette_px=None):
    """A picture (rows of colour indices, 16 x 16 a tile, any width a multiple of 16) as sprite tiles, left to right."""
    out = []
    for k in range(len(px[0]) // 16):
        sq = [row[16 * k:16 * k + 16] for row in px] + [[0] * 16] * (16 - len(px))
        out.append(rom.add_sprite_tile(sq, why=why, share=True) if any(any(r) for r in sq) else 0x80)
    return out


def big_word(rom, word, width, at):
    px = [[0] * width for _ in range(8)]
    for i, ch in enumerate(word):
        for y, row in enumerate(fix_tile(rom, BIG[ch])):
            for x, v in enumerate(row):
                if v:
                    px[y][at + 8 * i + x] = v
    return px


def tiny_word(word, width):
    w = sum(len(TINY[c][0]) + 1 for c in word) - 1
    px = [[0] * width for _ in range(8)]
    x = (width - w) // 2
    for ch in word:
        g = TINY[ch]
        for yy, row in enumerate(g):
            for xx, c in enumerate(row):
                if c == "#":
                    px[yy + 1][x + xx + 1] = px[yy + 1][x + xx + 1] or SHADOW
        for yy, row in enumerate(g):
            for xx, c in enumerate(row):
                if c == "#":
                    px[yy][x + xx] = GRADIENT[yy]
        x += len(g[0]) + 1
    return px


def apply_step3(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    yfield = lambda y, h=1: (((496 - y) & 0x1FF) << 7) | h
    # the tiles
    score_word = sprite_tiles(rom, big_word(rom, "SCORE", 48, 4), "HUD: SCORE")
    stage_word = sprite_tiles(rom, big_word(rom, "STAGE", 48, 0), "HUD: STAGE")
    lightning = sprite_tiles(rom, tiny_word("LIGHTNING", 48), "HUD: LIGHTNING")
    digits = []
    for t in DIGIT_TILES:                       # each doubled across: the 8 px shrink keeps the even columns
        g = fix_tile(rom, t)
        digits += sprite_tiles(rom, [[row[x // 2] for x in range(16)] for row in g], "HUD: a digit")
    dots = []
    for floor in range(10):
        px = [[0] * 48 for _ in range(3)]
        for i in range(10):
            c = GOLD if i < floor else WHITE if i == floor else DARK
            for y in range(3):
                for x in range(3):
                    px[y][4 + 4 * i + x] = c
        dots += sprite_tiles(rom, px, "HUD: the floor dots")
    frame = [[0] * 48 for _ in range(7)]
    for y in range(7):
        for x in range(4, 44):
            frame[y][x] = GOLD if y in (0, 6) or x in (4, 43) else DARK
    meter_frame = sprite_tiles(rom, frame, "HUD: the meter's frame")
    fill = sprite_tiles(rom, [[FILL[y]] * 16 for y in range(3)], "HUD: the meter's fill")[0]

    s = {"score": HUD, "digits": HUD + 3, "stage": HUD + 10, "stage_digit": HUD + 13, "dots": HUD + 14,
         "lightning": HUD + 17, "meter": HUD + 20, "fill": HUD + 23}
    left = HUD_X - 24
    # the fixed parts: (sprite, SCB2, SCB3, SCB4) - chains of 3 at x left (16 px tiles); the digits' 7 at 8 px
    fixed = []
    for name, y in (("score", SCORE_Y), ("stage", STAGE_Y), ("dots", DOTS_Y), ("lightning", LIGHTNING_Y),
                    ("meter", METER_Y)):
        fixed += [(s[name], 0x0FFF, yfield(y), left << 7), (s[name] + 1, 0x0FFF, 0x40, 0), (s[name] + 2, 0x0FFF, 0x40, 0)]
    fixed += [(s["digits"], 0x07FF, yfield(DIGITS_Y), 0)] + [(s["digits"] + k, 0x07FF, 0x40, 0) for k in range(1, 7)]
    fixed += [(s["stage_digit"], 0x07FF, yfield(STAGE_Y), (left + 40) << 7)]
    tiles = [(s["score"] + k, score_word[k], TEXT_PALETTE) for k in range(3)]
    tiles += [(s["stage"] + k, stage_word[k], TEXT_PALETTE) for k in range(3)]
    tiles += [(s["lightning"] + k, lightning[k], TEXT_PALETTE) for k in range(3)]
    tiles += [(s["meter"] + k, meter_frame[k], METER_PALETTE) for k in range(3)]
    tiles += [(s["fill"] + k, fill, METER_PALETTE) for k in range(3)]
    code = "".join(f"    move.w #0x{0x8000 + n:X},(%a4)\n    move.w #0x{b:X},2(%a4)\n"
                   f"    move.w #0x{0x8200 + n:X},(%a4)\n    move.w #0x{c:X},2(%a4)\n"
                   + (f"    move.w #0x{0x8400 + n:X},(%a4)\n    move.w #0x{d:X},2(%a4)\n" if d else "")
                   for n, b, c, d in fixed)
    code += "".join(f"    move.w #0x{n * 64:X},(%a4)\n    move.w #0x{t:X},2(%a4)\n    move.w #0x{p << 8:X},2(%a4)\n"
                    for n, t, p in tiles)
    tables = rom.place_code(
        "    dc.w " + ",".join("0x%X" % t for t in digits) + "\n"
        "    dc.w " + ",".join("0x%X" % t for t in dots) + "\n",
        why="HUD: the digits' and floor dots' tiles")
    digit_table, dots_table = tables, tables + 20

    divten = (                                  # d0.l / 10 -> d0.l, the remainder in d1.w
        "    moveq #0,%d1\n"
        "    swap %d0\n"
        "    move.w %d0,%d1\n"
        "    divu #10,%d1\n"
        "    move.w %d1,%d0\n"
        "    swap %d0\n"
        "    move.w %d0,%d1\n"
        "    divu #10,%d1\n"
        "    move.w %d1,%d0\n"
        "    swap %d1\n")
    floor_code = rom.place_code(
        "    movem.l %d0-%d4/%a0-%a1/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n" + code +
        # the score: its digits (P1 +0x300, then the game's trailing 0), right to left into HUD_DIGITS
        f"    lea 0x{HUD_DIGITS + 8:X},%a0\n"
        "    moveq #1,%d3\n"
        "    clr.b -(%a0)\n"
        f"    move.l 0x{P1_SCORE:X},%d0\n"
        "    beq.s 2f\n"
        "1:\n" + divten +
        "    move.b %d1,-(%a0)\n"
        "    addq.w #1,%d3\n"
        "    tst.l %d0\n"
        "    bne.s 1b\n"
        "2:  cmp.w #7,%d3\n"
        "    bls.s 3f\n"
        "    addq.l #1,%a0\n"
        "    subq.w #1,%d3\n"
        "    bra.s 2b\n"
        f"3:  move.w #0x{0x8400 + s['digits']:X},(%a4)\n"   # centred: x = middle - 4 x digits
        f"    move.w #{HUD_X},%d0\n"
        "    sub.w %d3,%d0\n"
        "    sub.w %d3,%d0\n"
        "    sub.w %d3,%d0\n"
        "    sub.w %d3,%d0\n"
        "    lsl.w #7,%d0\n"
        "    move.w %d0,2(%a4)\n"
        f"    lea 0x{digit_table:X},%a1\n"
        f"    move.w #0x{s['digits'] * 64:X},%d2\n"
        "    moveq #6,%d4\n"
        "4:  move.w %d2,(%a4)\n"
        "    tst.w %d3\n"
        "    beq.s 5f\n"
        "    subq.w #1,%d3\n"
        "    moveq #0,%d1\n"
        "    move.b (%a0)+,%d1\n"
        "    add.w %d1,%d1\n"
        "    move.w (%a1,%d1.w),2(%a4)\n"
        f"    move.w #0x{DIGIT_PALETTE << 8:X},2(%a4)\n"
        "    bra.s 6f\n"
        "5:  move.w #0x80,2(%a4)\n"
        "    clr.w 2(%a4)\n"
        "6:  add.w #64,%d2\n"
        "    dbra %d4,4b\n"
        # the stage's number (+0x307 + 1)
        "    moveq #0,%d1\n"
        f"    move.b 0x{P1_STAGE:X},%d1\n"
        "    addq.w #1,%d1\n"
        "    cmp.w #9,%d1\n"
        "    bls.s 7f\n"
        "    moveq #9,%d1\n"
        "7:  add.w %d1,%d1\n"
        f"    move.w #0x{s['stage_digit'] * 64:X},(%a4)\n"
        "    move.w (%a1,%d1.w),2(%a4)\n"
        f"    move.w #0x{DIGIT_PALETTE << 8:X},2(%a4)\n"
        # the floor dots (+0x308: 0-9)
        "    moveq #0,%d1\n"
        f"    move.b 0x{P1_FLOOR:X},%d1\n"
        "    cmp.w #9,%d1\n"
        "    bls.s 8f\n"
        "    moveq #9,%d1\n"
        "8:  move.w %d1,%d0\n"
        "    add.w %d1,%d1\n"
        "    add.w %d0,%d1\n"
        "    add.w %d1,%d1\n"
        f"    lea 0x{dots_table:X},%a1\n"
        "    add.w %d1,%a1\n"
        f"    move.w #0x{s['dots'] * 64:X},%d2\n"
        "    moveq #2,%d4\n"
        "9:  move.w %d2,(%a4)\n"
        "    move.w (%a1)+,2(%a4)\n"
        f"    move.w #0x{METER_PALETTE << 8:X},2(%a4)\n"
        "    add.w #64,%d2\n"
        "    dbra %d4,9b\n"
        # the meter: its width (the high byte, 0-12, x 3 px), the fill's three sprites
        "    moveq #0,%d0\n"
        f"    move.b 0x{P1_METER:X},%d0\n"
        "    bpl.s 10f\n"
        "    moveq #0,%d0\n"
        f"10: cmp.w #{METER_STEPS},%d0\n"
        "    bls.s 11f\n"
        f"    moveq #{METER_STEPS},%d0\n"
        "11: move.w %d0,%d1\n"
        "    add.w %d0,%d0\n"
        "    add.w %d1,%d0\n"                    # d0: the width in pixels
        + "".join(
            f"    move.w %d0,%d1\n"
            f"    sub.w #{16 * k},%d1\n"
            f"    ble.s 2{k}f\n"
            "    cmp.w #16,%d1\n"
            f"    bls.s 1{k}f\n"
            "    moveq #16,%d1\n"
            f"1{k}: subq.w #1,%d1\n"
            "    lsl.w #8,%d1\n"
            "    or.w #0xFF,%d1\n"
            f"    move.w #0x{0x8000 + s['fill'] + k:X},(%a4)\n"
            "    move.w %d1,2(%a4)\n"
            f"    move.w #0x{0x8200 + s['fill'] + k:X},(%a4)\n"
            f"    move.w #0x{yfield(METER_Y + 2):X},2(%a4)\n"
            f"    move.w #0x{0x8400 + s['fill'] + k:X},(%a4)\n"
            f"    move.w #0x{(left + 6 + 16 * k) << 7:X},2(%a4)\n"
            f"    bra.s 3{k}f\n"
            f"2{k}: move.w #0x{0x8200 + s['fill'] + k:X},(%a4)\n"
            "    clr.w 2(%a4)\n"
            f"3{k}:\n" for k in range(3)) +
        "    movem.l (%sp)+,%d0-%d4/%a0-%a1/%a4\n"
        "    rts\n",
        why="HUD: the right-hand panel, each frame of a floor")
    hide = rom.place_code(
        "    move.l %a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n" +
        "".join(f"    move.w #0x{0x8200 + n:X},(%a4)\n    clr.w 2(%a4)\n"
                for n in (s["score"], s["digits"], s["stage"], s["stage_digit"], s["dots"], s["lightning"],
                          s["meter"], s["fill"], s["fill"] + 1, s["fill"] + 2)) +
        "    move.l (%sp)+,%a4\n"
        "    rts\n",
        why="HUD: the right-hand panel hidden")

    # the game's panel text: saved and cleared when the HUD comes up, put back (score and meter printed again)
    # when it goes
    cells = [0x7000 + 32 * c + r for c in SAVED_COLUMNS for r in SAVED_ROWS]
    blank = lambda c: 0x00FF if c < 20 else FIX_BLANK
    up = rom.place_code(
        "    movem.l %d0-%d1/%a0-%a1/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        f"    lea 0x{FIX_SAVE:X},%a0\n"
        "    move.w #1,4(%a4)\n" +
        "".join(f"    move.w #0x{0x7000 + 32 * c + SAVED_ROWS[0]:X},%d0\n"
                f"    moveq #{len(SAVED_ROWS) - 1},%d1\n"
                f"1{i}: move.w %d0,(%a4)\n"
                "    move.w 2(%a4),(%a0)+\n"
                "    move.w %d0,(%a4)\n"
                f"    move.w #0x{blank(c):X},2(%a4)\n"
                "    addq.w #1,%d0\n"
                f"    dbra %d1,1{i}b\n" for i, c in enumerate(SAVED_COLUMNS)) +
        f"    move.b #1,0x{HUD_ON:X}\n"
        "    movem.l (%sp)+,%d0-%d1/%a0-%a1/%a4\n"
        "    rts\n",
        why="HUD: the game's panel text saved and cleared")
    down = rom.place_code(
        "    movem.l %d0-%d7/%a0-%a6,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        f"    lea 0x{FIX_SAVE:X},%a0\n"
        "    move.w #1,4(%a4)\n" +
        "".join(f"    move.w #0x{0x7000 + 32 * c + SAVED_ROWS[0]:X},(%a4)\n"
                f"    moveq #{len(SAVED_ROWS) - 1},%d1\n"
                f"1{i}: move.w (%a0)+,2(%a4)\n"
                f"    dbra %d1,1{i}b\n" for i, c in enumerate(SAVED_COLUMNS)) +
        f"    clr.b 0x{HUD_ON:X}\n"
        f"    move.b 0x{TOP_PLAYER:X},-(%sp)\n"   # the score and the meter as they are now (P1's)
        f"    clr.b 0x{TOP_PLAYER:X}\n"
        "    moveq #4,%d0\n"
        "    jsr 0x26DE\n"
        f"    move.l 0x{P1_SCORE:X},%d1\n"
        "    jsr 0x8C44\n"
        "    moveq #0,%d0\n"
        f"    move.b 0x{P1_METER:X},%d0\n"
        "    bpl.s 2f\n"
        "    moveq #0,%d0\n"
        "2:  add.w #17,%d0\n"
        "    jsr 0x8CC4\n"
        f"    move.b (%sp)+,0x{TOP_PLAYER:X}\n"
        "    movem.l (%sp)+,%d0-%d7/%a0-%a6\n"
        "    rts\n",
        why="HUD: the game's panel text put back")

    # the text queue (patch 110's, repeated here): while the HUD is up, writes to the left panel go off screen
    assert rom.u16(QUEUE) == 0x4EB9
    q110 = rom.u32(QUEUE + 2)
    # (move.w (a0)+,d0 ; bne.s ; addq.l #4,sp ; jmp 0x1448 (short) ; jsr active ; beq.s ; jsr fixmap)
    assert rom.u16(q110 + 6) == 0x4EF8 and rom.u16(q110 + 10) == 0x4EB9 and rom.u16(q110 + 18) == 0x4EB9
    active, fixmap = rom.u32(q110 + 12), rom.u32(q110 + 20)
    queue = rom.place_code(
        "    move.w (%a0)+,%d0\n"
        "    bne.s 1f\n"
        "    addq.l #4,%sp\n"
        f"    jmp 0x{QUEUE_END:X}\n"
        f"1:  jsr 0x{active:X}\n"
        "    beq.s 3f\n"
        f"    jsr 0x{fixmap:X}\n"
        f"    tst.b 0x{HUD_ON:X}\n"
        "    beq.s 3f\n"
        "    move.w %d0,-(%sp)\n"
        "    sub.w #0x7000,%d0\n"
        "    lsr.w #5,%d0\n"
        f"    cmp.w #{LEFT_TEXT[0]},%d0\n"
        "    blo.s 2f\n"
        f"    cmp.w #{LEFT_TEXT[1]},%d0\n"
        "    bhi.s 2f\n"
        "    or.w #31,(%sp)\n"                   # row 31: off screen
        "2:  move.w (%sp)+,%d0\n"
        "3:  rts\n",
        why="HUD: the text queue (patch 110's, the panel's text off screen while the HUD is up)")
    rom.write(QUEUE, jsr(queue), expect=jsr(q110), why="text queue: the HUD")
    return floor_code, hide, up, down
