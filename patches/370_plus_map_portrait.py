NAME = "plus-map-portrait"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the kid's portrait back on the tower map (still not in the NEXT box)"

# The user (2026-11-04): the kid's portrait that patch 240 took out of the NEXT box belongs to the tower map - the
# original puts it in the map's top-left corner (object 1, 2 x 2 tiles from 0x166 / 0x168), where it stays while the
# brick wall builds over the map (and ends up over the NEXT box). In 1 PLAYER PLUS it's shown while the map is up -
# P1's sub-modes 6-7 (the map; at 8 the wall has covered it) - in the moved map's corner (objects already move with
# the well, patch 110); from then on it's hidden as before.
OBJECTS = 0x1356                # jsr <patch 240's hook> (each object's sprite to the video chip; a5 = its record)
P1_SUB = 0x10066C
MAP_SUBS = (6, 7)               # P1's sub-modes while the map is up


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    assert rom.u16(OBJECTS) == 0x4EB9
    hide = rom.u32(OBJECTS + 2)                     # patch 240's: jsr <patch 220's> first, then the portrait hidden
    assert rom.u16(hide) == 0x4EB9
    shown = rom.u32(hide + 2)
    lo, hi = MAP_SUBS
    code = rom.place_code(
        f"    cmp.b #{lo},0x{P1_SUB:X}\n"
        "    blo.s 1f\n"
        f"    cmp.b #{hi},0x{P1_SUB:X}\n"
        "    bhi.s 1f\n"
        f"    jmp 0x{shown:X}\n"                    # the map up: the portrait as it is
        f"1:  jmp 0x{hide:X}\n",
        why="1P Plus: the portrait on the map")
    rom.write(OBJECTS, jsr(code), expect=jsr(hide), why="objects' sprites: the portrait on the map (1P Plus)")
