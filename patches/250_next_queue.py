NAME = "next-queue"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the two pieces after NEXT, small, in a row under it"

# The user (2026-11-02, from mock-ups; the idea from Rosy Retrospection's Tetris): under the NEXT piece, the two
# after it, small (5 px blocks), side by side, lying flat.
# The pieces aren't random: the spawn (0x2C0C) reads them in order from fixed sequences (0xA42A picks one by the
# falling timer's high byte / 8 and a row counter, 0xA52A holds them, 16 a row), each floor starting at a place
# taken from the frame counter (0x2B48). So in 1 PLAYER PLUS two more are read ahead into a queue (QUEUE, QUEUE+1):
# at a floor's start (as the first NEXT is picked) and on each spawn the queue moves up one - NEXT is always the
# queue's front, so what's shown is what comes. (The sequence's bank is picked a little earlier than the original
# would - only the timer's part, which changes every ~34 s.)
# Drawn on sprites 0x178-0x17B (never used): 2 per piece, its 32 x 16 picture from art/blocks/mini_X_5.png
# (tools/export_mini_blocks.py) in the piece's falling palette, shown while NEXT's piece is (sprite 0x076 up).
MINI_Y = 86                     # the small pieces' middle (screen y)
MINI_GAP = 24                   # between their middles (pixels)
CENTRE_X = 60                   # the left frames' middle (patch 170's LEFT_CENTRE_X)
ART = "art/blocks/mini_%s_5.png"

SETUP_NEXT = 0x2B5C             # andi.w #7,d0 ... move.b d0,0x73(fp) (a floor's first NEXT)
SPAWN_NEXT = 0x2C62             # move.b 0x73(fp),0x6E(fp) ; move.b d0,0x73(fp) (d0: the new one)
LIST = 0x136A                   # jsr <patch 210's list hook>
PLUS = 0x10C036
P1_AREA = 0x100600
QUEUE = 0x10C052                # spare RAM: the two pieces after NEXT (types)
READY = 0x10C051                # spare RAM: 1 once the queue is filled (this floor)
NEXT_SPRITE = 0x076             # NEXT's piece (object 1's chain)
MINI = 0x178                    # 4 sprites
PIECES = "ITLJSZO"
FALLING = [0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x51]


