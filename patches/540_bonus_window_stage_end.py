NAME = "bonus-window-stage-end"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - a stage's last CLEAR BONUS: the window stays open, the tower drifts to the end"

# The user (2026-11-22, a save at the bonus after 12-10 - plus_last_bonus): the CLEAR BONUS window glitched at the
# end, then (fixed) its animation stopped too early. Patch 490 moves the tower behind the window with the ship and
# shuts the window when the ship reaches y 24 - on an ordinary floor that's the count's end (sub-mode 25 next: the
# curtain slides away, its shut window painted at the tower's last place). On a stage's last floor (P1's floor 9) the
# count runs longer - its bonus is bigger and varies (2000-10000 seen) - and then a god's scene fades in (sub-mode 16):
# the ship went off the top (its y wrapped round, which 490 read as low again: the window reopened), and with that
# fixed the window sat shut for the rest. So there, on a stage's last floor:
#  * the window stays open the whole count (the game's window square kept open after 490's);
#  * the tower keeps drifting 1 px every EVERY frames from the ship's first frame (as 490's while the ship rises),
#    up to CAP (its top at the window's top), even once the ship has gone;
#  * into the god's scene it stays up, still drifting, until the fade is black (patch 430's HOLD: 0 then) - patch
#    300 puts it away when the count ends (its 0x02E-0x02F columns blanked: drawn again here, blanked again after).
# Ordinary floors: once 490 has shut the window, it stays shut (a safety - their count ends with the ship).
EVERY = 3                       # frames for each px the tower drifts (as patch 490's)
CAP = 96                        # px it may drift at most (the window's top is at y 96; the tower's top at 0)
LAST_FLOOR = 9
SUB, SCENE = 15, 16             # P1's sub-modes: the count, a god's scene
P1_SUB = 0x10066C
FLOOR = 0x100908                # P1 +0x308: the floor in the stage (0-9)
PLUS = 0x10C036
SETTLED = 0x10C096              # patch 490's: 1 once the tower has reached its final place
TOWER_UP = 0x10C061             # patch 300's: 1 while its tower is up - cleared here each frame of a stage's last
                                # count, so 300 doesn't put the tower away when the count ends (it showed black for
                                # 2 frames before this patch had it back); 300 sets it up again each frame meanwhile
HOLD = 0x10C070                 # patch 430's: frames left until the god scene's fade is black (0: it is)
STONE_WINDOW = (0x12D + 3) * 64 + 2 * 23   # the game's stone frame window square patch 140 follows
WINDOW_OPEN, WINDOW_SHUT = 0x00FF, 0x09FF
BOX = 0x032                     # the window's box (the ship on its top)
TOWER = 89                      # patch 300's tower: picture 89 (7 x 16), its columns 1-4 on 0x01E-0x021 and 5-6 on
HEADS = (0x01E, 0x02E)          # 0x02E-0x02F
REDRAW = (0x02E, 5, 2)          # (first sprite, the picture's first column, how many) - blanked by 300 after the count
TOWER_TOP, ROWS = 0, 16
BLANK = 0x0080
PICTURES = 0x1BB0A
RAM = 0x10CC0B                  # spare RAM (patch 510's block)
KEEP, STAGE_END, UP, CLOCK = RAM, RAM + 1, RAM + 2, RAM + 3   # bytes, then a word (0x10CC0E: even)
SYSTEM_MODE = 0x10FD82
FRAME_WORK = 0x126A


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    pic = rom.u32(PICTURES + 4 * TOWER)
    cols, rows = rom.u16(pic) + 1, rom.u16(pic + 2) + 1
    assert (cols, rows) == (7, ROWS)
    first, col0, n = REDRAW
    words = [w for c in range(col0, col0 + n) for r in range(rows)
             for w in (rom.u16(pic + 4 + 4 * (c * rows + r)), rom.u16(pic + 6 + 4 * (c * rows + r)))]
    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    put = lambda a, v: held(f"    move.w #0x{a:X},(%a4)\n    move.w {v},2(%a4)\n")
    columns = lambda src: "".join(held(f"    move.w #0x{(first + k) * 64:X},(%a4)\n    move.w #1,4(%a4)\n"
                                       f"    moveq #{rows - 1},%d1\n" + src(k)) for k in range(n))
    redraw = columns(lambda k: f"    lea tower+{4 * rows * k},%a0\n7{k}: move.w (%a0)+,2(%a4)\n"
                               f"    move.w (%a0)+,2(%a4)\n    dbra %d1,7{k}b\n")
    blank = columns(lambda k: f"8{k}: move.w #0x{BLANK:X},2(%a4)\n    clr.w 2(%a4)\n    dbra %d1,8{k}b\n")
    place = f"""
    move.w 0x{CLOCK:X},%d0             | the tower's drop: the clock / EVERY, at most CAP
    ext.l %d0
    divu #{EVERY},%d0
    cmp.w #{CAP},%d0
    bls.w 31f
    move.w #{CAP},%d0
31: move.w #{496 - TOWER_TOP},%d1
    sub.w %d0,%d1
    and.w #0x1FF,%d1
    lsl.w #7,%d1
    or.w #{ROWS},%d1
""" + "".join(put(0x8200 + h, "%d1") for h in HEADS)

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    tst.b 0x{PLUS:X}
    beq.w 99f
    movem.l %d0-%d1/%a0/%a4,-(%sp)
    lea 0x3C0000,%a4
    cmp.b #{SUB},0x{P1_SUB:X}
    bne.w 50f
    cmp.b #{LAST_FLOOR},0x{FLOOR:X}
    bne.w 40f
    tst.b 0x{STAGE_END:X}              | a stage's last count
    bne.w 10f
    move.b #1,0x{STAGE_END:X}
    clr.w 0x{CLOCK:X}
