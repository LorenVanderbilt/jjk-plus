NAME = "ending-credits"
DESCRIPTION = "Home console (AES): the ending's credits - a PLUS VERSION page; 1P Plus: the credits' black stops at the well's edge"

# The user (2026-11-22):
#  * "Add me to the credits as Plus Version: Loren Vanderbilt III" - one more page after SPECIAL THANKS, on the AES
#    (both games). The credits (P1 sub-mode 26): text messages 103-114 (the table 0x2A5DE; each page twice - P1's
#    palettes D / C, P2's F / E), drawn by the ending's steps (table 0x90A4) - each black break shows two pages, one per
#    256-frame cycle of the timer (P1 +0x100) that fades their palettes in and out (0x953A); the message number is
#    +0x104, 2 on each time. The last break's second step (0x9584, the step table's 15th entry) here runs one more
#    cycle after SPECIAL THANKS with PAGE (its rows blanked first). The name is 20 letters, wider than the window
#    (1 PLAYER PLUS: 16 columns, the original's: 12), so it takes two lines there (three in the original's).
#  * 1 PLAYER PLUS: the credits' black (patch 500: 9 sprites of 16 px from x 92) ran 8 px past the well (x 227)
#    into the right panel - its last sprite is drawn 8 px wide (horizontal shrink).
HEADING = "PLUS VERSION"
NAME_LINES = {True: ("LOREN", "VANDERBILT III"), False: ("LOREN", "VANDERBILT", "III")}   # 1P Plus / the original
HEADING_AT = (3, 10)            # (fix column, row) in P1's original layout (1 PLAYER PLUS moves P1's text 11 columns)
NAMES_AT = (3, 12)              # the first name line (the next ones below it)
BLANK_FIRST = [(3, 10, 7), (5, 11, 6), (4, 13, 11), (4, 15, 11), (4, 16, 4)]   # SPECIAL THANKS' rows: (col, row, n)
SPACE = 0x0420                  # the credits' space tile
PALETTES = {0: (0xD, 0xC), 1: (0xF, 0xE)}   # heading, names: P1's, P2's (as the game's pages)
STEPS = 0x90A4                  # the ending's step table (long pointers)
LAST_SECOND = 14                # its last credits break's second step (0x9584)
TIMER, MESSAGE, STEP, AFTER = 0x100, 0x104, 0x102, 0x79   # P1 area: the cycle's timer, the message, the step, ...
FADE = 0x953A                   # the steps' common end: the palettes' brightness from the timer
DRAW_AT = 0x8CFA                # the message drawer, after its table lookup (a0 = the message, d2 = P2's offset)
SIDE = 0x100547                 # 0: P1's side, 1: P2's
P2_OFFSET = 704                 # (fix columns 22 on)
EXTRA = 0x10CC08                # spare RAM (patch 510's block): 1 while our page's cycle runs
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
# the credits' black (patch 500)
BLACK_LAST = 0x022 + 8          # its 9th sprite
COLUMN = 0x10C098               # patch 500's: 1 while the black is up
LIST = 0x136A                   # jsr <an earlier patch's> (the vblank: the sprite set-up list)


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    assert rom.u32(STEPS + 4 * LAST_SECOND) == 0x9584, "the ending's step table"

    def tile(ch):
        if ch == " ":
            return SPACE
        if ch.isdigit():
            return 0xA1A + ord(ch) - 48
        return {"-": 0xA26, ".": 0xA27}.get(ch, 0xA00 + ord(ch) - 65)

    def message(plus, side):
        head, names = PALETTES[side]
        words = []
        line = lambda col, row, pal, text: [0x7000 + col * 32 + row, pal << 12 | (len(text) - 1)] + [tile(c) for c in text]
        for col, row, n in BLANK_FIRST:
            words += line(col, row, names, " " * n)
        words += line(*HEADING_AT, head, HEADING)
        for k, text in enumerate(NAME_LINES[plus]):
            words += line(NAMES_AT[0], NAMES_AT[1] + k, names, text)
        return ", ".join("0x%04X" % w for w in words + [0])

    step = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 90f                          | (the arcade: as it was)
    moveq #0,%d0                       | P1's message number after SPECIAL THANKS: 115 (P2's 116)
    move.b 0x{SIDE:X},%d0
    add.w #115,%d0
    cmp.b 0x{MESSAGE:X}(%a6),%d0
    bne.s 10f
    tst.b 0x{EXTRA:X}
    beq.s 20f
    cmp.w #255,0x{TIMER:X}(%a6)        | our cycle: its page drawn at the start
    bne.s 20f
    addq.b #2,0x{MESSAGE:X}(%a6)
    moveq #0,%d2
    lea plus_p1,%a0
    tst.b 0x{PLUS:X}
    bne.s 3f
    lea orig_p1,%a0
    tst.b 0x{SIDE:X}
    beq.s 3f
    move.w #{P2_OFFSET},%d2
    lea orig_p2,%a0
3:  jsr 0x{DRAW_AT:X}
    bra.s 20f
10: tst.b 0x{EXTRA:X}                  | (not our page's number: its cycle may be ending)
    beq.s 90f
20: tst.w 0x{TIMER:X}(%a6)
    bne.s 30f
    tst.b 0x{EXTRA:X}
    bne.s 25f
    move.b #1,0x{EXTRA:X}              | SPECIAL THANKS over: one more cycle for our page
    move.w #256,0x{TIMER:X}(%a6)
    moveq #0,%d0                       | (the fade this frame as the timer was: its table has 64 entries, 0-255)
    jmp 0x{FADE:X}
25: clr.b 0x{EXTRA:X}                  | our page over: on as the game goes
    move.b #31,0x{AFTER:X}(%a6)
    addq.b #1,0x{STEP:X}(%a6)
30: move.w 0x{TIMER:X}(%a6),%d0
    jmp 0x{FADE:X}
90: jmp 0x9584
    .even
plus_p1: .word {message(True, 0)}
orig_p1: .word {message(False, 0)}
orig_p2: .word {message(False, 1)}
""", why="ending credits (AES): a PLUS VERSION page after SPECIAL THANKS")
    rom.write(STEPS + 4 * LAST_SECOND, step.to_bytes(4, "big"), expect=(0x9584).to_bytes(4, "big"),
              why="the ending's last credits step: the PLUS VERSION page (AES)")

    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
    tst.b 0x{COLUMN:X}
    beq.s 9f
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #0x{0x8000 + BLACK_LAST:X},0x3C0000
    move.w #0x07FF,0x3C0002            | the black's last sprite: 8 px wide (x 220-227)
    move.w (%sp)+,%sr
9:  rts
""", why="1P Plus ending: the credits' black stops at the well's right edge")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: the credits' black's width (1P Plus)")
