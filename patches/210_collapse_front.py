NAME = "collapse-front"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the brick wall's collapse in front of the well's frame; no wall strip on the map"

# The user (2026-11-02): before a floor, the brick wall's collapse played behind the well's frame - it should be in
# front, as in the original; and on the map a strip of brick wall peeked out at the screen's left edge.
# * The collapse is the game's sprites 0x141-0x14C (12 wide), its picture redrawn each frame (0x8EBA at VRAM 0x5040)
#   and placed through the set-up list (an entry for 0x140, "first - 1"). The original's frame (0x12D-0x134) was
#   below them; patch 130's new frame (0x159-0x161) is above. In a 1 PLAYER PLUS game it now goes to sprites
#   DEBRIS-DEBRIS+11, above the frame: the picture's tiles there, the list entry renumbered (after patch 110 has
#   moved it), the old chain hidden. Patch 100's held piece moves from 0x170-0x173 to 0x174-0x177 to make room.
# * The map's strip: P1's wall chain (0x002) left at the original's x 8 by the how-to-play (played the original
#   way); in 1 PLAYER PLUS it goes to the well's x 96 instead, behind the map's picture.
DEBRIS = 0x166                  # the collapse's first sprite now (0x166-0x171: never drawn by the game)
OLD_DEBRIS = 0x141
HOLD_SPRITE = 0x174             # the held piece's (4 sprites)
WALL, WALL_OLD_X, WALL_X = 0x002, 8, 96

LIST = 0x136A                   # jsr <patch 200's ghost hook>
PICTURE = 0x8EBA                # lea 0x1BB0A,a0 (d0 = picture, d1 = VRAM address of its first sprite's tiles)
PLUS = 0x10C036
SETUP_LIST = 0x100100           # length in bytes, then entries of 5 words (first - 1, SCB2, count - 1, x, y)
# patch 100's held piece: move.w #<first - 1>,(a4) (a4 = its sprite entry)
OLD_HOLD = bytes.fromhex("38BC016F")
NEW_HOLD = bytes.fromhex("38BC") + (HOLD_SPRITE - 1).to_bytes(2, "big")


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    jmp = lambda a: bytes.fromhex("4EF9") + a.to_bytes(4, "big")
    assert rom.u16(LIST) == 0x4EB9
    prev = rom.u32(LIST + 2)
    old_tiles, new_tiles = OLD_DEBRIS * 64, DEBRIS * 64

    # the collapse's picture: its tiles to the new sprites
    picture = rom.place_code(
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 1f\n"
        f"    cmp.w #0x{old_tiles:X},%d1\n"
        "    blo.s 1f\n"
        f"    cmp.w #0x{old_tiles + 12 * 64:X},%d1\n"
        "    bhs.s 1f\n"
        f"    add.w #0x{new_tiles - old_tiles:X},%d1\n"
        "1:  lea 0x1BB0A,%a0\n"
        f"    jmp 0x{PICTURE + 6:X}\n",
        why="1P Plus: the brick wall's collapse drawn above the well's frame")
    rom.write(PICTURE, jmp(picture), expect=bytes.fromhex("41F90001BB0A"), why="pictures: the collapse moved (1P Plus)")

    # the set-up list (a4 = 0x3C0000, modulo 1; the game runs the list after this): the collapse's entry renumbered,
    # the old chain hidden; the wall chain off the map's edge
    lst = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        "    movem.l %d0/%a0,-(%sp)\n"
        f"    lea 0x{SETUP_LIST:X},%a0\n"
        "    move.w (%a0)+,%d0\n"
        "    beq.s 5f\n"
        f"1:  cmp.w #0x{OLD_DEBRIS - 1:X},(%a0)\n"
        "    bne.s 2f\n"
        f"    move.w #0x{DEBRIS - 1:X},(%a0)\n"
        f"    move.w #0x{0x8200 + OLD_DEBRIS:X},(%a4)\n"
        "    clr.w 2(%a4)\n"
        "2:  lea 10(%a0),%a0\n"
        "    sub.w #10,%d0\n"
        "    bhi.s 1b\n"
        f"5:  move.w #0x{0x8400 + WALL:X},(%a4)\n"
        "    nop\n"                             # (give the video chip a moment before reading)
        "    nop\n"
        "    move.w 2(%a4),%d0\n"
        f"    cmp.w #0x{WALL_OLD_X << 7:X},%d0\n"
        "    bne.s 8f\n"
        f"    move.w #0x{0x8400 + WALL:X},(%a4)\n"
        f"    move.w #0x{WALL_X << 7:X},2(%a4)\n"
        "8:  movem.l (%sp)+,%d0/%a0\n"
        "9:  rts\n",
        why="1P Plus: the set-up list - the collapse above the frame, the wall off the map's edge")
    rom.write(LIST, jsr(lst), expect=jsr(prev), why="set-up list: the collapse moved, the wall strip (1P Plus)")

    # patch 100's held piece, in its placed code
    found = [a for a in range(0x30600, len(rom.data) - 4, 2) if rom.data[a:a + 4] == OLD_HOLD]
    assert len(found) == 1, "patch 100's held piece sprite: %d found" % len(found)
    rom.write(found[0], NEW_HOLD, expect=OLD_HOLD, why="the held piece: sprites 0x174-0x177 (room for the collapse)")
