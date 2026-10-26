NAME = "options-difficulty-sound"
DESCRIPTION = "Home console (AES): OPTIONS gains DIFFICULTY (1-8) and a SOUND test"

# OPTIONS, now five lines:  LEVEL s-f BOY|GIRL   (A starts it - as before)
#                           TEST <god> BOY|GIRL  (A starts it - as before)
#                           DIFFICULTY n         (Left / Right: 1-8)
#                           SOUND xx             (Left / Right: the next sound, hex; A plays it, C stops the music)
#                           BACK
# The DIFFICULTY is the game's own setting - the one an arcade operator picks in the BIOS menu (the cartridge header:
# "DIFFICULTY LEVEL 1-8", default 4). The game keeps it in BIOS RAM 0x10FD8C (0-7) and uses it in one place: the
# pieces' fall speed (0x2BBA: stage + a late-floor boost + difficulty - 2, a speed step 0-15). The AES has no such
# menu, so it always played LEVEL 4; now it can be chosen. Kept until power-off.
# The SOUND line queues the number as a sound command (0x10054C + 0x8BD2, as the game does); C sends 0x20, which
# stops the music (what the game sends before each floor's music). Measured on recorded audio: 0x20 silences the
# music and the next command plays; 0x01 halts the sound driver for good (the BIOS's "cartridge swap" command) and
# 0x03 resets it into silence - neither is a usable stop.
#
# The menu's code is patch 040's (committed - never grown): this patch places an extended copy of it and points the
# title's wait (0x75AA) at the copy instead. Patch 040's other hooks (PLAYER_START, the attract dispatcher, the
# how-to-play / character select / test starts) share the same RAM flags, so they work with this copy unchanged.
DIFFICULTY = 0x10FD8C           # BIOS game setting 3 (0-7 = LEVEL 1-8)
SOUND_NUM = 0x10C034            # spare RAM: the SOUND line's position in SOUNDS
# The sound numbers the SOUND line steps through: the ones that make a sound (docs/sound_list.csv - each command
# played alone from silence, measured on recorded audio, 2026-10-26). Left out: the 79 that do nothing, 0x20 (the
# music stop - C), and the driver's controls 0x01 (halt), 0x03 (reset), 0x04 and 0x10 (they leave the driver
# broken or silent until power-off).
SOUNDS = [
    0x02, 0x23, 0x25, 0x26, 0x27, 0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30, 0x32, 0x33, 0x34, 0x35,
    0x36, 0x37, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x40, 0x41, 0x42, 0x43, 0x44, 0x45, 0x46, 0x47,
    0x48, 0x49, 0x4A, 0x4C, 0x4D, 0x4F, 0x5F, 0x60, 0x61, 0x62, 0x63, 0x64, 0x65, 0x7F, 0x80, 0x81, 0x82, 0x83,
    0x84, 0x85, 0x86, 0x87, 0x88, 0x89, 0x8A, 0x8B, 0x8C, 0x8D, 0x8E, 0x8F, 0x90, 0x91, 0x92, 0x93, 0x94, 0x95,
    0x96, 0x97, 0x98, 0x99, 0x9A, 0x9B, 0x9C, 0x9D, 0x9E, 0x9F, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5, 0xA6, 0xA7,
    0xA8, 0xA9, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF, 0xB0, 0xB1, 0xB2, 0xB3, 0xB4, 0xB5, 0xB6, 0xB7, 0xB8, 0xB9,
    0xBA, 0xBB, 0xBC, 0xBD, 0xBE, 0xBF, 0xC0, 0xC1, 0xC2, 0xC3, 0xC4, 0xC5, 0xC6, 0xC7, 0xC8, 0xC9, 0xCA, 0xCB,
    0xCC, 0xCD, 0xCE, 0xCF, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0xD9, 0xDA, 0xDB, 0xDC, 0xDD,
    0xDE, 0xDF, 0xE0, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xE8, 0xE9, 0xEA, 0xEB, 0xEC, 0xED, 0xEE, 0xEF,
    0xF0, 0xF1, 0xF2, 0xF3, 0xF4, 0xF5, 0xF6, 0xF7, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD, 0xFE]
