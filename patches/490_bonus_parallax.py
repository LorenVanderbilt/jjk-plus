NAME = "bonus-parallax"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the tower behind the CLEAR BONUS window drifts down as the ship rises"

# The user (2026-11-22): a parallax touch - while the big airship / balloon rises through the CLEAR BONUS window,
# the tower behind it (patch 300's, picture 89 on sprites 0x01E-0x021 / 0x02E-0x02F) moves down too, more slowly,
# as if we were rising with it. The ship (the window's box, sprites 0x032 on) rises 1 px a frame from y START_Y for
# the whole count (P1 sub-mode 15); while the window is open the tower moves 1 px each EVERY px the ship rises - an even
# rhythm (the user saw a ratio's uneven 3-3-4 steps as jerky).
# Sooner and longer (the user, 2026-11-22): the game keeps the window shut (still) until ~17 frames after the curtain
# has stopped, and shuts it ~8 frames before the count ends; here it opens as soon as the tower is up (the ship still
# below the window) and shuts at SHUT_Y, the tower moving from the ship's first frame (START_Y). Done by setting the
# game's own (hidden) stone frame's window square, which patch 140's curtain follows, every frame of the count.
# The window shut: the curtain paints the tower into its window squares while the window is shut (patch 300, at
# the tower's resting place). Once the tower has reached its final place, patch 140's copy of the window squares
# reads a second table instead, with copies painted at that place - drawn right the first time (repainting them
# after the curtain had drawn them flashed the old picture for a frame); it's used until the curtain has gone.
EVERY = 3                       # ship px for each tower px (2: faster, 4: slower; the tower can come down 96 px)
START_Y = 223                   # the ship's box (screen y of its top) on its first frame (measured: it rises 1 px a
                                # frame to 23, the count's last frame; the game opens the window at 208, shuts it at 31)
SHUT_Y = 24                     # here the window shuts at this ship y, the count's last frame but one (the user: "a
                                # little longer" - the game's own shut left it still for ~8 frames); the tower stops
                                # there, so it's where the shut window's squares show it. The next floor is put in
                                # place after the count (sub-mode 8), behind the shut window.
