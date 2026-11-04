NAME = "title-tm"
DESCRIPTION = "Home console (AES): the title logo's TM moved up, beside the \"d\" of \"Kid\""

# The user (2026-11-03): the TM on the title looks too low (it sat over the hills, well below the logo). Their pick
# from a mock-up ("A"): tucked against the bottom right of "Kid". The TM is two fix-layer letters printed by the
# text printer (0x8CEE) from a message (its first word: the place on the fix layer). On the AES the printer is given
# a new place for that message only; the arcade's Japanese title is as it was.
PRINTER_NEXT = 0x8D00           # move.w (a0)+,(a1)+ ; beq.w 0x8D1E  (a message's next place - 0 ends it)
PRINTER_END = 0x8D1E
TM_MESSAGE = 0x2A96C            # the title's TM: at fix column 31, row 23
TM_OLD = 0x73F7
TM_COLUMN, TM_ROW = 34, 15      # where it goes (screen x = column x 8, y = row x 8 - 16): beside the "d", low
SYSTEM_MODE = 0x10FD82          # BIOS: 0 on the AES


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    assert rom.u16(TM_MESSAGE) == TM_OLD
    new = 0x7000 + 32 * TM_COLUMN + TM_ROW
    code = rom.place_code(
        "    move.w (%a0)+,(%a1)+\n"                # (as it was)
        "    beq.s 8f\n"
        f"    tst.b 0x{SYSTEM_MODE:X}\n"
        "    bne.s 9f\n"
        f"    cmpa.l #0x{TM_MESSAGE + 2:X},%a0\n"   # the AES, the TM: its new place
        "    bne.s 9f\n"
        f"    move.w #0x{new:X},-2(%a1)\n"
        "9:  rts\n"
        "8:  addq.l #4,%sp\n"                       # the message's end
        f"    jmp 0x{PRINTER_END:X}\n",
        why="the text printer: the title's TM moved (AES)")
    rom.write(PRINTER_NEXT, jsr(code), expect=bytes.fromhex("32D86700001A"), why="the text printer: the TM moved (AES)")
