NAME = "plus-no-swap-screen"
DESCRIPTION = "1 PLAYER PLUS - no character select at the halfway swap - straight on to the next stage"

# After the Sun God's halfway speech, the game puts the character select up with the other
# kid already picked (it confirms itself after 96 frames) - not needed in 1 PLAYER PLUS. Between floors (0x2614)
# the game starts a new stage with sub-mode 5 (0x1C80: the tower map, the brick collapse); at level 60 (the swap -
# the kid was swapped at 0x613C) it goes to the character select first (0x264C: sub-mode 3, part way, 0x1B2E).
# In 1 PLAYER PLUS on the AES, level 60 is a new stage like any other. (Level 120, the ending, is as it was.)
SWAP_CHECK = 0x2642             # cmpi.b #60,774(a6) ; bne.w 0x2662  (else: the character select, 0x264C)
NOT_SWAP = 0x2662               # level 120? (else a new stage)
SWAP = 0x264C
SYSTEM_MODE = 0x10FD82          # BIOS: 0 on the AES (the patches' checks: 0 on both since patch 590)
PLUS = 0x10C036                 # patch 100's: 1 = this game is 1 PLAYER PLUS


def apply(rom):
    code = rom.place_code(
        f"    tst.b 0x{SYSTEM_MODE:X}\n"
        "    bne.s 1f\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 1f\n"
        f"    jmp 0x{NOT_SWAP:X}\n"                  # 1 PLAYER PLUS: no character select
        "1:  cmpi.b #60,774(%a6)\n"                 # (as it was)
        "    bne.s 2f\n"
        f"    jmp 0x{SWAP:X}\n"
        f"2:  jmp 0x{NOT_SWAP:X}\n",
        why="between floors: no character select at the swap (AES, 1 PLAYER PLUS)")
    rom.write(SWAP_CHECK, bytes.fromhex("4EF9") + code.to_bytes(4, "big"), expect=bytes.fromhex("0C2E003C0306"),
              why="between floors: the swap's character select (AES, 1 PLAYER PLUS)")
