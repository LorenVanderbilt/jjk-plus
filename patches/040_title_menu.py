NAME = "title-menu"
DESCRIPTION = "Home console (AES): Start on the title opens a menu - ORIGINAL GAME, OPTIONS (level select)"

# Where the menu goes: the fix-layer row of its first line (two lines) and the arrow's column (the text follows it).
# Rows 24-25 sit between the logo's TM (row 23) and the copyright line (row 27); PRESS START was on row 25.
MENU_ROW, MENU_COLUMN = 24, 13
# The OPTIONS screen (plain: black, white text - presentation later): the LEVEL line's row, the arrow's column, and
# the rows between lines (the heading sits two gaps above LEVEL, BACK one gap below it).
OPTIONS_ROW, OPTIONS_COLUMN, OPTIONS_GAP = 14, 13, 2
# The gods' tests (the platforming mini-levels after stages 3 and 5) on the OPTIONS TEST line: (name, the level of
# the stage's last floor). Which god you meet is set by the stage and the kid (the stage-end scripts at 0x2C73A:
# stage + 6 for Am): Rad meets Mars (stage 3) and Jupiter (5), Am meets Uranus (stage 9 = the second pass's 3) and
# Pluto (11).
TESTS = [("MARS", 29), ("JUPITER", 49), ("URANUS", 89), ("PLUTO", 109)]
# With no button pressed for this long (frames, 60 = 1 s) the menu closes and PRESS START blinks again.
MENU_IDLE_FRAMES = 1800
# How long the title stays after the menu closes by itself (frames).
TITLE_AFTER_MENU = 600
# Holding Left / Right in OPTIONS: repeats after this many frames, then every REPEAT_EVERY frames (a power of two).
REPEAT_AFTER, REPEAT_EVERY = 20, 4
# Sound when the arrow moves (0 = none) and when something is picked (0 = none).
SOUND_MOVE, SOUND_PICK = 0xD7, 0

# How it works (all AES only - the MVS checks the BIOS system mode 0x10FD82 and runs the original code):
#  * Start presses reach the game through the BIOS calling PLAYER_START (0x10B2) from the vblank. In the attract
#    loop that routine now refuses the start (as the game does when it doesn't want one) and only leaves a note:
#    on the title (attract step 9) "open the menu" or, with the menu open, "Start = A"; elsewhere in the attract
#    loop (story, high scores) "go to the title now and open the menu" (during the logo build-up, steps 3-8, it
#    just waits for the title).
#  * The attract loop's dispatcher (0x6F98, main loop) does the "go to the title now": the same clears as the
#    game's own screen changes (objects, sprites, fix layer), then attract step 0 -> the title (patch 030).
#  * The title's wait (step 9, which patch 030 routed through its PRESS START routine) now runs the menu when it's
#    open: input, drawing, and keeping the title up. ORIGINAL GAME starts a game the way PLAYER_START does: BIOS
#    user mode 0x10FDAF = 2 and P1's "playing" byte (+0x30A) = 1; the attract dispatcher then starts the game.
#    OPTIONS is its own screen while still in step 9: the title is cleared away (the game's own clears), leaving
#    black with the fix-layer text; BACK (or B) sends the attract loop to step 0, which builds the title again, and
#    the menu reopens there with the arrow on OPTIONS. A on the LEVEL line starts the game on that level at once.
#  * A on OPTIONS' LEVEL line starts a game the same way, marked as a level-select start: the how-to-play is
#    skipped, the character select confirms itself, and the chosen level (with its stage, floor and kid) goes in.
#    ORIGINAL GAME from the main menu is the untouched original (from the start, how-to-play, character select).
PLAYER_START = 0x10B2           # move.b 0x10FDAF,d0 ; bne.w ...
ATTRACT = 0x6F98                # lea 0x100600,a6  (attract dispatcher, mode 0)
TITLE_WAIT = 0x75AA             # jmp <patch 030's title routine> ; nop
FIX_CLEAR_CALL = 0x75CA         # jsr <patch 020's FIX_CLEAR>
HOWTO = 0x6D46                  # tst.b 0x10FD8B ; bne.w 0x6D64 (skip the how-to-play)
HOWTO_SKIP_BYTE = 0x10FD8B
CHARSEL = 0x1BB0                # P1 sub-mode 4: tst.w 286(a6) ; beq.w 0x1BD6 (the character select)
CHARSEL_CHOOSE = 0x1BD6
SUBMODE_DISPATCH = 0x19EA       # move.b 108(a6),d0 ; lsl.w #2,d0 (the player sub-mode dispatcher)
SYSTEM_MODE = 0x10FD82
USER_MODE = 0x10FDAF            # BIOS: 1 attract, 2 game
START_FLAGS = 0x10FDB4
TOP_MODE = 0x100546
ATTRACT_STEP = 0x1006F0
P1_PLAYING = 0x10090A
P1_LEVEL = 0x100906
P1_NEW, P1_HELD, P2_NEW, P2_HELD = 0x10FD97, 0x10FD96, 0x10FD9D, 0x10FD9C
SOUND_COMMAND, QUEUE_SOUND = 0x10054C, 0x8BD2
STORY_NEXT, STORY_DONE = 0x10C000, 0x10C001     # patch 030's flags
# spare RAM (never used by the game - docs/code_map.md)
MENU = 0x10C002         # 0 closed, 1 main menu, 2 options
CURSOR = 0x10C003
PENDING = 0x10C004      # open the menu as soon as the title is up
SWITCH = 0x10C005       # go to the title now (set in the vblank, done by the attract dispatcher)
SELECT = 0x10C006       # Start was pressed with the menu open
LEVEL = 0x10C007        # the start level, 0-119 (kept until power off)
REPEAT = 0x10C008       # frames Left / Right has been held
IDLE = 0x10C00A         # word: frames without a button
LINE = 0x10C010         # WIDTH words: the LEVEL line being built
LEVEL_START = 0x10C00C  # 1 = this game was started from the level select
START_AT = 0x10C00D     # the level it starts on (LEVEL, or a test's floor)
TEST = 0x10C00E         # the test chosen on the TEST line, 0-3
WIN_NOW = 0x10C00F      # 1 = count the first floor as won (a test start), 2 = its first frame has run

