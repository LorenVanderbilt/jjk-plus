NAME = "select-exit"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - a quick wipe to black and back from the character select to the map"

# The user (2026-11-22, recording line.inp): after picking a kid, "a brief horizontal static line" in the upper left
# panel. Frame by frame: the new select screen (patch 510) puts everything back the frame the game leaves the select,
# before the game has drawn the tower map (the old select screen flashed for a frame); and the map's first frame is
# the game's own changeover, drawn from the main loop while the screen is being drawn (in 1 PLAYER PLUS with the old
# select screen too): the NEXT / HOLD labels squashed into streaks (the line), leftovers, a frame of a garbage score.
# None of that can be moved into the vblank, so it's hidden (the user: "let's give it a shot"): the fix layer, drawn
# over everything, wipes to black over the select's last frames (the game's confirm wait), stays black while the game
# sets up the map, then wipes back to see-through - 2 rows a frame, top to bottom. While it runs, the game's own
# text-layer writes (its queue, written out in the vblank after the sprite list - only see-through blanks here) are
# dropped: they punched holes in the black. And patch 170 saves the game's panel text (fix columns 4-11, 29-32) when
# the HUD comes up - during the black: it saved black, to put back after the floor - so those columns are saved here
# before the wipe, and black in 170's copy is set back from them before the wipe back.
WIPE_ROWS = 2                   # fix rows a frame (28 rows: 14 frames each way)
HOLD = 4                        # frames into the map (sub-mode 6) before the wipe back
FIRST_ROW, LAST_ROW = 2, 29     # the visible fix rows
FIRST_COL, LAST_COL = 1, 38     # (columns 0 / 39 are the black side bars already)
BLACK, CLEAR = 0x0000, 0x00FF   # fix tile 0: solid colour 1 of palette 0 (black); 0xFF: see-through
SELECT, MAP = 4, 6              # P1's sub-modes (5 between them: leaving the select)
P1_SUB = 0x10066C
CONFIRMED = 0x10071E            # P1 +0x11E: the kid picked (the game then waits TIMER frames)
TIMER = 0x100648                # P1 +0x48
PLUS = 0x10C036
SYSTEM_MODE = 0x10FD82
STATE, STEP, COUNT = 0x10CE02, 0x10CE03, 0x10CE04   # spare RAM: 0 idle, 1 wiping out, 2 black, 3 wiping in
FRAME_WORK = 0x126A
LIST = 0x136A                   # jsr <an earlier patch's> (the vblank: the sprite list - before the text queue)
TEXT_QUEUE, TEXT_NEXT = 0x100304, 0x100300   # the queue's first entry (0: empty), its next-free pointer
HUD_SAVE = 0x10B000             # patch 170's copy of the panel text: SAVED_COLUMNS in order, rows 2-29 each
SAVED_COLUMNS = list(range(4, 12)) + list(range(29, 33))
PRE = 0x10B800                  # spare RAM (never used - code map; 170's ends at 0x10B2A0): the same, before the wipe


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    rows = LAST_ROW - FIRST_ROW + 1
    steps = rows // WIPE_ROWS
    assert steps * WIPE_ROWS == rows
    cols = LAST_COL - FIRST_COL + 1
    # one fix row (d0 = the row, d1 = the tile): the address steps 32 (a column) per write
    fill = rom.place_code(f"""
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #32,4(%a4)
    add.w #0x{0x7000 + FIRST_COL * 32:X},%d0
    move.w %d0,(%a4)
    moveq #{cols - 1},%d2
1:  move.w %d1,2(%a4)
    dbra %d2,1b
    move.w #1,4(%a4)
    move.w (%sp)+,%sr
    rts
""", why="1P Plus: the select's wipe - one fix row")
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    movem.l %d0-%d4/%a0-%a1/%a4,-(%sp)
    lea 0x3C0000,%a4
    move.b 0x{STATE:X},%d3
    bne.w 10f
    tst.b 0x{PLUS:X}                   | idle: the select's last frames - start the wipe
    beq.w 90f
    cmp.b #{SELECT},0x{P1_SUB:X}
    bne.w 90f
    tst.w 0x{CONFIRMED:X}
    beq.w 90f
    cmp.w #{steps},0x{TIMER:X}
    bhi.w 90f
    move.b #1,0x{STATE:X}
    clr.b 0x{STEP:X}
    lea 0x{PRE:X},%a0                  | the panel text as it is, for 170's copy later
