NAME = "plus-character-select"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - a full-screen character select (the tower, the two ships), a stop-gap"

# The user (2026-11-22, from a mock-up - a stop-gap until they redraw it): in 1 PLAYER PLUS the character select is a
# full-screen side view: sky, a strip of grass, the tower in the middle (the ending's, picture 110, its rock under the
# grass), the boy's airship on the left and the girl's balloon on the right (the CLEAR BONUS window's, with the kid
# aboard); the highlighted kid's name above their ship (ROD / AMY, the normal tall font) and their ship bobbing gently.
# Left highlights the boy, Right the girl, A picks (the game's own select: P1 sub-modes 3-4, 0x1B24 / 0x1BB0 - its
# timer and its confirm kept); then the game goes on as before.
# How: while P1 is in sub-mode 3 or 4 of a 1 PLAYER PLUS game, sprites nobody uses then are borrowed (their SCB2-4
# saved, put back after): SKY (19 sprites, a full-screen chain of solid tiles in palette PALETTE - drawn after the
# game's own select pictures and kids, so it covers them), TOWER (6), SHIPS (4 + 2 for the kid, each). The game's
# sprites drawn after the sky (the side pillars and panels) are hidden: their set-up list entries 0 tall, the
# panels' (set once) saved and put back.
NAMES = ("ROD", "AMY")
SKY_TOP, SKY_BOTTOM = (100, 150, 225), (195, 220, 248)   # the sky's gradient (12 rows of 16 px)
GRASS, GRASS_EDGE = (70, 150, 50), (100, 180, 70)        # the grass (the last 2 rows, 32 px), its top 2 px
PALETTE = 0xF3                  # (0xBB-0xFF never used by the game; 0xF0-0xF2 by patches 190 / 260 / 340)
SKY, SKY_WIDTH, SKY_X = 0x0F0, 19, 8   # x 8-311 (the screen's 8 px edges stay black); sprites 0x0F0-0x102 (never
                                # shown in any capture) - drawn after the old screen's pictures and kids, so it covers
                                # them (the kids are objects the game places itself; shrinking them broke the falling
                                # piece after, which uses the same sprites)
TOWER = 0x141                   # 6 sprites (the original collapse's - patch 210 draws it on 0x166 now)
SHIP = (0x147, 0x14D)           # the boy's, the girl's: 4 sprites the ship, 2 the kid
TOWER_PICTURE, TOWER_X, TOWER_BASE, TOWER_ROWS = 110, 112, 190, 12   # its base (above the rock) on the grass
SHIP_X = (28, 228)              # the ships' left edges (64 px wide; centred under the names)
SHIP_Y = 76                     # their tops
KID_AT = ((16, 16), (16, 24))   # the kid's place on the ship (as in the CLEAR BONUS window)
BOB = 3                         # px up and down, the highlighted ship...
BOB_FRAMES = 64                 # ...over this many frames
NAME_COLUMNS = (6, 31)          # the names' first fix column (3 letters: centred over the ships)
NAME_ROW = 7                    # the names' top fix row (y = (row - 2) x 8)
NAME_PALETTE = 6                # red (the credits' headings)
BLANK_FIX = 0x00FF
# the ships as the CLEAR BONUS window draws them (tile, palette) by column, top to bottom; the kids (tile, palette)
BOY_SHIP = [[(0xF04 + k + 0x10 * r, 0x48) for r in range(4)] for k in range(4)]
BOY_SHIP[2][3] = (0xF00, 0x48, 0x04)                     # (the propeller: animated by the video chip, 4 frames)
GIRL_SHIP = [[(0xF10 + k + 0x10 * r, 0x46 if r < 2 else 0x47) for r in range(4)] for k in range(4)]
BOY_KID = [[(0xF28 + k + 0x10 * r, 0x30) for r in range(2)] for k in range(2)]
GIRL_KID = [[(0xF08 + k + 0x10 * r, 0x32) for r in range(2)] for k in range(2)]
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
P1_SUB = 0x10066C
KID = 0x100909                  # P1 +0x309: 0 the boy, 1 the girl (the highlighted one during the select)
SELECT_SUBS = (3, 4)
PRESSES = 0x1BD6                # move.b 105(a6),d0 ; andi.b #3,d0 (Up / Down: swap the kid)
HIDE_FROM, HIDE_TO = SKY + SKY_WIDTH, 0x17C   # the game's sprites drawn after the sky: list entries 0 tall (ours excepted)
PANELS = (0x135, 0x136, 0x13C, 0x13D)  # the side pillars and panels (set once): saved, hidden, put back
RAM = 0x10CC00                  # spare RAM (0x10C900-0x10CFFF never used by the game; 470's cache ends 0x10CAFF)
ACTIVE, LAST_KID, PAL_DONE, CLOCK, SAVED = RAM, RAM + 1, RAM + 2, RAM + 4, RAM + 0x10
FRAME_WORK = 0x126A             # jsr <an earlier patch's> (the main loop: the frame's game work)
LIST = 0x136A                   # jsr <an earlier patch's> (the vblank: the sprite set-up list)
SETUP_LIST = 0x100100           # (count in bytes, then 10-byte entries: first - 1, SCB2, count - 1, SCB4, SCB3)
PICTURES = 0x1BB0A
SWAP_PATTERN = "04410F000C410050"   # patch 300: sub.w #0xF00,d1 ; cmp.w #80,d1 - then bhs, add.w d1,d1, lea <table>