SMALL = {chr(65 + i): 0x0A00 + i for i in range(26)}
SMALL.update({str(i): 0x0A1A + i for i in range(10)})
SMALL.update({" ": 0x0420, "-": 0x0A26})
ARROW, BLANK = 0x0A2B, 0x00FF
WIDTH = 16              # letters a menu line holds (after the arrow)


def kid(level):
    return "BOY" if level < 60 else "GIRL"     # Rad for levels 1-60, Am from 61 (the game swaps kids at 60)


def words(text):
    text = text.ljust(WIDTH)
    assert len(text) == WIDTH
    return ", ".join("0x%04X" % SMALL[c] for c in text)


def apply(rom):
    assert REPEAT_EVERY in (1, 2, 4, 8, 16)
    assert rom.u16(TITLE_WAIT) == 0x4EF9, "patch 030's title routine not found"
    title030 = rom.u32(TITLE_WAIT + 2)
    assert rom.u16(FIX_CLEAR_CALL) == 0x4EB9 and rom.u32(FIX_CLEAR_CALL + 2) != 0xC004C2, "patch 020 not found"
    fix_clear = rom.u32(FIX_CLEAR_CALL + 2)
    row0 = 0x7000 + MENU_COLUMN * 32 + MENU_ROW
    row1 = row0 + 1

    start = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.s orig\n"
        "    cmp.b #1,0x%X\n"              # attract (BIOS user mode 1)
        "    bne.s orig\n"
        "    tst.b 0x%X\n"                 # the game's attract mode
        "    bne.s orig\n"
        "    clr.b 0x%X\n"                 # refuse the start
        "    cmp.b #9,0x%X\n"
        "    bne.s 2f\n"
        "    tst.b 0x%X\n"
        "    bne.s 1f\n"
        "    move.b #1,0x%X\n"             # title up, menu closed: open it
        "    rts\n"
        "1:  move.b #1,0x%X\n"             # menu open: Start = A
        "    rts\n"
        "2:  move.b #1,0x%X\n"             # elsewhere: the menu once the title is up...
        "    cmp.b #3,0x%X\n"
        "    blo.s 3f\n"
        "    cmp.b #8,0x%X\n"
        "    bls.s 4f\n"                   # (logo being built: just wait for it)
        "3:  move.b #1,0x%X\n"             # ...and go to the title now
        "4:  rts\n"
        "orig:\n"
        "    move.b 0x%X,%%d0\n"
        "    jmp 0x%X\n" % (SYSTEM_MODE, USER_MODE, TOP_MODE, START_FLAGS, ATTRACT_STEP, MENU, PENDING, SELECT,
                           PENDING, ATTRACT_STEP, ATTRACT_STEP, SWITCH, USER_MODE, PLAYER_START + 6),
        why="PLAYER_START (AES attract): Start opens the title menu instead of starting a game")
    rom.write(PLAYER_START, bytes.fromhex("4EF9") + start.to_bytes(4, "big"),
              expect=bytes.fromhex("10390010FDAF"), why="PLAYER_START: the title menu (AES)")

    switch = rom.place_code(
        "    lea 0x100600,%%a6\n"
        "    tst.b 0x%X\n"
        "    beq.s 9f\n"
        "    clr.b 0x%X\n"
        "    movem.l %%d0-%%d7/%%a0-%%a5,-(%%sp)\n"
        "    lea 0x10E000,%%a0\n"          # the objects, as the game clears them (0x6FC0)
        "    moveq #17,%%d0\n"
        "1:  clr.w (%%a0)\n"
        "    lea 128(%%a0),%%a0\n"
        "    dbf %%d0,1b\n"
        "    jsr 0x12A4\n"                 # the clears the title -> high scores change does (0x75C6)
        "    jsr 0x%X\n"
        "    jsr 0x1278\n"
        "    movem.l (%%sp)+,%%d0-%%d7/%%a0-%%a5\n"
        "    clr.b 0x%X\n"
        "    clr.b 0x%X\n"
        "    clr.b 240(%%a6)\n"            # attract step 0: palettes, then the title
        "9:  rts\n" % (SWITCH, SWITCH, fix_clear, STORY_NEXT, STORY_DONE),
        why="attract dispatcher (AES): Start in the story / high scores goes to the title")
    rom.write(ATTRACT, bytes.fromhex("4EB9") + switch.to_bytes(4, "big"),
              expect=bytes.fromhex("4DF900100600"), why="attract dispatcher: go to the title on request (AES)")

    # A level-select start skips the how-to-play: the game itself skips it when A is pressed during it (0x6D46
    # tests the BIOS byte 0x10FD8B, then A; either one ends it), so the test now also counts a level-select start.
    howto = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.s 1f\n"                  # (Z clear: the game's "skip" branch is taken)
        "    tst.b 0x%X\n"                # the original test
        "1:  rts\n" % (LEVEL_START, HOWTO_SKIP_BYTE),
        why="how-to-play (AES level select): skipped, as if A was pressed")
    rom.write(HOWTO, bytes.fromhex("4EB9") + howto.to_bytes(4, "big"),
              expect=bytes.fromhex("4A390010FD8B"), why="how-to-play: skipped on a level-select start")

    # ... and the character select confirms itself at once, which is also the moment (after the how-to-play has
    # reset the floor, 0x7A54) the chosen level goes in: level +0x306, stage +0x307 and floor +0x308 worked out the
    # way the game does between floors (0x2614: level / 10, minus 6 from the second 60; level % 10), and the kid
    # +0x309: Rad (0) for levels 1-60, Am (1) for 61-120 - the game swaps kids at level 60 (0x613C).
    charsel = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.s 9f\n"
        "    cmpa.l #0x100600,%%a6\n"     # P1 only
        "    bne.s 9f\n"
        "    tst.b 0x%X\n"
        "    beq.s 9f\n"
        "    clr.b 0x%X\n"
        "    move.l %%d0,-(%%sp)\n"
        "    moveq #0,%%d0\n"
        "    move.b 0x%X,%%d0\n"
        "    move.b %%d0,0x306(%%a6)\n"   # level
        "    clr.b 0x309(%%a6)\n"         # Rad...
        "    cmp.b #60,%%d0\n"
        "    blo.s 1f\n"
        "    move.b #1,0x309(%%a6)\n"     # ...or Am from level 61
        "1:  divu #10,%%d0\n"
        "    cmp.b #6,%%d0\n"
        "    blo.s 2f\n"
        "    subq.b #6,%%d0\n"
        "2:  move.b %%d0,0x307(%%a6)\n"   # stage
        "    swap %%d0\n"
        "    move.b %%d0,0x308(%%a6)\n"   # floor
        "    move.l (%%sp)+,%%d0\n"
        "    move.w #1,286(%%a6)\n"       # chosen...
        "    clr.w 72(%%a6)\n"            # ...and no wait
        "9:  tst.w 286(%%a6)\n"           # the original sub-mode 4
        "    beq.s 1f\n"
        "    jmp 0x%X\n"
        "1:  jmp 0x%X\n" % (SYSTEM_MODE, LEVEL_START, LEVEL_START, START_AT, CHARSEL + 8, CHARSEL_CHOOSE),
        why="character select (AES level select): the level, its stage / floor and kid, confirmed at once")
    rom.write(CHARSEL, bytes.fromhex("4EF9") + charsel.to_bytes(4, "big") + bytes.fromhex("4E71"),
              expect=bytes.fromhex("4A6E011E67000020"), why="character select: level-select start (AES)")

    # A test start (OPTIONS' TEST line) begins on the stage's last floor and counts it as won at once: the player's
    # sub-mode dispatcher (0x19EA) lets the first frame of play (sub-mode 12) run, then switches to sub-mode 13, the
    # floor-cleared step - from there the game's own flow: the bonus count, the god's scene and the test.
    win = rom.place_code(
        "    tst.b 0x%X\n"
        "    beq.s 1f\n"
        "    cmpa.l #0x100600,%%a6\n"
        "    bne.s 1f\n"
        "    cmp.b #12,108(%%a6)\n"
        "    bne.s 1f\n"
        "    cmp.b #2,0x%X\n"
        "    beq.s 2f\n"
        "    move.b #2,0x%X\n"            # the first frame of play runs...
        "    bra.s 1f\n"
        "2:  clr.b 0x%X\n"                # ...then: floor cleared
        "    move.b #13,108(%%a6)\n"
        "1:  move.b 108(%%a6),%%d0\n"     # the original two instructions
        "    lsl.w #2,%%d0\n"
        "    rts\n" % (WIN_NOW, WIN_NOW, WIN_NOW, WIN_NOW),
        why="player sub-mode dispatcher (AES test start): the first floor counts as won")
    rom.write(SUBMODE_DISPATCH, bytes.fromhex("4EB9") + win.to_bytes(4, "big"),
              expect=bytes.fromhex("102E006CE548"), why="sub-mode dispatcher: test start (AES)")


    # (the game's sound routine uses d1 and a0 - the menu keeps the button presses in d1)
    sound = lambda n: ("    movem.l %%d1/%%a0,-(%%sp)\n    move.b #0x%X,0x%X\n    jsr 0x%X\n"
                       "    movem.l (%%sp)+,%%d1/%%a0\n" % (n, SOUND_COMMAND, QUEUE_SOUND)) if n else ""
    at = lambda row, col: 0x7000 + col * 32 + row
    v = dict(
        SYSTEM_MODE=SYSTEM_MODE, PENDING=PENDING, MENU=MENU, CURSOR=CURSOR, IDLE=IDLE, SELECT=SELECT, LEVEL=LEVEL,
        REPEAT=REPEAT, LINE=LINE, LEVEL_START=LEVEL_START, title030=title030, fix_clear=fix_clear, STORY_NEXT=STORY_NEXT,
        STORY_DONE=STORY_DONE, P1_NEW=P1_NEW, P2_NEW=P2_NEW, P1_HELD=P1_HELD, P2_HELD=P2_HELD,
        USER_MODE=USER_MODE, P1_PLAYING=P1_PLAYING, MENU_IDLE_FRAMES=MENU_IDLE_FRAMES,
        TITLE_AFTER_MENU=TITLE_AFTER_MENU, REPEAT_AFTER=REPEAT_AFTER, REPEAT_EVERY=REPEAT_EVERY,
        move=sound(SOUND_MOVE), pick=sound(SOUND_PICK), ARROW=ARROW, BLANK=BLANK, W1=WIDTH - 1,
        row0=at(MENU_ROW, MENU_COLUMN), row1=at(MENU_ROW + 1, MENU_COLUMN),
        opt0=at(OPTIONS_ROW, OPTIONS_COLUMN), opt1=at(OPTIONS_ROW + OPTIONS_GAP, OPTIONS_COLUMN),
        opt2=at(OPTIONS_ROW + 2 * OPTIONS_GAP, OPTIONS_COLUMN), W2=WIDTH * 2, START_AT=START_AT, TEST=TEST,
        WIN_NOW=WIN_NOW, tests=", ".join(words("TEST %s %s" % (name, kid(level))) for name, level in TESTS),
        boyw=", ".join("0x%04X" % SMALL[c] for c in " BOY"), girlw=", ".join("0x%04X" % SMALL[c] for c in " GIRL"),
        testlevels=", ".join(str(level) for name, level in TESTS),
        head=at(OPTIONS_ROW - 2 * OPTIONS_GAP, OPTIONS_COLUMN),
        dash=SMALL["-"], one=SMALL["1"], zero=SMALL["0"],
        main0=words("ORIGINAL GAME"), main1=words("OPTIONS"), back1=words("BACK"), level0=words("LEVEL"),
        title0=words(" OPTIONS"))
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
4:  moveq #1,%%d0                      | the last line: 1 in the main menu, 2 in OPTIONS
    cmp.b #1,0x%(MENU)X
    beq.w 1f
    moveq #2,%%d0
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
    cmp.b #1,0x%(CURSOR)X
    beq.w testline
    bhi.w 9f
    btst #4,%%d1                       | LEVEL: A starts the game on it
    beq.w 1f
