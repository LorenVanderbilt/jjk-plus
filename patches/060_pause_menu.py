NAME = "pause-menu"
DESCRIPTION = "Start during play pauses, with a menu: resume, next level, restart, title (1P Plus's box: patch 200)"

# Where the menu goes: the right-hand panel (P2's side, black in a one-player game). The fix-layer row of the
# heading, and the arrow's column (the text follows it). What was under it is put back afterwards.
PAUSE_ROW, PAUSE_COLUMN = 12, 25
GAP = 2                       # rows between the menu's lines
SOUND_MOVE = 0xD7             # when the arrow moves (0 = none)

# The original game has no pause in a one-player game: Start during play reaches PLAYER_START (from the BIOS, in the
# vblank), which ignores it for a player already playing. On the AES:
#  * PLAYER_START (patch 040's hook at 0x10B2, now reached through this one) notes a P1 Start during play
#    (game mode 3, P1's sub-mode 12 = a piece in play) as a pause request (and refuses it as a start).
#  * The main loop's call of the frame's game work (0x126A: jsr 0x174A) runs the pause instead while paused: the
#    game logic stands still (the vblank still draws, the music plays on), the menu reads P1's buttons.
#  * Its actions use the game's own steps for P1 (sub-mode +0x6C):
#      NEXT LEVEL - 13, "floor cleared" (bonus, the next floor; a stage's end brings its god scene, as in play)
#      RESTART    - 25, "start a floor" (the layout again, the intro, READY), with the piece state (+0x6D) back to
#                   0 so a fresh piece starts at the top
#      TITLE      - 24, the game-over step (GAME OVER, then the attract loop's title)
PLAYER_START = 0x10B2           # jmp <patch 040's PLAYER_START hook>
FRAME_WORK = 0x126A             # jsr 0x174A
GAME_FRAME = 0x174A
SYSTEM_MODE = 0x10FD82
USER_MODE = 0x10FDAF
START_FLAGS = 0x10FDB4          # BIOS: bit 0 / 1 = P1 / P2 pressed Start
TOP_MODE = 0x100546
P1_SUB, P1_PIECE, P1_PLAYING = 0x10066C, 0x10066D, 0x10090A
P1_NEW = 0x10FD97
SOUND_COMMAND, QUEUE_SOUND = 0x10054C, 0x8BD2
# spare RAM (never used by the game - docs/code_map.md)
PAUSED = 0x10C100
PAUSE_REQ = 0x10C101            # Start pressed during play (set in the vblank)
PCURSOR = 0x10C102
SAVED = 0x10C110                # the fix-layer words under the menu (ROWS x COLUMNS words)
ITEMS = ["RESUME", "NEXT LEVEL", "RESTART", "TITLE"]
COLUMNS = 12                    # arrow + 11 letters (the panel is 13 columns wide)
ROWS = 1 + GAP * len(ITEMS)    # the heading and the items (with their gaps)

SMALL = {chr(65 + i): 0x0A00 + i for i in range(26)}
SMALL.update({" ": 0x0420})
ARROW, BLANK = 0x0A2B, 0x00FF


def words(text):
    text = text.ljust(COLUMNS - 1)
    return ", ".join("0x%04X" % SMALL[c] for c in text)


