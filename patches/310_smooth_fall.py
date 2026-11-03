NAME = "smooth-fall"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the falling piece drawn at its exact height (smoother falling)"

# The user (2026-11-03): are the blocks falling as smoothly as they can? The game keeps the falling piece's height
# in 1/256ths of a pixel (P1 +0x3E whole pixels, +0x74 the fraction; it falls +0x44 a frame - 0x80 early on, half
# a pixel) but draws whole pixels only, so slowly it moves on every other frame; and in 1 PLAYER PLUS a game pixel
# is 1.25 on the screen (patch 130: y x 10 / 8, rounded down), so its steps there go 1, 1, 1, 2. Here the piece is
# drawn from its exact height: (y + fraction) x 10 / 8, rounded down - a pixel at a time, on most frames. Only while
# it falls freely (state 2, not touching down: +0x71 = 0), so it never sinks into the blocks; the game's own falling,
# landing and timing are as they were. Live switch (tools/probes/smooth_fall.lua): SMOOTH_OFF.
RUNNER_Y = 0x154E               # jsr <patch 170's runner y hook> (an object's y: the last word written for it)
PLUS = 0x10C036
PIECE_RECORD = 0x10E000         # object 0: P1's falling piece
P1_Y, P1_FRACTION = 0x10063E, 0x100674
P1_STATE, P1_GROUNDED = 0x10066D, 0x100671
FALLING = 2
CELL = 10                       # patch 130's: screen pixels a block (8 game pixels)
SMOOTH_OFF = 0x10C062           # spare RAM: 1 = drawn as before (the probe's switch)


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    assert rom.u16(RUNNER_Y) == 0x4EB9
    prev = rom.u32(RUNNER_Y + 2)
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    cmpa.l #0x{PIECE_RECORD:X},%a5\n"
        "    bne.s 9f\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        f"    cmp.b #{FALLING},0x{P1_STATE:X}\n"
        "    bne.s 9f\n"
        f"    tst.b 0x{P1_GROUNDED:X}\n"
        "    bne.s 9f\n"
        f"    tst.b 0x{SMOOTH_OFF:X}\n"
        "    bne.s 9f\n"
        "    movem.l %d0-%d2,-(%sp)\n"
        "    moveq #0,%d0\n"                        # d0: (y x 256 + fraction) x 10 / 2048 - y x 10 / 8 (0 or 1)
        f"    move.w 0x{P1_Y:X},%d0\n"
        "    move.l %d0,%d2\n"
        f"    mulu.w #{CELL},%d2\n"
        "    lsr.l #3,%d2\n"
        f"    mulu.w #{CELL * 256},%d0\n"
        "    moveq #0,%d1\n"
        f"    move.b 0x{P1_FRACTION:X},%d1\n"
        f"    mulu.w #{CELL},%d1\n"
        "    add.l %d1,%d0\n"
        "    moveq #11,%d1\n"
        "    lsr.l %d1,%d0\n"
        "    sub.l %d2,%d0\n"
        "    beq.s 8f\n"
        "    move.w (%a5),%d1\n"                    # its SCB3, as just written: that much lower
        "    add.w #0x8201,%d1\n"
        "    move.w %d1,(%a4)\n"
        "    nop\n"
        "    nop\n"
        "    move.w 2(%a4),%d2\n"
        "    lsl.w #7,%d0\n"
        "    sub.w %d0,%d2\n"
        "    move.w %d1,(%a4)\n"
        "    move.w %d2,2(%a4)\n"
        "8:  movem.l (%sp)+,%d0-%d2\n"
        "9:  rts\n",
        why="1P Plus: the falling piece at its exact height")
    rom.write(RUNNER_Y, jsr(code), expect=jsr(prev), why="object y: the falling piece's exact height (1P Plus)")
