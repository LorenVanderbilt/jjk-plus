NAME = "ending-art"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the ending's pictures widened to fill the 136 px well"

# The user (2026-11-27) painted the ending's scene pictures 20 px wider each side (art/ending/*.png, exported by
# tools/export_ending.py: 136 px, the original in the middle at x 20-115) - the 1 PLAYER PLUS well is 136 px between
# the panels (x 92-227), the pictures 96 (6 sprites at x 112). In the ending (patch 530's VIEW: 26 through the ending
# and its name entry), 1 PLAYER PLUS only:
#  * each picture is drawn 9 sprites wide at x 96 instead (the original's squares stay on the same 16 px grid, so a
#    square the user didn't change keeps its own tile - the desert's walking kids keep their animation): the doorway,
#    the sky, the tall sky and the desert on sprites 0x001-0x009 (the game's 0x002-0x007, one more in front and two
#    after - 0x008-0x009 are unused there), the hills on 0x166-0x16E (patch 210's place for the game's 0x141);
#  * the 4 px left over at x 92-95 is one more sprite at x 80 (only its last 4 px drawn), kept at its picture's
#    height and place every frame (sprites the ending never shows; under the credits' black as the picture is) - the
#    sprite after each is hidden meanwhile (0x018-0x019 were still glued on from a god's scene);
#  * the game's set-up list entries for those chains are widened and moved, and its scroll of the tall pictures
#    (0x1556: P1's 3 slots, "first - 1" 1 = sprite 0x002) moves sprite 0x001 instead;
#  * the fade's cover at the sides (fix columns 11, 27, 28) follows the middle's, as in the gods' scenes (patch 430);
#  * after the ending, the extra sprites are put away.
#  * the lifting tower is the user's taller redraw (see TOWER below).
# The colours: art/ending/palettes.txt (the palettes the art was exported with); each 16 px square is read back by the
# exact colour (else the nearest) of its row's palette. The dust cloud: see DUST_EXTRA.
PICTURES = [   # (file, the game's picture, its first sprite's tiles in VRAM as the game draws it, our first sprite, sliver)
    ("doorway", 104, 0x0080, 0x001, 0x017),
    ("sky", 105, 0x0080, 0x001, 0x017),
    ("sky_tall", 122, 0x0080, 0x001, 0x017),
    ("desert", 69, 0x0080, 0x001, 0x017),
    ("hills", 120, 0x5040, 0x166, 0x16F),     # (patch 210 moves the game's 0x141 to 0x166 after this hook)
] + [("dust_%d" % (i + 1), 111 + i, 0x0C80, 0x031, 0x03A) for i in range(9)]   # the dust cloud's 9 frames
# The lifting tower (picture 110: 6 x 17, an object on 0x01A-0x01F rising out of the hills): the user's redraw
# (art/tower_exterior/pieces/ending_lifting.png, 80 x 300 - the original's x 8-87, and 37 px more on top) drawn 19
# rows tall, placed 32 px higher (the object's SCB3 written again after the game's).
TOWER, TOWER_VRAM, TOWER_SPRITE = 110, 0x0680, 0x01A
TOWER_ART = "art/tower_exterior/pieces/ending_lifting.png"
TOWER_AT = (-8, 39)             # the original picture's (0, 0) in that PNG
TOWER_ROWS, TOWER_EXTRA = 19, 2
TOWER_PALETTE = 0xB5
TOWER_PLACE = 0x154E            # jsr <an earlier patch's> (an object's SCB3: (a4) set, 4(a5) the value)
SIDE = 20                      # px the art adds each side
WIDE_X, SLIVER_X = 96, 80       # the 9 sprites' x (the original's grid), the sliver's (its last 4 px at 92-95)
COLUMNS = 9                     # art x 4-147 (the last 12 px see-through)
CHAINS = [(0x0001, 0x001, 0x017), (0x0165, 0x166, 0x16F),   # (the list's "first - 1" for it, its head, its sliver)
          (0x0031, 0x031, 0x03A)]                            # (the dust cloud)
