NAME = "best-players-title"
DESCRIPTION = "Home console (AES): the high score screen's BEST PLAYERS title with a tighter gap between the words"

# The user (2026-11-22, mock-up "B"): the gap between BEST and PLAYERS (22 px, the letters 1-2 px apart) closes to
# 12 px; the title keeps its centre. The title is part of the frame's picture (103: 20 x 14 tiles, the high score
# screen), its top two tile rows. On the AES the picture routine draws a copy of it instead, with the two words
# moved and the changed squares as new tiles (the original tiles stay - the arcade's screen is unchanged).
GAP = 12                        # pixels between the words
FRAME = 103                     # the picture (drawn at x 0)
TITLE_ROWS = 2                  # tile rows holding the title
LETTER_ROWS = (13, 29)          # the letters' pixel rows
BETWEEN = (72, 248)             # the words lie between the ornaments (pixel columns)
NAVY = 15                       # palette 0xB9's background colour, painted in the tiles
PICTURES = 0x1BB0A              # the picture table (long pointers): columns - 1, rows - 1, then (tile, attr) a column
PICTURE = 0x8EBA                # jmp <an earlier patch's> (d0 = the picture, d1 = its first sprite's tiles in VRAM)
DRAW = 0x8EC0                   # (a0 = a table: d0 the picture in it)
SYSTEM_MODE = 0x10FD82          # BIOS: 0 on the AES


def apply(rom):
    jmp = lambda a: bytes.fromhex("4EF9") + a.to_bytes(4, "big")
    pic = rom.u32(PICTURES + 4 * FRAME)
    cols, rows = rom.u16(pic) + 1, rom.u16(pic + 2) + 1
    assert (cols, rows) == (20, 14), "picture %d: %d x %d" % (FRAME, cols, rows)
    cell = lambda c, r: pic + 4 + 4 * (c * rows + r)
    W, H = 16 * cols, 16 * TITLE_ROWS
    img = [[(0, 0)] * W for _ in range(H)]          # (palette, colour); colour 0 = see-through
    for c in range(cols):
        for r in range(TITLE_ROWS):
            t, a = rom.u16(cell(c, r)), rom.u16(cell(c, r) + 2)
            assert a & 0xF == 0, "picture %d: flipped / animated tile" % FRAME
            px = rom.sprite_tile(t | (a >> 4 & 0xF) << 16)
            for y in range(16):
                for x in range(16):
                    img[16 * r + y][16 * c + x] = (a >> 8, px[y][x])
    # the words: the inked columns between the ornaments, split at the widest gap
    bg = lambda p: p[1] in (0, NAVY)
    inked = [x for x in range(BETWEEN[0], BETWEEN[1] + 1)
             if any(not bg(img[y][x]) for y in range(LETTER_ROWS[0], LETTER_ROWS[1] + 1))]
    split = max(range(1, len(inked)), key=lambda i: inked[i] - inked[i - 1])
    BEST, PLAYERS = (inked[0], inked[split - 1]), (inked[split], inked[-1])
    for x in range(BETWEEN[0], BETWEEN[1] + 1):          # nothing else in the title rows there but the words
        if not (BEST[0] <= x <= BEST[1] or PLAYERS[0] <= x <= PLAYERS[1]):
            assert all(bg(img[y][x]) for y in range(H)), "something besides the words at x %d" % x
    print("    BEST PLAYERS: words at %s and %s, gap %d -> %d" % (BEST, PLAYERS, PLAYERS[0] - BEST[1] - 1, GAP))
    x_of = lambda sx: sx
    words = [[row[a:b + 1] for row in img] for a, b in (BEST, PLAYERS)]
    for a, b in (BEST, PLAYERS):
        for row in img:
            row[a:b + 1] = [(0xB9, NAVY)] * (b - a + 1)
    width = (BEST[1] - BEST[0] + 1) + GAP + (PLAYERS[1] - PLAYERS[0] + 1)
    left = round((BEST[0] + PLAYERS[1]) / 2 - (width - 1) / 2)
    for word, at in zip(words, (left, left + (BEST[1] - BEST[0] + 1) + GAP)):
        for y, row in enumerate(word):
            for i, p in enumerate(row):
                if not bg(p):
                    img[y][x_of(at) + i] = p
    # the copy: changed squares get new tiles
    words_out = [cols - 1, rows - 1]
    changed = 0
    for c in range(cols):
        for r in range(rows):
            t, a = rom.u16(cell(c, r)), rom.u16(cell(c, r) + 2)
            if r < TITLE_ROWS:
                sq = [img[16 * r + y][16 * c:16 * c + 16] for y in range(16)]
                old = rom.sprite_tile(t | (a >> 4 & 0xF) << 16)
                if [[p[1] for p in row] for row in sq] != old:
                    pals = {p[0] for row in sq for p in row if p[1]}
                    if len(pals) > 1 and {p[0] for row in sq for p in row if not bg(p)} == {0xB9}:
                        sq = [[(0xB9, NAVY) if p[0] != 0xB9 and p[1] == 7 else p for p in row] for row in sq]
                        pals = {0xB9}
                    assert len(pals) <= 1, "a square with two palettes"
                    pal = pals.pop() if pals else a >> 8
                    n = rom.add_sprite_tile([[p[1] for p in row] for row in sq],
                                            why="BEST PLAYERS: the words closer (AES)", share=True)
                    t, a = n & 0xFFFF, pal << 8 | (n >> 16) << 4
                    changed += 1
            words_out += [t, a]
    assert changed, "nothing changed"
    assert rom.u16(PICTURE) == 0x4EF9
    old = rom.u32(PICTURE + 2)
    hook = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    cmp.w #{FRAME},%d0
    bne.w 9f
    moveq #0,%d0
    lea pictures,%a0
    jmp 0x{DRAW:X}
9:  jmp 0x{old:X}
    .even
pictures: .long frame
frame: .word {", ".join("0x%04X" % w for w in words_out)}
""", why="pictures: the high score screen's frame with BEST PLAYERS closer (AES)")
    rom.write(PICTURE, jmp(hook), expect=jmp(old), why="pictures: BEST PLAYERS title spacing (AES)")
