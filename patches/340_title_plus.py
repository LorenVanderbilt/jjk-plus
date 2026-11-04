NAME = "title-plus"
DESCRIPTION = "Home console (AES): \"Plus\" floats up under the title logo and bumps to a stop under \"Kid\", like a balloon"

# The user (2026-11-03, from mock-ups; their own art, art/plus/plus_title.png): once the logo is up, "Plus" in
# the logo's balloon style floats up from the bottom of the screen, bumps against the underside of "Kid" a few
# times, each bounce smaller (a let-go balloon on the ceiling), and settles there, tucked a little behind Kid's
# shadow. The knobs (screen pixels, frames - 60 a second):
X = 196                         # the art's left edge
REST_Y = 119                    # the art's top, settled
START_Y = 226                   # the art's top when it sets off (just below the screen)
START_STEP = 6                  # when it sets off - the logo's build-up: 6 = "Kid" and the red "Joy" come in (the
                                # star then flies in: 7 = it lands, 8 = its sparkle, 9 = the finished logo)
DELAY = 0                       # frames after that before it sets off
LIFT = 0.035                    # how fast it speeds up rising (pixels a frame, each frame)
TOP_SPEED = 3.4                 # its fastest (pixels a frame)
BOUNCE = 0.28                   # how much speed a bump keeps (0 - 1: more = bigger bounces)
STOP_SPEED = 0.05               # a bounce slower than this: it stays put
ART = "art/plus/plus_title.png"
# The user (after seeing it): it sets off earlier, during the logo's build-up.
# On the title (attract steps START_STEP-9; not the OPTIONS screen, which clears the title), drawn from the set-up
# list each frame (where the game writes the sprites): sprites 0x0D0-0x0D5 (free on the title - after the logo's, 0x082-0x0C2,
# so it's in front of the letters: the user's pick), palette 0xF2 (not used on the title).
# Each time the title comes up it floats up again; when the title goes, it's hidden.
LIST = 0x136A                   # jsr <patch 260's list hook>
SPRITE = 0x0D0
PALETTE = 0xF2
SYSTEM_MODE = 0x10FD82          # BIOS: 0 on the AES
TOP_MODE = 0x100546             # 0: the attract loop
ATTRACT_STEP = 0x1006F0
TITLE_STEP = 9
MENU = 0x10C002                 # patch 040's: 2 = the OPTIONS screen
SHOWN = 0x10C063                # spare RAM: 1 while it's up
FRAME = 0x10C064                # spare RAM (a word): frames since it came up


def path():
    """The art's top (screen y) a frame: rising, bumping, settled."""
    ys, y, v = [START_Y] * DELAY, float(START_Y), 0.0
    while True:
        v = max(v - LIFT, -TOP_SPEED)
        y += v
        if y < REST_Y:
            y, v = REST_Y, -v * BOUNCE
            if v < STOP_SPEED:
                v = 0
        ys.append(int(round(y)))
        if y == REST_Y and v == 0:
            return ys


