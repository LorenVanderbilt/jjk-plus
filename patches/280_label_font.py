NAME = "label-font"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - NEXT and HOLD in the big font, as SCORE and STAGE"

# The user (2026-11-03): NEXT and HOLD (patch 170's labels, the small white font) in the font of SCORE and STAGE
# (the game's big panel font: fix tiles, rows shaded E E D D C B A top to bottom, a shadow F one pixel down and
# right). It has only the letters the game's panel uses (S C O R E T A G F L); N X H D are drawn here in its style
# (GLYPHS below: # = the letter, its shading and shadow added). 170's label tiles, in its code, are swapped for these.
GLYPHS = {
    "N": ["#.....#", "##....#", "#.#...#", "#..#..#", "#...#.#", "#....##", "#.....#"],
    "X": ["#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#"],
    "H": ["#.....#", "#.....#", "#.....#", "#######", "#.....#", "#.....#", "#.....#"],
    "D": ["######.", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#", "######."],
}
SHADE, SHADOW = [14, 14, 13, 13, 12, 11, 10], 15
BIG = {"E": 0xADB, "T": 0xADC, "O": 0xAD9, "L": 0xAE7}     # the game's own (patch 170's BIG, and its L)
LABELS = 0x162                  # patch 170's label sprites: NEXT (2), HOLD (2)


def apply(rom):
    import importlib.util
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("hud170", os.path.join(here, "170_hud.py"))
    hud = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hud)

    def glyph(ch):
        if ch in BIG:
            return hud.fix_tile(rom, BIG[ch])
        px = [[0] * 8 for _ in range(8)]
        body = {(x, y) for y, row in enumerate(GLYPHS[ch]) for x, c in enumerate(row) if c == "#"}
        for x, y in body:
            px[y][x] = SHADE[y]
        for x, y in body:
            if (x + 1, y + 1) not in body:
                px[y + 1][x + 1] = SHADOW
        return px

    def word_tiles(word):
        px = [[0] * 32 for _ in range(16)]
        for i, ch in enumerate(word):
            for y, row in enumerate(glyph(ch)):
                px[y][8 * i:8 * i + 8] = row
        return [rom.add_sprite_tile([row[h:h + 16] for row in px], why="HUD: the %s label, big font" % word)
                for h in (0, 16)]

    as_bytes = lambda *words: b"".join(w.to_bytes(2, "big") for w in words)
    for k, word in enumerate(("NEXT", "HOLD")):
        old = hud.label_tiles(rom, word)                    # (170's: the same pixels, so the shared ones)
        new = word_tiles(word)
        for half in range(2):
            s = LABELS + 2 * k + half
            # move.w #s*64,(a4) ; move.w #tile,2(a4)  in patch 170's label code
            pattern = bytes.fromhex("38BC") + as_bytes(s * 64) + bytes.fromhex("397C") + as_bytes(old[half]) + \
                bytes.fromhex("0002")
            found = [a for a in range(0x30600, len(rom.data) - len(pattern)) if rom.data[a:a + len(pattern)] == pattern]
            assert len(found) == 1, "patch 170's %s label: %d found" % (word, len(found))
            rom.write(found[0] + 6, as_bytes(new[half]), expect=as_bytes(old[half]),
                      why="HUD: the %s label in the big font (1P Plus)" % word)
