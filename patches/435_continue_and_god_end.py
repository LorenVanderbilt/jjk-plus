NAME = "continue-and-god-end"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the CONTINUE splash higher, CONTINUE?, a god's scene ending tidily"

# The user (2026-11-21), three things in 1 PLAYER PLUS:
#  * CONTINUE running out: the kid falls and splashes into the water at the bottom - the splash (object 0, its
#    4 x 4 tiles at y 152-215, then the kid's head bobbing up) was mostly behind the bigger well's ledge (y 208-223),
#    which the original's screen doesn't have. The game gives it one fixed height (0x62C4); it starts SPLASH_UP px
#    higher.
#  * CONTINUE needs a question mark. The word is one picture on the fix layer (16 tiles, 2 rows: palette 5, fix
#    columns 16-23 in the new layout, rows 12-13), its letters touching; its record (0x2A86A) has no room for more and
#    the original game reads it too. So, from the main loop (interrupts off round each VRAM access): while the word's
#    last column is there, the whole word is redrawn with the ? after the E (in its spare 2 px and on into column 24),
#    WORD_LEFT px to the left to stay centred - over columns 15-24 (what was in 15 and 24 kept, and put back once the
#    word's gone). The ? is drawn in the letters' gradient (QUESTION). The countdown below it (3 x 3 tiles at columns
#    18-20, rows 15-17: NUMBERS, 10 down to 0) is centred the same way: each number redrawn over columns 17-21, moved
#    by however much it's off centre (columns 17 and 21 kept and put back).
#  * A god's scene ending: after the scene P1's sub-mode is 25 (the game's "on to the next floor / restart", 16
#    frames, fading out) before the map - and patch 430's checks (cmp.b #16 of the sub-mode) all said "not a scene"
#    then: the well's frame, the kid's portrait and the moved sprites came back over the fading scene for those
#    frames. They now say yes to 25 too, when it came straight from 16 (GOD_ON - the pause menu's RESTART is 25 too);
#    and patch 290's copies of the sub-mode (which patch 130 reads: 25 is "a floor's start" to it, and it moved the
#    god and the kid to the floor's places) say 16 then.
#  * (The user, later: as GAME OVER ended, a flash of the old layout. Its sub-mode goes 24 (or 23) -> 0 a frame
#    before the screen's black - 290's copies said 0 then, so 130 put the original's frame back. They're held as they
#    were for END_HOLD_FRAMES frames then - and the blocks' chain 290 cut for the scene stays cut till then: joined
#    a frame early, the last floor's blocks showed beside the tower.)
SPLASH_UP = 4                   # pixels the splash goes up (4: its water line on the ledge's top edge, the head just in)
SPLASH_Y = 0x62C4               # move.w #0xAC04,4(a1) (the splash object's y / height)
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
P1_SUB = 0x10066C
FRAME_WORK = 0x126A             # jsr <patch 430's> (the main loop: the frame's game work)
SUB_FLOOR, SUB_FRAME = 0x10C05E, 0x10C05F   # patch 290's copies of the sub-mode
GOD_ON = 0x10C072               # spare RAM: 1 since sub-mode 16 (a god's scene), until neither 16 nor 25
WORD_LEFT = 3                   # pixels CONTINUE? goes left (3: centred in the well - x 125-194, the well's middle 159.5)
Q_ON = 0x10C073                 # spare RAM: 1 while the ? is up (columns 15 and 24 saved)
Q_SAVED = 0x10C074              # spare RAM: columns 15 and 24's two words each
WORD = (0xA38, 0xA48)           # the word's first column (top, bottom tiles: the next 7 columns follow on)
WORD_PALETTE = 5
WORD_COLUMN, WORD_ROW = 16, 12  # where it is on the fix layer (in 1 PLAYER PLUS)
MIDDLE = 159.5                  # the well's middle (its inside: x 100-219)
NUMBERS = [0xB00, 0xB03, 0xB06, 0xB09, 0xB0C, 0xB30, 0xB33, 0xB36, 0xB39, 0xB3C, 0xB60]   # 10 ... 0: top-left tiles
NUMBER_COLUMN, NUMBER_ROW = 18, 15
N_ON = 0x10C07C                 # spare RAM: 1 while a centred number is up (columns 17 and 21 saved)
LAST_SUB = 0x10C08A             # spare RAM: P1's sub-mode as 290 last copied it
END_HOLD = 0x10C08B             # spare RAM: frames the copies stay as they were (the game ending)
RECUT = 0x10C08C                # spare RAM: 1 while the blocks' chain is kept cut through the hold
TOWER, TOWER_COLUMNS = 0x012, 7 # patch 290's: the blocks' chain, cut after the tower's 7 columns in CONTINUE's scene
END_HOLD_FRAMES = 6             # (the screen's black 2 frames after GAME OVER's 24 -> 0; the title well after 6)
N_SAVED = 0x10C07E              # spare RAM: columns 17 and 21's three words each
SCENE = (21, 22)                # P1's sub-modes with CONTINUE up
# The ? (8 px wide, 16 tall, from 2 px into the word's last column): 1 the outline, X the fill - coloured by row like
# the letters (ROW_COLOURS).
QUESTION = [
    ".111111.",
    "11XXXX11",
    "1XXXXXX1",
    "1XX11XX1",
    "1XX11XX1",
    "11111XX1",
    "...1XXX1",
    "..1XXX11",
    "..1XX11.",
    "..1XX1..",
    "..1111..",
    "..1XX1..",
    "..1XX1..",
    "..1XX1..",
    "..1XX1..",
    "..1111..",
]
ROW_COLOURS = [0, 3, 4, 5, 6, 7, 7, 8, 8, 0xE, 0xD, 0xC, 0xB, 0xA, 9, 0]
GOD_CHECKS = 4                  # patch 430's cmp.b #16,P1_SUB


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    # the splash, higher
    old = bytes.fromhex("337CAC040004")
    splash = rom.place_code(f"""
    move.w #0xAC04,4(%a1)
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 1f
    tst.b 0x{PLUS:X}
    beq.s 1f
    add.w #0x{SPLASH_UP << 7:X},4(%a1)
1:  rts
""", why="CONTINUE's splash: higher, over the well's ledge (1P Plus)")
    rom.write(SPLASH_Y, jsr(splash), expect=old, why="CONTINUE's splash: its y through the 1P Plus check")

    # a god's scene: 430's checks see 25 (straight after 16) as the scene too (found before ours is placed)
    check = bytes.fromhex("0C390010") + P1_SUB.to_bytes(4, "big")
    found = []
    at = rom.data.find(check, 0x30600)
    while at > 0:
        found.append(at)
        at = rom.data.find(check, at + 2)
    assert len(found) == GOD_CHECKS, "patch 430's checks: %d found" % len(found)
    god = rom.place_code(f"""
    movem.l %d0,-(%sp)
    moveq #0,%d0                       | (0: a scene)
    cmp.b #16,0x{P1_SUB:X}
    beq.s 1f
    cmp.b #25,0x{P1_SUB:X}
    bne.s 2f
    tst.b 0x{GOD_ON:X}
    bne.s 3f
2:  clr.b 0x{GOD_ON:X}
    moveq #1,%d0
    bra.s 3f
1:  move.b #1,0x{GOD_ON:X}
3:  tst.b %d0
    movem.l (%sp)+,%d0                 | (the flags kept: Z set for a scene)
    rts
""", why="god floors (1P Plus): sub-mode 16, or 25 straight after it")
    for at in found:
        rom.write(at, jsr(god) + bytes.fromhex("4E71"), expect=check,
                  why="patch 430's scene check: 16, or 25 straight after it (1P Plus)")
    # ...and patch 290's copies of the sub-mode say 16 then (130 counts 25 as a floor's start: it moved the scene's
    # objects - the god, the kid - to the floor's places)
    for to in (SUB_FLOOR, SUB_FRAME):
        copy = bytes.fromhex("13F9") + P1_SUB.to_bytes(4, "big") + to.to_bytes(4, "big")
        at = rom.data.find(copy, 0x30600)
        assert at > 0 and rom.data.find(copy, at + 2) < 0, "patch 290's copy to 0x%X" % to
        first = to == SUB_FLOOR                    # (290 copies to SUB_FLOOR first)
        hold = (f"""
    tst.b 0x{P1_SUB:X}                 | the game ending (23 / 24 -> 0): the copies held a moment
    bne.s 3f
    cmp.b #23,0x{LAST_SUB:X}
    blo.s 3f
    cmp.b #24,0x{LAST_SUB:X}
    bhi.s 3f
    move.b #{END_HOLD_FRAMES},0x{END_HOLD:X}
3:  move.b 0x{P1_SUB:X},0x{LAST_SUB:X}
    tst.b 0x{END_HOLD:X}
    beq.s 2f
    tst.b 0x{P1_SUB:X}
    beq.s 4f
    clr.b 0x{END_HOLD:X}
    bra.s 2f
4:  rts
2:""" if first else f"""
    tst.b 0x{END_HOLD:X}
    beq.s 2f
    tst.b 0x{P1_SUB:X}
    bne.s 2f
    subq.b #1,0x{END_HOLD:X}
    rts
2:""")
        stub = rom.place_code(hold + f"""
    move.b 0x{P1_SUB:X},0x{to:X}
    cmp.b #25,0x{P1_SUB:X}
    bne.s 1f
    jsr 0x{god:X}
    bne.s 1f
    move.b #16,0x{to:X}
1:  rts
""", why="patch 290's copy of the sub-mode: 25 straight after a god's scene is 16, held as the game ends (1P Plus)")
        rom.write(at, jsr(stub) + bytes.fromhex("4E714E71"), expect=copy,
                  why="patch 290's copy of the sub-mode: through the god's scene check (1P Plus)")

    # the ?
    def fix_px(n):
        at = n * 32
        return [[(rom.fix[at + rom.FIX_COLUMN_BYTE[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)]
                for y in range(8)]
    q = [[(1 if ch == "1" else ROW_COLOURS[y] if ch == "X" else 0) for ch in line] for y, line in enumerate(QUESTION)]
    old = [sum((fix_px(WORD[h] + c)[y] for c in range(8)), []) for h in (0, 1) for y in range(8)]   # 64 x 16
    pic = [[0] * 80 for _ in range(16)]           # columns 15-24
    for y in range(16):
        for x, v in enumerate(old[y] + [0] * 8):
            if v:
                pic[y][8 + x - WORD_LEFT] = v
        for x, v in enumerate(q[y]):
            if v:
                pic[y][8 + 62 + x - WORD_LEFT] = v
    attr = lambda t: WORD_PALETTE << 12 | t
    cols = [[attr(rom.add_fix_tile([line[8 * c:8 * c + 8] for line in pic[8 * h:8 * h + 8]], why="CONTINUE?",
                                   share=True)) for h in (0, 1)] for c in range(10)]
    at = lambda c: 0x7000 + (WORD_COLUMN - 1 + c) * 32 + WORD_ROW
    last = at(8)                                   # the word's last column
    save = lambda c, i: f"""
    move.w #0x{at(c):X},(%a4)
    nop
    nop
    move.w 2(%a4),0x{Q_SAVED + 4 * i:X}
    move.w #0x{at(c) + 1:X},(%a4)
    nop
    nop
    move.w 2(%a4),0x{Q_SAVED + 4 * i + 2:X}"""
    restore = lambda c, i: f"""
    move.w #0x{at(c):X},(%a4)
    move.w 0x{Q_SAVED + 4 * i:X},2(%a4)
    nop
    move.w 0x{Q_SAVED + 4 * i + 2:X},2(%a4)"""
    draw = "".join(f"""
    move.w #0x{at(c):X},(%a4)
    move.w #0x{t:X},2(%a4)
    nop
    move.w #0x{b:X},2(%a4)""" for c, (t, b) in enumerate(cols))
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    work = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    movem.l %d0/%a4,-(%sp)
    lea 0x3C0000,%a4
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w #0x{last:X},(%a4)
    nop
    nop
    move.w 2(%a4),%d0                  | the word's last column (top)
    move.w (%sp)+,%sr
    cmp.b #{SCENE[0]},0x{P1_SUB:X}
    blo.w 5f
    cmp.b #{SCENE[1]},0x{P1_SUB:X}
    bhi.w 5f
    cmp.w #0x{attr(WORD[0] + 7):X},%d0
    bne.w 5f
    move.w %sr,-(%sp)                  | CONTINUE up: columns 15 and 24 kept, CONTINUE? drawn
    ori.w #0x0700,%sr
    tst.b 0x{Q_ON:X}
    bne.w 6f
    move.b #1,0x{Q_ON:X}{save(0, 0)}{save(9, 1)}
6:{draw}
    move.w (%sp)+,%sr
    bra.w 8f
5:  cmp.w #0x{cols[8][0]:X},%d0        | the word gone?
    beq.w 8f
    tst.b 0x{Q_ON:X}
    beq.w 8f
    move.w %sr,-(%sp)                  | columns 15 and 24 as they were
    ori.w #0x0700,%sr{restore(0, 0)}{restore(9, 1)}
    move.w (%sp)+,%sr
    clr.b 0x{Q_ON:X}
8:  movem.l (%sp)+,%d0/%a4
9:  rts
""", why="CONTINUE? (1P Plus): the word with its ?, centred, while it's up")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: CONTINUE's ? (1P Plus)")

    # the countdown, centred
    blocks, ours = [], []
    for first in NUMBERS:
        old = [sum((fix_px(first + 16 * r + c)[y] for c in range(3)), []) for r in range(3) for y in range(8)]
        xs = [x for line in old for x, v in enumerate(line) if v]
        move = round(MIDDLE - (NUMBER_COLUMN * 8 + (min(xs) + max(xs)) / 2))
        assert -8 <= move <= 8, "the number at 0x%X: %d px off" % (first, move)
        pic = [[0] * 40 for _ in range(24)]       # columns 17-21
        for y, line in enumerate(old):
            for x, v in enumerate(line):
                if v:
                    pic[y][8 + x + move] = v
        words = [attr(rom.add_fix_tile([line[8 * c:8 * c + 8] for line in pic[8 * r:8 * r + 8]],
                                       why="CONTINUE's countdown, centred", share=True))
                 for c in range(5) for r in range(3)]
        blocks.append(words)
        ours.append(words[3])                      # (column 18, row 15)
    nat = lambda c: 0x7000 + (NUMBER_COLUMN - 1 + c) * 32 + NUMBER_ROW
    nsave = "".join(f"""
    move.w #0x{nat(c) + r:X},(%a4)
    nop
    nop
    move.w 2(%a4),0x{N_SAVED + 2 * i:X}""" for i, (c, r) in enumerate((c, r) for c in (0, 4) for r in range(3)))
    nrestore = "".join(f"""
    move.w #0x{nat(c):X},(%a4)""" + "".join(f"""
    move.w 0x{N_SAVED + 2 * (3 * k + r):X},2(%a4)
    nop""" for r in range(3)) for k, c in enumerate((0, 4)))
    ndraw = "".join(f"""
    move.w #0x{nat(c):X},(%a4)
    move.w (%a0)+,2(%a4)
    nop
    move.w (%a0)+,2(%a4)
    nop
    move.w (%a0)+,2(%a4)""" for c in range(5))
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    work = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    movem.l %d0-%d2/%a0/%a4,-(%sp)
    lea 0x3C0000,%a4
    tst.b 0x{END_HOLD:X}               | the game ending: the blocks' chain kept cut (290 joined it again)...
    beq.w 3f
    tst.b 0x{P1_SUB:X}
    bne.w 3f
    move.b #1,0x{RECUT:X}
    moveq #0,%d0
    bra.w 4f
3:  tst.b 0x{RECUT:X}                  | ...and joined once the hold's over
    beq.w 7f
    clr.b 0x{RECUT:X}
    moveq #0x40,%d0
4:  move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #0x{0x8200 + TOWER + TOWER_COLUMNS:X},(%a4)
    move.w %d0,2(%a4)
    move.w (%sp)+,%sr
7:  move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w #0x{nat(1):X},(%a4)
    nop
    nop
    move.w 2(%a4),%d0                  | the number's top-left tile
    move.w (%sp)+,%sr
    lea ours,%a0                       | one of ours: nothing to do
    moveq #{len(ours) - 1},%d1
1:  cmp.w (%a0)+,%d0
    dbeq %d1,1b
    beq.w 8f
    cmp.b #{SCENE[0]},0x{P1_SUB:X}
    blo.w 5f
    cmp.b #{SCENE[1]},0x{P1_SUB:X}
    bhi.w 5f
    lea originals,%a0                  | one of the game's: ours drawn over it
    moveq #{len(NUMBERS) - 1},%d1
2:  cmp.w (%a0)+,%d0
    dbeq %d1,2b
    bne.w 5f
    moveq #{len(NUMBERS) - 1},%d2
    sub.w %d1,%d2
    mulu #30,%d2
    lea blocks,%a0
    adda.w %d2,%a0
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    tst.b 0x{N_ON:X}
    bne.w 6f
    move.b #1,0x{N_ON:X}{nsave}
6:{ndraw}
    move.w (%sp)+,%sr
    bra.w 8f
5:  tst.b 0x{N_ON:X}                   | the number gone: columns 17 and 21 as they were
    beq.w 8f
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr{nrestore}
    move.w (%sp)+,%sr
    clr.b 0x{N_ON:X}
8:  movem.l (%sp)+,%d0-%d2/%a0/%a4
9:  rts
    .even
ours: .word {", ".join("0x%04X" % w for w in ours)}
originals: .word {", ".join("0x%04X" % attr(t) for t in NUMBERS)}
blocks: .word {", ".join("0x%04X" % w for b in blocks for w in b)}
""", why="CONTINUE's countdown, centred (1P Plus)")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: CONTINUE's countdown centred (1P Plus)")