SOUND_STOP = 0x20
# The OPTIONS lines' rows: the first line's row and the rows between lines (the heading two gaps above).
OPTIONS_ROW, OPTIONS_GAP = 12, 2

import importlib.util, os
_spec = importlib.util.spec_from_file_location("p040", os.path.join(os.path.dirname(__file__), "040_title_menu.py"))
p040 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p040)

HEX = "0123456789ABCDEF"


def apply(rom):
    m = p040
    assert rom.u16(m.TITLE_WAIT) == 0x4EF9, "patch 040's menu not found"
    menu040 = rom.u32(m.TITLE_WAIT + 2)
    # patch 040's menu starts with its checks, then "jmp <patch 030's PRESS START routine>" - the first jmp in it
    title030 = next(rom.u32(a + 2) for a in range(menu040, menu040 + 64, 2) if rom.u16(a) == 0x4EF9)
    fix_clear = rom.u32(m.FIX_CLEAR_CALL + 2)
    at = lambda row, col: 0x7000 + col * 32 + row
    sound = lambda n: ("    movem.l %%d1/%%a0,-(%%sp)\n    move.b #0x%X,0x%X\n    jsr 0x%X\n"
                       "    movem.l (%%sp)+,%%d1/%%a0\n" % (n, m.SOUND_COMMAND, m.QUEUE_SOUND)) if n else ""
    col = m.OPTIONS_COLUMN
    v = dict(
        SYSTEM_MODE=m.SYSTEM_MODE, PENDING=m.PENDING, MENU=m.MENU, CURSOR=m.CURSOR, IDLE=m.IDLE, SELECT=m.SELECT,
        LEVEL=m.LEVEL, REPEAT=m.REPEAT, LINE=m.LINE, LEVEL_START=m.LEVEL_START, title030=title030,
        fix_clear=fix_clear, STORY_NEXT=m.STORY_NEXT, STORY_DONE=m.STORY_DONE, P1_NEW=m.P1_NEW, P2_NEW=m.P2_NEW,
        P1_HELD=m.P1_HELD, P2_HELD=m.P2_HELD, USER_MODE=m.USER_MODE, P1_PLAYING=m.P1_PLAYING,
        MENU_IDLE_FRAMES=m.MENU_IDLE_FRAMES, TITLE_AFTER_MENU=m.TITLE_AFTER_MENU, REPEAT_AFTER=m.REPEAT_AFTER,
        REPEAT_EVERY=m.REPEAT_EVERY, move=sound(m.SOUND_MOVE), pick=sound(m.SOUND_PICK), ARROW=m.ARROW,
        BLANK=m.BLANK, W1=m.WIDTH - 1, W2=m.WIDTH * 2, START_AT=m.START_AT, TEST=m.TEST, WIN_NOW=m.WIN_NOW,
        row0=at(m.MENU_ROW, m.MENU_COLUMN), row1=at(m.MENU_ROW + 1, m.MENU_COLUMN),
        head=at(OPTIONS_ROW - 2 * OPTIONS_GAP, col),
        opt0=at(OPTIONS_ROW, col), opt1=at(OPTIONS_ROW + OPTIONS_GAP, col),
        opt2=at(OPTIONS_ROW + 2 * OPTIONS_GAP, col), opt3=at(OPTIONS_ROW + 3 * OPTIONS_GAP, col),
        opt4=at(OPTIONS_ROW + 4 * OPTIONS_GAP, col),
        DIFFICULTY=DIFFICULTY, SOUND_NUM=SOUND_NUM, SOUND_COMMAND=m.SOUND_COMMAND, QUEUE_SOUND=m.QUEUE_SOUND,
        SOUND_STOP=SOUND_STOP, NSOUNDS=len(SOUNDS), soundlist=", ".join("0x%02X" % n for n in SOUNDS),
        tests=", ".join(m.words("TEST %s %s" % (name, m.kid(level))) for name, level in m.TESTS),
        testlevels=", ".join(str(level) for name, level in m.TESTS),
        boyw=", ".join("0x%04X" % m.SMALL[c] for c in " BOY"), girlw=", ".join("0x%04X" % m.SMALL[c] for c in " GIRL"),
        hexdigits=", ".join("0x%04X" % (m.SMALL[c] if c in m.SMALL else 0x0A00 + ord(c) - 65) for c in HEX),
        dash=m.SMALL["-"], one=m.SMALL["1"], zero=m.SMALL["0"],
        main0=m.words("ORIGINAL GAME"), main1=m.words("OPTIONS"), back1=m.words("BACK"), level0=m.words("LEVEL"),
        diff0=m.words("DIFFICULTY"), sound0=m.words("SOUND"), title0=m.words(" OPTIONS"))
    menu = rom.place_code("""
    tst.b 0x%(SYSTEM_MODE)X
    bne.w 1f
    moveq #0,%%d0
    move.b 0x%(PENDING)X,%%d0
    beq.w 1f
    clr.b 0x%(PENDING)X                | open the menu (PENDING = 1 + the line the arrow starts on)
    subq.b #1,%%d0
    move.b %%d0,0x%(CURSOR)X
    move.b #1,0x%(MENU)X
    clr.w 0x%(IDLE)X
1:  tst.b 0x%(MENU)X
    bne.w menu
    jmp 0x%(title030)X                 | closed (or MVS): patch 030's PRESS START and wait
menu:
    move.w #60,232(%%a6)               | keep the title step going
    movem.l %%d0-%%d3/%%a0-%%a1,-(%%sp)
    move.b 0x%(P1_NEW)X,%%d1           | new presses, either player
    or.b 0x%(P2_NEW)X,%%d1
    move.b 0x%(P1_HELD)X,%%d2          | held
    or.b 0x%(P2_HELD)X,%%d2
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
4:  moveq #1,%%d0                      | the last line: 1 in the main menu, 4 in OPTIONS
    cmp.b #1,0x%(MENU)X
    beq.w 1f
    moveq #4,%%d0
1:  btst #0,%%d1                       | Up (round to the last line)
    beq.w 2f
    subq.b #1,0x%(CURSOR)X
    bpl.w 3f
    move.b %%d0,0x%(CURSOR)X
    bra.w 3f
2:  btst #1,%%d1                       | Down (round to the first)
    beq.w 5f
    addq.b #1,0x%(CURSOR)X
    cmp.b 0x%(CURSOR)X,%%d0
    bhs.w 3f
    clr.b 0x%(CURSOR)X
3:
%(move)s
5:  cmp.b #1,0x%(MENU)X
    bne.w options
    btst #5,%%d1                       | main menu: B closes it
    bne.w close
    btst #4,%%d1
    beq.w draw
%(pick)s
    tst.b 0x%(CURSOR)X
    bne.w 6f
    clr.b 0x%(LEVEL_START)X            | ORIGINAL GAME: the original game, from the start
    move.b #2,0x%(USER_MODE)X          | (started as PLAYER_START would)
    move.b #1,0x%(P1_PLAYING)X
    clr.b 0x%(MENU)X
    bra.w blank
6:  move.b #2,0x%(MENU)X               | OPTIONS: its own screen - clear the title away
    clr.b 0x%(CURSOR)X
    bsr.w clearscreen
    bra.w draw
options:
    btst #5,%%d1
    bne.w back
    bsr.w leftright                    | d3 = -1 / 0 / +1 (Left / Right, with repeat)
    move.b 0x%(CURSOR)X,%%d0
    beq.w levelline0
    cmp.b #1,%%d0
    beq.w testline
    cmp.b #2,%%d0
    beq.w diffline
    cmp.b #3,%%d0
    beq.w soundline
    btst #4,%%d1                       | BACK
    beq.w draw
    bra.w back
levelline0:
    btst #4,%%d1                       | LEVEL: A starts the game on it
    beq.w 1f
%(pick)s
    move.b 0x%(LEVEL)X,0x%(START_AT)X
    move.b #1,0x%(LEVEL_START)X
    move.b #2,0x%(USER_MODE)X          | (the game's start clears the screen)
    move.b #1,0x%(P1_PLAYING)X
    clr.b 0x%(MENU)X
    bra.w done
1:  btst #6,%%d1                       | C / D: +-10
    beq.w 2f
    moveq #-10,%%d3
2:  btst #7,%%d1
    beq.w 3f
    moveq #10,%%d3
3:  tst.w %%d3
    beq.w draw
    moveq #0,%%d0
    move.b 0x%(LEVEL)X,%%d0
    add.w %%d3,%%d0
    bpl.w 4f
    add.w #120,%%d0                    | wrap round
4:  cmp.w #120,%%d0
    blo.w 5f
    sub.w #120,%%d0
5:  move.b %%d0,0x%(LEVEL)X
%(move)s
    bra.w draw
testline:
    btst #4,%%d1                       | TEST: A starts it - its stage's last floor, counted as won
    beq.w 1f
%(pick)s
    moveq #0,%%d0
    move.b 0x%(TEST)X,%%d0
    lea testlevels,%%a0
    move.b (%%a0,%%d0.w),0x%(START_AT)X
    move.b #1,0x%(WIN_NOW)X
    move.b #1,0x%(LEVEL_START)X
    move.b #2,0x%(USER_MODE)X
    move.b #1,0x%(P1_PLAYING)X
    clr.b 0x%(MENU)X
    bra.w done
1:  tst.w %%d3                         | Left / Right: the next test (four, round)
    beq.w draw
    add.b 0x%(TEST)X,%%d3
    and.b #3,%%d3
    move.b %%d3,0x%(TEST)X
%(move)s
    bra.w draw
diffline:
    tst.w %%d3                         | DIFFICULTY: Left / Right, 1-8 (round)
    beq.w draw
    add.b 0x%(DIFFICULTY)X,%%d3
    and.b #7,%%d3
    move.b %%d3,0x%(DIFFICULTY)X
%(move)s
    bra.w draw
soundline:
    btst #4,%%d1                       | SOUND: A plays the number...
    beq.w 1f
    movem.l %%d1/%%a0,-(%%sp)
    bsr.w soundcmd
    move.b %%d0,0x%(SOUND_COMMAND)X
    jsr 0x%(QUEUE_SOUND)X
    movem.l (%%sp)+,%%d1/%%a0
1:  btst #6,%%d1                       | ...C stops all sound
    beq.w 2f
    movem.l %%d1/%%a0,-(%%sp)
    move.b #0x%(SOUND_STOP)X,0x%(SOUND_COMMAND)X
    jsr 0x%(QUEUE_SOUND)X
    movem.l (%%sp)+,%%d1/%%a0
2:  tst.w %%d3                         | Left / Right: the next / previous sound in the list (round)
    beq.w draw
    moveq #0,%%d0
    move.b 0x%(SOUND_NUM)X,%%d0
    add.w %%d3,%%d0
    bpl.w 3f
    add.w #%(NSOUNDS)d,%%d0
3:  cmp.w #%(NSOUNDS)d,%%d0
    blo.w 4f
    sub.w #%(NSOUNDS)d,%%d0
4:  move.b %%d0,0x%(SOUND_NUM)X
    bra.w draw
back:
%(pick)s
    move.b #2,0x%(PENDING)X            | back to the title, the menu open on OPTIONS
    bra.w 1f
idle:
    clr.b 0x%(PENDING)X
    cmp.b #1,0x%(MENU)X
    beq.w close
1:  clr.b 0x%(MENU)X                   | leave OPTIONS: attract step 0 builds the title again
    bsr.w clearscreen                  | (the OPTIONS text off the fix layer)
    clr.b 0x%(STORY_NEXT)X
    clr.b 0x%(STORY_DONE)X
    clr.b 240(%%a6)
    bra.w done
close:
    clr.b 0x%(MENU)X
    move.w #%(TITLE_AFTER_MENU)d,232(%%a6)
blank:
    lea 0x3C0000,%%a0
    move.w #32,4(%%a0)
    move.w #0x%(row0)X,(%%a0)
    moveq #%(W1)d+1,%%d0
1:  move.w #0x%(BLANK)X,2(%%a0)
    dbf %%d0,1b
    move.w #0x%(row1)X,(%%a0)
    moveq #%(W1)d+1,%%d0
2:  move.w #0x%(BLANK)X,2(%%a0)
    dbf %%d0,2b
    bra.w done
draw:
    cmp.b #1,0x%(MENU)X
    bne.w 1f
    lea main0,%%a1
    move.w #0x%(row0)X,%%d0
    moveq #0,%%d1
    bsr.w line
    lea main1,%%a1
    move.w #0x%(row1)X,%%d0
    moveq #1,%%d1
    bsr.w line
    bra.w done
1:  lea title0,%%a1                    | OPTIONS: the heading (no arrow: line number 9)
    move.w #0x%(head)X,%%d0
    moveq #9,%%d1
    bsr.w line
    bsr.w levelline
    lea 0x%(LINE)X,%%a1
    move.w #0x%(opt0)X,%%d0
    moveq #0,%%d1
    bsr.w line
    moveq #0,%%d0                      | the TEST line
    move.b 0x%(TEST)X,%%d0
    mulu #%(W2)d,%%d0
    lea tests,%%a1
    add.l %%d0,%%a1
    move.w #0x%(opt1)X,%%d0
    moveq #1,%%d1
    bsr.w line
    bsr.w diffbuild                    | DIFFICULTY n
    lea 0x%(LINE)X,%%a1
    move.w #0x%(opt2)X,%%d0
    moveq #2,%%d1
    bsr.w line
    bsr.w soundbuild                   | SOUND xx
    lea 0x%(LINE)X,%%a1
    move.w #0x%(opt3)X,%%d0
    moveq #3,%%d1
    bsr.w line
    lea back1,%%a1
    move.w #0x%(opt4)X,%%d0
    moveq #4,%%d1
    bsr.w line
done:
    movem.l (%%sp)+,%%d0-%%d3/%%a0-%%a1
    rts
| leftright: d1 = new presses, d2 = held -> d3 = -1 / 0 / +1 (a press, or held: repeating)
leftright:
    moveq #0,%%d3
    btst #2,%%d1
    beq.w 1f
    moveq #-1,%%d3
1:  btst #3,%%d1
    beq.w 2f
    moveq #1,%%d3
2:  move.b %%d2,%%d0
    and.b #0x0C,%%d0
    bne.w 3f
    clr.b 0x%(REPEAT)X
    rts
3:  addq.b #1,0x%(REPEAT)X
    cmp.b #%(REPEAT_AFTER)d,0x%(REPEAT)X
    blo.w 4f
    subq.b #%(REPEAT_EVERY)d,0x%(REPEAT)X  | held: repeat every REPEAT_EVERY frames
    moveq #1,%%d3
    btst #2,%%d2
    beq.w 4f
    moveq #-1,%%d3
4:  rts
| clearscreen: the same clears the game does between attract screens (objects, sprites, fix layer)
clearscreen:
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
| copyline: a1 = a line's words -> LINE; a0 = LINE + d0 (where the value goes)
copyline:
    lea 0x%(LINE)X,%%a0
    move.w %%d0,-(%%sp)
    moveq #%(W1)d,%%d0
1:  move.w (%%a1)+,(%%a0)+
    dbf %%d0,1b
    move.w (%%sp)+,%%d0
    lea 0x%(LINE)X,%%a0
    add.w %%d0,%%a0
    rts
| levelline: LINE = "LEVEL s-f BOY|GIRL" (stage 1-12, floor 1-10)
levelline:
    lea level0,%%a1
    moveq #12,%%d0                     | after "LEVEL "
    bsr.w copyline
    moveq #0,%%d0
    move.b 0x%(LEVEL)X,%%d0
    divu #10,%%d0                      | d0.w = stage - 1, high word = floor - 1
    move.w %%d0,%%d1
    addq.w #1,%%d1
    bsr.w number
    move.w #0x%(dash)X,(%%a0)+
    swap %%d0
    move.w %%d0,%%d1
    addq.w #1,%%d1
    bsr.w number
    lea boyw,%%a1                      | then BOY (levels 1-60, Rad) or GIRL (61-120, Am)
    cmp.b #60,0x%(LEVEL)X
    blo.w 1f
    lea girlw,%%a1
1:  move.w (%%a1)+,%%d1
    beq.w 2f
    move.w %%d1,(%%a0)+
    bra.w 1b
2:  rts
| diffbuild: LINE = "DIFFICULTY n" (1-8)
diffbuild:
    lea diff0,%%a1
    moveq #22,%%d0                     | after "DIFFICULTY "
    bsr.w copyline
    moveq #0,%%d1
    move.b 0x%(DIFFICULTY)X,%%d1
    and.w #7,%%d1
    addq.w #1,%%d1
    bra.w number
| soundbuild: LINE = "SOUND xx" (hex)
soundbuild:
    lea sound0,%%a1
    moveq #12,%%d0                     | after "SOUND "
    bsr.w copyline
    move.l %%a0,-(%%sp)
    bsr.w soundcmd                     | d0 = the sound number
    move.l (%%sp)+,%%a0
    lea hexdigits,%%a1
    moveq #0,%%d1
    move.b %%d0,%%d1
    lsr.w #4,%%d1
    add.w %%d1,%%d1
    move.w (%%a1,%%d1.w),(%%a0)+
    moveq #0,%%d1
    move.b %%d0,%%d1
    and.w #15,%%d1
    add.w %%d1,%%d1
    move.w (%%a1,%%d1.w),(%%a0)+
    rts
| soundcmd: d0 = SOUNDS[SOUND_NUM]
soundcmd:
    lea soundlist,%%a0
    moveq #0,%%d0
    move.b 0x%(SOUND_NUM)X,%%d0
    move.b (%%a0,%%d0.w),%%d0
    rts
| number: d1 = 1-12 -> digit tiles at (a0)+
number:
    cmp.w #10,%%d1
    blo.w 1f
    move.w #0x%(one)X,(%%a0)+
    sub.w #10,%%d1
1:  add.w #0x%(zero)X,%%d1
    move.w %%d1,(%%a0)+
    rts
    .even
main0:  .word %(main0)s
main1:  .word %(main1)s
back1:  .word %(back1)s
level0: .word %(level0)s
diff0:  .word %(diff0)s
sound0: .word %(sound0)s
title0: .word %(title0)s
tests:  .word %(tests)s
boyw:   .word %(boyw)s, 0
girlw:  .word %(girlw)s, 0
hexdigits: .word %(hexdigits)s
testlevels: .byte %(testlevels)s
soundlist: .byte %(soundlist)s
    .even
""" % v, why="title (AES): the menu, OPTIONS with DIFFICULTY and SOUND (an extended copy of patch 040's)")
    rom.write(m.TITLE_WAIT, bytes.fromhex("4EF9") + menu.to_bytes(4, "big"),
              expect=bytes.fromhex("4EF9") + menu040.to_bytes(4, "big"), why="title wait: the extended menu (AES)")
