NAME = "hard-drop-sound"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS's hard drop makes the landing sound"

# A piece landing normally makes two sounds as it first touches (0x2F48): 0x18, then one by the floor's speed
# (table 0x3018, by +0x42 / 16, at most 2). Patch 100's hard drop (Up) locks the piece at once, skipping that moment,
# so it landed silently; now it makes the same two sounds.
# How: patch 100's falling-piece hook (at 0x2EA0) runs as before; afterwards, a hard drop done this frame (lock
# delay +0x71 = 1 with this frame's speed +0x44 = 0x100 - what patch 100 sets) gets the sounds.
MOVE_STEP = 0x2EA0              # jsr <patch 100's falling-piece hook> ; nop
LAND_SOUND = 0x18
SPEED_SOUNDS = 0x3018
SOUND_COMMAND, QUEUE_SOUND = 0x10054C, 0x8BD2
PLUS, USER_MODE, P1_AREA = 0x10C036, 0x10FDAF, 0x100600


def apply(rom):
    assert rom.u16(MOVE_STEP) == 0x4EB9, "patch 100's hook not found"
    step100 = rom.u32(MOVE_STEP + 2)
    step = rom.place_code(
        "    jsr 0x%X\n"
        "    tst.b 0x%X\n"
        "    beq.s 9f\n"
        "    cmpa.l #0x%X,%%a6\n"
        "    bne.s 9f\n"
        "    cmp.b #2,0x%X\n"
        "    bne.s 9f\n"
        "    cmp.b #1,113(%%a6)\n"             # a hard drop this frame?
        "    bne.s 9f\n"
        "    cmp.w #0x100,68(%%a6)\n"
        "    bne.s 9f\n"
        "    movem.l %%d0-%%d1/%%a0,-(%%sp)\n"
        "    move.b #0x%X,0x%X\n"              # the landing sounds, as 0x2F4E-0x2F7A
        "    jsr 0x%X\n"
        "    moveq #0,%%d1\n"
        "    move.b 66(%%a6),%%d1\n"
        "    lsr.b #4,%%d1\n"
        "    cmp.w #3,%%d1\n"
        "    blo.s 1f\n"
        "    moveq #2,%%d1\n"
        "1:  lea 0x%X,%%a0\n"
        "    move.b (%%a0,%%d1.w),0x%X\n"
        "    jsr 0x%X\n"
        "    movem.l (%%sp)+,%%d0-%%d1/%%a0\n"
        "9:  rts\n" % (step100, PLUS, P1_AREA, USER_MODE, LAND_SOUND, SOUND_COMMAND, QUEUE_SOUND, SPEED_SOUNDS,
                       SOUND_COMMAND, QUEUE_SOUND),
        why="1P Plus: the hard drop's landing sounds")
    rom.write(MOVE_STEP, bytes.fromhex("4EB9") + step.to_bytes(4, "big"),
              expect=bytes.fromhex("4EB9") + step100.to_bytes(4, "big"), why="falling piece: hard drop sound")
