NAME = "bonus-window"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the CLEAR BONUS window shows the CONTINUE scene's tower, not black"

# The user (2026-11-03, from a mock-up; option 2): the window in the brick curtain after a floor (CLEAR BONUS) shows
# the dark tower of the CONTINUE scene instead of black, standing still. The window's black is a tall box of black
# tiles (0x9FF; sprites 0x032-0x037, x 112) the game raises through the window from below, the big airship on its top;
# above it there's nothing (black too). So while the bonus is counted (sub-mode 15):
#  * the tower stands behind it - picture 89 (7 x 16, palette 0x60; drawn at x 96 in the CONTINUE scene), its
#    columns 1-6 at x 112-207, on sprites no one uses then: 0x01E-0x021 (never used) and 0x02E-0x02F (patch 190's
#    ghost - no piece, no ghost now; it redraws all of itself when it's back);
#  * the box's black tiles are made see-through (once the game has filled it), so only its airship rises.
# Put away when the count is over (the curtain's window is shut then) - and the ghost's sprites' tiles blanked again:
# it draws only its rows 0-3, but shrunk to 10 px a block its chain shows a few rows more, blank before. From the
# main loop (after the frame's game work), interrupts held off for each video write - nothing added to the vblank.
# The user (2026-11-03, after seeing it): never black in the window, and no black round the big airship.
#  * The game keeps the curtain's window shut (black, in the curtain's own tiles - patch 140's table of its shut
#    squares) while it slides in, opening it once the curtain is down, and shuts it again before it slides away:
#    the shut squares now show the tower too, just as the sprites behind will (the curtain at rest: its top at y
#    -32), so the window is never black and the tower comes and goes with the curtain.
#  * The big airship on the box (16 tiles, palette 0x48) is drawn on black (its colour 15, used for nothing else
#    there): copies of its tiles with that colour see-through are put in the box with the black's clearing.
SUB = 15                        # the bonus count
FRAME_WORK = 0x126A             # jsr <patch 290's> (the main loop: the frame's game work)
P1_SUB = 0x10066C
PLUS = 0x10C036
CHAINS = [(0x01E, 1, 4), (0x02E, 5, 2)]   # (first sprite, the tower's first column on it, how many)
TOWER_X = 96                    # the tower's column 0 (as in the CONTINUE scene)
TOWER_TOP = 0                   # its top (screen y)
BOX = 0x032                     # the window's black: 6 sprites
BOX_COLUMNS, BOX_ROWS = 6, 32
BLACK, CLEAR = 0x09FF, 0x0080   # a black tile, a see-through one
CHECK_ROW = 8                   # (a row of the box's first sprite that's black when it's to do)
PICTURES = 0x1BB0A              # the picture table (long pointers): columns - 1, rows - 1, then (tile, attr) a column
TOWER = 89                      # the CONTINUE scene's tower
SHOWN = 0x10C061                # spare RAM: 1 while the tower is up
FRAME_SPRITE, FRAME_X = 0x159, 92   # patch 130 / 140's new frame (the curtain in its rows 14-31)
CURTAIN_ROW, CURTAIN_REST_TOP = 14, -32
SHUT_PALETTE, BLACK_73 = 0x73, 14   # patch 140's shut squares: palette 0x73 (colours 1-9 as 0x60's), its black
AIRSHIP = range(0xF00, 0xF50)   # the big airships' tiles (the boy's palette 0x48, the girl's 0x46 / 0x47)...
                                # (all three palettes: colour 15 black, used for nothing else there)
