NAME = "four-letter-names"
DESCRIPTION = "Home console (AES): high-score names have 4 letters instead of 3"

# The high-score table (0x100000, 10 entries x 16 bytes) already keeps 4 bytes per name (+0, copied as one long from
# the player's name buffer +0x100 at 0x247A) - the original only fills 3. Letter codes: 10-35 = A-Z, 36 = space,
# 37-42 = symbols, 43 = END; 0-9 are digits, which the entry can't pick - so a 0 there (the built-in names' 4th
# byte) shows as a space. All of this is AES only (0x10FD82 = 0); the MVS keeps 3 letters.
SYSTEM_MODE = 0x10FD82
SPACE = 36

# Name entry (sub-mode 18 sets it up at 0x2366, sub-mode 19 = 0x239C runs it):
FILL_FIRST = 0x2380             # move.b #36,256(a6) - the first of the 3 letters pre-filled with spaces
SPOTS_LEA = 0x23BA              # lea 0x244A,a0 - the cursor spots on screen (fix addresses), one per letter + END
SPOTS = 0x244A
LETTERS_CMP = 0x23CE            # cmpi.b #3,261(a6) - no more letters once 3 are in (then only END is left)
# BEST PLAYERS (0x7792): after the 3rd letter, add.w #320,d0 / moveq #0,d1 move on to the next column printed.
AFTER_NAME = 0x77F8
PRINT_CHAR = 0x8EFE             # d0 = fix address, d1 = letter code


def apply(rom):
    fill = rom.place_code(
        "    move.b #%d,256(%%a6)\n"
        "    tst.b 0x%X\n"
        "    bne.s 1f\n"
        "    move.b #%d,259(%%a6)\n"           # AES: the 4th letter starts as a space too
        "1:  rts\n" % (SPACE, SYSTEM_MODE, SPACE),
        why="4-letter names: the 4th letter pre-filled with a space (AES)")
    rom.write(FILL_FIRST, bytes.fromhex("4EB9") + fill.to_bytes(4, "big"),
              expect=bytes.fromhex("1D7C00240100"), why="4-letter names: name buffer set-up (AES)")

    # The original 4 spots, one column apart, plus a 5th for END after the 4th letter.
    spots = [rom.u16(SPOTS + 2 * i) for i in range(4)]
    assert spots == [0x70D4, 0x70F4, 0x7114, 0x7134], [hex(s) for s in spots]
    spots5 = rom.place_code("    dc.w " + ",".join("0x%X" % s for s in spots + [spots[-1] + 0x20]) + "\n",
                            why="4-letter names: 5 cursor spots (AES)")
    lea = rom.place_code(
        "    lea 0x%X,%%a0\n"
        "    tst.b 0x%X\n"
        "    bne.s 1f\n"
        "    lea 0x%X,%%a0\n"
        "1:  rts\n" % (SPOTS, SYSTEM_MODE, spots5),
        why="4-letter names: pick the cursor spots (AES: 5)")
    rom.write(SPOTS_LEA, bytes.fromhex("4EB9") + lea.to_bytes(4, "big"),
              expect=bytes.fromhex("41F90000244A"), why="4-letter names: cursor spots (AES)")

    cmp = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.s 1f\n"
        "    cmpi.b #4,261(%%a6)\n"            # AES: 4 letters
        "    rts\n"
        "1:  cmpi.b #3,261(%%a6)\n"
        "    rts\n" % SYSTEM_MODE,
        why="4-letter names: letters allowed (AES: 4)")
    rom.write(LETTERS_CMP, bytes.fromhex("4EB9") + cmp.to_bytes(4, "big"),
              expect=bytes.fromhex("0C2E00030105"), why="4-letter names: letter count (AES)")

    show = rom.place_code(
        "    tst.b 0x%X\n"
        "    bne.s 2f\n"
        "    add.w #32,%%d0\n"                  # AES: the 4th letter, a column after the 3rd
        "    moveq #0,%%d1\n"
        "    move.b 3(%%a5,%%d5.w),%%d1\n"
        "    bne.s 1f\n"
        "    moveq #%d,%%d1\n"                  # 0 (the built-in names) = a space
        "1:  jsr 0x%X\n"
        "    add.w #288,%%d0\n"
        "    bra.s 3f\n"
        "2:  add.w #320,%%d0\n"
        "3:  moveq #0,%%d1\n"
        "    rts\n" % (SYSTEM_MODE, SPACE, PRINT_CHAR),
        why="4-letter names: BEST PLAYERS prints the 4th letter (AES)")
    rom.write(AFTER_NAME, bytes.fromhex("4EB9") + show.to_bytes(4, "big"),
              expect=bytes.fromhex("064001407200"), why="4-letter names: BEST PLAYERS (AES)")
