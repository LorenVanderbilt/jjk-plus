NAME = "options-plus"
DESCRIPTION = "Home console (AES): OPTIONS gains GAME ORIGINAL / 1P PLUS - which game LEVEL and TEST start"

# The user (2026-11-18): a toggle so OPTIONS' LEVEL and TEST lines start 1 PLAYER PLUS instead of the original game
# (saves of late floors and the gods' tests in Plus, without skipping floor by floor). OPTIONS is now:
#                           LEVEL s-f BOY|GIRL
#                           TEST <god> BOY|GIRL
#                           DIFFICULTY n
#                           SOUND xx
#                           GAME ORIGINAL | GAME 1P PLUS   (A or Left / Right switches it; kept until power-off)
#                           BACK
# The OPTIONS screen is patch 080's code (committed - never grown): its last line number (4 -> 5) and BACK's row and
# number are changed in place, so its own BACK moves down one; any line it doesn't know (the new 4) acts as BACK
# there, so on the new line A is taken away from it (and used here). The new line is drawn here, after 080's code.
# A start from OPTIONS (080 sets the BIOS user mode to 2 and closes the menu) then sets PLUS from the toggle.
GAME_LABELS = ("GAME ORIGINAL", "GAME 1P PLUS")
GAME_PLUS = 0x10C06D            # spare RAM: 1 = OPTIONS starts 1 PLAYER PLUS (kept until power-off)
LINE_NUMBER = 4                 # the new line's place in OPTIONS (BACK after it)

import importlib.util, os


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(__file__), file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


p040 = _load("p040", "040_title_menu.py")
p080 = _load("p080", "080_options_difficulty_sound.py")
p100 = _load("p100", "100_one_player_plus.py")


def apply(rom):
    m = p040
    at = lambda row, col: 0x7000 + col * 32 + row
    row = lambda n: at(p080.OPTIONS_ROW + n * p080.OPTIONS_GAP, m.OPTIONS_COLUMN)

    # patch 100's main menu (the title's wait jumps to it) hands OPTIONS to 080's with its first jmp
    assert rom.u16(m.TITLE_WAIT) == 0x4EF9
    menu100 = rom.u32(m.TITLE_WAIT + 2)
    old = next(a for a in range(menu100, menu100 + 128, 2) if rom.u16(a) == 0x4EF9)
    menu080 = rom.u32(old + 2)

    # 080's last line (moveq #4,d0 after "moveq #1,d0 ; cmp.b #1,MENU ; beq.w 1f") -> 5
    last = bytes.fromhex("70010C390001") + m.MENU.to_bytes(4, "big") + bytes.fromhex("670000047004")
    at_last = rom.data.find(last, menu080)
    assert menu080 < at_last < menu080 + 256 and rom.data.find(last, at_last + 2) < 0, "080's last line"
    rom.write(at_last + len(last) - 2, bytes.fromhex("7005"), expect=bytes.fromhex("7004"),
              why="OPTIONS: six lines (GAME before BACK)")
    # 080's BACK (move.w #<row 4>,d0 ; moveq #4,d1 ; bsr.w line) -> row 5, line 5
    back = bytes.fromhex("303C") + row(4).to_bytes(2, "big") + bytes.fromhex("72046100")
    at_back = rom.data.find(back, menu080)
    assert at_back > 0 and rom.data.find(back, at_back + 2) < 0, "080's BACK line"
    rom.write(at_back, bytes.fromhex("303C") + row(5).to_bytes(2, "big") + bytes.fromhex("7205"),
              expect=back[:6], why="OPTIONS: BACK one line down")

    sound = ("    movem.l %%d1/%%a0,-(%%sp)\n    move.b #0x%X,0x%X\n    jsr 0x%X\n"
             "    movem.l (%%sp)+,%%d1/%%a0\n" % (m.SOUND_MOVE, m.SOUND_COMMAND, m.QUEUE_SOUND)) if m.SOUND_MOVE else ""
    v = dict(SYSTEM_MODE=m.SYSTEM_MODE, MENU=m.MENU, CURSOR=m.CURSOR, SELECT=m.SELECT, P1_NEW=m.P1_NEW,
             P2_NEW=m.P2_NEW, P1_HELD=m.P1_HELD, P2_HELD=m.P2_HELD, USER_MODE=m.USER_MODE, PLUS=p100.PLUS, GAME_PLUS=GAME_PLUS, N=LINE_NUMBER,
             menu080=menu080, ROW=row(LINE_NUMBER), ARROW=m.ARROW, BLANK=m.BLANK, W1=m.WIDTH - 1, move=sound,
             label0=m.words(GAME_LABELS[0]), label1=m.words(GAME_LABELS[1]))
    wrap = rom.place_code("""
    tst.b 0x%(SYSTEM_MODE)X
    bne.w 9f
    cmp.b #2,0x%(MENU)X
    bne.w 9f                           | not OPTIONS: 080's code as before
    movem.l %%d0-%%d2/%%a0-%%a1,-(%%sp)
    move.w 0x%(P1_HELD)X,%%d2          | (P1's held and new presses, P2's: put back after)
    cmp.b #%(N)d,0x%(CURSOR)X
    bne.w 1f
    move.b 0x%(P1_NEW)X,%%d1           | on GAME: A (or Start), Left or Right switches it...
    or.b 0x%(P2_NEW)X,%%d1
    tst.b 0x%(SELECT)X
    beq.w 2f
    clr.b 0x%(SELECT)X
    bset #4,%%d1
2:  and.b #0x1C,%%d1
    beq.w 1f
    eor.b #1,0x%(GAME_PLUS)X
%(move)s
    and.b #0xE3,0x%(P1_NEW)X           | ...and 080 doesn't see it (A there = BACK)
    and.b #0xE3,0x%(P2_NEW)X
1:  move.w 0x%(P2_HELD)X,%%d0
    jsr 0x%(menu080)X                  | (it keeps d0-d3)
    move.w %%d2,0x%(P1_HELD)X
    move.w %%d0,0x%(P2_HELD)X
    cmp.b #2,0x%(MENU)X
    beq.w 3f
    cmp.b #2,0x%(USER_MODE)X           | OPTIONS left: by LEVEL or TEST (a game starts) - Plus or not
    bne.w 8f
    move.b 0x%(GAME_PLUS)X,0x%(PLUS)X
    bra.w 8f
3:  lea 0x3C0000,%%a0                  | still in OPTIONS: the GAME line
    move.w #32,4(%%a0)
    move.w #0x%(ROW)X,(%%a0)
    move.w #0x%(ARROW)X,%%d0
    cmp.b #%(N)d,0x%(CURSOR)X
    beq.w 4f
    move.w #0x%(BLANK)X,%%d0
4:  move.w %%d0,2(%%a0)
    lea label0,%%a1
    tst.b 0x%(GAME_PLUS)X
    beq.w 5f
    lea label1,%%a1
5:  moveq #%(W1)d,%%d0
6:  move.w (%%a1)+,2(%%a0)
    dbf %%d0,6b
8:  movem.l (%%sp)+,%%d0-%%d2/%%a0-%%a1
    rts
9:  jmp 0x%(menu080)X
    .even
label0: .word %(label0)s
label1: .word %(label1)s
""" % v, why="OPTIONS (AES): the GAME line - LEVEL and TEST start the original game or 1 PLAYER PLUS")
    rom.write(old, bytes.fromhex("4EF9") + wrap.to_bytes(4, "big"), expect=bytes.fromhex("4EF9") + menu080.to_bytes(4, "big"),
              why="title menu: OPTIONS through the GAME line (AES)")
