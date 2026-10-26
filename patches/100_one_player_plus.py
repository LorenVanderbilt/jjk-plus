NAME = "one-player-plus"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS on the title menu - new controls (rotate both ways, hold, hard drop)"

# Step 1 of 1 Player Plus (TODO 5): the mode on the title menu and its controls, in the original screen layout.
# Buttons (the user, 2026-10-26):  A / B rotate (one way each)   C hold   D the L-BALL   Up hard drop
#                                  Down faster drop (as before)  Start pause (patch 060)
# Where the held piece shows, for now: the right-hand panel (P2's side - P2 can't join a 1 PLAYER PLUS game), at
# P2's NEXT spot, with HOLD written above it.
MENU_ROW, MENU_COLUMN = 24, 13          # the title menu's first line (patch 040's place; three lines now)
HOLD_X, HOLD_Y = 232, 32                # the held piece's sprite (pixels: left, top)
HOLD_LABEL_ROW, HOLD_LABEL_COLUMN = 3, 29

# How it works (AES only; the in-play changes only for P1 in a game started from 1 PLAYER PLUS):
#  * Title menu: patch 080's menu (ORIGINAL GAME / OPTIONS) runs behind this one - this one runs the main menu
#    itself (three lines) and hands the OPTIONS screen (and the closed menu) to 080's code. PENDING 2 ("back from
#    OPTIONS") opens it on the OPTIONS line, now the third.
#  * B rotates the other way: the game's rotate (0x2DF0: A -> rotation + 1, wall kicks, undo if blocked) runs for B
#    too, with the rotation first turned back 2 - so it lands one back; the undo (0x2E7A) adds 1 instead of taking 1.
#  * D fires the L-BALL (0x1FDC tests B -> tests D).
#  * Up: the piece drops to the lowest free row (collision test 0x302E) and locks at once (lock delay +0x71 = 1).
#  * C: hold - nothing held: the piece is put away and the next one comes (the game's spawn, 0x2C0C); else the two
#    swap (the held one back at the top, rotation 0). Once per piece (until it locks). Emptied at each floor's start.
#    The held piece is drawn like P1's NEXT (half size), in its own sprites (HOLD_SPRITE), set up at a floor's start.
#  * P2's Start is refused during a 1 PLAYER PLUS game.
SYSTEM_MODE = 0x10FD82
USER_MODE = 0x10FDAF
START_FLAGS = 0x10FDB4
P1_AREA, P2_AREA = 0x100600, 0x100910
PLAYER_START = 0x10B2           # jmp <patch 060's hook>
LBALL_TEST = 0x1FDC             # btst #5,105(a6)
ROTATE_TEST = 0x2DF0            # btst #4,105(a6)
ROTATE_UNDO = 0x2E7A            # subq.b #1,111(a6) ; andi.b #3,111(a6)
MOVE_STEP = 0x2EA0              # clr.w 70(a6) ; move.b 106(a6),d0
PIECE_SETUP = 0x2B0A            # movea.l 52(a6),a2 ; jsr 0x2790
LOCK = 0x2F8C                   # move.b #1,109(a6)  (then jsr 0x3066: into the grid)
SPAWN = 0x2C0C                  # the spawn's work (after its wait): next -> current, a new next, the top, state + 1
SHAPE = 0x2C96                  # +0x6E / +0x6F -> the 4x4 shape at +0
DRAW_PIECE = 0x310C             # the current piece's sprite
DRAW_SHAPE = 0x3122             # d3 = type, a1 = shape, a5 = sprite tiles, a4 = sprite entry
COLLIDE = 0x302E                # d0 = x, d1 = y -> Z clear if blocked
VRAM_LIST = 0x2790              # a0 = room for a sprite set-up (5 words)
# spare RAM (never used by the game - docs/code_map.md)
PLUS = 0x10C036                 # 1 = this game is 1 PLAYER PLUS
HELD = 0x10C037                 # the held piece's type + 1 (0 = none)
HOLD_USED = 0x10C038            # 1 = this piece came from / went to the hold
BACKWARDS = 0x10C039            # 1 = this rotation is B's
# The held piece's sprites: 4 (a 4-wide chain) above P2's black panel (sprite 0x138 - it covers P2's NEXT spot),
# never used by the game (0x159-0x17C: none drawn in any test clip or save), and the object sprite entry that feeds
# them each frame (the 18 at 0x10E000; 0x10E880 is never used - 0x10E600-0x10E800 only by P2's objects). The title
# clears the entries, so it goes when the game ends.
HOLD_SPRITE = 0x170
HOLD_ENTRY = 0x10E880

