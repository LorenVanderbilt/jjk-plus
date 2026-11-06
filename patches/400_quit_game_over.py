NAME = "quit-game-over"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - quitting from the pause menu: the floor's objects stay put at GAME OVER"

# The user (2026-11-05, on real hardware): TITLE in the pause menu (patch 200: P1's sub-mode 24, GAME OVER, then the
# title) - at GAME OVER the blocks looked a little scrambled. Losing a floor goes 17 (the grey-out) ... 23 first, and
# the floor is gone by then; quitting goes from play (12) straight to 24 with the floor still up, and the floor's
# objects (the steel blocks' red lights, the poles' electricity, the airship) left the 10 px spacing (patch 130 uses
# it only in a floor's sub-modes) - drawn at the original's 8 px spacing over the bigger well, off their blocks.
# Here: while the game is at 24 having come straight from 12, the objects keep the floor's spacing - 130's test
# ("objects on the 10 px grid?", which reads patch 290's copy of the sub-mode) reads its own copy instead, set in the
# main loop (12 after a quit): nothing added to the vblank, where the objects are drawn.
# And (the user, floor 2's gold row): patch 290 tidies GAME OVER's tower scene (21-24) - the blocks' chain cut after
# column 7 and its column 0 blanked, the small next pieces put away. After a quit the floor's blocks are still on
# that chain: the leftmost gold block turned to junk (the blank tile, animated) and the right-hand ones vanished.
# After a quit, 290's scene check says "not the scene". And (the user, 1-2): NEXT's piece jumped to the right-hand
# panel (the HUD's NEXT / HOLD read 290's copy of the sub-mode too): after a quit that copy says "play" as well - the
# floor stays at GAME OVER just as it was (NEXT, HOLD, the small next pieces).
FRAME_WORK = 0x126A             # jsr <patch 290's> (the main loop: the frame's game work)
P1_SUB = 0x10066C
PLAY, GAME_OVER = 12, 24
PLUS = 0x10C036
P1_RECORDS_END = 0x10E480       # P1's object records (as 130's test)
QUIT = 0x10C06A                 # spare RAM: 1 = at GAME OVER straight from play (quit from the pause menu)
LAST_SUB = 0x10C06B             # spare RAM: P1's sub-mode last frame
SUB_OBJECTS = 0x10C06C          # spare RAM: the sub-mode as the objects' test sees it
SUB_FLOOR = 0x10C05E            # patch 290's copy (the well's checks)
SCENE_FIRST = 21                # patch 290's scene check: cmp.b #21,P1_SUB ; blo.w <not the scene>


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    # patch 130's objects' x and y: both call its test, found by the call before it (tst.b PLUS ; beq.w +12 ; jsr)
    lead = bytes.fromhex("4A39") + PLUS.to_bytes(4, "big") + bytes.fromhex("6700000C4EB9")
    tests, at = set(), rom.data.find(lead, 0x30600)
    while at >= 0:
        tests.add(rom.u32(at + len(lead)))
        at = rom.data.find(lead, at + 1)
    assert len(tests) == 1, "patch 130's objects' grid test: %s" % tests
    test = tests.pop()
    # its compares of patch 290's copy (cmp.b #n,SUB_FLOOR - 25, 8, 14), up to its rts
    end = rom.data.find(bytes.fromhex("4E75"), test)
    cmp = bytes.fromhex("0C39")
    found = [a for a in range(test, end, 2) if rom.data[a:a + 2] == cmp and rom.u32(a + 4) == SUB_FLOOR]
    assert [rom.data[a + 3] for a in found] == [25, 8, 14], "the objects' test: %s" % [hex(a) for a in found]
    for a in found:
        rom.write(a + 4, SUB_OBJECTS.to_bytes(4, "big"), expect=SUB_FLOOR.to_bytes(4, "big"),
                  why="patch 130's objects' test: its own copy of the sub-mode (1P Plus)")

    # patch 290's scene check (cmp.b #21,P1_SUB ; blo.w <after> ; cmp.b #24,P1_SUB ; bhi.w <after>)
    check = (bytes([0x0C, 0x39, 0, SCENE_FIRST]) + P1_SUB.to_bytes(4, "big") + bytes.fromhex("6500"))
    at = rom.data.find(check, 0x30600)
    assert at > 0 and rom.data.find(check, at + 1) < 0, "patch 290's scene check"
    assert rom.data[at + 12:at + 20] == bytes([0x0C, 0x39, 0, GAME_OVER]) + P1_SUB.to_bytes(4, "big")
    after = at + 10 + int.from_bytes(rom.data[at + 10:at + 12], "big", signed=True)
    scene = rom.place_code(
        f"    tst.b 0x{QUIT:X}\n"
        "    bne.s 1f\n"
        f"    cmp.b #{GAME_OVER},0x{P1_SUB:X}\n"   # (the quit's own frame: QUIT is set after the frame's work)
        "    bne.s 2f\n"
        f"    cmp.b #{PLAY},0x{LAST_SUB:X}\n"
        "    beq.s 1f\n"
        f"2:  cmp.b #{SCENE_FIRST},0x{P1_SUB:X}\n"  # (as it was: C = before the scene)
        "    rts\n"
        "1:  ori #1,%ccr\n"                         # a quit: not the scene (C set)
        "    rts\n",
        why="1P Plus: GAME OVER's scene tidying skipped after a quit")
    rom.write(at, jsr(scene) + bytes.fromhex("6500") + (after - (at + 8)).to_bytes(2, "big", signed=True) +
              bytes.fromhex("4E71"), expect=rom.data[at:at + 12],
              why="patch 290's GAME OVER scene: not after a quit (1P Plus)")

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        f"    cmp.b #{GAME_OVER},0x{P1_SUB:X}\n"
        "    beq.s 1f\n"
        f"    clr.b 0x{QUIT:X}\n"                    # not GAME OVER: off
        "    bra.s 8f\n"
        f"1:  cmp.b #{PLAY},0x{LAST_SUB:X}\n"         # GAME OVER, straight from play: a quit
        "    bne.s 8f\n"
        f"    move.b #1,0x{QUIT:X}\n"
        f"8:  move.b 0x{P1_SUB:X},0x{LAST_SUB:X}\n"
        f"    move.b 0x{SUB_FLOOR:X},0x{SUB_OBJECTS:X}\n"
        f"    tst.b 0x{QUIT:X}\n"
        "    beq.s 9f\n"
        f"    move.b #{PLAY},0x{SUB_OBJECTS:X}\n"
        f"    move.b #{PLAY},0x{SUB_FLOOR:X}\n"
        "9:  rts\n",
        why="1P Plus: a quit to GAME OVER noted")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's game work: a quit noted (1P Plus)")
