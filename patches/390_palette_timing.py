NAME = "palette-timing"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS's colour changes made between frames (no streaks on real hardware)"

# The user (2026-11-05, on a BackBit flash cart): in 1 PLAYER PLUS, 1-pixel-tall scrambled lines jumping about the
# top third of the screen (not in MAME). On the real Neo Geo, writing a colour while the screen is drawn puts that
# colour on screen for a pixel or more (the CPU has priority over the video chip). The game's vblank work runs on
# into the top of the picture (MAME lines 30-60, further on a busy frame), and three of our patches write colours
# from it each frame:
#   - patch 190, the ghost piece's pulse (palette 0xF0's colour 1)
#   - patch 260, the LIGHTNING meter's colours (palette 0xF1, 15 words copied from the ROM)
#   - patch 380, the obstacles' new shades (palettes 0x10 / 0x26)
# Here each one is made first thing in the vblank (the hook patch 270's L-BALL flash uses), before the long work:
# the ghost's colour and the meter's copy go to RAM with a flag (the vblank writes them), and 380's shades are
# written from the vblank instead of the set-up list (the same code, the same checks).
VBLANK_START = 0x1308           # jsr <patch 270's> (first thing in the vblank, a4 = 0x3C0000)
LIST = 0x136A                   # jsr <patch 380's shades> (which first does jsr <patch 340's>)
GHOST_WRITE = bytes.fromhex("33F000000040" "1E02")      # patch 190: move.w (a0,d0.w),0x401E02
METER_COPY = bytes.fromhex("41F9" "00036580" "43F9" "00401E22" "700E" "32D8" "51C8FFFC")
                                # patch 260: lea <colours>,a0 ; lea 0x401E22,a1 ; moveq #14,d0 ; 1: move.w (a0)+,(a1)+
                                # ; dbf d0,1b
GHOST_COLOUR = 0x401E02
METER_COLOURS, METER_WORDS = 0x401E22, 15
GHOST_PENDING = 0x10C066        # spare RAM: 1 = the ghost's colour to write in the vblank
METER_PENDING = 0x10C067        # spare RAM: 1 = the meter's colours to write in the vblank
GHOST_VALUE = 0x10C068          # spare RAM (a word): the ghost's colour
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    jmp = lambda a: bytes.fromhex("4EF9") + a.to_bytes(4, "big")

    def find1(pat):                     # the one place in the patches' code with these bytes
        hits, at = [], rom.data.find(pat, 0x30600)
        while at >= 0:
            hits.append(at)
            at = rom.data.find(pat, at + 1)
        if len(hits) != 1:
            raise SystemExit("palette timing: %s found at %s" % (pat.hex(), [hex(h) for h in hits]))
        return hits[0]

    # the ghost's colour: to RAM, flagged
    ghost = find1(GHOST_WRITE)
    stub = rom.place_code(
        f"    move.w (%a0,%d0.w),0x{GHOST_VALUE:X}\n"
        f"    move.b #1,0x{GHOST_PENDING:X}\n"
        "    rts\n",
        why="1P Plus: the ghost's colour kept for the vblank")
    rom.write(ghost, jsr(stub) + bytes.fromhex("4E71"), expect=GHOST_WRITE,
              why="the ghost's colour: written in the vblank (1P Plus)")

    # the meter's colours: flagged (the colours themselves are the ROM's, read again in the vblank)
    meter = find1(METER_COPY)
    colours = int.from_bytes(METER_COPY[2:6], "big")
    rom.write(meter, bytes.fromhex("13FC0001") + METER_PENDING.to_bytes(4, "big") + bytes.fromhex("4E71") * 6,
              expect=METER_COPY, why="the LIGHTNING meter's colours: written in the vblank (1P Plus)")

    # patch 380's shades: off the set-up list (back to the hook it called first), its code called from the vblank
    assert rom.u16(LIST) == 0x4EB9
    shades = rom.u32(LIST + 2)
    assert rom.u16(shades) == 0x4EB9
    before = rom.u32(shades + 2)
    rom.write(LIST, jsr(before), expect=jsr(shades), why="set-up list: the obstacles' shades moved to the vblank")

    assert rom.u16(VBLANK_START) == 0x4EB9
    prev = rom.u32(VBLANK_START + 2)
    code = rom.place_code(
        f"    tst.b 0x{SYSTEM_MODE:X}\n"
        "    bne.s 9f\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        f"    tst.b 0x{GHOST_PENDING:X}\n"
        "    beq.s 1f\n"
        f"    clr.b 0x{GHOST_PENDING:X}\n"
        f"    move.w 0x{GHOST_VALUE:X},0x{GHOST_COLOUR:X}\n"
        f"1:  tst.b 0x{METER_PENDING:X}\n"
        "    beq.s 2f\n"
        f"    clr.b 0x{METER_PENDING:X}\n"
        "    movem.l %d0/%a0-%a1,-(%sp)\n"
        f"    lea 0x{colours:X},%a0\n"
        f"    lea 0x{METER_COLOURS:X},%a1\n"
        f"    moveq #{METER_WORDS - 1},%d0\n"
        "3:  move.w (%a0)+,(%a1)+\n"
        "    dbf %d0,3b\n"
        "    movem.l (%sp)+,%d0/%a0-%a1\n"
        f"2:  jsr 0x{shades + 6:X}\n"            # 380's checks and shades (past its jsr to the set-up list's next)
        f"9:  jmp 0x{prev:X}\n",
        why="the vblank: 1P Plus's colour changes first")
    rom.write(VBLANK_START, jsr(code), expect=jsr(prev), why="the vblank: 1P Plus's colours first")