import importlib.util, os
_spec = importlib.util.spec_from_file_location("p040", os.path.join(os.path.dirname(__file__), "040_title_menu.py"))
p040 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p040)


def apply(rom):
    m = p040
    at = lambda row, col: 0x7000 + col * 32 + row
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    sound = lambda n: ("    movem.l %%d1/%%a0,-(%%sp)\n    move.b #0x%X,0x%X\n    jsr 0x%X\n"
                       "    movem.l (%%sp)+,%%d1/%%a0\n" % (n, m.SOUND_COMMAND, m.QUEUE_SOUND)) if n else ""
    # in play: only P1, only in a 1 PLAYER PLUS game (not the attract demo)
    plus_only = ("    tst.b 0x%X\n    beq.w %%s\n    cmpa.l #0x%X,%%%%a6\n    bne.w %%s\n"
                 "    cmp.b #2,0x%X\n    bne.w %%s\n" % (PLUS, P1_AREA, USER_MODE))

    # --- the title menu -------------------------------------------------------------------------------------------
    assert rom.u16(m.TITLE_WAIT) == 0x4EF9
    menu080 = rom.u32(m.TITLE_WAIT + 2)
    fix_clear = rom.u32(m.FIX_CLEAR_CALL + 2)
    rows = [at(MENU_ROW + i, MENU_COLUMN) for i in range(3)]
    v = dict(SYSTEM_MODE=SYSTEM_MODE, PENDING=m.PENDING, MENU=m.MENU, CURSOR=m.CURSOR, IDLE=m.IDLE, SELECT=m.SELECT,
             PLUS=PLUS, LEVEL_START=m.LEVEL_START, USER_MODE=USER_MODE, P1_PLAYING=m.P1_PLAYING, menu080=menu080,
             P1_NEW=m.P1_NEW, P2_NEW=m.P2_NEW, MENU_IDLE_FRAMES=m.MENU_IDLE_FRAMES,
             TITLE_AFTER_MENU=m.TITLE_AFTER_MENU, move=sound(m.SOUND_MOVE), pick=sound(m.SOUND_PICK),
             ARROW=m.ARROW, BLANK=m.BLANK, W1=m.WIDTH - 1, row0=rows[0], row1=rows[1], row2=rows[2],
             fix_clear=fix_clear, main0=m.words("ORIGINAL GAME"), main1=m.words("1 PLAYER PLUS"),
             main2=m.words("OPTIONS"))
    menu = rom.place_code("""
    tst.b 0x%(SYSTEM_MODE)X
    bne.w old
    moveq #0,%%d0
    move.b 0x%(PENDING)X,%%d0
    beq.w 1f
    clr.b 0x%(PENDING)X                | open the menu: on ORIGINAL GAME, or back from OPTIONS on OPTIONS
    moveq #0,%%d1
    cmp.b #2,%%d0
    bne.w 2f
    moveq #2,%%d1
2:  move.b %%d1,0x%(CURSOR)X
    move.b #1,0x%(MENU)X
    clr.w 0x%(IDLE)X
    clr.b 0x%(PLUS)X
1:  cmp.b #1,0x%(MENU)X
    beq.w menu
old:
    jmp 0x%(menu080)X                  | closed, OPTIONS (or MVS): patch 080's menu
menu:
    move.w #60,232(%%a6)               | keep the title step going
    movem.l %%d0-%%d3/%%a0-%%a1,-(%%sp)
    move.b 0x%(P1_NEW)X,%%d1
    or.b 0x%(P2_NEW)X,%%d1
    tst.b 0x%(SELECT)X
    beq.w 2f
    clr.b 0x%(SELECT)X
    bset #4,%%d1                       | Start = A
2:  tst.b %%d1
    beq.w 3f
    clr.w 0x%(IDLE)X
    bra.w 4f
3:  addq.w #1,0x%(IDLE)X
    cmp.w #%(MENU_IDLE_FRAMES)d,0x%(IDLE)X
    bhs.w idle
4:  btst #0,%%d1                       | Up (round to the last line)
    beq.w 2f
    subq.b #1,0x%(CURSOR)X
    bpl.w 3f
    move.b #2,0x%(CURSOR)X
    bra.w 3f
2:  btst #1,%%d1                       | Down (round to the first)
    beq.w 5f
    addq.b #1,0x%(CURSOR)X
    cmp.b #2,0x%(CURSOR)X
    bls.w 3f
    clr.b 0x%(CURSOR)X
3:
%(move)s
5:  btst #5,%%d1                       | B closes it
    bne.w close
    btst #4,%%d1
    beq.w draw
%(pick)s
    move.b 0x%(CURSOR)X,%%d0
    cmp.b #2,%%d0
    beq.w options
    clr.b 0x%(LEVEL_START)X            | ORIGINAL GAME / 1 PLAYER PLUS: a game from the start
    move.b %%d0,0x%(PLUS)X             | (line 1 = PLUS)
    move.b #2,0x%(USER_MODE)X          | (started as PLAYER_START would)
    move.b #1,0x%(P1_PLAYING)X
    clr.b 0x%(MENU)X
    bra.w blank
options:
    move.b #2,0x%(MENU)X               | OPTIONS: patch 080 runs it from the next frame - clear the title away
    clr.b 0x%(CURSOR)X
    movem.l %%d0-%%d7/%%a0-%%a5,-(%%sp)
    lea 0x10E000,%%a0
    moveq #17,%%d0
1:  clr.w (%%a0)
    lea 128(%%a0),%%a0
    dbf %%d0,1b
    jsr 0x12A4
    jsr 0x%(fix_clear)X
    jsr 0x1278
    movem.l (%%sp)+,%%d0-%%d7/%%a0-%%a5
    bra.w done
idle:
    clr.b 0x%(PENDING)X
close:
    clr.b 0x%(MENU)X
    move.w #%(TITLE_AFTER_MENU)d,232(%%a6)
blank:
    lea 0x3C0000,%%a0
    move.w #32,4(%%a0)
    lea rows,%%a1
    moveq #2,%%d2
1:  move.w (%%a1)+,(%%a0)
    moveq #%(W1)d+1,%%d0
2:  move.w #0x%(BLANK)X,2(%%a0)
    dbf %%d0,2b
    dbf %%d2,1b
    bra.w done
draw:
    lea main0,%%a1
    move.w #0x%(row0)X,%%d0
    moveq #0,%%d1
    bsr.w line
    lea main1,%%a1
    move.w #0x%(row1)X,%%d0
    moveq #1,%%d1
    bsr.w line
    lea main2,%%a1
    move.w #0x%(row2)X,%%d0
    moveq #2,%%d1
    bsr.w line
done:
    movem.l (%%sp)+,%%d0-%%d3/%%a0-%%a1
    rts
| line: d0 = VRAM address of the arrow column, a1 = the line's tile words, d1 = this line's number
line:
    lea 0x3C0000,%%a0
    move.w #32,4(%%a0)
    move.w %%d0,(%%a0)
    move.w #0x%(ARROW)X,%%d0
    cmp.b 0x%(CURSOR)X,%%d1
    beq.w 1f
    move.w #0x%(BLANK)X,%%d0
1:  move.w %%d0,2(%%a0)
    moveq #%(W1)d,%%d0
2:  move.w (%%a1)+,2(%%a0)
    dbf %%d0,2b
    rts
    .even
rows:   .word 0x%(row0)X, 0x%(row1)X, 0x%(row2)X
main0:  .word %(main0)s
main1:  .word %(main1)s
main2:  .word %(main2)s
""" % v, why="title (AES): the main menu - ORIGINAL GAME / 1 PLAYER PLUS / OPTIONS (OPTIONS: patch 080's)")
    rom.write(m.TITLE_WAIT, bytes.fromhex("4EF9") + menu.to_bytes(4, "big"),
              expect=bytes.fromhex("4EF9") + menu080.to_bytes(4, "big"), why="title wait: 1 PLAYER PLUS menu (AES)")

    # --- P2 can't join a 1 PLAYER PLUS game ---------------------------------------------------------------------
    assert rom.u16(PLAYER_START) == 0x4EF9
    start060 = rom.u32(PLAYER_START + 2)
    start = rom.place_code(
        "    tst.b 0x%X\n"
        "    beq.s 9f\n"
        "    cmp.b #2,0x%X\n"
        "    bne.s 9f\n"
        "    bclr #1,0x%X\n"               # P2's Start: refused
        "9:  jmp 0x%X\n" % (PLUS, USER_MODE, START_FLAGS, start060),
        why="PLAYER_START (AES 1 PLAYER PLUS): P2 can't join")
    rom.write(PLAYER_START, bytes.fromhex("4EF9") + start.to_bytes(4, "big"),
              expect=bytes.fromhex("4EF9") + start060.to_bytes(4, "big"), why="PLAYER_START: no P2 in 1P Plus")

    # --- D fires the L-BALL -------------------------------------------------------------------------------------
    lball = rom.place_code(
        plus_only % ("1f", "1f", "1f") +
        "    btst #7,105(%a6)\n"               # D
        "    rts\n"
        "1:  btst #5,105(%a6)\n"               # B (the original)
        "    rts\n",
        why="1P Plus: D fires the L-BALL")
    rom.write(LBALL_TEST, jsr(lball), expect=bytes.fromhex("082E00050069"), why="L-BALL button (1P Plus)")

    # --- B rotates the other way --------------------------------------------------------------------------------
    rotate = rom.place_code(
        "    clr.b 0x%X\n" % BACKWARDS +
        plus_only % ("1f", "1f", "1f") +
        "    btst #5,105(%%a6)\n"              # B (and not A)
        "    beq.s 1f\n"
        "    btst #4,105(%%a6)\n"
        "    bne.s 1f\n"
        "    move.b #1,0x%X\n"
        "    subq.b #2,111(%%a6)\n"            # back 2: the rotate's +1 makes it one back
        "    andi.b #3,111(%%a6)\n"
        "    andi #0xFB,%%ccr\n"               # (Z clear: rotate)
        "    rts\n"
        "1:  btst #4,105(%%a6)\n"              # A (the original)
        "    rts\n" % BACKWARDS,
        why="1P Plus: B rotates the other way")
    rom.write(ROTATE_TEST, jsr(rotate), expect=bytes.fromhex("082E00040069"), why="rotate buttons (1P Plus)")
    undo = rom.place_code(
        "    tst.b 0x%X\n"
        "    beq.s 1f\n"
        "    addq.b #1,111(%%a6)\n"            # B's rotation undone
        "    bra.s 2f\n"
        "1:  subq.b #1,111(%%a6)\n"            # A's (the original)
        "2:  andi.b #3,111(%%a6)\n"
        "    rts\n" % BACKWARDS,
        why="1P Plus: a blocked B rotation undone")
    rom.write(ROTATE_UNDO, jsr(undo) + bytes.fromhex("4E714E71"),
              expect=bytes.fromhex("532E006F022E0003006F"), why="rotate undo (1P Plus)")

    # --- the held piece's sprite ----------------------------------------------------------------------------------
    yfield = ((496 - HOLD_Y) << 7) | 4
    label = ", ".join("0x%04X" % m.SMALL[c] for c in "HOLD")
    drawhold = rom.place_code(
        "    lea 0x%X,%%a4\n"                  # the sprite entry, its sprites (the entry holds the first - 1)...
        "    move.w #0x%X,(%%a4)\n"
        "    jsr 0x%X\n"                      # ...set up like P1's NEXT (0x2B0E: half size, 4 sprites wide)
        "    move.w (%%a4),(%%a0)+\n"
        "    move.w #0x077F,(%%a0)+\n"
        "    move.w #3,(%%a0)+\n"
        "    move.w #0x%X,(%%a0)+\n"
        "    move.w #0x%X,(%%a0)+\n"
        "    lea 0x3C0000,%%a0\n"              # HOLD above it
        "    move.w #32,4(%%a0)\n"
        "    move.w #0x%X,(%%a0)\n"
        "    lea 8f(%%pc),%%a1\n"
        "    moveq #3,%%d0\n"
        "3:  move.w (%%a1)+,2(%%a0)\n"
        "    dbf %%d0,3b\n"
        "    move.l %%a4,%%a5\n"               # the held piece in it
        "    lea 32(%%a5),%%a5\n"
        "    moveq #0,%%d3\n"
        "    move.b 0x%X,%%d3\n"
        "    beq.s 1f\n"
        "    subq.w #1,%%d3\n"
        "    move.w %%d3,%%d0\n"
        "    lsl.w #6,%%d0\n"                  # its shape, rotation 0
        "    lea 0xA000,%%a1\n"
        "    add.w %%d0,%%a1\n"
        "    bra.s 2f\n"
        "1:  lea 9f(%%pc),%%a1\n"              # nothing held: an empty shape
        "2:  jsr 0x%X\n"
        "    move.w #0x%X,2(%%a4)\n"           # x
        "    move.w #0x%X,4(%%a4)\n"           # y, 4 tiles tall
        "    rts\n"
        "9:  .long 0, 0, 0, 0\n"
        "8:  .word %s\n" % (HOLD_ENTRY, HOLD_SPRITE - 1, VRAM_LIST, HOLD_X << 7, yfield,
                            at(HOLD_LABEL_ROW, HOLD_LABEL_COLUMN), HELD, DRAW_SHAPE, HOLD_X << 7, yfield, label),
        why="1P Plus: the held piece's sprite")

    setup = rom.place_code(
        plus_only % ("9f", "9f", "9f") +
        "    movem.l %%d0-%%d7/%%a0-%%a5,-(%%sp)\n"
        "    clr.b 0x%X\n"                     # nothing held at a floor's start
        "    clr.b 0x%X\n"
        "    jsr 0x%X\n"                      # the empty hold, and its label
        "    movem.l (%%sp)+,%%d0-%%d7/%%a0-%%a5\n"
        "9:  move.l 52(%%a6),%%a2\n"           # the original two
        "    jmp 0x%X\n" % (HELD, HOLD_USED, drawhold, VRAM_LIST),
        why="1P Plus: a floor's start - the hold emptied, its sprite and label")
    rom.write(PIECE_SETUP, jsr(setup) + bytes.fromhex("4E714E71"),
              expect=bytes.fromhex("246E00344EB900002790"), why="piece set-up (1P Plus)")

    # --- a piece locks: the hold can be used again --------------------------------------------------------------
    lock = rom.place_code(
        "    clr.b 0x%X\n"
        "    move.b #1,109(%%a6)\n"
        "    rts\n" % HOLD_USED,
        why="1P Plus: hold allowed again once a piece locks")
    rom.write(LOCK, jsr(lock), expect=bytes.fromhex("1D7C0001006D"), why="piece lock (1P Plus)")

    # --- each frame of a falling piece: C hold, Up hard drop ----------------------------------------------------
    step = rom.place_code(
        plus_only % ("9f", "9f", "9f") +
        "    movem.l %%d0-%%d7/%%a0-%%a5,-(%%sp)\n"
        "    btst #6,105(%%a6)\n"              # C: hold
        "    beq.w 5f\n"
        "    tst.b 0x%(HOLD_USED)X\n"
        "    bne.w 5f\n"
        "    move.b #1,0x%(HOLD_USED)X\n"
        "    moveq #0,%%d0\n"
        "    move.b 0x%(HELD)X,%%d0\n"
        "    move.b 110(%%a6),%%d1\n"
        "    addq.b #1,%%d1\n"
        "    move.b %%d1,0x%(HELD)X\n"
        "    tst.b %%d0\n"
        "    bne.s 1f\n"
        "    move.b #1,109(%%a6)\n"            # nothing held: the next piece comes (the spawn sets state 2 again)
        "    jsr 0x%(SPAWN)X\n"
        "    bra.s 2f\n"
        "1:  subq.b #1,%%d0\n"                 # swap: the held one at the top
        "    move.b %%d0,110(%%a6)\n"
        "    clr.b 111(%%a6)\n"
        "    jsr 0x%(SHAPE)X\n"
        "    move.w #16,62(%%a6)\n"
        "    move.w #48,60(%%a6)\n"
        "    clr.b 113(%%a6)\n"
        "    clr.b 116(%%a6)\n"
        "    jsr 0x%(DRAW_PIECE)X\n"
        "2:  jsr 0x%(drawhold)X\n"
        "5:  btst #0,105(%%a6)\n"              # Up: hard drop
        "    beq.w 8f\n"
        "    move.w 62(%%a6),%%d2\n"
        "    andi.w #0xFFF8,%%d2\n"
        "6:  move.w 60(%%a6),%%d0\n"           # down a row while the row below is free (the test looks
        "    move.w %%d2,%%d1\n"               # at the row under the piece's)
        "    jsr 0x%(COLLIDE)X\n"
        "    bne.s 7f\n"
        "    addq.w #8,%%d2\n"
        "    cmp.w #0x200,%%d2\n"
        "    blo.s 6b\n"
        "7:  move.w %%d2,62(%%a6)\n"
        "    move.b #1,113(%%a6)\n"            # lands this frame (1 px down) and locks at once
        "    move.w #0x100,68(%%a6)\n"
        "    clr.b 116(%%a6)\n"
        "8:  movem.l (%%sp)+,%%d0-%%d7/%%a0-%%a5\n"
        "9:  clr.w 70(%%a6)\n"                 # the original two
        "    move.b 106(%%a6),%%d0\n"
        "    rts\n" % dict(HOLD_USED=HOLD_USED, HELD=HELD, SPAWN=SPAWN, SHAPE=SHAPE, DRAW_PIECE=DRAW_PIECE,
                         drawhold=drawhold, COLLIDE=COLLIDE),
        why="1P Plus: C holds, Up drops")
    rom.write(MOVE_STEP, jsr(step) + bytes.fromhex("4E71"), expect=bytes.fromhex("426E0046102E006A"),
              why="falling piece: hold and hard drop (1P Plus)")