def apply(rom):
    import math
    from png_tiles import rgb_to_neo
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    # the sky and the grass: solid tiles in our palette (colour 1-12 the sky's rows, 13 the grass, 14 its edge)
    colours = [tuple(round(SKY_TOP[i] + (SKY_BOTTOM[i] - SKY_TOP[i]) * r / 11) for i in range(3)) for r in range(12)]
    colours += [GRASS, GRASS_EDGE]
    solid = lambda v: [[v] * 16 for _ in range(16)]
    sky_tiles = [rom.add_sprite_tile(solid(r + 1), why="1P Plus select: the sky", share=True) for r in range(12)]
    grass_top = rom.add_sprite_tile([[14] * 16] * 2 + [[13] * 16] * 14, why="1P Plus select: the grass", share=True)
    grass = rom.add_sprite_tile(solid(13), why="1P Plus select: the grass", share=True)
    column = [(t, PALETTE) for t in sky_tiles] + [(grass_top, PALETTE), (grass, PALETTE)]

    # the ships without their black: patch 300's see-through copies (by tile - 0xF00; 0 = the tile has no black)
    at = rom.data.find(bytes.fromhex(SWAP_PATTERN), 0x30600)
    assert at > 0 and rom.data.find(bytes.fromhex(SWAP_PATTERN), at + 2) < 0, "patch 300's airship table"
    lea = at + 12                                   # (bhs.s, add.w d1,d1, then lea <table>,a0)
    assert rom.u16(lea) == 0x41F9, "patch 300's lea: %04X" % rom.u16(lea)
    swaps = rom.u32(lea + 2)
    see_through = lambda t: (rom.u16(swaps + 2 * (t - 0xF00)) or t) if 0xF00 <= t < 0xF50 else t

    def cells(grid, swap):                          # [[(tile, palette[, attr bits]), ...] a column] -> words
        out = []                                    # (swap: the see-through copies - the ships only: in the kids'
        for col in grid:                            # palettes colour 15 is white, their eyes)
            words = []
            for c in col:
                t = see_through(c[0]) if swap else c[0]
                words += [t & 0xFFFF, c[1] << 8 | (t >> 16) << 4 | (c[2] if len(c) > 2 else 0)]
            out.append(words)
        return out

    pic = rom.u32(PICTURES + 4 * TOWER_PICTURE)
    cols, rows = rom.u16(pic) + 1, rom.u16(pic + 2) + 1
    assert cols == 6 and rows >= TOWER_ROWS
    tower = [[w for r in range(TOWER_ROWS) for w in (rom.u16(pic + 4 + 4 * (c * rows + r)),
                                                     rom.u16(pic + 6 + 4 * (c * rows + r)))] for c in range(cols)]
    # (sprite, tile / attribute words a column) for every column we draw
    columns = [(SKY + k, [w for t, p in column for w in (t & 0xFFFF, p << 8 | (t >> 16) << 4)]) for k in range(SKY_WIDTH)]
    columns += [(TOWER + k, tower[k]) for k in range(6)]
    for i, (ship, kid) in enumerate(((BOY_SHIP, BOY_KID), (GIRL_SHIP, GIRL_KID))):
        columns += [(SHIP[i] + k, w) for k, w in enumerate(cells(ship, True))]
        columns += [(SHIP[i] + 4 + k, w) for k, w in enumerate(cells(kid, False))]
    ours = [s for s, _ in columns]
    assert len(set(ours)) == len(ours)
    tiles_src = "".join(f"    .word 0x{s * 64:X}, {len(w) // 2 - 1}\n    .word {', '.join('0x%04X' % v for v in w)}\n"
                        for s, w in columns)
    bob = ", ".join(str(round(BOB * math.sin(2 * math.pi * i / 32))) for i in range(32))

    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    put = lambda a, v: held(f"    move.w #0x{a:X},(%a4)\n    move.w {v},2(%a4)\n")
    scb3 = lambda y, h: ((496 - y) & 511) << 7 | h
    saved = [s for s in ours] + list(PANELS)
    # each saved sprite: SCB2, SCB3, SCB4 at SAVED + 6 x its index
    save_all = "".join(held(f"    move.w #0x{0x8000 + 0x200 * j + s:X},(%a4)\n    nop\n    nop\n"
                            f"    move.w 2(%a4),0x{SAVED + 6 * i + 2 * j:X}\n") for i, s in enumerate(saved) for j in range(3))
    restore_all = "".join(put(0x8000 + 0x200 * j + s, f"0x{SAVED + 6 * i + 2 * j:X}")
                          for i, s in enumerate(saved) for j in range(3))
    place = "".join(put(0x8000 + s, "#0x0FFF") for s in ours)
    place += put(0x8400 + SKY, f"#0x{SKY_X << 7:X}") + put(0x8200 + SKY, f"#0x{scb3(0, 14):X}")
    place += "".join(put(0x8200 + SKY + k, "#0x40") for k in range(1, SKY_WIDTH))
    place += put(0x8400 + TOWER, f"#0x{TOWER_X << 7:X}")
    place += put(0x8200 + TOWER, f"#0x{scb3(192 - TOWER_BASE, TOWER_ROWS):X}")
    place += "".join(put(0x8200 + TOWER + k, "#0x40") for k in range(1, 6))
    for i in range(2):
        place += put(0x8400 + SHIP[i], f"#0x{SHIP_X[i] << 7:X}")
        place += "".join(put(0x8200 + SHIP[i] + k, "#0x40") for k in range(1, 4))
        place += put(0x8400 + SHIP[i] + 4, f"#0x{(SHIP_X[i] + KID_AT[i][0]) << 7:X}")
        place += put(0x8200 + SHIP[i] + 5, "#0x40")
    place += "".join(put(0x8200 + s, "#0") for s in PANELS)
    fix_name = lambda i, text: "".join(
        put(0x7000 + (NAME_COLUMNS[i] + k) * 32 + NAME_ROW + half,
            "#0x%04X" % (NAME_PALETTE << 12 | (BLANK_FIX if ch == " " else
                                               (0xA56 + ord(ch) - 65 if ord(ch) - 65 < 10 else 0xA70 + ord(ch) - 75)
                                               + 0x10 * half)))   # (the font: top tile, the bottom one 0x10 on)
        for k, ch in enumerate(text) for half in range(2))
    erase = lambda i: fix_name(i, "   ").replace("#0x6", "#0x0")

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    ship_y = "".join(f"""
    move.w #{SHIP_Y},%d1                   | ship {i}: its y (bobbing if it's the highlighted one)
    cmp.b #{i},0x{KID:X}
    bne.s 6{i}f
    add.w %d2,%d1
6{i}: move.w #496,%d0
    sub.w %d1,%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    or.w #4,%d0
""" + put(0x8200 + SHIP[i], "%d0") + f"""
    sub.w #{KID_AT[i][1] << 7},%d0         | the kid, KID_AT[1] lower
    and.w #0xFF80,%d0
    or.w #2,%d0
""" + put(0x8200 + SHIP[i] + 4, "%d0") for i in range(2))
    work = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    movem.l %d0-%d3/%a0/%a4,-(%sp)
    lea 0x3C0000,%a4
    tst.b 0x{PLUS:X}
    beq.w 80f
    cmp.b #{SELECT_SUBS[0]},0x{P1_SUB:X}
    blo.w 80f
    cmp.b #{SELECT_SUBS[1]},0x{P1_SUB:X}
    bhi.w 80f
    tst.b 0x{ACTIVE:X}                 | the select, first frame: the sprites borrowed and drawn
    bne.w 20f
    move.b #1,0x{ACTIVE:X}
    clr.b 0x{PAL_DONE:X}
    move.b #0xFF,0x{LAST_KID:X}
    clr.w 0x{CLOCK:X}