ENDING = 26
VIEW = 0x10CC09                 # patch 530's: 26 through the ending and the name entry after it
P1_SUB = 0x10066C
PLUS = 0x10C036
SYSTEM_MODE = 0x10FD82
ON = 0x10CE06                   # spare RAM (past patch 550's 0x10CE00; shelved 560 had 0x10CE02-04): 1 while widened
SETUP_LIST = 0x100100
# The fade into the ending (the fix layer's dither tiles 0x400-0x407 over columns 12-26): patch 430 copies it to
# column 27 and halves of it to 11 and 28 (x 92-95, 216-227) - but only in a god's scene, so its black stayed over the
# right 12 px of the ending's pictures. Kept in step here through the ending as 430 does (its half tiles).
FADE_COLUMN, HALF_LEFT, HALF_RIGHT = 26, 11, 28
FADE_TILES = (0x400, 0x407)
SCROLL = 0x1560                 # move.w 86(a6),d0 ; addi.w #0x8201,d0 (the tall pictures' scroll: a slot's sprite)
P1_AREA = 0x100600
PICTURE = 0x8EBA                # jmp <an earlier patch's> (d0 = the picture, d1 = its first sprite's tiles in VRAM)
DRAW = 0x8EC0                   # (a0 = a table: d0 the picture in it)
PICTURES_TABLE = 0x1BB0A
LIST = 0x136A
# The desert's bottom strip (step 4): the user's art below the desert's last row, on sprites the ending never uses
BOTTOM_ART = "desert_bottom.png"   # 136 x 16 (only its top 8 px show: the screen ends there)
BOTTOM_SPRITE = 0x14E           # 9 + the sliver: 0x14E-0x157 (0x141-0x159 never set from the desert to the title)
BOTTOM_FIELDS = (257, 495)      # the desert's y field while the strip is on screen (its scroll: 496 up to 280)
DESERT = 0x10CE07               # spare RAM: 1 while the desert is the picture up
BOTTOM_ON = 0x10CE08            # 1 while the strip is shown
# The dust cloud (pictures 111-119, 6 x 4 on 0x032-0x037 at x 112, drawn at VRAM 0xC80 and placed once by a set-up
# list entry, "first - 1" 0x031): the user's widened frames (art/ending/dust_1-9.png) drawn on 0x031-0x039 and the
# sliver 0x03A like the other pictures (PICTURES, CHAINS); 0x031 and 0x038-0x039 put away after the ending too.
DUST_EXTRA = (0x031, 0x038, 0x039)


