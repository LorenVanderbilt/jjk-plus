NAME = "lock-reset"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - moving or rotating a landed piece restarts its lock delay"

# When a piece touches down the game gives LOCK_FRAMES (30) frames before it locks (+0x71, counted down at 0x2F7E);
# moves and rotations on the ground didn't add time. In 1 PLAYER PLUS each move or rotation of a landed piece now
# restarts the count, up to MAX_RESETS times a piece (so a piece can't be kept up forever). Hard drop still locks
# at once.
# How: where a frame finds the piece on the ground (0x2F34), the piece's x (+0x3C) and rotation (+0x6F) are compared
# with the last grounded frame's; if either changed while already landed (+0x71 set), +0x71 starts again. The count
# of restarts is cleared when the piece locks (0x2F86).
LOCK_FRAMES = 30                # frames a landed piece waits after each move / rotate (the original's own wait: 30)
MAX_RESETS = 15                 # restarts a piece may have

GROUNDED = 0x2F34               # move.w #0x70,68(a6)  (the piece is on the ground this frame)
LOCKS = 0x2F86                  # move.b #48,114(a6)   (the piece locks: the wait before the next one)
PLUS = 0x10C036
P1_AREA = 0x100600
LAST_X = 0x10C044               # spare RAM (word): the piece's x on the last grounded frame
LAST_ROTATION = 0x10C046        # spare RAM: its rotation then
RESETS = 0x10C047               # spare RAM: restarts this piece has had


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    grounded = rom.place_code(
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 9f\n"
        f"    cmpa.l #0x{P1_AREA:X},%a6\n"
        "    bne.w 9f\n"
        "    cmp.w #0x100,68(%a6)\n"            # a hard drop this frame (patch 100): left alone
        "    beq.w 8f\n"
        "    tst.b 113(%a6)\n"                  # landed already, and moved / rotated since the last frame?
        "    beq.w 8f\n"
        f"    move.w 60(%a6),%d0\n"
        f"    cmp.w 0x{LAST_X:X},%d0\n"
        "    bne.w 1f\n"
        f"    move.b 111(%a6),%d0\n"
        f"    cmp.b 0x{LAST_ROTATION:X},%d0\n"
        "    beq.w 8f\n"
        f"1:  cmp.b #{MAX_RESETS},0x{RESETS:X}\n"
        "    bhs.w 8f\n"
        f"    addq.b #1,0x{RESETS:X}\n"
        f"    move.b #{LOCK_FRAMES},113(%a6)\n"  # (counted down this frame, as the first landing's)
        f"8:  move.w 60(%a6),0x{LAST_X:X}\n"
        f"    move.b 111(%a6),0x{LAST_ROTATION:X}\n"
        "9:  move.w #0x70,68(%a6)\n"
        "    rts\n",
        why="1P Plus lock reset: a move / rotate on the ground restarts the lock delay")
    rom.write(GROUNDED, jsr(grounded), expect=bytes.fromhex("3D7C00700044"), why="piece grounded: lock reset")
    locks = rom.place_code(
        f"    clr.b 0x{RESETS:X}\n"
        "    move.b #48,114(%a6)\n"
        "    rts\n",
        why="1P Plus lock reset: a new piece's restarts")
    rom.write(LOCKS, jsr(locks), expect=bytes.fromhex("1D7C00300072"), why="piece locks: lock reset")
