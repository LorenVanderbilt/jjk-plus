NAME = "name-entry"
DESCRIPTION = "Home console (AES): name entry - B goes back a letter, digits, each letter starts on the last one, an A / B hint"

# The user (2026-11-22, from Claude's suggestions): the high-score name entry (P1 / P2 sub-mode 18 sets it up at
# 0x233A, 19 runs it at 0x239C; the letter under the cursor +0x104, the slot +0x105, the name +0x100) gets:
#  * B = back: the cursor goes back one slot with that slot's letter under it (the slot a space again until A); nothing
#    in the first slot. (The original has no way to erase.)
#  * the first slot starts on A, each next one on the letter just entered (the original: every slot on END) - after the
#    4th letter only END is left, as before;
#  * digits 0-9 in the Left / Right cycle, after Z: A-Z, 0-9, space, the 6 symbols, END (letter codes: 0-9 the digits,
#    10-35 A-Z, 36 space, 37-42 symbols, 43 END). A 0 in a name shows as 0 in BEST PLAYERS now (patch 090 showed a 4th
#    letter 0 as a space, for the built-in names - their 4th byte is a space (36) instead here);
#  * a hint under the TIME: "A-ENTER" / "B-BACK" (the small font has no colon; the user: with the dash);
#  * the whole group (NAME ENTRY, the name, TIME and its count, the hint) UP rows higher (the user: it sat low) - the
#    game's message 53 drawn moved, the cursor's spots (patch 090's table) and the count's place moved;
#  * in 1 PLAYER PLUS, the name entry straight after the ending keeps the ending's layout (patch 500: no well frame,
#    the HUD as in the gods' scenes) - patch 500's four "sub-mode 26" checks read VIEW instead of P1's sub-mode: 26
#    through the ending and the name entry after it (sub-modes 18-24, to the title), else P1's sub-mode.
# All AES only (0x10FD82 = 0); the MVS keeps the original's name entry. (Its time limit: patch 070.)
UP = 3                          # rows the name entry's text moves up (8 px each)
HINT = ["A-ENTER", "B-BACK"]
HINT_AT = (5, 27 - UP)          # (fix column, row) of the first line, in P1's original layout (1P Plus moves P1's text)
HINT_PALETTE = 0
TITLE_MESSAGE = 53              # NAME ENTRY / TIME
MESSAGES = 0x2A5DE              # the message table (long pointers)
COUNT = 0x23A4                  # move.w #0x70B8,d0 ; move.w 72(a6),d1 (the count's place, then the frames left)
COUNT_AT = 0x70B8
SPOTS_LEA = "41F8244A" "4A390010FD82" "6606" "41F9"   # patch 090: lea 0x244A.w,a0 ; tst ; bne.s ; lea <5 spots>,a0
ENDING, ENDING_SUBS = 26, (18, 19, 20, 21, 22, 23, 24)   # (after the name: 20, 21, 24, then the title)
ENDING_CHECK = "0C39001A0010066C"   # cmp.b #26,0x10066C (patch 500's checks: 4)
VIEW, AFTER_ENDING = 0x10CC09, 0x10CC0A   # spare RAM (patch 510's block)
FRAME_WORK = 0x126A
P1_SUB = 0x10066C
ORDER = list(range(10, 36)) + list(range(0, 10)) + list(range(36, 44))
A, END, SPACE = 10, 43, 36
LETTERS = 4                     # (patch 090)
SPOTS = [0x70D4, 0x70F4, 0x7114, 0x7134, 0x7154]   # the cursor's spots (patch 090's 5: 4 letters + END)
FIRST_LETTER = 0x236A           # move.b #43,260(a6) - sub-mode 18: the letter under the cursor at the start
TITLE = 0x2374                  # moveq #53,d0 ; jsr 0x8CD8 (NAME ENTRY / TIME)
CYCLE = 0x23D8                  # move.b 105(a6),d0 ; andi.w #12,d0 (Left / Right; then beq 0x2412)
A_TEST = 0x2412                 # btst #4,105(a6) (A; then beq 0x2442)
NEXT_LETTER = 0x2438            # move.b #43,260(a6) - after a letter is entered
DRAW_MESSAGE = 0x8CFA           # (a0 = a message, d2 = P2's offset)
DRAW_LETTER = 0x8EF0            # d0 = fix address, d1 = letter code (P2's offset added there)
SIDE = 0x100547
P2_OFFSET = 704
BUILT_IN = 0x1044               # the built-in high scores: 10 x 10 bytes, the name's 4th byte (+3) 0
SHOW_PATTERN = "12355003" "6602" "7224"   # patch 090: move.b 3(a5,d5.w),d1 ; bne.s 1f ; moveq #36,d1
SYSTEM_MODE = 0x10FD82
LETTER, SLOT, NAME_BUF, PRESSES = 260, 261, 256, 105   # player area offsets


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    set43 = bytes.fromhex("1D7C002B0104")
    assert [rom.u16(0x244A + 2 * i) for i in range(4)] == SPOTS[:4]
    nxt = [0] * 44
    prv = [0] * 44
    for i, c in enumerate(ORDER):
        nxt[c] = ORDER[(i + 1) % 44]
        prv[c] = ORDER[(i - 1) % 44]
    aes = f"    tst.b 0x{SYSTEM_MODE:X}\n"

    first = rom.place_code(aes + f"""
    bne.s 1f
    move.b #{A},{LETTER}(%a6)          | AES: the first slot starts on A
    rts
1:  move.b #{END},{LETTER}(%a6)
    rts
""", why="name entry: the first letter starts on A (AES)")
    rom.write(FIRST_LETTER, jsr(first), expect=set43, why="name entry: the first letter (AES)")

    after = rom.place_code(aes + f"""
    bne.s 1f
    cmpi.b #{LETTERS - 1},{SLOT}(%a6)  | AES: the next slot starts on the letter just entered (after the last: END)
    bne.s 2f
1:  move.b #{END},{LETTER}(%a6)
2:  rts
""", why="name entry: the next slot starts on the letter just entered (AES)")
    rom.write(NEXT_LETTER, jsr(after), expect=set43, why="name entry: the next letter (AES)")

    cycle = rom.place_code(aes + f"""
    beq.s 1f
    move.b {PRESSES}(%a6),%d0          | (the MVS: as it was)
    andi.w #12,%d0
    rts
1:  moveq #0,%d1
    move.b {LETTER}(%a6),%d1
    btst #3,{PRESSES}(%a6)             | Right: the next in the cycle
    beq.s 2f
    lea next,%a0
    move.b (%a0,%d1.w),{LETTER}(%a6)
    bra.s 3f
2:  btst #2,{PRESSES}(%a6)             | Left: the one before
    beq.s 3f
    lea prev,%a0
    move.b (%a0,%d1.w),{LETTER}(%a6)
3:  moveq #0,%d0                       | (Z set: the original's own cycle skipped)
    rts
next: .byte {", ".join(map(str, nxt))}
prev: .byte {", ".join(map(str, prv))}
    .even
""", why="name entry: Left / Right through A-Z, 0-9, space, symbols, END (AES)")
    rom.write(CYCLE, jsr(cycle) + bytes.fromhex("4E71"), expect=bytes.fromhex("102E00690240000C"),
              why="name entry: the letter cycle (AES)")

    back = rom.place_code(aes + f"""
    bne.s 9f
    btst #5,{PRESSES}(%a6)             | B, past the first slot: back one
    beq.s 9f
    tst.b {SLOT}(%a6)
    beq.s 9f
    moveq #0,%d0                       | the spot left: blank
    move.b {SLOT}(%a6),%d0
    add.w %d0,%d0
    lea spots,%a0
    move.w (%a0,%d0.w),%d0
    moveq #{SPACE},%d1
    jsr 0x{DRAW_LETTER:X}
    subq.b #1,{SLOT}(%a6)              | the slot before: its letter under the cursor, the slot a space again
    moveq #0,%d0
    move.b {SLOT}(%a6),%d0
    lea {NAME_BUF}(%a6),%a0
    move.b (%a0,%d0.w),{LETTER}(%a6)
    move.b #{SPACE},(%a0,%d0.w)
    cmp.b %d0,%d0                      | (Z set: no A this frame)
    rts
9:  btst #4,{PRESSES}(%a6)             | (as it was: A)
    rts
spots: .word {", ".join("0x%04X" % (s - UP) for s in SPOTS)}
""", why="name entry: B goes back a letter (AES)")
    rom.write(A_TEST, jsr(back), expect=bytes.fromhex("082E00040069"), why="name entry: B = back (AES)")

    line = lambda col, row, text: [0x7000 + col * 32 + row, HINT_PALETTE << 12 | (len(text) - 1)] + [
        0x0420 if c == " " else 0xA26 if c == "-" else 0xA00 + ord(c) - 65 for c in text]
    words = [w for k, t in enumerate(HINT) for w in line(HINT_AT[0], HINT_AT[1] + k, t)] + [0]
    # the game's NAME ENTRY / TIME message, UP rows higher
    p = rom.u32(MESSAGES + 4 * TITLE_MESSAGE)
    moved = []
    while rom.u16(p):
        addr, attr = rom.u16(p), rom.u16(p + 2)
        n = (attr & 0xFF) + 1
        moved += [addr - UP, attr] + [rom.u16(p + 4 + 2 * i) for i in range(n)]
        p += 4 + 2 * n
    moved.append(0)
    title = rom.place_code(aes + f"""
    beq.s 1f
    moveq #{TITLE_MESSAGE},%d0         | (the MVS: as it was)
    jmp 0x8CD8
1:  moveq #0,%d2                       | AES: NAME ENTRY / TIME, moved up, and the A / B hint under them
    tst.b 0x{SIDE:X}
    beq.s 2f
    move.w #{P2_OFFSET},%d2
2:  move.w %d2,-(%sp)
    lea moved,%a0
    jsr 0x{DRAW_MESSAGE:X}
    move.w (%sp)+,%d2
    lea hint,%a0
    jmp 0x{DRAW_MESSAGE:X}
    .even
moved: .word {", ".join("0x%04X" % w for w in moved)}
hint: .word {", ".join("0x%04X" % w for w in words)}
""", why="name entry: its text moved up, the A / B hint (AES)")
    rom.write(TITLE, jsr(title), expect=bytes.fromhex("70354EBA6960"), why="name entry: the A / B hint (AES)")

    # a 0 in a name shows as 0 in BEST PLAYERS: patch 090's "0 = a space" (for the built-in names) off, and the
    # built-in names' 4th byte a space (36) instead (the MVS prints 3 letters - it never shows it)
    at = rom.data.find(bytes.fromhex(SHOW_PATTERN), 0x30600)
    assert at > 0 and rom.data.find(bytes.fromhex(SHOW_PATTERN), at + 2) < 0, "patch 090's 4th letter print"
    rom.write(at + 4, bytes.fromhex("6002"), expect=bytes.fromhex("6602"),
              why="BEST PLAYERS' 4th letter: a 0 is a digit now (AES)")
    for k in range(10):
        rom.write(BUILT_IN + 10 * k + 3, bytes([SPACE]), expect=b"\0", why="built-in names: the 4th letter a space")

    # the cursor's spots moved up: patch 090's lea of its 5 spots (the AES's) re-pointed to a moved copy
    at = rom.data.find(bytes.fromhex(SPOTS_LEA), 0x30600)
    assert at > 0 and rom.data.find(bytes.fromhex(SPOTS_LEA), at + 2) < 0, "patch 090's spots"
    lea = at + len(SPOTS_LEA) // 2
    old_spots = rom.u32(lea)
    assert [rom.u16(old_spots + 2 * i) for i in range(5)] == SPOTS
    spots_up = rom.place_code("    dc.w " + ", ".join("0x%04X" % (s - UP) for s in SPOTS) + "\n",
                              why="name entry: the cursor's spots, moved up (AES)")
    rom.write(lea, spots_up.to_bytes(4, "big"), expect=old_spots.to_bytes(4, "big"),
              why="patch 090's cursor spots: moved up (AES)")
    # the count's place moved up
    count = rom.place_code(aes + f"""
    bne.s 1f
    move.w #0x{COUNT_AT - UP:X},%d0
    bra.s 2f
1:  move.w #0x{COUNT_AT:X},%d0
2:  move.w 72(%a6),%d1
    rts
""", why="name entry: the TIME count moved up (AES)")
    rom.write(COUNT, jsr(count) + bytes.fromhex("4E71"), expect=bytes.fromhex("303C70B8322E0048"),
              why="name entry: the count's place (AES)")

    # 1 PLAYER PLUS: the name entry after the ending keeps the ending's layout (patch 500's checks read VIEW)
    pattern = bytes.fromhex(ENDING_CHECK)
    checks = []
    at = rom.data.find(pattern, 0x30600)
    while at > 0:
        checks.append(at)
        at = rom.data.find(pattern, at + 2)
    assert len(checks) == 4, "patch 500's ending checks: %d found" % len(checks)
    for at in checks:
        rom.write(at + 4, VIEW.to_bytes(4, "big"), expect=P1_SUB.to_bytes(4, "big"),
                  why="patch 500's ending check: the ending's name entry too (1P Plus)")
    view = f"""
    move.b 0x{P1_SUB:X},%d0
    cmp.b #{ENDING},%d0
    bne.s 1f
    move.b #1,0x{AFTER_ENDING:X}
    bra.s 3f
1:  tst.b 0x{AFTER_ENDING:X}
    beq.s 3f
""" + "".join(f"    cmp.b #{s},%d0\n    beq.s 2f\n" for s in ENDING_SUBS) + f"""
    clr.b 0x{AFTER_ENDING:X}
    bra.s 3f
2:  moveq #{ENDING},%d0
3:  move.b %d0,0x{VIEW:X}
"""
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    work = rom.place_code("    move.l %d0,-(%sp)\n" + view.replace("1:", "11:").replace("2:", "12:").replace("3:", "13:")
                          .replace("1f", "11f").replace("2f", "12f").replace("3f", "13f") + f"""
    move.l (%sp)+,%d0
    jsr 0x{prev:X}
    move.l %d0,-(%sp)
""" + view + """
    move.l (%sp)+,%d0
    rts
""", why="1P Plus: the ending's layout through the name entry after it (the sub-mode patch 500 sees)")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: the ending's name entry (1P Plus)")
