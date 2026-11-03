NAME = "pause-ghost"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the pause menu in a box in the well, with GHOST ON / OFF"

# The user's pick (2026-11-02, from a mock-up; a nicer design comes later, with more items): in 1 PLAYER PLUS the
# pause menu sits in a black box in the middle of the well (it also hides the board while paused), with a new line
# GHOST ON / GHOST OFF - A switches it, the menu stays up. The ghost starts on (RAM is cleared at power on) and keeps
# its setting until the machine is switched off.
# How: the main loop's call of patch 060's pause (0x126A) now comes here; outside 1 PLAYER PLUS it goes on to
# patch 060's menu as before. The ghost's set-up list hook (patch 190, at 0x136A) now comes here too: with the
# ghost off it skips the ghost and hides it.
MENU_ROW, MENU_COLUMN = 11, 14  # fix-layer row of the heading, column of the arrow (the text follows it)
GAP = 2                         # rows between the menu's lines
SOUND_MOVE = 0xD7               # when the arrow moves or GHOST switches (0 = none)

FRAME_WORK = 0x126A             # jsr <patch 060's pause>
LIST = 0x136A                   # jsr <patch 190's ghost>
PLUS = 0x10C036
SYSTEM_MODE, TOP_MODE = 0x10FD82, 0x100546
P1_SUB, P1_PIECE, P1_NEW = 0x10066C, 0x10066D, 0x10FD97
SOUND_COMMAND, QUEUE_SOUND = 0x10054C, 0x8BD2
PAUSED, PAUSE_REQ = 0x10C100, 0x10C101      # patch 060's
GHOST, GHOST_ON = 0x02E, 0x10C04C           # patch 190's
# spare RAM (cleared at power on)
GHOST_OFF = 0x10C04E            # 1 = the ghost switched off
PCURSOR = 0x10C04F
SAVED = 0x10C400                # the fix-layer words under the box
ITEMS = ["RESUME", "NEXT LEVEL", "RESTART", "GHOST ON", "TITLE", "GHOST OFF"]   # the last: line 3 when off
COLUMNS = 11                    # letters after the arrow
BOX_ROWS = 1 + 1 + GAP * 5 + 1  # a row above, the heading, the items, a row below
BOX_COLUMNS = 1 + 1 + COLUMNS + 1
SMALL_A, SMALL_ARROW = 0x0A00, 0x0A2B


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    assert rom.u16(FRAME_WORK) == 0x4EB9 and rom.u16(LIST) == 0x4EB9
    pause060 = rom.u32(FRAME_WORK + 2)
    ghost190 = rom.u32(LIST + 2)
    assert rom.u16(ghost190) == 0x4EB9, "patch 190's ghost not found"
    list170 = rom.u32(ghost190 + 2)

    # the letters on black (the font's own have see-through backgrounds): palette 0's colour 1 is black
    def on_black(n):
        at = n * 32
        tile = [[(rom.fix[at + rom.FIX_COLUMN_BYTE[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)]
                for y in range(8)]
        return [[c or 1 for c in row] for row in tile]
    black = rom.add_fix_tile([[1] * 8 for _ in range(8)], why="pause box: black", share=True)
    glyph = {" ": black, ">": rom.add_fix_tile(on_black(SMALL_ARROW), why="pause box: the arrow", share=True)}
    for ch in sorted(set("".join(ITEMS) + "PAUSE") - {" "}):
        glyph[ch] = rom.add_fix_tile(on_black(SMALL_A + ord(ch) - 65), why="pause box: " + ch, share=True)
    words = lambda text: ", ".join("0x%04X" % glyph[c] for c in text.ljust(COLUMNS))

    at = lambda row, col: 0x7000 + col * 32 + row
    sound = ("    movem.l %%d1/%%a0,-(%%sp)\n    move.b #0x%X,0x%X\n    jsr 0x%X\n    movem.l (%%sp)+,%%d1/%%a0\n"
             % (SOUND_MOVE, SOUND_COMMAND, QUEUE_SOUND)) if SOUND_MOVE else ""
    v = dict(PLUS=PLUS, pause060=pause060, SYSTEM_MODE=SYSTEM_MODE, PAUSED=PAUSED, PAUSE_REQ=PAUSE_REQ,
             PCURSOR=PCURSOR, SAVED=SAVED, TOP_MODE=TOP_MODE, P1_SUB=P1_SUB, P1_PIECE=P1_PIECE, P1_NEW=P1_NEW,
             GHOST_OFF=GHOST_OFF, first=at(MENU_ROW - 1, MENU_COLUMN - 1), R1=BOX_ROWS - 1, C1=BOX_COLUMNS - 1,
             L1=COLUMNS - 1, head=at(MENU_ROW, MENU_COLUMN), item0=at(MENU_ROW + GAP, MENU_COLUMN), GAP=GAP,
             ARROW=glyph[">"], BLACK=black, move=sound, ITEM=COLUMNS * 2,
             heading=words("  PAUSE"), items="\n    .word ".join(words(t) for t in ITEMS))
    pause = rom.place_code("""
    tst.b 0x%(PLUS)X
    beq.w old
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
    move.b #1,0x%(PAUSED)X             | pause: keep what's under the box, then draw it
    clr.b 0x%(PCURSOR)X
    bsr.w save
    bsr.w wipe
    bsr.w draw
    rts
old:
    jmp 0x%(pause060)X
run:
    jmp 0x174A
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
    move.b #4,0x%(PCURSOR)X
    bra.w 3f
2:  btst #1,%%d1
    beq.w 4f
    addq.b #1,0x%(PCURSOR)X
    cmp.b #4,0x%(PCURSOR)X
    bls.w 3f
    clr.b 0x%(PCURSOR)X
3:
%(move)s
4:  btst #4,%%d1                       | A: do it
    beq.w 8f
    move.b 0x%(PCURSOR)X,%%d0
    beq.w resume
    cmp.b #3,%%d0                      | GHOST: switch it, the menu stays
    bne.w 7f
    eori.b #1,0x%(GHOST_OFF)X
%(move)s
    bra.w 8f
7:  bsr.w restore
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
| save / restore: the fix-layer words under the box <-> SAVED (column by column)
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
| wipe: the box, black
wipe:
    movem.l %%d0-%%d2/%%a0-%%a1,-(%%sp)
    lea 0x3C0000,%%a0
    move.w #1,4(%%a0)
    move.w #0x%(first)X,%%d2
    moveq #%(C1)d,%%d1
1:  move.w %%d2,(%%a0)
    moveq #%(R1)d,%%d0
2:  move.w #0x%(BLACK)X,2(%%a0)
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
    move.w #0x%(BLACK)X,2(%%a0)
    lea heading,%%a1
    moveq #%(L1)d,%%d0
1:  move.w (%%a1)+,2(%%a0)
    dbf %%d0,1b
    move.w #0x%(item0)X,%%d2
    moveq #0,%%d1
2:  move.w %%d2,(%%a0)
    move.w #0x%(BLACK)X,%%d0
    cmp.b 0x%(PCURSOR)X,%%d1
    bne.w 3f
    move.w #0x%(ARROW)X,%%d0
3:  move.w %%d0,2(%%a0)
    moveq #0,%%d0                      | the line's words: items + line x %(ITEM)d bytes (GHOST OFF: the 6th)
    move.b %%d1,%%d0
    cmp.b #3,%%d0
    bne.w 5f
    tst.b 0x%(GHOST_OFF)X
    beq.w 5f
    moveq #5,%%d0
5:  mulu #%(ITEM)d,%%d0
    lea items,%%a1
    add.w %%d0,%%a1
    moveq #%(L1)d,%%d0
4:  move.w (%%a1)+,2(%%a0)
    dbf %%d0,4b
    addq.w #%(GAP)d,%%d2
    addq.b #1,%%d1
    cmp.b #4,%%d1
    bls.w 2b
    movem.l (%%sp)+,%%d0-%%d2/%%a0-%%a1
    rts
    .even
heading: .word %(heading)s
items:
    .word %(items)s
""" % v, why="1P Plus: the pause menu in the well, with GHOST ON / OFF")
    rom.write(FRAME_WORK, jsr(pause), expect=jsr(pause060), why="main loop: the pause (1P Plus: in the well)")

    ghost = rom.place_code(
        f"    tst.b 0x{GHOST_OFF:X}\n"
        "    bne.s 1f\n"
        f"    jmp 0x{ghost190:X}\n"
        f"1:  jsr 0x{list170:X}\n"
        f"    tst.b 0x{GHOST_ON:X}\n"               # off while it's up: hidden
        "    beq.s 9f\n"
        f"    clr.b 0x{GHOST_ON:X}\n"
        f"    move.w #0x{0x8200 + GHOST:X},0x3C0000\n"
        "    clr.w 0x3C0002\n"
        "9:  rts\n",
        why="1P Plus: the ghost piece, unless switched off")
    rom.write(LIST, jsr(ghost), expect=jsr(ghost190), why="set-up list: the ghost piece, unless switched off")