def apply(rom):
    import os
    from png_tiles import read_rgba, neo_to_rgb
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    art = os.path.join(root, "art", "ending")
    palettes = {}
    for line in open(os.path.join(art, "palettes.txt")):
        if line.startswith("#") or not line.strip():
            continue
        w = line.split()
        palettes[(w[0], int(w[1], 16))] = [neo_to_rgb(int(v, 16)) for v in w[2:]]

    tables = []                 # (main 9 columns, sliver 1 column): lists of (tile, attr) per column, rows each
    report = []
    for name, number, _, _, _ in PICTURES:
        p = rom.u32(PICTURES_TABLE + 4 * number)
        cols, rows = rom.u16(p) + 1, rom.u16(p + 2) + 1
        orig = {(c, r): (rom.u16(p + 4 + 4 * (c * rows + r)), rom.u16(p + 6 + 4 * (c * rows + r)))
                for c in range(cols) for r in range(rows)}
        img = read_rgba(os.path.join(art, name + ".png"))
        assert len(img) == 16 * rows and len(img[0]) == 16 * cols + 2 * SIDE, name
        pname = name.split("_")[0] if name.startswith("dust_") else name    # (the dust's frames: one palette)
        common = max({at >> 8 for t, at in orig.values()}, key=lambda n: sum(1 for t, at in orig.values() if at >> 8 == n and n))
        row_pal = [next((at >> 8 for (c, rr), (t, at) in sorted(orig.items()) if rr == r and at >> 8), common)
                   for r in range(rows)]

        def pixel(x, y):        # the art's pixel, x in the 136 px picture (outside: see-through)
            if 0 <= x < len(img[0]):
                return img[y][x]
            return ((0, 0, 0), 0)

        kept = new = near = 0

        def square(x0, r):      # (tile, attr) for the art's 16 px square at x x0, row r
            nonlocal kept, new, near
            c = (x0 - SIDE) // 16
            px = [[pixel(x0 + x, 16 * r + y) for x in range(16)] for y in range(16)]
            if (x0 - SIDE) % 16 == 0 and (c, r) in orig:
                t, at = orig[(c, r)]
                pal = palettes.get((pname, at >> 8))
                if pal:
                    src = rom.sprite_tile(t | (at >> 4 & 15) << 16)
                    v = lambda x, y: src[15 - y if at & 2 else y][15 - x if at & 1 else x]
                    same = all((v(x, y) == 0) == (px[y][x][1] == 0) and (v(x, y) == 0 or pal[v(x, y)] == px[y][x][0])
                               for y in range(16) for x in range(16))
                    if same:
                        kept += 1
                        return t, at
                elif not any(a for row in px for _, a in row):
                    kept += 1
                    return t, at
            if not any(a for row in px for _, a in row):
                return 0x0080, 0x0000                    # see-through (the game's blank tile)
            pal_n = row_pal[r]
            pal = palettes[(pname, pal_n)]
            out = []
            for row in px:
                line = []
                for rgb, a in row:
                    if not a:
                        line.append(0)
                        continue
                    hits = [i for i in range(1, 16) if pal[i] == rgb]
                    if hits:
                        line.append(hits[0])
                    else:
                        near += 1
                        line.append(min(range(1, 16), key=lambda i: sum((rgb[k] - pal[i][k]) ** 2 for k in range(3))))
                out.append(line)
            new += 1
            t = rom.add_sprite_tile(out, why="1P Plus ending: %s, widened" % name, share=True)
            return t & 0xFFFF, pal_n << 8 | (t >> 16 & 15) << 4

        main = [[square(SIDE - 16 + 16 * k, r) for r in range(rows)] for k in range(COLUMNS)]
        sliver = [[square(SIDE - 32, r) for r in range(rows)]]        # art x -12..3
        tables.append((rows, main, sliver))
        report.append("%s: %d kept, %d new%s" % (name, kept, new, ", %d px by the nearest colour" % near if near else ""))

    # the lifting tower (picture 110, 6 x 17): the user's taller one - 2 rows more on top (its art 37 px taller), the
    # same squares below where unchanged
    p = rom.u32(PICTURES_TABLE + 4 * TOWER)
    cols, rows = rom.u16(p) + 1, rom.u16(p + 2) + 1
    assert (cols, rows) == (6, TOWER_ROWS - TOWER_EXTRA)
    orig = {(c, r): (rom.u16(p + 4 + 4 * (c * rows + r)), rom.u16(p + 6 + 4 * (c * rows + r)))
            for c in range(cols) for r in range(rows)}
    img = read_rgba(os.path.join(root, TOWER_ART))
    ox, oy = TOWER_AT
    pal = palettes[("tower", TOWER_PALETTE)]
    kept = new = near = 0

    def tower_pixel(x, y):      # x, y in our picture (its top TOWER_EXTRA rows above the original's)
        u, v = x + ox, y - 16 * TOWER_EXTRA + oy
        if 0 <= v < len(img) and 0 <= u < len(img[0]):
            return img[v][u]
        return ((0, 0, 0), 0)

    columns = []
    for c in range(cols):
        col = []
        for r in range(TOWER_ROWS):
            px = [[tower_pixel(16 * c + x, 16 * r + y) for x in range(16)] for y in range(16)]
            o = orig.get((c, r - TOWER_EXTRA))
            if o:
                t, at = o
                src = rom.sprite_tile(t | (at >> 4 & 15) << 16)
                vv = lambda x, y: src[15 - y if at & 2 else y][15 - x if at & 1 else x]
                if all((vv(x, y) == 0) == (px[y][x][1] == 0) and (vv(x, y) == 0 or pal[vv(x, y)] == px[y][x][0])
                       for y in range(16) for x in range(16)):
                    kept += 1
                    col.append((t, at))
                    continue
            if not any(a for row in px for _, a in row):
                col.append((0x0080, 0x0000))
                continue
            out = []
            for row in px:
                line = []
                for rgb, a in row:
                    hits = [i for i in range(1, 16) if pal[i] == rgb] if a else [0]
                    if not hits:
                        near += 1
                        hits = [min(range(1, 16), key=lambda i: sum((rgb[k] - pal[i][k]) ** 2 for k in range(3)))]
                    line.append(hits[0])
                out.append(line)
            new += 1
            t = rom.add_sprite_tile(out, why="1P Plus ending: the lifting tower", share=True)
            col.append((t & 0xFFFF, TOWER_PALETTE << 8 | (t >> 16 & 15) << 4))
        columns.append(col)
    report.append("tower: %d kept, %d new%s" % (kept, new, ", %d px by the nearest colour" % near if near else ""))
    rom.log.append("  ending art: " + "; ".join(report))

    # 1. the pictures: drawn 9 wide on our sprites, and their slivers
    def table(cols):
        rows = len(cols[0])
        return ", ".join("0x%04X" % v for v in [len(cols) - 1, rows - 1] + [w for col in cols for ta in col for w in ta])
    hook = f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    tst.b 0x{PLUS:X}
    beq.w 99f
    cmp.b #{ENDING},0x{P1_SUB:X}
    bne.w 99f
