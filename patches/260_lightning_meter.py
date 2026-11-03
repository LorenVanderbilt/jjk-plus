NAME = "lightning-meter"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the LIGHTNING meter's beads, a spark when it's full, a flash on firing"

# The user (2026-11-03, from mock-ups): the meter fills with the original L-BALL bar's 12 beads (blue, yellow, red -
# art/meter/beads.png, tools/export_meter.py), a step showing one more bead (patch 170's flat fill, shrunk to the
# width, is drawn over each frame), its frame 2 px narrower so the beads fill it (no dark gap at the ends). When it's
# full: a zig-zag bolt runs through the beads left to right, branches crackling off its head above and below; a rest;
# again, while it stays full. When the L-BALL fires (the meter emptied - 0xFFFF, then 0): a flash runs back from the
# last bead lit to the first (each bead white, then pale, then gone - the beads it hasn't reached yet still shown).
# Drawn from the set-up list each frame of a floor (while patch 170's HUD is up): the fill on 170's 3 fill sprites
# (one tile each, by the width), the bolt on sprites 0x172-0x173 (never used: a 32 x 16 picture a frame, moved with
# its head), the flash on sprite 0x17C (never used: a picture of the beads lit, moved with them), the colours in
# palette 0xF1 (never used: 0xBB-0xFF free).
RUN_SPEED = 1                   # the bolt's head: pixels a frame
REST_FRAMES = 240                # after the bolt, before the next (60 = 1 second)
TRAIL = 10                      # the bolt's length (pixels)
BRANCH_CHANCE = 0.7             # how often branches crackle off the head (0 - 1)
BRANCH_LENGTH = (4, 6)          # their length (rows), shortest - longest
SEED = 7                        # a different number: different branches
BEAD_DELAY = 2                  # the flash: frames between one bead and the one before it
WHITE_FRAMES = 4                # how long each bead is white...
PALE_FRAMES = 4                 # ...then pale

LIST = 0x136A                   # jsr <patch 250's list hook>
PLUS = 0x10C036
HUD_ON = 0x10C04B               # patch 170's: 1 while the HUD is up
P1_METER = 0x100904             # the meter (its high byte, 0-12 steps)
FILL = 0x110 + 23               # patch 170's fill sprites (3)
FILL_X, FILL_Y = 242, 93        # the meter's inside: 36 x 5 (patch 170's frame at x 240, y 92; now 241 - 278)
STEPS = 12
BOLT = 0x172                    # 2 sprites
BOLT_TOP = FILL_Y - 6           # the bolt's picture: 16 rows from here...
HEAD_COLUMN = 20                # ...its head at this column of 32
FLASH = 0x17C                   # 1 sprite
PALETTE = 0xF1
TIMER = 0x10C054                # spare RAM (a word): frames into the full meter's cycle
BOLT_SHOWN = 0x10C059           # spare RAM: 1 while the bolt's sprites are up
LAST_STEPS = 0x10C056           # spare RAM: the meter's steps last frame
FLASH_STEPS = 0x10C057          # spare RAM: the steps lit when the L-BALL fired (0: no flash)
FLASH_FRAME = 0x10C058          # spare RAM: frames into the flash
ZIG = [2, 1, 0, 1, 2, 3, 4, 3]  # the bolt's row (of the beads' 5) by x
# patch 170's meter frame (48 x 7: gold edges at x 4 and 43, dark inside), palette 3's colours
OLD_FRAME_EDGES, NEW_FRAME_EDGES, GOLD, DARK = (4, 43), (5, 42), 7, 15