""" + save_all + f"""
    lea tiles,%a0
    moveq #{len(columns) - 1},%d3
1:  move.w (%a0)+,%d0                  | a column: its first SCB1 word, its rows - 1, then (tile, attribute) a row
    move.w (%a0)+,%d1
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w %d0,(%a4)
2:  move.w (%a0)+,2(%a4)
    move.w (%a0)+,2(%a4)
    dbra %d1,2b
    move.w (%sp)+,%sr
    dbra %d3,1b
""" + place + f"""
20: addq.w #1,0x{CLOCK:X}              | every frame: the ships' y, the name
    move.w 0x{CLOCK:X},%d2
    lsr.w #{int(math.log2(BOB_FRAMES // 32))},%d2
    and.w #31,%d2
    lea bob,%a0
    move.b (%a0,%d2.w),%d2
    ext.w %d2
""" + ship_y + f"""
    move.b 0x{KID:X},%d0
    cmp.b 0x{LAST_KID:X},%d0
    beq.w 90f
    move.b %d0,0x{LAST_KID:X}
    tst.b %d0
    bne.w 30f
""" + fix_name(0, NAMES[0]) + erase(1) + """
    bra.w 90f
30:""" + erase(0) + fix_name(1, NAMES[1]) + f"""
    bra.w 90f