""" + "".join(f"""
    cmp.w #{number},%d0
    bne.s 1{i}f
    cmp.w #0x{vram:X},%d1
    bne.s 1{i}f
    move.w #0x{first * 64:X},%d1
    moveq #{2 * i},%d0
    lea pictures,%a0
    jsr 0x{DRAW:X}
    move.w #0x{sliver * 64:X},%d1
    moveq #{2 * i + 1},%d0
    lea pictures,%a0
    jmp 0x{DRAW:X}
1{i}:""" for i, (_, number, vram, first, sliver) in enumerate(PICTURES))
    assert rom.u16(PICTURE) == 0x4EF9
    old = rom.u32(PICTURE + 2)
    data = "".join(f"main{i}: .word {table(main)}\nslv{i}: .word {table(sliver)}\n"
                   for i, (_, main, sliver) in enumerate(tables))
    data += f"tower: .word {table(columns)}\n"
    code = rom.place_code(hook + f"""
    cmp.w #{TOWER},%d0
    bne.s 99f
    cmp.w #0x{TOWER_VRAM:X},%d1
    bne.s 99f
    moveq #{2 * len(PICTURES)},%d0
    lea pictures,%a0
    jmp 0x{DRAW:X}
99: jmp 0x{old:X}
    .even
pictures: .long {", ".join(f"main{i}, slv{i}" for i in range(len(PICTURES)))}, tower
""" + data, why="1P Plus ending: the scene pictures 9 sprites wide (the user's widened art), the taller tower")

    # 1b. the tower's place (an object: 0x154E writes its SCB3 from its record): 2 rows higher, 2 rows taller
    assert rom.u16(TOWER_PLACE) == 0x4EB9
    old_place = rom.u32(TOWER_PLACE + 2)
    place = rom.place_code(f"""
    jsr 0x{old_place:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    tst.b 0x{PLUS:X}
    beq.s 9f
    cmp.b #{ENDING},0x{P1_SUB:X}
    bne.s 9f
    cmp.w #0x{TOWER_SPRITE - 1:X},(%a5)
    bne.s 9f
    move.l %d0,-(%sp)
    move.w 4(%a5),%d0
    and.w #63,%d0
    cmp.w #{TOWER_ROWS - TOWER_EXTRA},%d0
    bne.s 8f
    move.w 4(%a5),%d0
    add.w #0x{(16 * TOWER_EXTRA) << 7:X},%d0
    and.w #0xFFC0,%d0
    or.w #{TOWER_ROWS},%d0
    move.w #0x{0x8200 + TOWER_SPRITE:X},(%a4)
    move.w %d0,2(%a4)
8:  move.l (%sp)+,%d0
9:  rts
""", why="1P Plus ending: the lifting tower 2 rows taller")
    rom.write(TOWER_PLACE, bytes.fromhex("4EB9") + place.to_bytes(4, "big"),
              expect=bytes.fromhex("4EB9") + old_place.to_bytes(4, "big"), why="objects' SCB3: the ending's tower (1P Plus)")
    jmp = lambda a: bytes.fromhex("4EF9") + a.to_bytes(4, "big")
    rom.write(PICTURE, jmp(code), expect=jmp(old), why="pictures: the ending's widened scenes (1P Plus)")

    # 2. the tall pictures' scroll: sprite 0x002's slot moves 0x001 (in the ending, 1P Plus)
    scroll = rom.place_code(f"""
    move.w 86(%a6),%d0
    add.w #0x8201,%d0
    cmp.w #0x8202,%d0
    bne.s 9f
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    tst.b 0x{PLUS:X}
    beq.s 9f
    cmp.b #{ENDING},0x{VIEW:X}
    bne.s 9f
    cmp.l #0x{P1_AREA:X},%a6
    bne.s 9f
    move.w #0x8201,%d0
9:  rts
""", why="1P Plus ending: the tall pictures' scroll moves the widened chain")
    rom.write(SCROLL, bytes.fromhex("4EB9") + scroll.to_bytes(4, "big") + bytes.fromhex("4E71"),
              expect=bytes.fromhex("302E005606408201"), why="the scroll slots' sprite: the widened chain (1P Plus ending)")

    REGS = ["%d3", "%d4", "%d5"]      # (each chain's SCB3 from its list entry this frame, else -1)
    # 3. the set-up list (vblank, after the others): the chains widened and moved, the slivers kept with them
    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    put = lambda a, v: held(f"    move.w #0x{a:X},(%a1)\n    move.w {v},2(%a1)\n")
    get = lambda a: held(f"    move.w #0x{a:X},(%a1)\n    nop\n    nop\n    move.w 2(%a1),%d1\n")
    scan = "".join(f"""
    cmp.w #0x{key:X},(%a0)
    bne.w 2{i}f
    {f"move.w #0x{head - 1:X},(%a0)" if head != key + 1 else "nop"}
    cmp.w #5,4(%a0)
    bne.s 3{i}f
    move.w #{COLUMNS - 1},4(%a0)
    move.w #0x{(WIDE_X & 511) << 7:X},6(%a0)
3{i}: move.w 8(%a0),{REGS[i]}
    bra.w 15f
2{i}:""" for i, (key, head, _) in enumerate(CHAINS))
    slivers = "".join(f"""
    move.w {REGS[i]},%d1
    cmp.w #-1,%d1
    bne.s 4{i}f
""" + get(0x8200 + head) + f"""
4{i}:""" + put(0x8200 + sliver, "%d1") + put(0x8000 + sliver, "#0x0FFF") + put(0x8400 + sliver,
                                                                         f"#0x{(SLIVER_X & 511) << 7:X}")
                      + put(0x8200 + sliver + 1, "#0")    # (the sprite after it: its own, hidden - else it, and
                                                          # what's glued to it from earlier scenes, follows the sliver)
                      for i, (_, head, sliver) in enumerate(CHAINS))
    # the dust: the game hides it by its own first sprite 0x032 (SCB3 written straight, no list entry) - then our head
    # 0x031 (0x032 no longer glued on behind it) is hidden too
    dust_check = f"""
    cmp.w #-1,{REGS[2]}
    bne.w 70f
""" + get(0x8200 + DUST_EXTRA[0] + 1) + f"""
    btst #6,%d1
    bne.w 70f
""" + put(0x8200 + DUST_EXTRA[0], "#0") + """
70:"""
    # patch 430's half tiles of the fade's cover (columns 11 and 28: lea halfl,a0 / lea halfr,a0 after these)
    pattern = bytes.fromhex("0242F000" "3602" "41FA")
    hits = [a for a in range(0x30600, len(rom.data) - 16, 2) if rom.data[a:a + len(pattern)] == pattern]
    assert len(hits) == 2, "patches 430 / 450's fade cover copies: %d found" % len(hits)
    at = hits[0] + 6                   # (430's - placed first; 450's copy has the same tiles' pattern)
    halfl = at + 2 + int.from_bytes(rom.data[at + 2:at + 4], "big", signed=True)
    assert rom.data[at + 4:at + 8] == bytes.fromhex("84701000") and rom.u16(at + 8) == 0x41FA
    halfr = at + 10 + int.from_bytes(rom.data[at + 10:at + 12], "big", signed=True)
    hide = (put(0x8201, "#0") + put(0x8202, "#0") + "".join(put(0x8200 + s, "#0") for s in DUST_EXTRA)
            + "".join(put(0x8200 + sliver, "#0") for _, _, sliver in CHAINS))
    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    movem.l %d0-%d1/%d3-%d6/%a0-%a1,-(%sp)
    lea 0x3C0000,%a1
    tst.b 0x{PLUS:X}
    beq.w 50f
    cmp.b #{ENDING},0x{VIEW:X}
    bne.w 50f
    move.b #1,0x{ON:X}
    moveq #-1,%d3
    moveq #-1,%d4
    moveq #-1,%d5
    lea 0x{SETUP_LIST:X},%a0
    move.w (%a0)+,%d0
    beq.w 13f
11:""" + scan + f"""
15: lea 10(%a0),%a0
    sub.w #10,%d0
    bhi.w 11b
13:""" + dust_check + slivers + f"""
    move.w #0x{0x7000 + FADE_COLUMN * 32:X},%d5   | the fade's cover: columns 27 / 11, 28 follow 26 (as patch 430's)
    moveq #31,%d4
60: move.w %d5,(%a1)
    nop
    nop
    move.w 2(%a1),%d0
    move.w %d0,%d1
    and.w #0x0FFF,%d1
    cmp.w #0x{FADE_TILES[0]:X},%d1
    blo.w 61f
    cmp.w #0x{FADE_TILES[1]:X},%d1
    bhi.w 61f
    sub.w #0x{FADE_TILES[0]:X},%d1
    add.w %d1,%d1
    move.w %d5,%d6
    add.w #32,%d6
    move.w %d6,(%a1)
    move.w %d0,2(%a1)
    and.w #0xF000,%d0
    move.w %d0,%d3
    lea 0x{halfl:X},%a0
    or.w (%a0,%d1.w),%d0
    lea 0x{halfr:X},%a0
    or.w (%a0,%d1.w),%d3
    sub.w #{(FADE_COLUMN + 1 - HALF_LEFT) * 32},%d6   | (d6: column 27's)
    move.w %d6,(%a1)
    move.w %d0,2(%a1)
    add.w #{(HALF_RIGHT - HALF_LEFT) * 32},%d6
    move.w %d6,(%a1)
    move.w %d3,2(%a1)
61: addq.w #1,%d5
    dbf %d4,60b
    bra.w 90f
50: tst.b 0x{ON:X}                     | (after the ending: the extra sprites put away, once)
    beq.w 90f
    clr.b 0x{ON:X}
""" + hide + f"""
90: movem.l (%sp)+,%d0-%d1/%d3-%d6/%a0-%a1
99: rts
""", why="1P Plus ending: the widened chains (the set-up list) and their slivers")
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: the ending's widened pictures (1P Plus)")


    # 4. the desert's bottom strip (art/ending/desert_bottom.png, 136 x 16 - the user, 2026-11-28: the desert, 32 rows
    # = 512 px, a sprite's most, ends scrolled up at field 280: its last row at screen y 215, and the 8 lines below
    # showed its own top again - the night sky's dark blue). The strip is drawn under it on spare sprites, 9 wide + a
    # sliver as the picture, only once the scroll is past the start (its top at y 0, field 496, is the real top).
    path = os.path.join(art, BOTTOM_ART)
    if os.path.exists(path):
        bottom_strip(rom, path, read_rgba, palettes, put, get, jmp, jsr)


