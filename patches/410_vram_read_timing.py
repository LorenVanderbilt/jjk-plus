NAME = "vram-read-timing"
DESCRIPTION = "Home console (AES): the patches' VRAM reads wait as the real console needs (no stale reads on real hardware)"

# The LSPC returns valid VRAM data only 16 CPU cycles or more after the address is set (the NeoGeo Dev Wiki's VRAM
# page); MAME and FBNeo don't enforce it. Blue's Journey Plus read 8 cycles after and got random missing / misplaced
# sprites on the BackBit. A check over all the recorded tests (2026-11-18, Blue's Journey Plus's tools/vram_timing.py)
# found the earlier patches here reading 12 cycles after - the original game never reads that fast. Later patches
# already wait (two nops). Here each too-fast read is sent to a copy of it with the two nops: "set the address ;
# read" becomes a jsr (same size, nops after). The two loops that read many times are replaced as whole loops, so
# they don't pay a jsr each time round. (The clr.w writes to VRAMRW read too, but throw the value away - harmless.)
# Patches' code only runs on the AES: the MVS game is untouched.
NOP, RTS = "4E71", "4E75"

# "set the address ; read" pairs: the bytes, how many to expect, what they are
PAIRS = [
    ("38BC8212" "302C0002", 2, "the 10 px well: a sprite's position read (split / joined)"),
    ("38BC832D" "33EC00020010C040", 1, "1P Plus curtain: the frame's position saved"),
    ("38BC832D" "302C0002", 1, "1P Plus curtain: the frame's position read"),
    ("38BC833D" "33EC00020010C048", 1, "HUD: the tall frame's position saved"),
    ("38BC833D" "322C0002", 1, "HUD: the tall frame's position read"),
    ("38BC823E" "302C0002", 1, "1P Plus ghost piece: the piece's position read"),
    ("38BC843E" "302C0002", 1, "1P Plus ghost piece: the well's position read"),
    ("3880" "382C0002" "5240", 1, "the 10 px well's set-up list: a sprite's first word"),
    ("3880" "3A2C0002" "3003", 1, "the 10 px well's set-up list: a sprite's second word"),
    ("3881" "302C0002" "06400300", 1, "1P Plus: the 10 px poles' electricity, a sprite's position"),
]
# patch 130's well split / join: 12 x 32 words copied from one sprite column to another
SPLIT_LOOP = ("740B" "761F" "3880" "382C0002" "3881" "39440002" "5240" "5241" "51CBFFEE" "06400020" "06410020"
              "51CAFFE0")
# patch 170's panel text saved and cleared: 12 loops of 28 (move.w #<address>,d0 ; then this, the fill differs)
PANEL_LOOP = lambda fill: ("721B" "3880" "30EC0002" "3880" "397C" + fill + "0002" "5240" "51C9FFEE")
PANEL_FILLS = {"00FF": 8, "2407": 4}


def find_all(rom, pattern, count, what):
    found, at = [], rom.data.find(pattern, 0x30600)
    while at >= 0:
        found.append(at)
        at = rom.data.find(pattern, at + 2)
    assert len(found) == count, "%s: %d found (%s)" % (what, len(found), [hex(a) for a in found])
    return found


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    words = lambda b: "    .word " + ",".join("0x%02X%02X" % (b[i], b[i + 1]) for i in range(0, len(b), 2)) + "\n"

    for hexed, count, what in PAIRS:
        pattern = bytes.fromhex(hexed)
        sites = find_all(rom, pattern, count, what)
        setter = 2 if pattern[0:2] in (b"\x38\x80", b"\x38\x81") else 4
        read = 8 if pattern[setter:setter + 2] == b"\x33\xEC" else 4      # (move.w 2(a4),<address>: 8 bytes)
        pair = pattern[:setter + read]
        stub = rom.place_code(words(pair[:setter]) + "    nop\n    nop\n" + words(pair[setter:]) + "    rts\n",
                              why=what + ", 16 cycles after its address")
        new = jsr(stub) + bytes.fromhex(NOP) * ((len(pair) - 6) // 2)
        for at in sites:
            rom.write(at, new, expect=pair, why=what + " (the LSPC's wait)")

    at = find_all(rom, bytes.fromhex(SPLIT_LOOP), 1, "patch 130's split / join loop")[0]
    loop = rom.place_code(
        "    moveq #11,%d2\n"
        "1:  moveq #31,%d3\n"
        "2:  move.w %d0,(%a4)\n"
        "    nop\n"                               # 16 cycles or more before the read
        "    nop\n"
        "    move.w 2(%a4),%d4\n"
        "    move.w %d1,(%a4)\n"
        "    move.w %d4,2(%a4)\n"
        "    addq.w #1,%d0\n"
        "    addq.w #1,%d1\n"
        "    dbf %d3,2b\n"
        "    add.w #32,%d0\n"
        "    add.w #32,%d1\n"
        "    dbf %d2,1b\n"
        "    rts\n", why="the 10 px well split / joined: each read 16 cycles after its address")
    size = len(bytes.fromhex(SPLIT_LOOP))
    rom.write(at, jsr(loop) + bytes([0x60, size - 8]), expect=rom.data[at:at + 8],
              why="the 10 px well split / joined: the loop that waits for the LSPC")

    for fill, count in PANEL_FILLS.items():
        loop = rom.place_code(
            "    moveq #27,%d1\n"
            "1:  move.w %d0,(%a4)\n"
            "    nop\n"
            "    nop\n"
            "    move.w 2(%a4),(%a0)+\n"
            "    move.w %d0,(%a4)\n"
            f"    move.w #0x{fill},2(%a4)\n"
            "    addq.w #1,%d0\n"
            "    dbf %d1,1b\n"
            "    rts\n", why="HUD: the game's panel text saved and cleared, 16 cycles after each address")
        pattern = bytes.fromhex(PANEL_LOOP(fill))
        for at in find_all(rom, pattern, count, "patch 170's panel text loops (fill %s)" % fill):
            rom.write(at, jsr(loop) + bytes([0x60, len(pattern) - 8]), expect=rom.data[at:at + 8],
                      why="HUD: a panel text row saved with the LSPC's wait")