""" + "".join(f"""    move.w #0x{0x7000 + 32 * c + FIRST_ROW:X},%d0
    moveq #{LAST_ROW - FIRST_ROW},%d2
2{i}: move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d0,(%a4)
    nop
    nop
    move.w 2(%a4),(%a0)+
    move.w (%sp)+,%sr
    addq.w #1,%d0
    dbra %d2,2{i}b
""" for i, c in enumerate(SAVED_COLUMNS)) + f"""
    moveq #1,%d3
10: move.b 0x{P1_SUB:X},%d0            | (anything unexpected: back to see-through)
    cmp.b #{SELECT},%d0
    blo.s 11f
    cmp.b #{MAP},%d0
    bls.s 12f
11: cmp.b #3,%d3
    beq.s 12f
    move.b #3,0x{STATE:X}
    clr.b 0x{STEP:X}
    moveq #3,%d3
12: cmp.b #2,%d3
    beq.w 30f
    moveq #0,%d4                       | 1 / 3: the next WIPE_ROWS rows, black or see-through
    move.b 0x{STEP:X},%d4
    mulu #{WIPE_ROWS},%d4
    add.w #{FIRST_ROW},%d4
    move.w #0x{BLACK:X},%d1
    cmp.b #1,%d3
    beq.s 13f
    move.w #0x{CLEAR:X},%d1
13:""" + "".join(f"""
    move.w %d4,%d0""" + (f"""
    addq.w #{k},%d0""" if k else "") + f"""
    jsr 0x{fill:X}""" for k in range(WIPE_ROWS)) + f"""
    addq.b #1,0x{STEP:X}
    cmp.b #{steps},0x{STEP:X}
    blo.w 90f
    clr.b 0x{STEP:X}
    clr.b 0x{COUNT:X}
    cmp.b #1,%d3
    bne.s 14f
    move.b #2,0x{STATE:X}              | wiped out: black
    bra.w 90f
14: clr.b 0x{STATE:X}                  | wiped in: done
    bra.w 90f
30: move.w #{FIRST_ROW},%d4            | 2: black, every row again (the game may write the fix meanwhile)
    move.w #0x{BLACK:X},%d1
31: move.w %d4,%d0
    jsr 0x{fill:X}
    addq.w #1,%d4
    cmp.w #{LAST_ROW},%d4
    bls.s 31b
    cmp.b #{MAP},0x{P1_SUB:X}
    bne.w 90f
    addq.b #1,0x{COUNT:X}
    cmp.b #{HOLD},0x{COUNT:X}
    blo.w 90f
    move.b #3,0x{STATE:X}              | the map set up: wipe back in
    clr.b 0x{STEP:X}
    lea 0x{HUD_SAVE:X},%a0             | 170's copy of the panel text: black (ours) -> as it was before the wipe
    lea 0x{PRE:X},%a1
    move.w #{len(SAVED_COLUMNS) * (LAST_ROW - FIRST_ROW + 1) - 1},%d2
40: move.w (%a1)+,%d0
    cmp.w #0x{BLACK:X},(%a0)
    bne.s 41f
    move.w %d0,(%a0)
41: addq.l #2,%a0
    dbra %d2,40b
90: movem.l (%sp)+,%d0-%d4/%a0-%a1/%a4
99: rts
""", why="1P Plus: a wipe to black and back from the character select to the map")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's game work: the select's wipe (1P Plus)")

    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
    tst.b 0x{STATE:X}
    beq.s 9f
    clr.w 0x{TEXT_QUEUE:X}             | the wipe running: the game's text writes this frame dropped
    move.l #0x{TEXT_QUEUE:X},0x{TEXT_NEXT:X}
    cmp.b #2,0x{STATE:X}               | black: all of it again before the picture (other patches write the fix
    bne.s 9f                           | from the main loop, while it's drawn)
    movem.l %d0-%d4/%a4,-(%sp)
    lea 0x3C0000,%a4
    move.w #{FIRST_ROW},%d4
    move.w #0x{BLACK:X},%d1
1:  move.w %d4,%d0
    jsr 0x{fill:X}
    addq.w #1,%d4
    cmp.w #{LAST_ROW},%d4
    bls.s 1b
    movem.l (%sp)+,%d0-%d4/%a4
9:  rts
""", why="1P Plus: the select's wipe - the game's text writes dropped meanwhile (vblank)")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: the select's wipe (1P Plus)")
