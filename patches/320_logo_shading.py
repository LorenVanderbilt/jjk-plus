NAME = "logo-shading"
DESCRIPTION = "Home console (AES): the Joy Joy Kid title logo shaded - balloon letters (a soft shine, shaded edges)"

# The user (2026-11-03, from mock-ups: style "B", soft gloss + bevel): the logo's flat red / yellow / magenta letters
# get a soft shine just inside the top of each stroke and a darker bottom and right edge - balloon letters.
# The finished logo is picture 80 (14 x 11 tiles, palettes 0xA1-0xA3), drawn by the picture routine (0x8EBA) once
# its palettes are loaded. On the AES the routine now draws a copy of it with shaded tiles instead (the arcade's
# Japanese logo is left as it was). The shades are the palettes' own where they have them (the darker ones, used by
# the letters' edges, and the red's soft red, made brighter); a light yellow and a light magenta are new, in slots freed in these tiles
# (a colour used by a few pixels, drawn with its nearest twin instead), written when the logo is drawn.
# The user (after seeing it): the shading comes in as the star lands, a little before the finished logo. The logo
# builds up from three pictures - 70 (the yellow "Joy", sprites 0x096 on), 71 (the red "Joy", 0x0AA on), 72 ("Kid",
# 0x082 on) - then the star flies in (pictures 73-79, sprites 0x0BE-0x0C1), and after a flash the finished logo.
# On the AES, when the star's sparkle is part way (picture 77 - the user's pick: LANDED): the new colours are
# written and the three letter pictures' tiles are replaced by shaded copies - shaded just as the finished logo is
# where they lie on the screen (the same shade for each of their pixels as the finished logo's there), so they match
# it; the star's pictures from then on are drawn from copies without the freed colours.
FILLS = {(0xA1, 4): "red", (0xA1, 8): "yellow", (0xA2, 8): "yellow", (0xA2, 12): "magenta", (0xA3, 12): "magenta"}
# by palette and letter colour: (the shine, the shade)
SHADES = {0xA1: {"red": (9, 3), "yellow": (1, 7)},
          0xA2: {"yellow": (6, 7), "magenta": (4, 10)},
          0xA3: {"magenta": (2, 10)}}
FREED = {0xA1: {1: 2}, 0xA2: {6: 5}, 0xA3: {2: 15}}   # colour -> its stand-in (0xA3's 2 and 15: one colour)
# light yellow, light magenta, and the red's own soft red (9, only the red letters' - their shine) made a little
# brighter (the user; freeing a colour for it darkened the yellow "Joy"'s soft edges, which use it a lot)
NEW = {(0xA1, 1): 0x7FF9, (0xA2, 6): 0x7FF9, (0xA2, 4): 0x7F8F, (0xA3, 2): 0x7F8F, (0xA1, 9): 0x7F76}
SHINE = 2                       # the shine: this many pixels just inside a stroke's top
EDGE = 2                        # the shade: this many pixels along a stroke's bottom and right
PICTURES = 0x1BB0A              # the picture table (long pointers): columns - 1, rows - 1, then (tile, attr) a column
LOGO = 80
LANDED = 77                     # when the shading comes in: a star picture (it lands at 75, frame 186; 76-79 its
                                # sparkle - 77 at frame 193, the user's pick: a few frames before 79's)
STARS = range(LANDED, 80)           # the star's pictures from then on: drawn without the freed colours
FINISHED_AT = (48, 16)          # the finished logo's place on the screen (sprite 0x082 on)
# the letter pictures: (picture, its first sprite, its place on the screen, art pixels a screen pixel - the yellow
# "Joy" is drawn at half size)
LETTERS = [(70, 0x096, (116, 64), 2), (71, 0x0AA, (48, 64), 1), (72, 0x082, (192, 16), 1)]
PICTURE = 0x8EC0                # lsl.w #2,d0 ; movea.l (a0,d0.w),a0  (d0 = the picture; a0 = the table - the
                                # lea before it is patch 210's hook)
