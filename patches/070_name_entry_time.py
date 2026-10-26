NAME = "name-entry-time"
DESCRIPTION = "Home console (AES): more time for the high-score name entry"

# What the name entry's TIME counter starts at (the original: 15). The counter is the frames left / 64, so one of
# its "seconds" is 64 frames - a little over a real second. Two digits on screen: at most 99.
NAME_ENTRY_TIME = 30

# The name entry is P1's / P2's sub-mode 19 (0x239C); sub-mode 18 starts it, setting the player's frame timer
# 72(a6) to 960 (= 15 x 64) at 0x237A. On the AES that's NAME_ENTRY_TIME x 64 instead; the MVS keeps 15.
TIMER_SET = 0x237A              # move.w #960,72(a6)
SYSTEM_MODE = 0x10FD82


def apply(rom):
    assert 1 <= NAME_ENTRY_TIME <= 99
    timer = rom.place_code(
        "    move.w #960,72(%%a6)\n"
        "    tst.b 0x%X\n"
        "    bne.s 1f\n"
        "    move.w #%d,72(%%a6)\n"        # AES: longer
        "1:  rts\n" % (SYSTEM_MODE, NAME_ENTRY_TIME * 64),
        why="name entry: TIME starts at NAME_ENTRY_TIME on the AES (MVS: 15)")
    rom.write(TIMER_SET, bytes.fromhex("4EB9") + timer.to_bytes(4, "big"),
              expect=bytes.fromhex("3D7C03C00048"), why="name entry: its time limit (AES)")