10: tst.w 0x{CLOCK:X}                  | the clock: from the ship's first frame
    bne.w 11f
""" + held(f"    move.w #0x{0x8200 + BOX:X},(%a4)\n    nop\n    nop\n    move.w 2(%a4),%d0\n") + f"""
    and.w #63,%d0
    beq.w 12f
11: addq.w #1,0x{CLOCK:X}
12:""" + place + put(STONE_WINDOW, f"#0x{WINDOW_OPEN:X}") + f"""
    clr.b 0x{TOWER_UP:X}
    move.b #1,0x{UP:X}
    bra.w 90f
40: tst.b 0x{SETTLED:X}                | an ordinary floor: once 490 has shut the window, it stays shut
    beq.w 90f
    tst.b 0x{KEEP:X}
    bne.w 41f
""" + held(f"    move.w #0x{STONE_WINDOW:X},(%a4)\n    nop\n    nop\n    move.w 2(%a4),%d0\n") + f"""
    cmp.w #0x{WINDOW_SHUT:X},%d0
    bne.w 90f
    move.b #1,0x{KEEP:X}
41:""" + put(STONE_WINDOW, f"#0x{WINDOW_SHUT:X}") + f"""
    bra.w 90f
50: clr.b 0x{KEEP:X}
    tst.b 0x{STAGE_END:X}
    beq.w 90f
    cmp.b #{SCENE},0x{P1_SUB:X}        | the god's scene after it: the tower up until the fade is black
    bne.w 60f
    tst.b 0x{HOLD:X}
    beq.w 60f
    tst.b 0x{UP:X}
    bne.w 51f
    move.b #1,0x{UP:X}
""" + redraw + f"""
51: addq.w #1,0x{CLOCK:X}
""" + place + f"""
    bra.w 90f
60: clr.b 0x{STAGE_END:X}              | over: the tower put away (as patch 300 leaves it)
    tst.b 0x{UP:X}
    beq.w 90f
    clr.b 0x{UP:X}
""" + "".join(put(0x8200 + h, "#0") for h in HEADS) + blank + f"""
90: movem.l (%sp)+,%d0-%d1/%a0/%a4
99: rts
    .even
tower: .word {", ".join("0x%04X" % w for w in words)}
""", why="1P Plus: a stage's last CLEAR BONUS - the window open, the tower drifting to the end")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's game work: a stage's last bonus window (1P Plus)")