def apply(rom):
    import os
    from png_tiles import read_rgba, rgb_to_neo
    here = os.path.dirname(os.path.abspath(__file__))
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    art = read_rgba(os.path.join(os.path.dirname(here), ART))
    h, w = len(art), len(art[0])
    cols, rows = (w + 15) // 16, (h + 15) // 16
    colours = sorted({rgb for row in art for rgb, a in row if a}, key=lambda c: sum(c))
    assert len(colours) <= 15, "%s: %d colours (15 at most)" % (ART, len(colours))
    index = {c: i + 1 for i, c in enumerate(colours)}
    px = [[index[rgb] if a else 0 for rgb, a in row] for row in art]
    get = lambda x, y: px[y][x] if x < w and y < h else 0
    words = []                                       # the tiles: (tile, attr) a row, a column after another
    for c in range(cols):
        for r in range(rows):
            t = [[get(16 * c + x, 16 * r + y) for x in range(16)] for y in range(16)]
            n = rom.add_sprite_tile(t, why="the title's Plus", share=True)   # (a blank one too: tile 0 isn't)
            words += [n & 0xFFFF, PALETTE << 8 | (n >> 16 & 15) << 4]
    tiles = rom.place_code("    dc.w " + ",".join("0x%X" % v for v in words) + "\n", why="the title's Plus: tiles")
    palette = rom.place_code("    dc.w " + ",".join("0x%X" % rgb_to_neo(c) for c in colours) + "\n",
                             why="the title's Plus: colours")
    ys = path()
    assert max(ys) < 256
    table = rom.place_code("    dc.b " + ",".join(str(y) for y in ys) + "\n    .even\n",
                           why="the title's Plus: its height a frame")

    assert rom.u16(LIST) == 0x4EB9
    prev = rom.u32(LIST + 2)
    code = rom.place_code(
        f"    jsr 0x{prev:X}\n"
        f"    tst.b 0x{TOP_MODE:X}\n"                # the title (not OPTIONS)? (a game: out quickly)
        "    bne.w 80f\n"
        f"    tst.b 0x{SYSTEM_MODE:X}\n"
        "    bne.w 99f\n"
        f"    cmp.b #{START_STEP},0x{ATTRACT_STEP:X}\n"
        "    blo.w 80f\n"
        f"    cmp.b #{TITLE_STEP},0x{ATTRACT_STEP:X}\n"
        "    bhi.w 80f\n"
        f"    cmp.b #2,0x{MENU:X}\n"
        "    beq.w 80f\n"
        "    movem.l %d0-%d2/%a0-%a1,-(%sp)\n"
        f"    tst.b 0x{SHOWN:X}\n"
        "    bne.w 30f\n"
        f"    move.b #1,0x{SHOWN:X}\n"               # just up: the tiles, from the start
        f"    clr.w 0x{FRAME:X}\n"
        f"    lea 0x{tiles:X},%a0\n"
        + "".join(
            f"    move.w #0x{(SPRITE + c) * 64:X},(%a4)\n"
            f"    moveq #{2 * rows - 1},%d0\n"
            f"2{c}: move.w (%a0)+,2(%a4)\n"
            f"    dbra %d0,2{c}b\n"
            f"    move.w #0x{0x8000 + SPRITE + c:X},(%a4)\n"
            "    move.w #0x0FFF,2(%a4)\n" for c in range(cols)) +
        f"30: lea 0x{palette:X},%a0\n"               # the colours
        f"    lea 0x{0x400000 + PALETTE * 32 + 2:X},%a1\n"
        f"    moveq #{len(colours) - 1},%d0\n"
        "4:  move.w (%a0)+,(%a1)+\n"
        "    dbra %d0,4b\n"
        f"    move.w 0x{FRAME:X},%d0\n"               # this frame's height
        f"    cmp.w #{len(ys) - 1},%d0\n"
        "    bhs.s 3f\n"
        f"    addq.w #1,0x{FRAME:X}\n"
        f"3:  lea 0x{table:X},%a0\n"
        "    moveq #0,%d1\n"
        "    move.b (%a0,%d0.w),%d1\n"
        "    move.w #496,%d2\n"
        "    sub.w %d1,%d2\n"
        "    andi.w #0x1FF,%d2\n"
        "    lsl.w #7,%d2\n"
        f"    or.w #{rows},%d2\n"
        f"    move.w #0x{0x8200 + SPRITE:X},(%a4)\n"
        "    move.w %d2,2(%a4)\n"
        + "    move.w #0x40,2(%a4)\n" * (cols - 1) +
        f"    move.w #0x{0x8400 + SPRITE:X},(%a4)\n"
        f"    move.w #0x{(X & 0x1FF) << 7:X},2(%a4)\n"
        "    movem.l (%sp)+,%d0-%d2/%a0-%a1\n"
        "    rts\n"
        f"80: tst.b 0x{SHOWN:X}\n"                   # not the title: hidden (once)
        "    beq.s 99f\n"
        f"    clr.b 0x{SHOWN:X}\n"
        f"    move.w #0x{0x8200 + SPRITE:X},(%a4)\n"
        + "    clr.w 2(%a4)\n" * cols +
        "99: rts\n",
        why="the title's Plus (AES)")
    rom.write(LIST, jsr(code), expect=jsr(prev), why="set-up list: the title's Plus (AES)")
