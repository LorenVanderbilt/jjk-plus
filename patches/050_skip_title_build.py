NAME = "skip-title-build"
DESCRIPTION = "Home console (AES): a button during the Joy Joy Kid logo build-up cuts straight to the finished title"

# The Joy Joy Kid logo is built over attract steps 4-8 (~4.5 s): four objects (0x10E000-0x10E180) fly the letters
# in, and at the end of step 8 the game itself puts the finished title up: with its timer 232(a6) at 1 it hides
# the four objects (height 0, sent to the sprites by that frame's vblank), at 0 it switches them off and draws the
# whole logo as one fixed sprite block with its final palettes (0x2F93E), the TM and the copyright, then step 9.
# So the cut is: on a press, jump to step 8 with 3 frames left on its timer (which the attract dispatcher counts
# down before the step runs, so the step sees 2 - past the white flash at 3) and let the game finish it. A cold
# cut for now (no flash, no sound).
# Buttons: A, B, C or D of either player (new presses), or Start - which reaches the game as patch 040's "open the
# menu when the title is up" note (PENDING), so Start both skips the build-up and opens the menu.
ATTRACT = 0x6F98                # jsr <patch 040's attract dispatcher hook>
ATTRACT_STEP = 0x1006F0         # 240(a6) of the attract area 0x100600
TIMER = 232                     # 232(a6): the attract steps' frame timer
SYSTEM_MODE = 0x10FD82
TOP_MODE = 0x100546
P1_NEW, P2_NEW = 0x10FD97, 0x10FD9D
PENDING = 0x10C004              # patch 040: open the menu once the title is up (set by Start)
CUT_TIMER = 3


def apply(rom):
    assert rom.u16(ATTRACT) == 0x4EB9, "patch 040's attract hook not found"
    hook040 = rom.u32(ATTRACT + 2)
    skip = rom.place_code(
        "    jsr 0x%X\n"                   # patch 040's hook (it also sets a6 = 0x100600)
        "    tst.b 0x%X\n"
        "    bne.s 9f\n"                   # MVS: as before
        "    tst.b 0x%X\n"
        "    bne.s 9f\n"                   # attract only
        "    cmp.b #4,240(%%a6)\n"         # the build-up: steps 4-8
        "    blo.s 9f\n"
        "    cmp.b #8,240(%%a6)\n"
        "    bhi.s 9f\n"
        "    blo.s 1f\n"
        "    cmp.w #%d,%d(%%a6)\n"         # step 8 already this close to the end: nothing to do
        "    bls.s 9f\n"
        "1:  move.b 0x%X,%%d0\n"
        "    or.b 0x%X,%%d0\n"
        "    and.b #0xF0,%%d0\n"           # A B C D
        "    bne.s 2f\n"
        "    tst.b 0x%X\n"                 # or Start (patch 040's note)
        "    beq.s 9f\n"
        "2:  move.b #8,240(%%a6)\n"
        "    move.w #%d,%d(%%a6)\n"
        "9:  rts\n" % (hook040, SYSTEM_MODE, TOP_MODE, CUT_TIMER, TIMER, P1_NEW, P2_NEW, PENDING, CUT_TIMER, TIMER),
        why="attract (AES): a button during the logo build-up jumps to its last frames - the finished title")
    rom.write(ATTRACT, bytes.fromhex("4EB9") + skip.to_bytes(4, "big"),
              expect=bytes.fromhex("4EB9") + hook040.to_bytes(4, "big"), why="attract dispatcher: skip the build-up")
