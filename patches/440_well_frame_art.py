NAME = "well-frame-art"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the well frame and the HUD's gold boxes from the user's art"

# The user (2026-11-21): the well's frame and the gold boxes at the sides, to redraw. From art/well_frame/
# (tools/export_well_frame.py writes them), when they're there:
#  * top.png, bottom.png (136 x 16) - the frame's band and ledge; wall_left.png, wall_right.png (8 x 192, y 16-207) -
#    its side columns. Patch 130 builds the frame (136 x 224, 9 sprites x 14 tiles) from the original frame's tiles;
#    the squares that differ get new tiles, written into 130's table of the frame's tiles in place.
#  * panel_right.png (64 x 224) - the tall box on the right (patch 170's, from the score panel picture): new tiles in
#    170's table, and its "already drawn?" check (column 0, row 7) moved to the new tile there.
#  * panel_left.png (64 x 224) - the two boxes on the left: the score panel picture (48), which patch 170 draws on
#    0x00E and the game on its score panel chain (0x13D, between floors). In 1 PLAYER PLUS, in the vblank after the
#    set-up list hooks, wherever that picture is found (its first changed square still the original's) its tiles are
#    swapped for the new ones; 170's own "already drawn?" check (its first tile) follows.
#  * pillar_left.png, pillar_right.png (16 x 224) - the gray pillars at the screen's edges: patch 110 puts the empty P2
#    frame picture's (91) first column alone at the left (0x135) and its last at the right (0x13C). Swapped the same
#    way (in 1 PLAYER PLUS, wherever they're found).
# All of it only in 1 PLAYER PLUS: the MVS game and ORIGINAL GAME keep the original art.
ART = "art/well_frame"
FRAME_PARTS = {"top": (0, 0, 136, 16), "bottom": (0, 208, 136, 16),     # name: x, y, width, height in the frame
               "wall_left": (0, 16, 8, 192), "wall_right": (128, 16, 8, 192)}
PANEL_PALETTE = 0xA0
PANEL_COLOURS = "0000 6322 2433 6544 1765 2976 5CB5 5FE7 6FEC 7FFF 2755 3173 2185 11A5 31B6 7013"
PILLARS = {"pillar_left": (0x135, 0), "pillar_right": (0x13C, 7)}    # name: its sprite, picture 91's column
P2_PICTURE = 91                 # the empty P2 frame (the pillars come from it)
PILLAR_PALETTE = 0x72
PILLAR_COLOURS = "0000 6322 2433 6544 1765 2976 7A98 6CBA 5EEC 7FFF 0000 0000 0000 0000 0000 3013"
LEFT_CHAINS = (0x00E, 0x13D)    # patch 170's copy of the left boxes, the game's score panel chain
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
LIST = 0x136A                   # jsr <patch 430's> (the vblank: the sprite set-up list)

import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from png_tiles import neo_to_rgb, read_indices  # noqa: E402


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "patches", file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


p130 = _load("p130", "130_big_blocks_prototype.py")
p170 = _load("p170", "170_hud.py")
panel_palette = lambda: [neo_to_rgb(int(w, 16)) for w in PANEL_COLOURS.split()]
pillar_palette = lambda: [neo_to_rgb(int(w, 16)) for w in PILLAR_COLOURS.split()]
key = lambda px: bytes(v for row in px for v in row)
square = lambda pic, c, r: [row[16 * c:16 * c + 16] for row in pic[16 * r:16 * r + 16]]


def art(name, w, h, pal):
    path = os.path.join(ROOT, ART, name + ".png")
    if not os.path.exists(path):
        return None
    px = read_indices(path, pal)
    assert len(px) == h and all(len(line) == w for line in px), "%s: should be %d x %d" % (path, w, h)
    return px


def left_panel(rom):
    """The score panel picture (48) as pixels (64 x 224) and its tiles [column][row]."""
    a = rom.u32(p170.PICTURES + 4 * p170.PANEL_PICTURE)
    rows = rom.u16(a + 2) + 1
    tiles = [[rom.u16(a + 4 + 4 * (c * rows + r)) for r in range(rows)] for c in range(4)]
    px = [[0] * 64 for _ in range(16 * rows)]
    for c in range(4):
        for r in range(rows):
            for y, line in enumerate(rom.sprite_tile(tiles[c][r])):
                px[16 * r + y][16 * c:16 * c + 16] = line
    return px, tiles


