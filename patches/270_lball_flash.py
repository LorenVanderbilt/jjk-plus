NAME = "lball-flash"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the L-BALL's white flash covers the whole (bigger) well"

# The user (2026-11-03): when the L-BALL fires, the white flash covered only the well's lower left. The game flashes
# the wall (0x2942, each frame of the L-BALL): 2 frames white - rows 3-12 of its 7 sprites given palette 0x24 (all
# white), the original wall's size - then 2 frames back, by drawing the stage's wall picture again (0x8E7C). In
# 1 PLAYER PLUS the wall is patch 130's, 8 sprites x 14 rows (stretched), so the white missed its top and right, and
# redrawing the picture showed the original small wall until 130 stretched it again. Here, in 1 PLAYER PLUS: white
# is all 8 x 14 (its palette saved first), and back is the saved palette put back (no redraw). The game does
# its part while the screen is drawn, so the change showed half-way down a frame (a slanting edge): here it only
# asks (REQUEST), and the change is made between frames - first thing in the vblank, before the grid (on the
# flash's first frame the game recolours every block, which ran the set-up list late).
WHITE_SET = 0x297C              # movew #2,4(a4) ; moveq #6,d7  (the white: d0 = sprite x 64 + 7; the loop goes
                                # back to 0x2984 after it, so that stays)
BACK = 0x2962                   # moveq #1,d1 ; jmp 0x8E7C  (back: the wall's picture drawn again)
PLUS = 0x10C036
COLUMNS, ROWS = 8, 14           # patch 130's wall
WALL = 0x002                    # P1's wall chain (the only player in 1 PLAYER PLUS)
WHITE = 0x2400                  # the game's white (palette 0x24)
VBLANK_START = 0x1308           # lea 0x100600,fp  (the vblank: before P1's grid goes to the video chip)
REQUEST = 0x10C05A              # spare RAM: 1 white, 2 back (0: nothing to do)
SAVED = 0x10C05C                # spare RAM (a word): the wall's attribute while white (a stage's wall is all
                                # one palette, 0x60 + the stage: patch 130's pictures)


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    jmp = lambda a: bytes.fromhex("4EF9") + a.to_bytes(4, "big")
    first = WALL * 64 + 1               # the wall's first sprite, row 0's attribute
    each = lambda body: (
        f"    move.w #0x{first:X},%d2\n"
        f"    moveq #{COLUMNS - 1},%d7\n"
        "1:  move.w %d2,%d3\n"
        f"    moveq #{ROWS - 1},%d6\n"
        "2:  move.w %d3,(%a4)\n" + body +
        "    addq.w #2,%d3\n"
        "    dbra %d6,2b\n"
        "    add.w #64,%d2\n"
        "    dbra %d7,1b\n")
    white = rom.place_code(
        f"    tst.b 0x{PLUS:X}\n"
        "    bne.s 0f\n"
        "    move.w #2,4(%a4)\n"                    # (as it was)
        "    moveq #6,%d7\n"
        "    rts\n"
        "0:  addq.l #4,%sp\n"                       # 1 PLAYER PLUS: asked for, done (back to 0x2942's caller)
        f"    move.b #1,0x{REQUEST:X}\n"
        "    rts\n",
        why="1P Plus: the L-BALL's flash, white over the whole wall")
    rom.write(WHITE_SET, jsr(white) + bytes.fromhex("4E71"),
              expect=bytes.fromhex("397C000200047E06"),
              why="the L-BALL's flash: white (1P Plus: the whole wall)")
    back = rom.place_code(
        "    moveq #1,%d1\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    bne.s 0f\n"
        "    jmp 0x8E7C\n"
        f"0:  move.b #2,0x{REQUEST:X}\n"             # 1 PLAYER PLUS: asked for (no redraw)
        "    rts\n",
        why="1P Plus: the L-BALL's flash, the wall back")
    rom.write(BACK, jmp(back), expect=bytes.fromhex("72014EFA6516"),
              why="the L-BALL's flash: back (1P Plus: the saved palettes)")

    # between frames: what was asked for
    fill = lambda value: (                  # every attribute of the wall (down each column: every other word)
        "    move.w #2,4(%a4)\n"
        f"    move.w #0x{first:X},%d2\n"
        f"    moveq #{COLUMNS - 1},%d7\n"
        "1:  move.w %d2,(%a4)\n"
        f"    moveq #{ROWS - 1},%d6\n"
        f"2:  move.w {value},2(%a4)\n"
        "    dbra %d6,2b\n"
        "    add.w #64,%d2\n"
        "    dbra %d7,1b\n")
    code = rom.place_code(
        f"    lea 0x{0x100600:X},%fp\n"             # (as it was)
        f"    tst.b 0x{REQUEST:X}\n"
        "    beq.w 9f\n"
        "    movem.l %d2-%d3/%d6-%d7/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    move.w #0x{first + 6:X},(%a4)\n"     # white now? (row 3, as the game's white has it)
        "    nop\n"
        "    nop\n"
        "    move.w 2(%a4),%d3\n"
        "    move.w %d3,%d2\n"
        "    andi.w #0xFF00,%d2\n"
        f"    cmp.b #1,0x{REQUEST:X}\n"
        "    bne.s 6f\n"
        f"    cmp.w #0x{WHITE:X},%d2\n"             # white: the palette saved (unless white already), all white
        "    beq.s 5f\n"
        f"    move.w %d2,0x{SAVED:X}\n"
        "5:\n" + fill(f"#0x{WHITE:X}") +
        "    bra.s 8f\n"
        f"6:  cmp.w #0x{WHITE:X},%d2\n"             # back: the saved palette, if white
        "    bne.s 8f\n"
        + fill(f"0x{SAVED:X}") +
        f"8:  clr.b 0x{REQUEST:X}\n"
        "    move.w #1,4(%a4)\n"
        "    movem.l (%sp)+,%d2-%d3/%d6-%d7/%a4\n"
        "9:  rts\n",
        why="1P Plus: the L-BALL's flash, between frames")
    rom.write(VBLANK_START, jsr(code), expect=bytes.fromhex("4DF900100600"),
              why="the vblank: the L-BALL's flash first (1P Plus)")