%(pick)s
    move.b 0x%(LEVEL)X,0x%(START_AT)X
    move.b #1,0x%(LEVEL_START)X
    move.b #2,0x%(USER_MODE)X          | (the game's start clears the screen)
    move.b #1,0x%(P1_PLAYING)X
    clr.b 0x%(MENU)X
    bra.w done
1:  moveq #0,%%d3                      | Left / Right +-1 (with repeat), C / D +-10
    btst #2,%%d1
    beq.w 1f
    moveq #-1,%%d3
1:  btst #3,%%d1
    beq.w 2f
    moveq #1,%%d3
2:  btst #6,%%d1
    beq.w 3f
    moveq #-10,%%d3
3:  btst #7,%%d1
    beq.w 4f
    moveq #10,%%d3
4:  move.b %%d2,%%d0
    and.b #0x0C,%%d0
    bne.w 5f
    clr.b 0x%(REPEAT)X
    bra.w 7f
5:  addq.b #1,0x%(REPEAT)X
    cmp.b #%(REPEAT_AFTER)d,0x%(REPEAT)X
    blo.w 7f
    subq.b #%(REPEAT_EVERY)d,0x%(REPEAT)X  | held: repeat every REPEAT_EVERY frames
    moveq #1,%%d3
    btst #2,%%d2
    beq.w 7f
    moveq #-1,%%d3
