NAME = "aes-title-first"
DESCRIPTION = "boot to the title with a blinking PRESS START; the story plays if nothing is pressed"

# How long the title stays up on the AES before the next screen, in frames (60 = 1 second). The original: 128.
TITLE_FRAMES = 600
# PRESS START blinks: on for this many frames, off for as many (a power of two: 16, 32, 64).
BLINK_FRAMES = 32
# Where PRESS START goes: fix-layer row (0 top - 27 bottom) and first column. The title's TM mark is on row 23 and
# the copyright line on row 27; 11 letters from column 14 are centred like the copyright line.
TEXT_ROW, TEXT_COLUMN = 25, 14

# The attract loop is a state machine (step byte 240(a6) = 0x1006F0, jump table 0x7018). Originally:
#   AES:  0 palettes -> 1, 2 story -> 3 title (Joy Joy Kid logo steps 4-8 / Puzzled 18-19) -> 9 title shown
#         (128 frames) -> 14-16 high scores -> 0
#   MVS:  0 palettes -> 3 title -> 9 -> 10-11 gameplay demo -> ...           (already title first - unchanged)
# On the AES this patch makes it
#   0 palettes -> title (blinking PRESS START, TITLE_FRAMES) -> 0 palettes -> story -> title -> high scores -> 0 ...
# i.e. title, story, title, high scores, title, story ... Two flags in spare RAM decide where step 0 and the end of
# the title go. Start works on every screen as before (the game starts from any attract step).
STEP0_AES_BRANCH = 0x70AC   # tst.b 0x10FD82 ; beq.w 0x70D2 (AES: rts, step 1 = story) ; jsr 0x76DE (MVS: title)
TITLE_TIMER_SET = 0x7598    # move.w #128,232(a6)  - the Joy Joy Kid title's wait (step 8 -> 9)
TITLE_WAIT = 0x75AA         # step 9: tst.w 232(a6) ; bne.w 0x75D4 (rts)
TITLE_NEXT_AES = 0x75C0     # move.b #14,240(a6)   - AES: after the title, the high scores
START_TITLE = 0x76DE        # the MVS path: attract music (0x43), then the title's messages
SYSTEM_MODE = 0x10FD82      # BIOS: 0 on the AES (the patches' checks: 0 on both since patch 590)
FRAME_COUNTER = 0x100545
STORY_NEXT = 0x10C000       # spare RAM (never used by the game): 1 = step 0 goes to the story
STORY_DONE = 0x10C001       # spare RAM: 1 = the story was the last screen before this title
# PRESS START in the copyright line's small 8x8 font (palette 0): letter n of the alphabet = tile 0xA00 + n,
# space = 0x420; 0xFF = blank.
TEXT = "PRESS START"


def font_tile(ch):
    return 0x0420 if ch == " " else 0x0A00 + ord(ch) - ord("A")


def apply(rom):
    assert BLINK_FRAMES in (8, 16, 32, 64, 128)
    step0 = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.s mvs\n"
        "    tst.b 0x%X\n"
        "    beq.s title\n"
        "    clr.b 0x%X\n"                 # AES, story next: step 1 (already set) = the story
        "    move.b #1,0x%X\n"
        "    rts\n"
        "title:\n"
        "    clr.b 0x%X\n"
        "    jsr 0x%X\n"                   # attract music + title messages, as the MVS does
        "    move.b #3,240(%%a6)\n"        # the title
        "    rts\n"
        "mvs:\n"
        "    jmp 0x%X\n" % (SYSTEM_MODE, STORY_NEXT, STORY_NEXT, STORY_DONE, STORY_DONE, START_TITLE,
                           STEP0_AES_BRANCH + 10),
        why="attract step 0 (AES): go to the title, or to the story when the title asked for it")
    rom.write(STEP0_AES_BRANCH, bytes.fromhex("4EF9") + step0.to_bytes(4, "big") + bytes.fromhex("4E714E71"),
              expect=bytes.fromhex("4A390010FD82" "6700001E"), why="attract step 0: where to go next")

    timer = rom.place_code(
        "    move.w #128,232(%%a6)\n"
        "    tst.b 0x%X\n"
        "    bne.s 1f\n"
        "    move.w #%d,232(%%a6)\n"       # AES: a longer title
        "1:  rts\n" % (SYSTEM_MODE, TITLE_FRAMES),
        why="title wait: TITLE_FRAMES on the AES (MVS: 128 frames as before)")
    rom.write(TITLE_TIMER_SET, bytes.fromhex("4EB9") + timer.to_bytes(4, "big"),
              expect=bytes.fromhex("3D7C008000E8"), why="title wait length")

    on = "".join("    move.w #0x%04X,2(%%a0)\n" % font_tile(c) for c in TEXT)
    off = "".join("    move.w #0x00FF,2(%a0)\n" for c in TEXT)    # (pasted in with %s: a single %)
    wait = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.w 3f\n"
        "    move.l %%a0,-(%%sp)\n"
        "    lea 0x3C0000,%%a0\n"
        "    move.w #32,4(%%a0)\n"         # VRAM step 32 = the next fix column, same row
        "    move.w #0x%X,(%%a0)\n"
        "    btst #%d,0x%X\n"
        "    bne.s 1f\n"
        "%s"
        "    bra.s 2f\n"
        "1:\n"
        "%s"
        "2:  move.l (%%sp)+,%%a0\n"
        "3:  tst.w 232(%%a6)\n"            # the original wait
        "    bne.s 4f\n"
        "    jmp 0x%X\n"                   # timer done: on to the next screen
        "4:  rts\n" % (SYSTEM_MODE, 0x7000 + TEXT_COLUMN * 32 + TEXT_ROW, BLINK_FRAMES.bit_length() - 1,
                       FRAME_COUNTER, on, off, TITLE_WAIT + 8),
        why="title (AES): blinking PRESS START while it waits")
    rom.write(TITLE_WAIT, bytes.fromhex("4EF9") + wait.to_bytes(4, "big") + bytes.fromhex("4E71"),
              expect=bytes.fromhex("4A6E00E866000024"), why="title wait: also blinks PRESS START (AES)")

    after = rom.place_code(
        "    tst.b 0x%X\n"
        "    beq.s 1f\n"
        "    clr.b 0x%X\n"                 # the story was just shown: the high scores
        "    move.b #14,240(%%a6)\n"
        "    rts\n"
        "1:  move.b #1,0x%X\n"             # otherwise: palettes again (step 0), then the story
        "    clr.b 240(%%a6)\n"
        "    rts\n" % (STORY_DONE, STORY_DONE, STORY_NEXT),
        why="after the title (AES): the story, or the high scores if the story was just shown")
    rom.write(TITLE_NEXT_AES, bytes.fromhex("4EB9") + after.to_bytes(4, "big"),
              expect=bytes.fromhex("1D7C000E00F0"), why="after the title (AES): story or high scores")