AIRSHIP_BLACK = 15              # ...its black


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    pic = rom.u32(PICTURES + 4 * TOWER)
    cols, rows = rom.u16(pic) + 1, rom.u16(pic + 2) + 1
    assert (cols, rows) == (7, 16), "picture %d: %d x %d" % (TOWER, cols, rows)

    def tile_px(n):                         # a sprite tile's pixels as built so far (new tiles too)
        a, b, at = rom._sprite_at(n)
        A, B = rom.sprites[a], rom.sprites[b]
        px = [[0] * 16 for _ in range(16)]
        for blk in range(4):
            bx, by = (8 if blk < 2 else 0), (0 if blk % 2 == 0 else 8)
            for y in range(8):
                o = at + blk * 16 + y * 2
                q = (A[o], A[o + 1], B[o], B[o + 1])
                for x in range(8):
                    px[by + y][bx + x] = sum(((q[k] >> x) & 1) << k for k in range(4))
        return px

    # the tower as a picture (112 x 256, screen x 96 on), the sprites' part of it: columns 1-6
    tower = [[0] * 16 * cols for _ in range(16 * rows)]
    for c in range(cols):
        for r in range(rows):
            for y, row in enumerate(tile_px(rom.u16(pic + 4 + 4 * (c * rows + r)))):
                tower[16 * r + y][16 * c:16 * c + 16] = row
    shown_from = TOWER_X + 16 * CHAINS[0][1]
    def tower_at(x, y):
        tx, ty = x - TOWER_X, y - TOWER_TOP
        if x < shown_from or not (0 <= tx < 16 * cols and 0 <= ty < 16 * rows):
            return 0
        return tower[ty][tx]

    # patch 140's window squares: (VRAM, open tile, open attr, shut tile, shut attr) each - found in the ROM
    entry = lambda a: [rom.u16(a + 2 * i) for i in range(5)]
    in_frame = lambda w: FRAME_SPRITE * 64 <= w < (FRAME_SPRITE + 9) * 64 and (w % 64) // 2 >= CURTAIN_ROW
    starts = [a for a in range(0x30600, len(rom.data) - 100, 2)
              if all(in_frame(entry(a + 10 * i)[0]) and entry(a + 10 * i)[4] == SHUT_PALETTE << 8 for i in range(10))
              and not (in_frame(entry(a - 10)[0]) and entry(a - 10)[4] == SHUT_PALETTE << 8)]
    assert len(starts) == 1, "patch 140's window table: %d found" % len(starts)
    a = starts[0]
    count = 0
    while in_frame(entry(a)[0]) and entry(a)[4] == SHUT_PALETTE << 8:
        vram, _, _, shut, _ = entry(a)
        k, r = (vram - FRAME_SPRITE * 64) // 64, ((vram % 64) // 2) - CURTAIN_ROW
        x0, y0 = FRAME_X + 16 * k, CURTAIN_REST_TOP + 16 * r
        px = tile_px(shut)
        new = [[(tower_at(x0 + x, y0 + y) or BLACK_73) if v == BLACK_73 else v for x, v in enumerate(row)]
               for y, row in enumerate(px)]
        tile = rom.add_sprite_tile(new, why="brick curtain, its window shut: the tower", share=True)
        rom.write(a + 6, tile.to_bytes(2, "big"), expect=shut.to_bytes(2, "big"),
                  why="the curtain's shut window: the tower (1P Plus)")
        a += 10
        count += 1
    assert count > 10

    # the big airship without its black: copies, and a table (by tile - 0xF00) of them (0: not one). Some of its
    # tiles are animated by the video chip (attribute bit 2 or 3: the tile number's low 2 or 3 bits run through
    # 4 or 8 frames - the propeller, 0xF00-0xF03), so each 8 tiles are copied as a group, to 8 free tiles in a row
    # starting at a multiple of 8, the copy keeping the tile's place in its group.
    def free_run(k):
        pool = set(rom.tile_pool)
        base = next(n for n in sorted(pool) if n % k == 0 and all(n + i in pool for i in range(k)))
        rom.tile_pool = [n for n in rom.tile_pool if not base <= n < base + k]
        return base
    swap = [0] * len(AIRSHIP)
    for g in range(AIRSHIP[0], AIRSHIP[-1] + 1, 8):
        tiles = [tile_px(g + i) for i in range(8)]
        if not any(v == AIRSHIP_BLACK for px in tiles for row in px for v in row):
            continue
        base = free_run(8)
        for i, px in enumerate(tiles):
            rom.put_sprite_tile(base + i, [[0 if v == AIRSHIP_BLACK else v for v in row] for row in px],
                                why="the big airship (CLEAR BONUS), its black see-through")
            swap[g + i - AIRSHIP[0]] = base + i
    swaps = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in swap) + "\n",
                           why="1P Plus: the big airship's see-through tiles")

    # one VRAM word: read (d0 = address -> d1) / write (d0 = address, d1 = value), interrupts off for it
    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    read = held("    move.w %d0,0x3C0000\n    nop\n    nop\n    move.w 0x3C0002,%d1\n")
    write = held("    move.w %d0,0x3C0000\n    move.w %d1,0x3C0002\n")
    put = lambda a, v: f"    move.w #0x{a:X},%d0\n    move.w #0x{v:X},%d1\n" + write

    # the tower: its tiles (each chain's columns, top to bottom) and its sprites' places
    words, places = [], ""
    for first, col, count in CHAINS:
        for c in range(col, col + count):
            for r in range(rows):
                a = pic + 4 + 4 * (c * rows + r)
                words += [rom.u16(a), rom.u16(a + 2)]
        for k in range(count):
            s = first + k
            places += put(0x8000 + s, 0x0FFF)
            places += put(0x8200 + s, (((496 - TOWER_TOP) & 0x1FF) << 7 | rows) if k == 0 else 0x40)
            places += put(0x8400 + s, ((TOWER_X + 16 * (col + k)) & 0x1FF) << 7)
    table = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n",
                           why="1P Plus: the CLEAR BONUS window's tower (picture 89, columns 1-6)")
    tiles = ""
    for i, (first, col, count) in enumerate(CHAINS):
        tiles += (f"    move.w #0x{first * 64:X},%d2\n"
                  f"    moveq #{count - 1},%d3\n"
                  f"1{i}: move.w %d2,%d0\n"
                  f"    moveq #{2 * rows - 1},%d4\n"
                  f"2{i}: move.w (%a0)+,%d1\n" + write +
                  "    addq.w #1,%d0\n"
                  f"    dbra %d4,2{i}b\n"
                  "    add.w #64,%d2\n"
                  f"    dbra %d3,1{i}b\n")

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(
        f"    tst.b 0x{PLUS:X}\n"                     # (not 1P Plus: straight on - as little time added as can be)
        "    bne.s 0f\n"
        f"    jmp 0x{prev:X}\n"
        f"0:  jsr 0x{prev:X}\n"
        "    movem.l %d0-%d4/%a0,-(%sp)\n"
        f"    cmp.b #{SUB},0x{P1_SUB:X}\n"
        "    bne.w 80f\n"
        f"    tst.b 0x{SHOWN:X}\n"                    # the count: the tower up (once)
        "    bne.w 30f\n"
        f"    move.b #1,0x{SHOWN:X}\n"
        f"    lea 0x{table:X},%a0\n" + tiles + places +
        f"30: move.w #0x{BOX * 64 + 2 * CHECK_ROW:X},%d0\n"     # the box's black see-through (when it's there)
        + read +
        f"    cmp.w #0x{BLACK:X},%d1\n"
        "    bne.w 90f\n"
        f"    move.w #0x{BOX * 64:X},%d2\n"
        f"    moveq #{BOX_COLUMNS - 1},%d3\n"
        f"4:  moveq #{BOX_ROWS - 1},%d4\n"
        "    move.w %d2,%d0\n"
        "5:\n" + read +
        f"    cmp.w #0x{BLACK:X},%d1\n"               # black: see-through
        "    bne.s 61f\n"
        f"    move.w #0x{CLEAR:X},%d1\n"
        "    bra.s 62f\n"
        f"61: sub.w #0x{AIRSHIP[0]:X},%d1\n"         # the airship's: its copy
        f"    cmp.w #{len(AIRSHIP)},%d1\n"
        "    bhs.s 6f\n"
        "    add.w %d1,%d1\n"
        f"    lea 0x{swaps:X},%a0\n"
        "    move.w (%a0,%d1.w),%d1\n"
        "    beq.s 6f\n"
        "62:\n" + write +
        "6:  addq.w #2,%d0\n"
        "    dbra %d4,5b\n"
        "    add.w #64,%d2\n"
        "    dbra %d3,4b\n"
        "    bra.w 90f\n"
        f"80: tst.b 0x{SHOWN:X}\n"                    # after it: the tower put away
        "    beq.w 90f\n"
        f"    clr.b 0x{SHOWN:X}\n"
        + "".join(put(0x8200 + first, 0) for first, _, _ in CHAINS) +
        "".join(f"    move.w #0x{s * 64:X},%d0\n"
                f"    move.w #0x{CLEAR:X},%d1\n"
                f"    moveq #{rows - 1},%d4\n"
                f"7{k}:\n" + write +
                "    addq.w #2,%d0\n"
                f"    dbra %d4,7{k}b\n" for k, s in enumerate(range(CHAINS[1][0], CHAINS[1][0] + CHAINS[1][2]))) +
        "90: movem.l (%sp)+,%d0-%d4/%a0\n"
        "99: rts\n",
        why="1P Plus: the CLEAR BONUS window's tower")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's game work: the CLEAR BONUS window (1P Plus)")
