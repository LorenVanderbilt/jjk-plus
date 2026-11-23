NAME = "piece-shadows"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - a soft drop shadow under the NEXT, queue and HOLD pieces"

# The user (2026-11-22, mock-up "B"): the pieces in the NEXT and HOLD boxes get a slight drop shadow - 2 px down and
# right, the panel's brown darkened. Each piece's sprites are copied every frame (main loop) to sprites drawn just
# before them, 2 px down and right: the same tiles with SHADOW_PALETTE, whose 15 colours are all the shadow colour -
# so any piece, style or size becomes a flat silhouette. The shadow sprites were never shown in any capture (and come
# after the panels' art, before the pieces). Hidden when its piece is (its first sprite 0 tall), outside a floor
# (P1 sub-modes 8-12: READY and play - in the scenes the game uses NEXT's sprites for the kid, who got a shadow too)
# and outside 1 PLAYER PLUS.
FLOOR_SUBS = (8, 12)
P1_SUB = 0x10066C
OFFSET = 2                      # px down and right
SHADOW = (65, 52, 47)           # the panel's brown (109, 86, 79) x 0.6
SHADOW_PALETTE = 0xF4           # (0xBB-0xFF never used by the game; 0xF0-0xF3 by patches 190 / 260 / 340 / 510)
# (the piece's first sprite, its shadow's first sprite, sprites, rows)
PIECES = [(0x076, 0x06E, 4, 4),   # NEXT (object 1's chain)
          (0x174, 0x072, 4, 4),   # HOLD (patch 100)
          (0x178, 0x058, 2, 1),   # the queue's two small pieces (patch 250)
          (0x17A, 0x05C, 2, 1)]
PLUS = 0x10C036
SYSTEM_MODE = 0x10FD82
SHOWN = 0x10CE00                # spare RAM (0x10C900-0x10CFFF block, past patch 510's saves, to 0x10CD06): 1 while a shadow may be up
FRAME_WORK = 0x126A
LIST = 0x136A


def apply(rom):
    from png_tiles import rgb_to_neo
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    colour = rgb_to_neo(SHADOW)
    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    read = lambda a: held(f"    move.w {a},(%a4)\n    nop\n    nop\n    move.w 2(%a4),%d1\n")
    put = lambda a, v: held(f"    move.w {a},(%a4)\n    move.w {v},2(%a4)\n")

    body = ""
    for i, (src, dst, n, rows) in enumerate(PIECES):
        body += read(f"#0x{0x8200 + src:X}") + f"""
    tst.b %d3
    beq.w 8{i}f
    move.w %d1,%d0
    and.w #63,%d0
    beq.w 8{i}f
    move.w %d1,%d2                     | piece {i}: up - its shadow's place, 2 px down (y counts up)
    sub.w #{OFFSET << 7},%d2
"""
        for k in range(n):
            for r in range(rows):
                body += read(f"#0x{(src + k) * 64 + 2 * r:X}") + put(f"#0x{(dst + k) * 64 + 2 * r:X}", "%d1")
                body += read(f"#0x{(src + k) * 64 + 2 * r + 1:X}") + f"""
    and.w #0x00FF,%d1
    or.w #0x{SHADOW_PALETTE << 8:X},%d1
""" + put(f"#0x{(dst + k) * 64 + 2 * r + 1:X}", "%d1")
            body += read(f"#0x{0x8000 + src + k:X}") + put(f"#0x{0x8000 + dst + k:X}", "%d1")
            if k:
                body += put(f"#0x{0x8200 + dst + k:X}", "#0x40")
        body += read(f"#0x{0x8400 + src:X}") + f"""
    add.w #{OFFSET << 7},%d1
""" + put(f"#0x{0x8400 + dst:X}", "%d1") + put(f"#0x{0x8200 + dst:X}", "%d2") + f"""
    move.b #1,0x{SHOWN:X}
    bra.w 9{i}f
8{i}:""" + put(f"#0x{0x8200 + dst:X}", "#0") + f"""
9{i}:
"""

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    work = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    tst.b 0x{PLUS:X}                   | (outside 1P Plus: once, the shadows hidden)
    bne.s 1f
    tst.b 0x{SHOWN:X}
    beq.w 99f
    clr.b 0x{SHOWN:X}
1:  movem.l %d0-%d3/%a4,-(%sp)
    lea 0x3C0000,%a4
    moveq #0,%d3                       | (d3: 1 in a floor of 1P Plus - shadows shown)
    tst.b 0x{PLUS:X}
    beq.s 2f
    cmp.b #{FLOOR_SUBS[0]},0x{P1_SUB:X}
    blo.s 2f
    cmp.b #{FLOOR_SUBS[1]},0x{P1_SUB:X}
    bhi.s 2f
    moveq #1,%d3
2:""" + body + f"""
    movem.l (%sp)+,%d0-%d3/%a4
99: rts
""", why="1P Plus: the NEXT / queue / HOLD pieces' shadows (main loop)")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: the pieces' shadows (1P Plus)")

    # the shadow palette, written in the vblank (palette writes during the picture show on real hardware) when it's
    # not there (the game loads every palette from the ROM, where 0xF4 is all 0)
    first = 0x400000 + SHADOW_PALETTE * 32 + 2
    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
    tst.b 0x{SHOWN:X}
    beq.s 9f
    cmp.w #0x{colour:X},0x{first:X}
    beq.s 9f
    move.l %a0,-(%sp)
    lea 0x{first:X},%a0
""" + "".join(f"    move.w #0x{colour:X},(%a0)+\n" for _ in range(15)) + """
    move.l (%sp)+,%a0
9:  rts
""", why="1P Plus: the pieces' shadow colour (vblank)")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: the pieces' shadow colour (1P Plus)")