SYSTEM_MODE = 0x10FD82          # BIOS: 0 on the AES


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    looks = {}                                      # the finished logo's shading: screen (x, y) -> (letter, shine / shade / -)

    def shaded(n, like=None):
        """A copy of picture n with its letters shaded (and the freed colours drawn as their stand-ins); like =
        (its place on the screen, art pixels a screen pixel): each letter pixel shaded as the finished logo is
        there (else as worked out here)."""
        pic = rom.u32(PICTURES + 4 * n)
        cols, rows = rom.u16(pic) + 1, rom.u16(pic + 2) + 1
        cells = [[(rom.u16(pic + 4 + 4 * (c * rows + r)), rom.u16(pic + 6 + 4 * (c * rows + r))) for r in range(rows)]
                 for c in range(cols)]
        W, H = 16 * cols, 16 * rows
        img = [[None] * W for _ in range(H)]            # (palette, colour) a pixel (None: see-through)
        for c in range(cols):
            for r in range(rows):
                t, a = cells[c][r]
                for y, row in enumerate(rom.sprite_tile(t)):
                    for x, v in enumerate(row):
                        if v:
                            img[16 * r + y][16 * c + x] = (a >> 8, v)
        letter = lambda x, y: 0 <= x < W and 0 <= y < H and img[y][x] is not None and FILLS.get(img[y][x])

        def run(x, y, dx, dy):                  # how far the same letter colour goes from here (up to 20)
            k, want = 0, letter(x, y)
            while k < 20 and letter(x + dx * (k + 1), y + dy * (k + 1)) == want:
                k += 1
            return k
        out = [row[:] for row in img]
        for y in range(H):
            for x in range(W):
                p = img[y][x]
                if p is None:
                    continue
                pal, v = p
                v = FREED.get(pal, {}).get(v, v)
                name = FILLS.get(p)
                if name:
                    shine, shade = SHADES[pal][name]
                    above, below, right = run(x, y, 0, -1), run(x, y, 0, 1), run(x, y, 1, 0)
                    look = "shade" if below < EDGE or right < EDGE else "shine" if above < SHINE and below > 3 else "-"
                    # (a shade's edge: the screen pixel where the letter's colour stops, below or to the right)
                    end = (x, y + below + 1) if below < EDGE else (x + right + 1, y) if right < EDGE else None
                    if like:
                        (ox, oy), k = like
                        found = looks.get((ox + x // k, oy + y // k))
                        if found and found[0] == name:
                            # the finished logo's look - but not a shade whose edge isn't one here: there the
                            # finished logo's letter stops at a drop shadow the build-up hasn't, and here it goes on
                            if found[1] != "shade" or letter((found[2][0] - ox) * k, (found[2][1] - oy) * k) != name:
                                look = found[1]
                    elif n == LOGO:
                        at = lambda px, py: (FINISHED_AT[0] + px, FINISHED_AT[1] + py)
                        looks[at(x, y)] = (name, look, end and at(*end))
                    v = shine if look == "shine" else shade if look == "shade" else v
                out[y][x] = (pal, v)
        words = [rom.u16(pic), rom.u16(pic + 2)]        # the new tiles (a tile unchanged keeps its number)
        for c in range(cols):
            for r in range(rows):
                t, a = cells[c][r]
                px = [[(out[16 * r + y][16 * c + x] or (0, 0))[1] for x in range(16)] for y in range(16)]
                if px != rom.sprite_tile(t):
                    t = rom.add_sprite_tile(px, why="the title logo, shaded", share=True)
                words += [t, a]
        return rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n",
                              why="the title logo, shaded: picture %d's copy" % n), cols, rows

    copy80, cols, rows = shaded(LOGO)
    assert (cols, rows) == (14, 11), "picture %d: %d x %d" % (LOGO, cols, rows)
    stars = [(n, shaded(n)[0]) for n in STARS]
    colours = "".join(f"    move.w #0x{w:X},0x{0x400000 + pal * 32 + 2 * i:X}\n" for (pal, i), w in NEW.items())
    redraw = ""                                      # the letter pictures' tiles: their shaded copies
    for k, (n, sprite, at, scale) in enumerate(LETTERS):
        copy, cols, rows = shaded(n, like=(at, scale))
        redraw += (f"    lea 0x{copy + 4:X},%a2\n"
                   f"    move.w #0x{sprite * 64:X},%d2\n"
                   f"    moveq #{cols - 1},%d3\n"
                   f"1{k}: move.w %d2,(%a1)\n"
                   f"    moveq #{rows - 1},%d0\n"
                   f"2{k}: move.w (%a2)+,2(%a1)\n"
                   "    move.w (%a2)+,2(%a1)\n"
                   f"    dbra %d0,2{k}b\n"
                   "    add.w #64,%d2\n"
                   f"    dbra %d3,1{k}b\n")

    code = rom.place_code(
        "    lsl.w #2,%d0\n"                       # (as it was)
        "    movea.l (%a0,%d0.w),%a0\n"
        f"    tst.b 0x{SYSTEM_MODE:X}\n"
        "    bne.w 9f\n"
        f"    cmp.w #{4 * LOGO},%d0\n"              # the AES: the finished logo - the shaded copy, its colours
        "    bne.w 50f\n"
        f"    lea 0x{copy80:X},%a0\n" + colours +
        "    rts\n"
        "50:\n" + "".join(                        # the star's pictures: their copies (75, landed: and more)
            f"    cmp.w #{4 * n},%d0\n"
            f"    bne.s 5{k + 1}f\n"
            f"    lea 0x{copy:X},%a0\n"
            + ("    bra.w 6f\n" if n == LANDED else "    rts\n") + f"5{k + 1}:\n" for k, (n, copy) in enumerate(stars)) +
        "    rts\n"
        "6:\n" + colours +                        # the star landed (75): the colours, the letters shaded
        "    movem.l %d0/%d2-%d3/%a1-%a2,-(%sp)\n"
        "    lea 0x3C0000,%a1\n"
        "    move.w #1,4(%a1)\n" + redraw +
        "    movem.l (%sp)+,%d0/%d2-%d3/%a1-%a2\n"
        "9:  rts\n",
        why="the picture routine: the title logo shaded (AES)")
    rom.write(PICTURE, jsr(code), expect=bytes.fromhex("E54820700000"), why="the picture routine: the shaded logo (AES)")