def apply(rom):
    import importlib.util
    import os
    import random
    from png_tiles import read_indices
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("export_meter", os.path.join(os.path.dirname(here), "tools",
                                                                               "export_meter.py"))
    em = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(em)
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    yfield = lambda y, h=1: (((496 - y) & 0x1FF) << 7) | h
    square = lambda px: [row + [0] * (16 - len(row)) for row in px] + [[0] * 16] * (16 - len(px))
    tile = lambda px, why: rom.add_sprite_tile(square(px), why=why, share=True) if any(any(r) for r in px) else 0

    beads = read_indices(em.PATH, em.colours())
    if (len(beads), len(beads[0])) != (5, 3 * STEPS):
        raise SystemExit("art/meter/beads.png: should be 36 x 5 pixels")

    # the meter's frame, 2 px narrower: patch 170's tiles (the same pixels, so the shared ones) redrawn
    def frame(edges):
        return [[GOLD if y in (0, 6) and edges[0] <= x <= edges[1] or x in edges and 0 <= y <= 6 else
                 DARK if edges[0] < x < edges[1] and y < 7 else 0 for x in range(48)] for y in range(7)]
    old, new = frame(OLD_FRAME_EDGES), frame(NEW_FRAME_EDGES)
    for k in range(3):
        key = bytes(v for row in square([row[16 * k:16 * k + 16] for row in old]) for v in row)
        assert key in rom.__dict__.get("shared_tiles", {}), "patch 170's meter frame: its tiles not found"
        n = rom.add_sprite_tile(square([row[16 * k:16 * k + 16] for row in old]), why="HUD: the meter's frame",
                                share=True)
        rom.put_sprite_tile(n, square([row[16 * k:16 * k + 16] for row in new]),
                            why="1P Plus: the LIGHTNING meter's frame, narrower")

    # the fill's tiles: (sprite k's tile for k = 0-2) for each width (0-12 steps)
    fills = []
    for s in range(STEPS + 1):
        px = [[v if x < 3 * s else 0 for x, v in enumerate(row)] for row in beads]
        fills += [tile([row[16 * k:16 * k + 16] for row in px], "1P Plus: the LIGHTNING meter's beads")
                  for k in range(3)]
    fill_table = rom.place_code("    dc.w " + ",".join("0x%X" % t for t in fills) + "\n",
                                why="1P Plus: the LIGHTNING meter's tiles")

    # the bolt: a picture for each step of its run (its head from 4 px before the beads to 6 past them)
    rnd = random.Random(SEED)
    heads = list(range(-4, 3 * STEPS + 6, RUN_SPEED))
    bolt = []
    for h in heads:
        px = [[0] * 32 for _ in range(16)]
        put = lambda x, y, c: (0 <= x - h + HEAD_COLUMN < 32 and 0 <= y < 16) and px[y].__setitem__(x - h + HEAD_COLUMN, c)
        for k in range(TRAIL):
            x = h - k
            if not 0 <= x < 3 * STEPS:
                continue
            y = 6 + ZIG[x % 8]
            put(x, y, em.WHITE if k < 3 else em.PALE if k < 7 else em.YELLOW if k < 11 else em.ORANGE)
            if k < 2:
                put(x, y - 1, em.PALE)
                put(x, y + 1, em.PALE)
        if 0 <= h < 3 * STEPS and rnd.random() < BRANCH_CHANCE:
            for sign in (-1, 1):
                if rnd.random() < 0.7:
                    x, y = h, 8
                    for j in range(rnd.randint(*BRANCH_LENGTH)):
                        x += rnd.choice((-1, 0, 1))
                        y += sign
                        put(x, y, em.WHITE if j < 2 else em.PALE if j < 4 else em.YELLOW)
        bolt += [tile([row[:16] for row in px], "1P Plus: the LIGHTNING meter's bolt") or 0x80,
                 tile([row[16:] for row in px], "1P Plus: the LIGHTNING meter's bolt") or 0x80]
    bolt_table = rom.place_code("    dc.w " + ",".join("0x%X" % t for t in bolt) + "\n",
                                why="1P Plus: the LIGHTNING meter's bolt, its tiles")
    run = len(heads)
    cycle = run + REST_FRAMES
    assert cycle < 0x8000

    # the flash: for each number of steps lit (1-12) and each frame, (its tile, its x, the beads still shown) - the
    # beads lit then, as one picture from the first of them (0, 0, 0: done)
    flash_len = (STEPS - 1) * BEAD_DELAY + WHITE_FRAMES + PALE_FRAMES
    flash = []
    for s in range(1, STEPS + 1):
        for f in range(flash_len):
            lit = {}
            for b in range(s):
                age = f - (s - 1 - b) * BEAD_DELAY
                if 0 <= age < WHITE_FRAMES + PALE_FRAMES:
                    lit[b] = em.WHITE if age < WHITE_FRAMES else em.PALE_BY_BEAD[b]
            if not lit:
                flash += [0, 0, 0]
                continue
            first = min(lit)
            assert 3 * (max(lit) - first + 1) <= 16, "the flash: more beads lit at once than a sprite holds"
            px = [[0] * 16 for _ in range(5)]
            for b, c in lit.items():
                for row in px:
                    for x in range(3):
                        row[3 * (b - first) + x] = c
            shown = sum(1 for b in range(s) if f - (s - 1 - b) * BEAD_DELAY < WHITE_FRAMES + PALE_FRAMES)
            flash += [tile(px, "1P Plus: the LIGHTNING meter's flash"), ((FILL_X + 3 * first) & 0x1FF) << 7, shown]
    flash_table = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in flash) + "\n",
                                 why="1P Plus: the LIGHTNING meter's flash, its tiles")
    colours = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in em.PALETTE[1:]) + "\n",
                             why="1P Plus: the LIGHTNING meter's colours")

    assert rom.u16(LIST) == 0x4EB9
    prev = rom.u32(LIST + 2)
    attr = PALETTE << 8
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 99f\n"
        "    movem.l %d0-%d3/%a0-%a1/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    tst.b 0x{HUD_ON:X}\n"
        "    beq.w 70f\n"
        f"    lea 0x{colours:X},%a0\n"                 # the colours
        f"    lea 0x{0x400000 + PALETTE * 32 + 2:X},%a1\n"
        "    moveq #14,%d0\n"
        "1:  move.w (%a0)+,(%a1)+\n"
        "    dbra %d0,1b\n"
        "    moveq #0,%d0\n"                        # the steps (as patch 170 reads them)
        f"    move.b 0x{P1_METER:X},%d0\n"
        "    bpl.s 2f\n"
        "    moveq #0,%d0\n"
        f"2:  cmp.w #{STEPS},%d0\n"
        "    bls.s 3f\n"
        f"    moveq #{STEPS},%d0\n"
        f"3:  move.b 0x{LAST_STEPS:X},%d1\n"          # fewer than last frame: the L-BALL fired - the flash
        f"    move.b %d0,0x{LAST_STEPS:X}\n"
        "    cmp.b %d0,%d1\n"
        "    bls.s 4f\n"
        f"    move.b %d1,0x{FLASH_STEPS:X}\n"
        f"    clr.b 0x{FLASH_FRAME:X}\n"
        f"4:  cmp.w #{STEPS},%d0\n"
        "    beq.s 5f\n"
        f"    clr.w 0x{TIMER:X}\n"                   # not full: the bolt from the start when it is
        "    moveq #-1,%d1\n"
        "    bra.s 6f\n"
        "5:  moveq #0,%d1\n"                        # full: the bolt's cycle goes on
        f"    move.w 0x{TIMER:X},%d1\n"              # (this frame's: 0 first)
        "    move.w %d1,%d2\n"
        "    addq.w #1,%d2\n"
        f"    cmp.w #{cycle},%d2\n"
        "    blo.s 7f\n"
        "    moveq #0,%d2\n"
        f"7:  move.w %d2,0x{TIMER:X}\n"
        f"    cmp.w #{run},%d1\n"
        "    blo.s 6f\n"
        "    moveq #-1,%d1\n"                       # (resting: no bolt)
        "6:  moveq #0,%d2\n"                        # a flash going: at least the beads it hasn't burnt yet
        f"    move.b 0x{FLASH_STEPS:X},%d2\n"
        "    beq.s 61f\n"
        "    subq.w #1,%d2\n"
        f"    mulu.w #{flash_len},%d2\n"
        "    moveq #0,%d3\n"
        f"    move.b 0x{FLASH_FRAME:X},%d3\n"
        f"    cmp.w #{flash_len},%d3\n"
        "    bhs.s 61f\n"
        "    add.w %d3,%d2\n"
        "    mulu.w #6,%d2\n"
        f"    lea 0x{flash_table + 4:X},%a0\n"
        "    cmp.w (%a0,%d2.l),%d0\n"
        "    bhs.s 61f\n"
        "    move.w (%a0,%d2.l),%d0\n"
        "61: move.w %d0,%d2\n"                      # the fill: 3 tiles from the table
        "    add.w %d0,%d0\n"
        "    add.w %d2,%d0\n"
        "    add.w %d0,%d0\n"
        f"    lea 0x{fill_table:X},%a0\n"
        "    adda.w %d0,%a0\n"
        + "".join(
            "    move.w (%a0)+,%d0\n"
            f"    beq.s 2{k}f\n"
            f"    move.w #0x{(FILL + k) * 64:X},(%a4)\n"
            "    move.w %d0,2(%a4)\n"
            f"    move.w #0x{attr:X},2(%a4)\n"
            f"    move.w #0x{0x8000 + FILL + k:X},(%a4)\n"
            "    move.w #0x0FFF,2(%a4)\n"
            f"    move.w #0x{0x8200 + FILL + k:X},(%a4)\n"
            f"    move.w #0x{yfield(FILL_Y):X},2(%a4)\n"
            f"    move.w #0x{0x8400 + FILL + k:X},(%a4)\n"
            f"    move.w #0x{(FILL_X + 16 * k) << 7:X},2(%a4)\n"
            f"    bra.s 3{k}f\n"
            f"2{k}: move.w #0x{0x8200 + FILL + k:X},(%a4)\n"
            "    clr.w 2(%a4)\n"
            f"3{k}:\n" for k in range(3)) +
        "    tst.w %d1\n"                           # the bolt: its picture, at its head
        "    bmi.s 80f\n"
        "    move.w %d1,%d0\n"
        "    lsl.w #2,%d0\n"
        f"    lea 0x{bolt_table:X},%a0\n"
        "    adda.w %d0,%a0\n"
        f"    move.w #0x{BOLT * 64:X},(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        f"    move.w #0x{attr:X},2(%a4)\n"
        f"    move.w #0x{(BOLT + 1) * 64:X},(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        f"    move.w #0x{attr:X},2(%a4)\n"
        f"    move.w #0x{0x8000 + BOLT:X},(%a4)\n"
        "    move.w #0x0FFF,2(%a4)\n"
        "    move.w #0x0FFF,2(%a4)\n"
        f"    move.w #0x{0x8200 + BOLT:X},(%a4)\n"
        f"    move.w #0x{yfield(BOLT_TOP):X},2(%a4)\n"
        "    move.w #0x40,2(%a4)\n"
        + (f"    mulu.w #{RUN_SPEED},%d1\n" if RUN_SPEED != 1 else "") +
        f"    add.w #{FILL_X + heads[0] - HEAD_COLUMN},%d1\n"
        "    andi.w #0x1FF,%d1\n"
        "    lsl.w #7,%d1\n"
        f"    move.w #0x{0x8400 + BOLT:X},(%a4)\n"
        "    move.w %d1,2(%a4)\n"
        f"    move.b #1,0x{BOLT_SHOWN:X}\n"
        "    bra.s 50f\n"
        f"70: clr.b 0x{LAST_STEPS:X}\n"              # no HUD: no flash, none to start
        f"    clr.b 0x{FLASH_STEPS:X}\n"
        f"80: tst.b 0x{BOLT_SHOWN:X}\n"              # no bolt now: hidden (once)
        "    beq.s 50f\n"
        f"    clr.b 0x{BOLT_SHOWN:X}\n"
        f"    move.w #0x{0x8200 + BOLT:X},(%a4)\n"
        "    clr.w 2(%a4)\n"
        "50: moveq #0,%d0\n"                        # the flash: this frame's picture, at its beads
        f"    move.b 0x{FLASH_STEPS:X},%d0\n"
        "    beq.s 59f\n"
        "    subq.w #1,%d0\n"
        f"    mulu.w #{flash_len},%d0\n"
        "    moveq #0,%d1\n"
        f"    move.b 0x{FLASH_FRAME:X},%d1\n"
        f"    addq.b #1,0x{FLASH_FRAME:X}\n"
        f"    cmp.w #{flash_len},%d1\n"
        "    bhs.s 58f\n"
        "    add.w %d1,%d0\n"
        "    mulu.w #6,%d0\n"
        f"    lea 0x{flash_table:X},%a0\n"
        "    adda.w %d0,%a0\n"
        "    move.w (%a0)+,%d0\n"
        "    beq.s 58f\n"
        f"    move.w #0x{FLASH * 64:X},(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        f"    move.w #0x{attr:X},2(%a4)\n"
        f"    move.w #0x{0x8000 + FLASH:X},(%a4)\n"
        "    move.w #0x0FFF,2(%a4)\n"
        f"    move.w #0x{0x8200 + FLASH:X},(%a4)\n"
        f"    move.w #0x{yfield(FILL_Y):X},2(%a4)\n"
        f"    move.w #0x{0x8400 + FLASH:X},(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        "    bra.s 90f\n"
        f"58: clr.b 0x{FLASH_STEPS:X}\n"             # done: hidden
        f"    move.w #0x{0x8200 + FLASH:X},(%a4)\n"
        "    clr.w 2(%a4)\n"
        "    bra.s 90f\n"
        f"59: move.w #0x{0x8200 + FLASH:X},(%a4)\n"   # (none: kept hidden - one word a frame)
        "    clr.w 2(%a4)\n"
        "90: movem.l (%sp)+,%d0-%d3/%a0-%a1/%a4\n"
        "99: rts\n",
        why="1P Plus: the LIGHTNING meter")
    rom.write(LIST, jsr(code), expect=jsr(prev), why="set-up list: the LIGHTNING meter (1P Plus)")