def apply(rom):
    assert rom.u16(PLAYER_START) == 0x4EF9, "patch 040's PLAYER_START hook not found"
    start040 = rom.u32(PLAYER_START + 2)
    at = lambda row, col: 0x7000 + col * 32 + row
    sound = ("    movem.l %%d1/%%a0,-(%%sp)\n    move.b #0x%X,0x%X\n    jsr 0x%X\n    movem.l (%%sp)+,%%d1/%%a0\n"
             % (SOUND_MOVE, SOUND_COMMAND, QUEUE_SOUND)) if SOUND_MOVE else ""

    start = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.s 9f\n"
        "    cmp.b #2,0x%X\n"              # a game on
        "    bne.s 9f\n"
        "    cmp.b #3,0x%X\n"              # in play
        "    bne.s 9f\n"
        "    tst.b 0x%X\n"                 # P1 playing...
        "    beq.s 9f\n"
        "    cmp.b #12,0x%X\n"             # ...with a piece in play
        "    bne.s 9f\n"
        "    bclr #0,0x%X\n"               # P1's Start: not a start...
        "    beq.s 9f\n"
        "    move.b #1,0x%X\n"             # ...a pause (or, paused, resume)
        "9:  jmp 0x%X\n" % (SYSTEM_MODE, USER_MODE, TOP_MODE, P1_PLAYING, P1_SUB, START_FLAGS, PAUSE_REQ, start040),
        why="PLAYER_START (AES): P1's Start during play = pause")
    rom.write(PLAYER_START, bytes.fromhex("4EF9") + start.to_bytes(4, "big"),
              expect=bytes.fromhex("4EF9") + start040.to_bytes(4, "big"), why="PLAYER_START: pause (AES)")

    v = dict(SYSTEM_MODE=SYSTEM_MODE, PAUSED=PAUSED, PAUSE_REQ=PAUSE_REQ, PCURSOR=PCURSOR, SAVED=SAVED,
             TOP_MODE=TOP_MODE, P1_SUB=P1_SUB, P1_PIECE=P1_PIECE, P1_NEW=P1_NEW, GAME_FRAME=GAME_FRAME,
             first=at(PAUSE_ROW, PAUSE_COLUMN), R1=ROWS - 1, C1=COLUMNS - 1, L1=COLUMNS - 2, N1=len(ITEMS) - 1,
             head=at(PAUSE_ROW, PAUSE_COLUMN), item0=at(PAUSE_ROW + GAP, PAUSE_COLUMN), GAP=GAP,
             ARROW=ARROW, BLANK=BLANK, move=sound, STEP=COLUMNS * 2,
             heading=words(" PAUSE"), items="\n    .word ".join(words(t) for t in ITEMS))
    pause = rom.place_code("""
    tst.b 0x%(SYSTEM_MODE)X
    bne.w run
    tst.b 0x%(PAUSED)X
    bne.w paused
    tst.b 0x%(PAUSE_REQ)X
    beq.w run
    clr.b 0x%(PAUSE_REQ)X
    cmp.b #3,0x%(TOP_MODE)X            | still in play with a piece?
    bne.w run
    cmp.b #12,0x%(P1_SUB)X
    bne.w run
    move.b #1,0x%(PAUSED)X             | pause: keep what's under the menu, then draw it
    clr.b 0x%(PCURSOR)X
    bsr.w save
    bsr.w wipe
    bsr.w draw
    rts
run:
    jmp 0x%(GAME_FRAME)X
paused:
    movem.l %%d0-%%d2/%%a0-%%a1,-(%%sp)
    move.b 0x%(P1_NEW)X,%%d1
    tst.b 0x%(PAUSE_REQ)X              | Start again: resume
    beq.w 1f
    clr.b 0x%(PAUSE_REQ)X
    bra.w resume
1:  btst #5,%%d1                       | B: resume
    bne.w resume
    btst #0,%%d1                       | Up / Down (round)
    beq.w 2f
    subq.b #1,0x%(PCURSOR)X
    bpl.w 3f
    move.b #%(N1)d,0x%(PCURSOR)X
    bra.w 3f
2:  btst #1,%%d1
    beq.w 4f
    addq.b #1,0x%(PCURSOR)X
    cmp.b #%(N1)d,0x%(PCURSOR)X
    bls.w 3f
    clr.b 0x%(PCURSOR)X
3:
%(move)s
4:  btst #4,%%d1                       | A: do it
    beq.w 8f
    move.b 0x%(PCURSOR)X,%%d0
    beq.w resume
    bsr.w restore
    clr.b 0x%(PAUSED)X
    cmp.b #1,%%d0
    bne.w 5f
    move.b #13,0x%(P1_SUB)X            | NEXT LEVEL: floor cleared
    bra.w 9f
5:  cmp.b #2,%%d0
    bne.w 6f
    move.b #25,0x%(P1_SUB)X            | RESTART: start the floor again...
    clr.b 0x%(P1_PIECE)X               | ...with a fresh piece
    bra.w 9f
6:  move.b #24,0x%(P1_SUB)X            | TITLE: game over -> the title
    bra.w 9f
resume:
    bsr.w restore
    clr.b 0x%(PAUSED)X
    bra.w 9f
8:  bsr.w draw
9:  movem.l (%%sp)+,%%d0-%%d2/%%a0-%%a1
    rts
| save / restore: the fix-layer words under the menu <-> SAVED (column by column)
save:
    movem.l %%d0-%%d2/%%a0-%%a1,-(%%sp)
    lea 0x3C0000,%%a0
    lea 0x%(SAVED)X,%%a1
    move.w #0x%(first)X,%%d2
    moveq #%(C1)d,%%d1
1:  moveq #%(R1)d,%%d0
2:  move.w %%d2,(%%a0)
    nop                                | (give the video chip a moment before reading)
    nop
    move.w 2(%%a0),(%%a1)+
    addq.w #1,%%d2
    dbf %%d0,2b
    add.w #32-%(R1)d-1,%%d2
    dbf %%d1,1b
    movem.l (%%sp)+,%%d0-%%d2/%%a0-%%a1
    rts
restore:
    movem.l %%d0-%%d2/%%a0-%%a1,-(%%sp)
    lea 0x3C0000,%%a0
    lea 0x%(SAVED)X,%%a1
    move.w #1,4(%%a0)
    move.w #0x%(first)X,%%d2
    moveq #%(C1)d,%%d1
1:  move.w %%d2,(%%a0)
    moveq #%(R1)d,%%d0
2:  move.w (%%a1)+,2(%%a0)
    dbf %%d0,2b
    add.w #32,%%d2
    dbf %%d1,1b
    movem.l (%%sp)+,%%d0-%%d2/%%a0-%%a1
    rts
| wipe: blank the whole menu area (its gaps too - e.g. the P2 side's PUSH START BUTTON)
wipe:
    movem.l %%d0-%%d2/%%a0-%%a1,-(%%sp)
    lea 0x3C0000,%%a0
    move.w #1,4(%%a0)
    move.w #0x%(first)X,%%d2
    moveq #%(C1)d,%%d1
1:  move.w %%d2,(%%a0)
    moveq #%(R1)d,%%d0
2:  move.w #0x%(BLANK)X,2(%%a0)
    dbf %%d0,2b
    add.w #32,%%d2
    dbf %%d1,1b
    movem.l (%%sp)+,%%d0-%%d2/%%a0-%%a1
    rts
| draw: the heading and the items, the arrow at the cursor (rows across: VRAM step 32)
draw:
    movem.l %%d0-%%d2/%%a0-%%a1,-(%%sp)
    lea 0x3C0000,%%a0
    move.w #32,4(%%a0)
    move.w #0x%(head)X,(%%a0)
    move.w #0x%(BLANK)X,2(%%a0)
    lea heading,%%a1
    moveq #%(L1)d,%%d0
1:  move.w (%%a1)+,2(%%a0)
    dbf %%d0,1b
    lea items,%%a1
    move.w #0x%(item0)X,%%d2
    moveq #0,%%d1
2:  move.w %%d2,(%%a0)
    move.w #0x%(BLANK)X,%%d0
    cmp.b 0x%(PCURSOR)X,%%d1
    bne.w 3f
    move.w #0x%(ARROW)X,%%d0
3:  move.w %%d0,2(%%a0)
    moveq #%(L1)d,%%d0
4:  move.w (%%a1)+,2(%%a0)
    dbf %%d0,4b
    addq.w #%(GAP)d,%%d2
    addq.b #1,%%d1
    cmp.b #%(N1)d,%%d1
    bls.w 2b
    movem.l (%%sp)+,%%d0-%%d2/%%a0-%%a1
    rts
    .even
heading: .word %(heading)s
items:
    .word %(items)s
""" % v, why="main loop (AES): the pause - the game stands still, the debug menu runs")
    rom.write(FRAME_WORK, bytes.fromhex("4EB9") + pause.to_bytes(4, "big"),
              expect=bytes.fromhex("4EB90000174A"), why="main loop: the frame's game work, or the pause (AES)")