def bottom_strip(rom, path, read_rgba, palettes, put, get, jmp, jsr):
    img = read_rgba(path)
    assert len(img) == 16 and len(img[0]) == 16 * 6 + 2 * SIDE, "desert_bottom.png: 136 x 16"
    pals = [(n, pal) for (nm, n), pal in sorted(palettes.items()) if nm == "desert"]
    strip_new = strip_near = 0

    def strip_square(x0):       # (tile, attr) for the strip's 16 px square at art x x0 (the desert palette that fits it best)
        nonlocal strip_new, strip_near
        px = [[img[y][x0 + x] if 0 <= x0 + x < len(img[0]) else ((0, 0, 0), 0) for x in range(16)] for y in range(16)]
        if not any(a for row in px for _, a in row):
            return 0x0080, 0x0000
        n, pal = max(pals, key=lambda np: sum(1 for row in px for rgb, a in row if a and rgb in np[1][1:]))
        out = []
        for row in px:
            line = []
            for rgb, a in row:
                hits = [i for i in range(1, 16) if pal[i] == rgb] if a else [0]
                if not hits:
                    strip_near += 1
                    hits = [min(range(1, 16), key=lambda i: sum((rgb[k] - pal[i][k]) ** 2 for k in range(3)))]
                line.append(hits[0])
            out.append(line)
        strip_new += 1
        t = rom.add_sprite_tile(out, why="1P Plus ending: the desert's bottom strip", share=True)
        return t & 0xFFFF, n << 8 | (t >> 16 & 15) << 4
    squares = [strip_square(SIDE - 16 + 16 * k) for k in range(COLUMNS)] + [strip_square(SIDE - 32)]
    rom.log.append("  ending art: desert's bottom strip: %d squares%s"
                   % (strip_new, ", %d px by the nearest colour" % strip_near if strip_near else ""))

    first, sliver = BOTTOM_SPRITE, BOTTOM_SPRITE + COLUMNS
    tiles = "".join(put((first + k) * 64, f"#0x{t:X}") + put((first + k) * 64 + 1, f"#0x{at:X}")
                    + put(0x8000 + first + k, "#0x0FFF") for k, (t, at) in enumerate(squares))
    show = tiles + "".join(put(0x8200 + first + k, "#0x40") for k in range(1, COLUMNS)) + f"""
    move.w %d1,%d0
    and.w #0xFF80,%d0
    or.w #1,%d0
""" + put(0x8200 + first, "%d0") + put(0x8400 + first, f"#0x{(WIDE_X & 511) << 7:X}") \
        + put(0x8200 + sliver, "%d0") + put(0x8400 + sliver, f"#0x{(SLIVER_X & 511) << 7:X}") \
        + put(0x8200 + sliver + 1, "#0")
    hide_strip = "".join(put(0x8200 + first + k, "#0") for k in range(COLUMNS + 1))

    # which picture is up: the desert (69 at VRAM 0x80) or another at 0x80
    old_pic = rom.u32(PICTURE + 2)
    pic = rom.place_code(f"""
    cmp.w #0x0080,%d1
    bne.s 9f
    clr.b 0x{DESERT:X}
    cmp.w #69,%d0
    bne.s 9f
    move.b #1,0x{DESERT:X}
9:  jmp 0x{old_pic:X}
""", why="1P Plus ending: is the desert up (its bottom strip)")
    rom.write(PICTURE, jmp(pic), expect=jmp(old_pic), why="pictures: the desert noted (1P Plus ending)")

    prev_list = rom.u32(LIST + 2)
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    movem.l %d0-%d1/%a1,-(%sp)
    lea 0x3C0000,%a1
    tst.b 0x{PLUS:X}
    beq.w 50f
    cmp.b #{ENDING},0x{VIEW:X}
    bne.w 50f
    tst.b 0x{DESERT:X}
    beq.w 50f
""" + get(0x8201) + f"""
    move.w %d1,%d0
    lsr.w #7,%d0
    cmp.w #{BOTTOM_FIELDS[0]},%d0
    blo.w 50f
    cmp.w #{BOTTOM_FIELDS[1]},%d0
    bhi.w 50f
""" + show + f"""
    move.b #1,0x{BOTTOM_ON:X}
    bra.w 90f
50: tst.b 0x{BOTTOM_ON:X}
    beq.w 90f
    clr.b 0x{BOTTOM_ON:X}
""" + hide_strip + f"""
90: movem.l (%sp)+,%d0-%d1/%a1
99: rts
""", why="1P Plus ending: the desert's bottom strip")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: the desert's bottom strip (1P Plus ending)")

