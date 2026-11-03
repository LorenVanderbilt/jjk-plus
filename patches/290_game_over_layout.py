NAME = "game-over-layout"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - losing a floor keeps the new layout (the grey-out, CONTINUE, GAME OVER)"

# The user (2026-11-03, save plus_lose): losing a floor, once the pieces had turned grey the screen went back to the
# original's layout - its small well and stone frame, and the old score panel in the upper left box. Patches 130
# (the bigger well, its frame) and 170 (the HUD) are on only while P1's sub-mode is a floor's (5-15, 8-14, ...);
# losing is 17 (the grey-out), 18 (a frame), then 21-22 (CONTINUE), 23 (GAME OVER), 24 (the save screen). Their
# checks read the sub-mode from P1 +0x6C; here they read copies instead, set after each frame's game work (the main
# loop - nothing added to the vblank, whose timing the original's drawing is close to the edge of):
#  * AS_FLOOR (the well's checks, the objects', the HUD's NEXT / HOLD): the grey-out is still the floor's;
#  * AS_FRAME (130's new frame - and so 170's HUD, which goes with it): the CONTINUE / GAME OVER scene too, keeping
#    the frame and panels round it (the scene's own picture and the kid are left as the game draws them).
# In the scene the two small next pieces (patch 250, shown while object 1 is up - the kid there now) are put away,
# and the tower's edges tidied. The scene's tower is drawn on the blocks' chain (0x012-0x01D, full size, its columns
# 0-6): its other columns still held old blocks, which showed at the bigger well's right edge - the chain is cut
# after column 6 (0 tall from there; joined again after the scene); and its column 0 is an edge strip (light brown)
# the original's frame mostly hides, here in the well's left side - blanked (the user: the same as the right side).
# Done from the main loop, interrupts held off for each write. (Moving the tower to centre it was tried: the
# CONTINUE text and the kid stay where they are, so it looked worse.)
AS_FLOOR = {17: 12, 18: 12, 19: 12, 20: 12}
AS_FRAME = {17: 12, 18: 12, 19: 12, 20: 12, 21: 12, 22: 12, 23: 12, 24: 12}
SCENE = (21, 24)
FRAME_WORK = 0x126A             # jsr <patch 200's> (the main loop: the frame's game work, 0x174A)
P1_SUB = 0x10066C
PLUS = 0x10C036
READY = 0x10C051                # patch 250's: the small next pieces' queue filled (0: not shown)
SUB_FLOOR = 0x10C05E            # spare RAM: the sub-mode as the well's checks see it
SUB_FRAME = 0x10C05F            # spare RAM: the sub-mode as the frame's check sees it
TOWER = 0x012                   # the blocks' chain (12 sprites), the tower drawn on its first 7
TOWER_COLUMNS = 7
BLANK = 0x80                    # a see-through tile
CUT = 0x10C060                  # spare RAM: 1 while the chain is cut
# the checks: cmp.b #n,P1_SUB in patches 130 and 170 (found by their (n, the branch after) in the placed code); the
# frame's is 130's first 5-15 (its set-up list: "not in a floor: ... the new frame hidden"), 3 compares of 12 bytes
CHECKS = [(25, "6700001A"), (5, "65000016"), (15, "6200000A"), (11, "65000014"), (12, "62000008"), (8, "65000016"),
          (14, "6200000A"), (8, "655A"), (15, "6250"), (8, "656A"), (15, "6260")]


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    sub = P1_SUB.to_bytes(4, "big")
    found = []
    for n, after in sorted(set(CHECKS)):
        pattern = bytes([0x0C, 0x39, 0, n]) + sub + bytes.fromhex(after)
        found += [a for a in range(0x30600, len(rom.data) - len(pattern)) if rom.data[a:a + len(pattern)] == pattern]
    assert len(found) == 17, "the floor checks: %d found" % len(found)
    hi = bytes([0x0C, 0x39, 0, 15]) + sub + bytes.fromhex("6200000A")
    first_515 = min(a for a in found if rom.data[a:a + len(hi)] == hi)
    frame = {first_515 - 24, first_515 - 12, first_515}
    assert frame <= set(found)
    for a in found:
        to = SUB_FRAME if a in frame else SUB_FLOOR
        rom.write(a + 4, to.to_bytes(4, "big"), expect=sub,
                  why="patches 130 / 170's floor check: the sub-mode as seen (1P Plus)")

    mapping = lambda table, to, k: "".join(
        f"    cmp.b #{s},0x{P1_SUB:X}\n    bne.s {k}{i}f\n    move.b #{f},0x{to:X}\n{k}{i}:\n"
        for i, (s, f) in enumerate(table.items()))
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(
        f"    tst.b 0x{PLUS:X}\n"                     # (not 1P Plus: straight on - the copies are read only in
        "    bne.s 0f\n"                            # 1P Plus; as little time added as can be)
        f"    jmp 0x{prev:X}\n"
        f"0:  jsr 0x{prev:X}\n"
        f"    move.b 0x{P1_SUB:X},0x{SUB_FLOOR:X}\n"
        f"    move.b 0x{P1_SUB:X},0x{SUB_FRAME:X}\n"
        + mapping(AS_FLOOR, SUB_FLOOR, 1) + mapping(AS_FRAME, SUB_FRAME, 2) +
        f"    cmp.b #{SCENE[0]},0x{P1_SUB:X}\n"      # the scene: the small next pieces put away
        "    blo.w 9f\n"
        f"    cmp.b #{SCENE[1]},0x{P1_SUB:X}\n"
        "    bhi.w 9f\n"
        f"    clr.b 0x{READY:X}\n"
        f"    move.b #1,0x{CUT:X}\n"
        "    moveq #0,%d0\n"                        # the chain cut (0 tall: the columns after follow)
        "    bsr.s 5f\n"
        f"    move.w #0x{TOWER * 64:X},%d1\n"           # its column 0 blank
        "    moveq #31,%d2\n"
        "6:  move.w %sr,-(%sp)\n"
        "    ori.w #0x0700,%sr\n"
        "    move.w %d1,0x3C0000\n"
        f"    move.w #0x{BLANK:X},0x3C0002\n"
        "    move.w (%sp)+,%sr\n"
        "    addq.w #2,%d1\n"
        "    dbra %d2,6b\n"
        "    rts\n"
        f"9:  tst.b 0x{CUT:X}\n"                     # after the scene: joined again
        "    beq.s 8f\n"
        f"    clr.b 0x{CUT:X}\n"
        "    moveq #0x40,%d0\n"
        "5:  move.w %sr,-(%sp)\n"
        "    ori.w #0x0700,%sr\n"
        f"    move.w #0x{0x8200 + TOWER + TOWER_COLUMNS:X},0x3C0000\n"
        "    move.w %d0,0x3C0002\n"
        "    move.w (%sp)+,%sr\n"
        "8:  rts\n",
        why="1P Plus: the sub-mode as patches 130 / 170 see it")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's game work: the sub-mode as seen (1P Plus)")
