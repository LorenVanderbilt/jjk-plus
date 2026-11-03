NAME = "no-portrait-flash"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - no kid's portrait in the NEXT box before a floor"

# The user (2026-11-02): before a floor, the kid's portrait flashed in the NEXT box. The original shows it there for
# about 5 seconds while the brick wall builds (object 1's sprite, record 0x10E080: 2 x 2 tiles from 0x166 - the boy -
# or 0x168 - the girl), but in 1 PLAYER PLUS the screen is still black for nearly all of that, so only its last
# moments showed. The user's pick: in 1 PLAYER PLUS it's never shown (the NEXT box stays empty until the first piece).
OBJECTS = 0x1356                # jsr <patch 220's hook> (each object's sprite to the video chip; a5 = its record)
RECORD = 0x10E080               # object 1's
PORTRAITS = [0x166, 0x168]      # the boy's, the girl's (the first tile)
PLUS = 0x10C036


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    assert rom.u16(OBJECTS) == 0x4EB9
    prev = rom.u32(OBJECTS + 2)
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    cmpa.l #0x{RECORD:X},%a5\n"
        "    bne.s 9f\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.s 9f\n"
        "    cmp.l #0x00010001,0x20(%a5)\n"     # 2 x 2
        "    bne.s 9f\n"
        + "".join(f"    cmp.w #0x{t:X},0x24(%a5)\n    beq.s 1f\n" for t in PORTRAITS) +
        "    bra.s 9f\n"
        "1:  move.w (%a5),%d0\n"                # the portrait: its chain 0 tall
        "    add.w #0x8201,%d0\n"
        "    move.w %d0,(%a4)\n"
        "    clr.w 2(%a4)\n"
        "9:  rts\n",
        why="1P Plus: no portrait in the NEXT box")
    rom.write(OBJECTS, jsr(code), expect=jsr(prev), why="objects' sprites: no portrait in NEXT (1P Plus)")