STONE_WINDOW = (0x12D + 3) * 64 + 2 * 23   # patch 140's: the stone chain's window square it follows
WINDOW_OPEN, WINDOW_SHUT = 0x00FF, 0x09FF  # the game's: see-through, black
SUB, AFTER = 15, 25             # P1 sub-modes: the count, the curtain going away
FRAME_WORK = 0x126A             # jsr <an earlier patch's> (the main loop: the frame's game work)
P1_SUB = 0x10066C
PLUS = 0x10C036
SHOWN = 0x10C061                # patch 300's: 1 while its tower is up
SETTLED = 0x10C096              # spare RAM: 1 once the tower has reached its final place (until the curtain's gone)
BOX = 0x032                     # the window's box (the ship on its top)
TOWER_HEADS = (0x01E, 0x02E)    # patch 300's tower chains
TOWER = 89                      # the CONTINUE scene's tower (7 x 16 tiles, palette 0x60)
TOWER_X, TOWER_TOP = 96, 0      # patch 300's place for it
FIRST_COLUMN = 1                # patch 300 shows its columns 1-6
PICTURES = 0x1BB0A
FRAME_SPRITE, FRAME_X = 0x159, 92   # patch 130 / 140's frame (the curtain in its rows 14-31)
CURTAIN_ROW, CURTAIN_REST_TOP = 14, -32
SHUT_PALETTE, BLACK_73 = 0x73, 14   # patch 140's shut squares: palette 0x73, its black


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    final = (START_Y - SHUT_Y) // EVERY
    pic = rom.u32(PICTURES + 4 * TOWER)
    cols, rows = rom.u16(pic) + 1, rom.u16(pic + 2) + 1
    assert (cols, rows) == (7, 16)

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

    tower = [[0] * 16 * cols for _ in range(16 * rows)]
    for c in range(cols):
        for r in range(rows):
            for y, row in enumerate(tile_px(rom.u16(pic + 4 + 4 * (c * rows + r)))):
                tower[16 * r + y][16 * c:16 * c + 16] = row

    def tower_at(x, y, down):
        tx, ty = x - TOWER_X, y - TOWER_TOP - down
        if x < TOWER_X + 16 * FIRST_COLUMN or not (0 <= tx < 16 * cols and 0 <= ty < 16 * rows):
            return 0
        return tower[ty][tx]

    # patch 140's window table (VRAM, open tile, open attr, shut tile, shut attr) - its shut tiles now patch 300's
    entry = lambda a: [rom.u16(a + 2 * i) for i in range(5)]
    in_frame = lambda w: FRAME_SPRITE * 64 <= w < (FRAME_SPRITE + 9) * 64 and (w % 64) // 2 >= CURTAIN_ROW
    starts = [a for a in range(0x30600, len(rom.data) - 100, 2)
              if all(in_frame(entry(a + 10 * i)[0]) and entry(a + 10 * i)[4] == SHUT_PALETTE << 8 for i in range(10))
              and not (in_frame(entry(a - 10)[0]) and entry(a - 10)[4] == SHUT_PALETTE << 8)]
    assert len(starts) == 1, "patch 140's window table: %d found" % len(starts)
    a, swaps, top = starts[0], [], 999
    window_table = starts[0]
    alt = []
    while in_frame(entry(a)[0]) and entry(a)[4] == SHUT_PALETTE << 8:
        vram, opened, _, shut, _ = entry(a)
        k, r = (vram - FRAME_SPRITE * 64) // 64, ((vram % 64) // 2) - CURTAIN_ROW
        x0, y0 = FRAME_X + 16 * k, CURTAIN_REST_TOP + 16 * r
        open_px, shut_px = tile_px(opened), tile_px(shut)
        # the window's pixels: see-through when open; elsewhere the shut square is the open one
        assert all(o == s for ro, rs in zip(open_px, shut_px) for o, s in zip(ro, rs) if o), "window square differs"
        if any(o == 0 for row in open_px for o in row):
            top = min(top, y0 + min(y for y, row in enumerate(open_px) if 0 in row))
        new = [[o if o else (tower_at(x0 + x, y0 + y, final) or BLACK_73) for x, o in enumerate(row)]
               for y, row in enumerate(open_px)]
        if new != shut_px:
            tile = rom.add_sprite_tile(new, why="CLEAR BONUS: the shut window, the tower at its final place", share=True)
            swaps += [vram, shut, tile]
            alt += [vram, opened, entry(a)[2], tile, entry(a)[4]]
        else:
            alt += entry(a)
        a += 10
    assert swaps
    assert final <= top, "EVERY too small: the tower would come down %d px, the window's top is at y %d" % (final, top)
    print("    bonus parallax: the tower comes down %d px (the window's top at y %d), %d shut squares" %
          (final, top, len(swaps) // 3))

    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    read = held("    move.w %d0,0x3C0000\n    nop\n    nop\n    move.w 0x3C0002,%d1\n")
    write = held("    move.w %d0,0x3C0000\n    move.w %d1,0x3C0002\n")
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(f"""
    tst.b 0x{PLUS:X}
    bne.s 0f
    jmp 0x{prev:X}
0:  jsr 0x{prev:X}
    movem.l %d0-%d3/%a0,-(%sp)
    move.b 0x{P1_SUB:X},%d3
    cmp.b #{SUB},%d3
    beq.s 1f
    cmp.b #{AFTER},%d3
    bne.w 80f
    bra.w 90f                          | (the curtain going away: SETTLED kept)
1:  tst.b 0x{SHOWN:X}                  | the count, the tower up: its place by the ship's
    beq.w 90f
    move.w #0x{0x8200 + BOX:X},%d0
""" + read + f"""
    move.w #{START_Y},%d2               | (no box yet: at the start)
    move.w %d1,%d0
    and.w #63,%d0
    beq.s 20f
    lsr.w #7,%d1
    move.w #496,%d2
    sub.w %d1,%d2
    and.w #0x1FF,%d2                   | the box's top (screen y)
20: move.w %d2,-(%sp)                  | the window: open until the ship is at SHUT_Y, then shut
    move.w #0x{WINDOW_OPEN:X},%d3
    cmp.w #{SHUT_Y},%d2
    bhi.s 23f
    move.w #0x{WINDOW_SHUT:X},%d3
23: move.w #0x{STONE_WINDOW:X},%d0
""" + read + f"""
    cmp.w %d3,%d1
    beq.s 22f
    move.w %d3,%d1
""" + write + f"""
22: move.w (%sp)+,%d2
21: neg.w %d2
    add.w #{START_Y},%d2               | risen
    bpl.s 11f
    moveq #0,%d2
11: cmp.w #{START_Y - SHUT_Y},%d2
    bls.s 12f
    move.w #{START_Y - SHUT_Y},%d2
12: divu #{EVERY},%d2                   | the tower's drop
    and.l #0xFFFF,%d2
2:  cmp.w #{final - 1},%d2
    blt.s 3f
    move.b #1,0x{SETTLED:X}
3:  move.w #{496 - TOWER_TOP},%d1
    sub.w %d2,%d1
    and.w #0x1FF,%d1
    lsl.w #7,%d1
    or.w #{rows},%d1
""" + "".join(f"    move.w #0x{0x8200 + h:X},%d0\n" + write for h in TOWER_HEADS) + f"""
    bra.s 90f
80: clr.b 0x{SETTLED:X}
90: movem.l (%sp)+,%d0-%d3/%a0
    rts
""", why="1P Plus: the CLEAR BONUS window's tower drifts down as the ship rises")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's game work: the bonus window's parallax (1P Plus)")
    # patch 140's window copy: lea <its table>,a0 -> jsr here (the same 6 bytes): its table, or the settled one
    lea = bytes.fromhex("41F9") + window_table.to_bytes(4, "big")
    found = [i for i in range(0x30600, len(rom.data) - 6, 2) if rom.data[i:i + 6] == lea]
    assert len(found) == 1, "patch 140's lea of its window table: %d found" % len(found)
    pick = rom.place_code(f"""
    lea 0x{window_table:X},%a0
    tst.b 0x{SETTLED:X}
    beq.s 1f
    lea settled,%a0
1:  rts
    .even
settled: .word {", ".join("0x%04X" % w for w in alt)}
""", why="1P Plus curtain: its window squares - at the tower's final place once it's settled")
    rom.write(found[0], jsr(pick), expect=lea, why="1P Plus curtain: the window table, settled or not")