80: tst.b 0x{ACTIVE:X}                 | the select over: everything put back
    beq.w 90f
    clr.b 0x{ACTIVE:X}
""" + restore_all + erase(0) + erase(1) + f"""
90: movem.l (%sp)+,%d0-%d3/%a0/%a4
99: rts
    .even
bob: .byte {bob}
    .even
tiles:
{tiles_src}""", why="1P Plus character select: the scene (main loop)")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: the 1P Plus character select")

    # the vblank, after the set-up list: our palette (once), the game's sprites after the sky hidden
    words = ", ".join("0x%04X" % rgb_to_neo(c) for c in colours)
    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
    tst.b 0x{ACTIVE:X}
    beq.w 9f
    movem.l %d0-%d1/%a0-%a1,-(%sp)
    tst.b 0x{PAL_DONE:X}
    bne.s 1f
    move.b #1,0x{PAL_DONE:X}
    lea colours,%a0
    lea 0x{0x400000 + PALETTE * 32 + 2:X},%a1
    moveq #{len(colours) - 1},%d0
2:  move.w (%a0)+,(%a1)+
    dbra %d0,2b
1:  lea 0x{SETUP_LIST:X},%a0
    move.w (%a0)+,%d0
    beq.w 8f
3:  move.w (%a0),%d1
    addq.w #1,%d1                      | (the entry's first sprite)
    cmp.w #0x{HIDE_FROM:X},%d1
    blo.s 4f
    cmp.w #0x{HIDE_TO:X},%d1
    bhi.s 4f
    cmp.w #0x{TOWER:X},%d1
    blo.s 5f
    cmp.w #0x{SHIP[1] + 5:X},%d1
    bls.s 4f
5:  clr.w 8(%a0)                       | drawn after the sky: 0 tall
4:  lea 10(%a0),%a0
    sub.w #10,%d0
    bhi.w 3b
8:  movem.l (%sp)+,%d0-%d1/%a0-%a1
9:  rts
    .even
colours: .word {words}
""", why="1P Plus character select: its colours, the game's sprites hidden (the set-up list)")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: the 1P Plus character select")

    # Left highlights the boy, Right the girl (the game's select swaps the kid when this says so); Up / Down as before
    # outside 1 PLAYER PLUS
    swap = rom.place_code(f"""
    move.b 105(%a6),%d0
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 8f
    tst.b 0x{PLUS:X}
    beq.s 8f
    btst #2,%d0                        | Left, the girl highlighted: swap
    beq.s 1f
    tst.b 0x{KID:X}
    bne.s 7f
1:  btst #3,%d0                        | Right, the boy highlighted: swap
    beq.s 6f
    tst.b 0x{KID:X}
    beq.s 7f
6:  moveq #0,%d0                       | (Z set: no swap)
    rts
7:  moveq #1,%d0
    rts
8:  andi.b #3,%d0                      | (as it was)
    rts
""", why="1P Plus character select: Left / Right pick the kid")
    rom.write(PRESSES, jsr(swap) + bytes.fromhex("4E71"), expect=bytes.fromhex("102E00690200" "0003"),
              why="the character select's swap: Left / Right in 1P Plus")