7:  tst.w %%d3
    beq.w draw
    moveq #0,%%d0
    move.b 0x%(LEVEL)X,%%d0
    add.w %%d3,%%d0
    bpl.w 8f
    add.w #120,%%d0                    | wrap round
8:  cmp.w #120,%%d0
    blo.w 1f
    sub.w #120,%%d0
1:  move.b %%d0,0x%(LEVEL)X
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
1:  moveq #0,%%d3                      | Left / Right: the next test (four, round)
    btst #2,%%d1
    beq.w 2f
    moveq #-1,%%d3
2:  btst #3,%%d1
    beq.w 3f
    moveq #1,%%d3
3:  tst.w %%d3
    beq.w draw
    add.b 0x%(TEST)X,%%d3
    and.b #3,%%d3
    move.b %%d3,0x%(TEST)X
%(move)s
    bra.w draw
9:  btst #4,%%d1                       | BACK
    beq.w draw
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
    lea back1,%%a1
    move.w #0x%(opt2)X,%%d0
    moveq #2,%%d1
    bsr.w line
done:
    movem.l (%%sp)+,%%d0-%%d3/%%a0-%%a1
    rts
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
| line: d0 = VRAM address of the arrow column, a1 = 13 tile words, d1 = this line's number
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
| levelline: LINE = "LEVEL s-f" (stage 1-12, floor 1-10) padded with spaces
levelline:
    lea 0x%(LINE)X,%%a0
    lea level0,%%a1
    moveq #%(W1)d,%%d0
1:  move.w (%%a1)+,(%%a0)+
    dbf %%d0,1b
    lea 0x%(LINE)X+12,%%a0             | the number goes after "LEVEL "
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
title0: .word %(title0)s
tests:  .word %(tests)s
boyw:   .word %(boyw)s, 0
girlw:  .word %(girlw)s, 0
testlevels: .byte %(testlevels)s
    .even
""" % v, why="title (AES): the menu - ORIGINAL GAME / OPTIONS (its own screen: LEVEL, BACK) - or 030's PRESS START")
    rom.write(TITLE_WAIT, bytes.fromhex("4EF9") + menu.to_bytes(4, "big"),
              expect=bytes.fromhex("4EF9") + title030.to_bytes(4, "big"), why="title wait: the menu (AES)")