def apply(rom):
    import importlib.util
    import os
    from png_tiles import read_indices
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("export_mini_blocks", os.path.join(os.path.dirname(here), "tools",
                                                                                      "export_mini_blocks.py"))
    em = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(em)
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    nop = bytes.fromhex("4E71")

    # each piece's picture: 32 x 16, the piece in the middle, as 2 tiles (left, right)
    tiles = []
    for i, p in enumerate(PIECES):
        mini = read_indices(os.path.join(os.path.dirname(here), ART % p), em.eb.palette(FALLING[i]))
        if (len(mini), len(mini[0])) != (5, 5):
            raise SystemExit("%s: should be 5 x 5 pixels" % (ART % p))
        cells = em.FLAT[p]
        w, h = 5 * (max(c for c, r in cells) + 1), 5 * (max(r for c, r in cells) + 1)
        x0, y0 = 16 - w // 2, 8 - h // 2
        px = [[0] * 32 for _ in range(16)]
        for c, r in cells:
            for y in range(5):
                for x in range(5):
                    px[y0 + r * 5 + y][x0 + c * 5 + x] = mini[y][x]
        for half in (0, 16):
            tiles.append(rom.add_sprite_tile([row[half:half + 16] for row in px], why="1P Plus small %s" % p))
    words = []
    for i in range(7):
        words += [tiles[2 * i], FALLING[i] << 8, tiles[2 * i + 1], FALLING[i] << 8]
    pictures = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n",
                              why="1P Plus: the small pieces' tiles by type")

    # the next one in the sequence (as the spawn reads it, without counting a spawn): d0 = its type
    gen = rom.place_code(
        "    addq.b #1,0x86(%fp)\n"
        "    cmp.b #15,0x86(%fp)\n"
        "    bls.s 1f\n"
        "    addq.b #1,0x87(%fp)\n"
        "    clr.b 0x86(%fp)\n"
        "1:  moveq #0,%d0\n"
        "    move.b 0x42(%fp),%d0\n"
        "    lsr.b #3,%d0\n"
        "    cmp.b #8,%d0\n"
        "    bmi.s 2f\n"
        "    moveq #7,%d0\n"
        "2:  lsl.w #5,%d0\n"
        "    move.b 0x87(%fp),%d1\n"
        "    andi.w #31,%d1\n"
        "    or.w %d1,%d0\n"
        "    lea 0xA42A,%a0\n"
        "    move.b (%a0,%d0.w),%d0\n"
        "    andi.w #0xFF,%d0\n"
        "    lsl.w #4,%d0\n"
        "    or.b 0x86(%fp),%d0\n"
        "    lea 0xA52A,%a0\n"
        "    move.b (%a0,%d0.w),%d0\n"
        "    rts\n",
        why="1P Plus: the next piece in the sequence")
    plus_p1 = (f"    tst.b 0x{PLUS:X}\n"
               "    beq.s 9f\n"
               f"    cmpa.l #0x{P1_AREA:X},%fp\n"
               "    bne.s 9f\n")

    # a floor's start: the first NEXT as the game picks it, then the two after it
    setup = rom.place_code(
        "    andi.w #7,%d0\n"
        "    cmp.w #7,%d0\n"
        "    bne.s 1f\n"
        "    moveq #0,%d0\n"
        "1:  move.b %d0,0x73(%fp)\n"
        + plus_p1 +
        "    movem.l %d0-%d1/%a0,-(%sp)\n"
        f"    jsr 0x{gen:X}\n"
        f"    move.b %d0,0x{QUEUE:X}\n"
        f"    jsr 0x{gen:X}\n"
        f"    move.b %d0,0x{QUEUE + 1:X}\n"
        f"    move.b #1,0x{READY:X}\n"
        "    movem.l (%sp)+,%d0-%d1/%a0\n"
        "9:  rts\n",
        why="1P Plus: a floor's first NEXT and the two after it")
    rom.write(SETUP_NEXT, jsr(setup) + nop * 6, expect=bytes.fromhex("024000070C4000076600000470001D400073"),
              why="a floor's first NEXT: the queue filled (1P Plus)")

    # the spawn: NEXT -> the piece, the queue's front -> NEXT, the new one to the queue's back
    spawn = rom.place_code(
        "    move.b 0x73(%fp),0x6E(%fp)\n"
        + plus_p1 +
        "    movem.l %d1/%a0,-(%sp)\n"
        f"    tst.b 0x{READY:X}\n"              # (a save from before: filled now)
        "    bne.s 1f\n"
        f"    move.b %d0,0x{QUEUE:X}\n"
        f"    jsr 0x{gen:X}\n"
        f"    move.b %d0,0x{QUEUE + 1:X}\n"
        f"    jsr 0x{gen:X}\n"
        f"    move.b #1,0x{READY:X}\n"
        f"1:  move.b 0x{QUEUE:X},0x73(%fp)\n"
        f"    move.b 0x{QUEUE + 1:X},0x{QUEUE:X}\n"
        f"    move.b %d0,0x{QUEUE + 1:X}\n"
        "    movem.l (%sp)+,%d1/%a0\n"
        "    rts\n"
        "9:  move.b %d0,0x73(%fp)\n"
        "    rts\n",
        why="1P Plus: the spawn takes NEXT from the queue")
    rom.write(SPAWN_NEXT, jsr(spawn) + nop * 2, expect=bytes.fromhex("1D6E0073006E1D400073"),
              why="the spawn: NEXT from the queue (1P Plus)")

    # each frame: the two small pieces, while NEXT's piece is up
    assert rom.u16(LIST) == 0x4EB9
    prev = rom.u32(LIST + 2)
    xs = [CENTRE_X - MINI_GAP // 2 - 16, CENTRE_X + MINI_GAP // 2 - 16]
    scb3 = ((496 - (MINI_Y - 8)) & 0x1FF) << 7 | 1
    show = ""
    for k, x in enumerate(xs):
        n = MINI + 2 * k
        show += (
            "    moveq #0,%d0\n"
            f"    move.b 0x{QUEUE + k:X},%d0\n"
            "    cmp.w #6,%d0\n"
            "    bhi.w 8f\n"
            "    lsl.w #3,%d0\n"
            f"    lea 0x{pictures:X},%a0\n"
            "    adda.w %d0,%a0\n"
            f"    move.w #0x{n * 64:X},(%a4)\n"
            "    move.w (%a0)+,2(%a4)\n"
            "    move.w (%a0)+,2(%a4)\n"
            f"    move.w #0x{(n + 1) * 64:X},(%a4)\n"
            "    move.w (%a0)+,2(%a4)\n"
            "    move.w (%a0)+,2(%a4)\n"
            f"    move.w #0x{0x8000 + n:X},(%a4)\n"
            "    move.w #0x0FFF,2(%a4)\n"
            "    move.w #0x0FFF,2(%a4)\n"
            f"    move.w #0x{0x8200 + n:X},(%a4)\n"
            f"    move.w #0x{scb3:X},2(%a4)\n"
            "    move.w #0x40,2(%a4)\n"
            f"    move.w #0x{0x8400 + n:X},(%a4)\n"
            f"    move.w #0x{(x & 0x1FF) << 7:X},2(%a4)\n")
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 9f\n"
        "    movem.l %d0/%a0/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    tst.b 0x{READY:X}\n"
        "    beq.w 8f\n"
        f"    move.w #0x{0x8200 + NEXT_SPRITE:X},(%a4)\n"   # NEXT's piece up?
        "    nop\n"                             # (give the video chip a moment before reading)
        "    nop\n"
        "    move.w 2(%a4),%d0\n"
        "    andi.w #0x3F,%d0\n"
        "    beq.w 8f\n"
        + show +
        "    bra.w 7f\n"
        f"8:  move.w #0x{0x8200 + MINI:X},(%a4)\n"     # hidden
        "    clr.w 2(%a4)\n"
        f"    move.w #0x{0x8200 + MINI + 2:X},(%a4)\n"
        "    clr.w 2(%a4)\n"
        "7:  movem.l (%sp)+,%d0/%a0/%a4\n"
        "9:  rts\n",
        why="1P Plus: the two small pieces under NEXT")
    rom.write(LIST, jsr(code), expect=jsr(prev), why="set-up list: the small pieces under NEXT (1P Plus)")
