NAME = "hard-drop-fix"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - a hard drop told apart from a normal landing (no second landing sound)"

# Patches 120 (the hard drop's landing sound) and 160 (the lock reset) took "+0x71 = 1 with this frame's speed
# +0x44 = 0x100" for a hard drop (what patch 100's Up sets). But floors whose normal fall speed is 0x100 have that
# too, on the last frame of every landed piece's wait: the landing sound played a second time as the piece locked
# (the user's save plus_double_sound), and the lock reset could be skipped on such a frame.
# A hard drop goes from falling (+0x71 = 0) straight to locking (1) within one frame; the wait counting down never
# does. So: patch 120's step now also asks that +0x71 was 0 before the frame's move (replaced here, the same
# sounds), and patch 160 tells a hard drop by +0x71 = 1 alone (one frame of the count lost to it - nothing).
MOVE_STEP = 0x2EA0              # jsr <patch 120's step> ; nop  (120's step starts: jsr <patch 100's hook>)
LAND_SOUND = 0x18
SPEED_SOUNDS = 0x3018
SOUND_COMMAND, QUEUE_SOUND = 0x10054C, 0x8BD2
PLUS, USER_MODE, P1_AREA = 0x10C036, 0x10FDAF, 0x100600
# patch 160's hard drop test: cmp.w #0x100,68(a6) ; beq.w -> cmp.b #1,113(a6) ; beq.w
OLD_TEST = bytes.fromhex("0C6E01000044" "6700")
NEW_TEST = bytes.fromhex("0C2E00010071" "6700")


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    assert rom.u16(MOVE_STEP) == 0x4EB9
    step120 = rom.u32(MOVE_STEP + 2)
    assert rom.u16(step120) == 0x4EB9, "patch 120's step not found"
    step100 = rom.u32(step120 + 2)
    step = rom.place_code(
        "    subq.l #2,%sp\n"
        "    move.b 113(%a6),(%sp)\n"             # +0x71 before the move
        f"    jsr 0x{step100:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        f"    cmpa.l #0x{P1_AREA:X},%a6\n"
        "    bne.s 9f\n"
        f"    cmp.b #2,0x{USER_MODE:X}\n"
        "    bne.s 9f\n"
        "    tst.b (%sp)\n"                       # it was falling...
        "    bne.s 9f\n"
        "    cmp.b #1,113(%a6)\n"                 # ...and locks now: a hard drop this frame
        "    bne.s 9f\n"
        "    cmp.w #0x100,68(%a6)\n"
        "    bne.s 9f\n"
        "    movem.l %d0-%d1/%a0,-(%sp)\n"
        f"    move.b #0x{LAND_SOUND:X},0x{SOUND_COMMAND:X}\n"   # the landing sounds, as 0x2F4E-0x2F7A
        f"    jsr 0x{QUEUE_SOUND:X}\n"
        "    moveq #0,%d1\n"
        "    move.b 66(%a6),%d1\n"
        "    lsr.b #4,%d1\n"
        "    cmp.w #3,%d1\n"
        "    blo.s 1f\n"
        "    moveq #2,%d1\n"
        f"1:  lea 0x{SPEED_SOUNDS:X},%a0\n"
        f"    move.b (%a0,%d1.w),0x{SOUND_COMMAND:X}\n"
        f"    jsr 0x{QUEUE_SOUND:X}\n"
        "    movem.l (%sp)+,%d0-%d1/%a0\n"
        "9:  addq.l #2,%sp\n"
        "    rts\n",
        why="1P Plus: the hard drop's landing sounds (only on a real hard drop)")
    rom.write(MOVE_STEP, jsr(step), expect=jsr(step120), why="falling piece: hard drop sound, fixed")

    # patch 160's test, in its placed code
    found = [a for a in range(0x30600, len(rom.data) - len(OLD_TEST), 2) if rom.data[a:a + len(OLD_TEST)] == OLD_TEST]
    assert len(found) == 1, "patch 160's hard drop test: %d found" % len(found)
    rom.write(found[0], NEW_TEST, expect=OLD_TEST, why="lock reset: a hard drop told by +0x71 = 1")