def picture(rom, n):
    """One of the game's pictures (columns - 1, rows - 1, then (tile, attributes) a column) as colour indices, and its
    tiles [column][row]."""
    a = rom.u32(p170.PICTURES + 4 * n)
    cols, rows = rom.u16(a) + 1, rom.u16(a + 2) + 1
    tiles = [[rom.u16(a + 4 + 4 * (c * rows + r)) for r in range(rows)] for c in range(cols)]
    px = [[0] * (16 * cols) for _ in range(16 * rows)]
    for c in range(cols):
        for r in range(rows):
            for y, line in enumerate(rom.sprite_tile(tiles[c][r])):
                px[16 * r + y][16 * c:16 * c + 16] = line
    return px, tiles


def find_table(rom, words, what):
    table = b"".join(w.to_bytes(2, "big") for w in words)
    at = rom.data.find(table, 0x30600)
    assert at > 0 and rom.data.find(table, at + 2) < 0, what
    return at


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    shared = rom.__dict__.get("shared_tiles", {})

    # the frame: 130's table of its 9 x 14 tiles (shared: the same pixels give the same number)
    f = p130.frame_pixels(rom)
    frame_sq = lambda pic, k, r: [[(pic[16 * r + y][16 * k + x] if 16 * k + x < 136 else 0) for x in range(16)]
                                  for y in range(16)]
    tile_of = lambda px: shared[key(px)] if any(any(line) for line in px) else 0x80
    old = [tile_of(frame_sq(f, k, r)) for k in range(9) for r in range(14)]
    at = find_table(rom, old, "patch 130's frame tile table")
    new = [list(line) for line in f]
    for name, (x0, y0, w, h) in FRAME_PARTS.items():
        px = art(name, w, h, p130.wall_palette(0))
        for y in range(h if px else 0):
            new[y0 + y][x0:x0 + w] = px[y]
    for k in range(9):
        for r in range(14):
            sq = frame_sq(new, k, r)
            if sq != frame_sq(f, k, r):
                n = rom.add_sprite_tile(sq, why="well frame: the user's art", share=True) \
                    if any(any(line) for line in sq) else 0x80
                i = k * 14 + r
                rom.write(at + 2 * i, n.to_bytes(2, "big"), expect=old[i].to_bytes(2, "big"),
                          why="well frame: tile %d, row %d (the user's art)" % (k, r))

    # the right-hand tall box: 170's table of (tile, attributes) words, 4 columns x 14 rows
    px, pal, original = p170.tall_frame(rom)
    known = {}
    for column in original:
        for t in column:
            known.setdefault(key(rom.sprite_tile(t)), t)
    words = []
    for c in range(4):
        for r in range(14):
            sq = square(px, c, r)
            words += [known.get(key(sq)) or shared[key(sq)], pal << 8]
    right = art("panel_right", 64, 224, panel_palette())
    if right:
        at = find_table(rom, words, "patch 170's tall box table")
        check = 2 * 7                                    # (column 0, row 7: 170's "already drawn?" tile)
        for c in range(4):
            for r in range(14):
                sq = square(right, c, r)
                if sq != square(px, c, r):
                    n = rom.add_sprite_tile(sq, why="HUD's tall box: the user's art", share=True)
                    i = 2 * (c * 14 + r)
                    rom.write(at + 2 * i, (n & 0xFFFF).to_bytes(2, "big"), expect=words[i].to_bytes(2, "big"),
                              why="HUD's tall box: column %d, row %d (the user's art)" % (c, r))
                    rom.write(at + 2 * i + 2, (pal << 8 | (n >> 16) << 4).to_bytes(2, "big"),
                              expect=words[i + 1].to_bytes(2, "big"), why="HUD's tall box: its attributes")
                    if i == check:
                        imm = bytes.fromhex("0C6C") + words[check].to_bytes(2, "big") + bytes.fromhex("0002")
                        where = rom.data.find(imm, 0x30600)
                        assert where > 0 and rom.data.find(imm, where + 2) < 0, "patch 170's tall box check"
                        rom.write(where + 2, (n & 0xFFFF).to_bytes(2, "big"), expect=words[check].to_bytes(2, "big"),
                                  why="patch 170's tall box check: the new tile")

    # the left boxes and the pillars: swapped in the vblank wherever they're found
    swaps = []                                           # (sprites, columns, the check's square and tile, cells)
    left = art("panel_left", 64, 224, panel_palette())
    lpx, ltiles = left_panel(rom)
    changed = [(c, r) for c in range(4) for r in range(14) if left and square(left, c, r) != square(lpx, c, r)]
    if changed:
        cells = []
        for c in range(4):
            for r in range(14):
                sq = square(left, c, r)
                n = ltiles[c][r] if sq == square(lpx, c, r) else \
                    rom.add_sprite_tile(sq, why="HUD's left boxes: the user's art", share=True)
                cells += [n & 0xFFFF, PANEL_PALETTE << 8 | (n >> 16) << 4]
        cc, cr = changed[0]                              # the check: this square still the picture's?
        swaps += [(head, 4, cc, cr, ltiles[cc][cr], cells) for head in LEFT_CHAINS]
        first = cells[0]
        if first != ltiles[0][0]:                        # 170's own check (its first tile) follows
            imm = bytes.fromhex("38BC") + (p170.LEFT_PANEL * 64).to_bytes(2, "big") + bytes.fromhex("0C6C") + \
                ltiles[0][0].to_bytes(2, "big")
            where = rom.data.find(imm, 0x30600)
            assert where > 0 and rom.data.find(imm, where + 2) < 0, "patch 170's left boxes check"
            rom.write(where + 6, first.to_bytes(2, "big"), expect=ltiles[0][0].to_bytes(2, "big"),
                      why="patch 170's left boxes check: the new first tile")
    ppx, ptiles = picture(rom, P2_PICTURE)
    for name, (head, col) in PILLARS.items():
        px = art(name, 16, 224, pillar_palette())
        orig = [row[16 * col:16 * col + 16] for row in ppx]
        changed = [r for r in range(14) if px and square(px, 0, r) != square(orig, 0, r)]
        if not changed:
            continue
        cells = []
        for r in range(14):
            n = ptiles[col][r] if r not in changed else \
                rom.add_sprite_tile(square(px, 0, r), why="the %s: the user's art" % name.replace("_", " "), share=True)
            cells += [n & 0xFFFF, PILLAR_PALETTE << 8 | (n >> 16) << 4]
        swaps.append((head, 1, 0, changed[0], ptiles[col][changed[0]], cells))
    if not swaps:
        return
    code = "".join(f"""
    move.w #0x{head * 64 + cc * 64 + cr * 2:X},(%a4)
    nop
    nop
    cmp.w #0x{tile:X},2(%a4)
    bne.w 2f
    lea cells{i},%a0
    move.w #0x{head * 64:X},%d1
    moveq #{cols - 1},%d0
1:  move.w %d1,(%a4)
    moveq #13,%d2
3:  move.w (%a0)+,2(%a4)
    move.w (%a0)+,2(%a4)
    dbf %d2,3b
    add.w #64,%d1
    dbf %d0,1b
2:""" for i, (head, cols, cc, cr, tile, cells) in enumerate(swaps))
    tables = "".join(f"""
cells{i}: .word {", ".join("0x%04X" % w for w in cells)}""" for i, (*_, cells) in enumerate(swaps))
    assert rom.u16(LIST) == 0x4EB9
    prev = rom.u32(LIST + 2)
    hook = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    movem.l %d0-%d2/%a0/%a4,-(%sp)
    lea 0x3C0000,%a4
    move.w #1,4(%a4)
{code}
    movem.l (%sp)+,%d0-%d2/%a0/%a4
9:  rts
    .even{tables}
""", why="HUD's left boxes and the pillars (1P Plus): the user's art wherever they're found")
    rom.write(LIST, jsr(hook), expect=jsr(prev), why="sprite set-up list: the HUD's left boxes, the pillars (1P Plus)")
