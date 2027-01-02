NAME = "plus-select-world"
DESCRIPTION = "1 PLAYER PLUS - the character select in the story's world: its sky, mountains and hills, a tall tower, a meadow"

from patchlib import jsr, load_patch, load_tool

# Patch 510's character select set in the world of the story intro, close to the
# ground - from the back:
#  * the story's sky, clouds and snowy mountains (its back layer, picture 92: 28 x 8, palette 0x6E; 448 px wide, its
#    first and last columns plain sky, so it wraps), drifting slowly left (DRIFT); below it the sky's haze colour;
#  * the story's green hills (picture 93, the front layer: 32 x 14, palette 0x6F), raised to HILLS_Y, from its column
#    HILLS_X (left of the little tower in it), still;
#  * the taller tower (the ending's redraw, art/tower_exterior/pieces/ending_lifting.png, palette 0xB5 as in
#    patch 570) at full size where patch 510 stands its tower - its base on the grass, its top off the screen;
#  * a near meadow (MEADOW_ART, 320 x 48 - a placeholder of grass blades, to be painted) along the
#    bottom, over the tower's foot;
#  * patch 510's ships and names on top, as before.
# How: on our own sprites (0x080-0x0C3: never written while the select is up - a census over plus_select), placed
# from the main loop the frame patch 510 sets its scene up (patch 510's sky and tower then hidden: 0 tall - it puts
# them back itself after), and put away (0 tall) once it's over. The back layer's x each frame, its columns'
# tiles again each time it has drifted 16 px.
DRIFT = None                    # the back layer drifts 1 px every 2^DRIFT frames (2: 15 px a second) - None: it
                                # stays still, at BACK_AT
BACK_AT = 50                     # (when still) how far along the back layer it shows, px (0-447)
HILLS_X, HILLS_Y = 20, 44       # the hills: picture 93's x at the screen's left edge; its top's y
HILLS_ROWS = 10                 # (to y 204: the meadow covers the rest)
BACK_ROWS = 12                  # the back layer: its 8 rows, then the haze down to y 192
TOWER_ART = "art/tower_exterior/pieces/ending_lifting.png"
TOWER_X, TOWER_TOP = 112, -34   # patch 510's tower picture's left edge (its art 8 px in); the art's top (its base, art
                                # y 224, on the grass at y 190 - as patch 510's)
TOWER_ROWS = 14
TOWER_PALETTE = 0xB5            # (patch 570's: art/ending/palettes.txt "tower")
MEADOW_ART, MEADOW_Y = "art/select/meadow.png", 176
MEADOW_PALETTES = [0xF5, 0xF6]   # (0xBB-0xFF never used by the game; 0xF0-0xF4 by patches)
EDGE, EDGE_X, EDGE_PALETTE = 0x0D0, 312, 0xF7   # the screen's right 8 px black, as the left's (the fix layer's) and
                                                # patch 510's were: one sprite of black
# The headline: a torn-paper banner with the words drawn on it, all as sprites - the
# words can go anywhere (to the pixel), any size. Change the numbers, then ./run.sh to see it.
BANNER_ART = "art/select/panels/test_banner.png"   # (any size up to 208 x 64 px; its colours + the words' 15 at most)
BANNER_X, BANNER_Y = None, 10    # the banner's top-left corner on the screen, in px (None: centred left to right)
HEADLINE = "SELECT A PLAYER"
TEXT_FONT = "tall"              # "paper": the green letters off the original select screen's paper (only has
                                #   S E L C T A P Y R !) - "tall": the game's tall letters (the old headline's)
TEXT_SIZE = (1, 1)              # stretch (wide, tall): 1 = as drawn, 2 = double; in-between sizes (1.5) work
                                # but some pixel rows / columns come out doubled and others not
TEXT_X, TEXT_Y = None, 8     # the words' top-left corner on the banner, in px (None: centred)
TEXT_GAP = 1                    # px between letters
TEXT_SPACE = 5                  # px for a space
TEXT_COLOUR = (123, 74, 24)     # the letters (this green: the original paper's heading)
TEXT_SHADOW = (238, 205, 164)     # a shadow under them (this brown: the original's) - None for no shadow
TEXT_SHADOW_AT = (-1, 1)        # the shadow's offset in px: (right, down) - the original's is 1 left, 1 down
BANNER_PALETTE = 0xC0           # (0xBB-0xEF never used)
BANNER, BANNER_MAX_W, BANNER_MAX_H = 0x0D9, 208, 64   # one sprite per 16 px of its width (to 0x0E5 at most)
HEADLINE_COLUMN, HEADLINE_ROW = 12, 3   # the old headline's place on the fix layer (kept blank)
BLANK_FIX = 0x00FF              # (as patch 510 leaves its names' places)
# The clouds: the hills picture's loose single clouds (six, palette 0x75 - not the big bank at
# the little tower's top) taken out of the still hills and floating slowly left, behind the hills, the tower and the
# ships - spread evenly round a loop wider than the screen, so only two or three show at a time.
CLOUD_FRAMES = 3                # they move 1 px every this many frames (the mountains: every 4)
CLOUD_LOOP = 768                # px round the loop (the screen is 320): bigger = sparser
CLOUD_PATH = [(3, 36), (1, 74), (5, 44), (2, 86), (4, 32), (6, 62)]   # in this order round the loop, evenly spaced:
                                # (which cloud - 1 to 6, left to right in the picture - its top's y)
# The ships' shadows: each ship's own outline (patch 510's ships, the kid left out) squashed
# flat into a dark patch on the ground below it - a checkerboard of it, swapped for the other checkerboard every
# frame (on a CRT: half see-through; in MAME / on an LCD it shimmers or shows the dots).
SHADOW_Y = 200                 # the shadows' middle (the meadow is y 176-223)
SHADOW_GROW = 0.04              # the highlighted ship bobs (patch 510): its shadow this much bigger for each px
                                # the ship sinks, smaller for each px it rises
BOB, BOB_TABLE = 3, 0x10CC04    # (patch 510's: px up and down; its clock - the bob is BOB x sin, 32 steps, the
                                # clock / 2)
SHADOW_H = 7                    # px tall
SHADOW_SCALE = 0.8              # its width, of the ship's (64 px)
SHADOW = (20, 56, 12)           # its colour
SHADOW_PALETTE = 0xFE           # (never used by the game or another patch)
SHIP_X = (28, 228)              # patch 510's ships' left edges
SHIP_TILES = ([[0xF04 + k + 0x10 * r for r in range(4)] for k in range(4)],   # patch 510's ships' tiles by column
              [[0xF10 + k + 0x10 * r for r in range(4)] for k in range(4)])
SHIP_TILES[0][2][3] = 0xF00     # (the boy's propeller)
SHIP_BLACK = 15                 # (the ships' black: not part of them)
# The kids on the ships: hands down and still; once A picks one, that one waves as in the
# CLEAR BONUS window - its two poses, KID_POSES, each shown 8 frames.
KID_SPRITES = (0x14B, 0x151)    # patch 510's kid chains (2 x 2 tiles), the boy's, the girl's
KID_POSES = ((0xF2A, 0xF28), (0xF0A, 0xF08))   # each kid's (hands down, arms out) first tile; the others +1, +0x10
KID_SELECTED = 0x100909         # 0 the boy picked, 1 the girl
KID_WAVE = 8                    # frames per pose
KID_PALETTES = (0x30, 0x32)     # (as patch 510 draws them)
# Rod's hands-down pose has one eye shut (both open here): a copy of its tile with the eye
# (EYE: x, y, width, height in the 32 x 32 kid) from his arms-out pose - the game's own tiles left as they are.
EYE = (12, 19, 4, 3)
SHIP_DROP = 8                   # Rod's and Amy's ships (and kids) this many px lower than patch 510 put them
NAME_DROP = 1                   # (patch 510's red names: moved down, then hidden - the frames below carry the names)
# The picked kid's frame: a brown frame round the highlighted kid's ship, the name
# set into a gap in its top edge. Drawn here unless FRAME_ART is given (a drawn PNG: the frame alone, its
# top edge FRAME_EDGE px thick - the gap and the name are added to it).
FRAME_ART = None                # e.g. "art/select/name_frame.png" (FRAME_BOX's width x height)
FRAME_BOX = (-6, -8, 77, 81)    # the frame from each ship's top-left corner: x, y, width, height (px)
FRAME_EDGE = 4                  # its edge's thickness, px
FRAME_LINES = ((82, 49, 32), (123, 74, 24), (238, 205, 164), (123, 74, 24))   # its edge, outside to inside
NAME_COLOUR = (238, 205, 164)   # the name's letters (the game's tall font)...
NAME_OUTLINE = (82, 49, 32)     # ...and their outline
NAME_GAP = 3                    # px of the edge left out each side of the name
FRAME_PALETTE = 0xC1
NAMES = ("ROD", "AMY")
SHIP_TOP = 76                   # (patch 510's ships' top, before SHIP_DROP)
FRAMES = 0x0E6                  # 2 x 5 sprites (to 0x0EF): the boy's frame, the girl's
NO_TIME_LIMIT = False           # True: the select's timer held full until A is pressed (for composing the screen)
SELECT_SECONDS = 25             # the select's time limit (the game's own: 320 frames, 5.4 s), then it picks for you
SWAP_SECONDS = 5                # halfway (the first kid's tower done): the select again, that kid gone, the other
                                # one picked by itself after this long, or when A is pressed (2 s was
                                # too quick; the game's own: 96 frames)
P1_PRESSED = 0x100669           # P1 +105: buttons pressed this frame (bit 4: A)
FPS = 59.185                    # (the Neo Geo's frames a second)
SHIP_SPRITES = (0x147, 0x14D)   # patch 510's ship chains (4 sprites; the kid's chain, KID_SPRITES, separate)
P1_SUB, PLUS = 0x10066C, 0x10C036
# The halfway select's fade: the screen cut to black as the god scene ends, held black a moment
# (it hides the play screen being taken down), then the select faded in. How: the Neo Geo's second colour bank is
# filled with black (a piece each frame of the god scene's last frames) and shown; the select's colours are copied
# into it a step brighter each time; then the normal bank is shown again.
FADE_BLACK = 8                  # the halfway's fade in: frames held black first
FADE_IN_STEP_FRAMES = 2         # ... and frames per brightness step (16 steps: 2 = about half a second)
# (Was 8 black + 2 a step, ~2/3 s: on real hardware the whole screen went flat bright for ~10 frames as it ended -
# videos of a BackBit on an RGB CRT, 2026-12-05. Tests: no fade = no flash; the fade's work at full brightness
# = no flash; fading in bank 0 without switching banks = flash. So the long dark-to-bright picture sets it off
# (not MAME). 2 black + 1 a step (~1/3 s) flashed too. The TV: a Sony Profeel KX-1901A (early 80s, RGB, no
# menus) - possibly its own circuits. So for now no fade in at the halfway, to come back to; these values are the
# look picked in MAME.)
FADE_TEST_FULL = False          # TEST only: the fade in's work at full brightness (never dark)
HALFWAY_FADE_IN = False         # False = no fade in at the halfway (the select just appears) - off for now, see above
FADE_STEP_FRAMES = 2            # the select's fade OUT: frames per brightness step (16 steps: 2 = about half a second)
FADE_PALETTES = (0x46, 0x47, 0x48, 0x30, 0x32)   # the ships' and kids' colours - and every palette our layers'
                                # tiles use (found at build time)
METER_PENDING, GHOST_PENDING = 0x10C066 + 1, 0x10C066   # (patch 390's: held off during the fade - its colours
                                # would land in the black bank)
FADE_OUT = True                 # the select's end (it was abrupt): faded out to black over its last
                                # 16 x FADE_STEP_FRAMES frames, then black FADE_OUT_HOLD frames more, then the map
FADE_OUT_HOLD = 14              # (also hides 2 frames of the game's own select pictures as the map comes up;
                                # now the dots' black: the map drawn under it - select_dot_dissolve)
P1_LEVEL = 0x100906             # P1 +774: the level (60 at the halfway)
WELL_FADE = 0x100679             # P1 +0x79: the game's fade of the well from black (counts down from 31; at the
                                # halfway select it showed over our scene - kept at 0 there)
SWAP_HIDE = (0x13D, 0x170, 0x174)   # the play screen's chains still up at the halfway select (the score panel,
                                # the HOLD box's) - hidden while it shows
NO_SWAP_PATTERN = "4A390010C036"  # patch 360: tst.b <PLUS> ; beq.s ; jmp <no character select>
SELECT_TIMER, SELECT_PICKED = 0x100648, 0x10071E   # P1 +0x48 (the countdown), +0x11E (set once A is pressed)
BACK, CLOUDS, HILLS, TOWER, MEADOW = 0x080, 0x095, 0x0A1, 0x0B6, 0x0BC   # 21, 12, 21, 6, 20 sprites
SHADOWS = 0x0D1                 # 2 x 4 sprites (to 0x0D8; 0x080-0x0EF are free during the select)
BACK_W, HILLS_W, MEADOW_W = 21, 21, 20
PICTURES = 0x1BB0A
BACK_PICTURE, HILLS_PICTURE = 92, 93
SKY510, TOWER510 = 0x0F0, 0x141   # patch 510's sky and tower chains (hidden while ours show)
ACTIVE510 = 0x10CC00            # patch 510's: 1 while its scene is up
RAM = 0x10CD80                  # spare RAM (past patch 510's saves, to 0x10CD06)
MINE, CLOCK, LAST_COL, SWAPPING, TIMED = RAM, RAM + 2, RAM + 4, RAM + 6, RAM + 7
FADE, FADE_COUNT, BANK_CLEARED, FADE_BUF = RAM + 8, RAM + 9, RAM + 10, RAM + 16   # (the fade: to 0x10CDAF)
FADING_OUT, OUT_COUNT = RAM + 11, RAM + 12
FADE_DONE = RAM + 13            # 1 once the halfway's fade in has started (it can't start again until the level
                                # moves on from 60 - it played twice on real hardware)
                                # (to 0x10CD87; SWAPPING: 1 at
                                # the halfway select; TIMED: 1 once the time limit is set)
SYSTEM_MODE = 0x10FD82
GAME_COLOURS = 0x2E520 - 2       # the game's colour table: palette n's colour c (1-15) at this + 32n + 2c
FRAME_WORK = 0x126A             # jsr <an earlier patch's> (the main loop: the frame's game work)


def font(rom, root, read_rgba, which):
    """A font's letters: {letter: rows of 1 (ink) / 0}."""
    import os
    glyphs = {}
    if which == "paper":            # the green heading on the original select screen's paper (two lines)
        paper = read_rgba(os.path.join(root, "art", "player_select", "pieces", "panel_01.png"))
        for word, y0 in (("SELECT", 7), ("PLAYER!", 16)):
            ink = [[1 if paper[y][x][0] == (131, 255, 0) else 0 for x in range(128)] for y in range(y0, y0 + 7)]
            cols = [x for x in range(128) if any(row[x] for row in ink)]
            runs = []
            for x in cols:
                if runs and x == runs[-1][-1] + 1:
                    runs[-1].append(x)
                else:
                    runs.append([x])
            assert len(runs) == len(word), (word, len(runs))
            for ch, run in zip(word, runs):
                glyphs.setdefault(ch, [row[run[0]:run[-1] + 1] for row in ink])
    elif which == "tall":           # the game's tall font (fix tiles: top half, bottom half 0x10 on)
        cb = (16, 16, 24, 24, 0, 0, 8, 8)
        fx = lambda t: [[rom.fix[32 * t + cb[x] + y] >> 4 * (x & 1) & 15 for x in range(8)] for y in range(8)]
        for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            t = 0xA56 + ord(ch) - 65 if ord(ch) - 65 < 10 else 0xA70 + ord(ch) - 75
            px = fx(t) + fx(t + 0x10)
            px = [[1 if v >= 3 else 0 for v in row] for row in px[:15]]
            used = [x for x in range(8) if any(row[x] for row in px)]
            glyphs[ch] = [row[used[0]:used[-1] + 1] for row in px]
    else:
        raise SystemExit("which: \"paper\" or \"tall\"")
    return glyphs


def make_banner(rom, root, read_rgba, rgb_to_neo):
    """The banner art with HEADLINE drawn on it: (its 9 columns of 3 (tile, attribute), its palette's 15 colours,
    its x on the screen)."""
    import os
    art = read_rgba(os.path.join(root, BANNER_ART))
    bw, bh = len(art[0]), len(art)
    if bw > BANNER_MAX_W or bh > BANNER_MAX_H:
        raise SystemExit("%s: %d x %d px - %d x %d at most" % (BANNER_ART, bw, bh, BANNER_MAX_W, BANNER_MAX_H))
    W, H = (bw + 15) // 16, (bh + 15) // 16      # in sprites (16 px) across, rows down
    glyphs = font(rom, root, read_rgba, TEXT_FONT)
    sx, sy = TEXT_SIZE
    def scaled(g):
        w, h = max(1, round(len(g[0]) * sx)), max(1, round(len(g) * sy))
        return [[g[int(y / sy)][int(x / sx)] for x in range(w)] for y in range(h)]
    # the words, laid out
    ink, x = {}, 0
    for ch in HEADLINE:
        if ch == " ":
            x += round(TEXT_SPACE * sx)
            continue
        if ch not in glyphs:
            raise SystemExit("TEXT_FONT %s has no %r" % (TEXT_FONT, ch))
        g = scaled(glyphs[ch])
        for y, row in enumerate(g):
            for gx, v in enumerate(row):
                if v:
                    ink[(x + gx, y)] = 1
        x += len(g[0]) + TEXT_GAP
    tw, th = x - TEXT_GAP, max(y for _, y in ink) + 1
    tx = (bw - tw) // 2 if TEXT_X is None else TEXT_X
    ty = (bh - th) // 2 if TEXT_Y is None else TEXT_Y
    # the picture: the banner, the shadow, the letters (on 144 x 48)
    pic = [[art[y][x][0] if y < bh and x < bw and art[y][x][1] >= 128 else None for x in range(16 * W)]
           for y in range(16 * H)]
    layers = ([(TEXT_SHADOW, TEXT_SHADOW_AT)] if TEXT_SHADOW else []) + [(TEXT_COLOUR, (0, 0))]
    for colour, (dx, dy) in layers:
        for (x, y) in ink:
            X, Y = tx + x + dx, ty + y + dy
            if 0 <= X < 16 * W and 0 <= Y < 16 * H:
                pic[Y][X] = tuple(colour)
    colours = sorted({rgb_to_neo(c) for row in pic for c in row if c is not None})
    if len(colours) > 15:
        raise SystemExit("the banner and its words: %d colours (15 at most)" % len(colours))
    cols = []
    for c in range(W):
        col = []
        for r in range(H):
            out = [[0 if v is None else 1 + colours.index(rgb_to_neo(v)) for v in row[16 * c:16 * c + 16]]
                   for row in pic[16 * r:16 * r + 16]]
            if any(any(row) for row in out):
                t = rom.add_sprite_tile(out, why="1P Plus select: the headline banner", share=True)
                col.append((t & 0xFFFF, BANNER_PALETTE << 8 | (t >> 16 & 15) << 4))
            else:
                col.append((0x0080, 0x0000))     # (the game's blank tile)
        cols.append(col)
    x = (320 - bw) // 2 if BANNER_X is None else BANNER_X
    return cols, colours + [0] * (15 - len(colours)), x


def make_frames(rom, root, read_rgba, rgb_to_neo):
    """The two frames (ROD's, AMY's): each its columns of (tile, attribute); the palette's 15 colours; rows."""
    import os
    fx, fy, fw, fh = FRAME_BOX
    if FRAME_ART:
        art = read_rgba(os.path.join(root, FRAME_ART))
        if (len(art[0]), len(art)) != (fw, fh):
            raise SystemExit("%s: should be %d x %d px (FRAME_BOX)" % (FRAME_ART, fw, fh))
        frame = [[p[0] if p[1] >= 128 else None for p in row] for row in art]
    else:                               # FRAME_LINES' rectangles, the outer corners cut
        frame = [[None] * fw for _ in range(fh)]
        for i, col in enumerate(FRAME_LINES):
            for x in range(i, fw - i):
                frame[i][x] = frame[fh - 1 - i][x] = col
            for y in range(i, fh - i):
                frame[y][i] = frame[y][fw - 1 - i] = col
        for x, y in ((0, 0), (fw - 1, 0), (0, fh - 1), (fw - 1, fh - 1)):
            frame[y][x] = None
    glyphs = font(rom, root, read_rgba, "tall")
    above = 9                           # px above the frame (the name's top half and outline)
    W, H = (fw + 15) // 16, (fh + above + 15) // 16
    if 2 * W > 10:
        raise SystemExit("FRAME_BOX: %d px wide - 80 at most" % fw)
    out, colours = [], set()
    for name in NAMES:
        pic = [[None] * (16 * W) for _ in range(16 * H)]
        for y in range(fh):
            for x in range(fw):
                pic[above + y][x] = frame[y][x]
        ink, x = set(), 0
        for ch in name:
            for gy, row in enumerate(glyphs[ch]):
                for gx, v in enumerate(row):
                    if v:
                        ink.add((x + gx, gy))
            x += len(glyphs[ch][0]) + 1
        tw, th = x - 1, len(glyphs[name[0]])
        tx, ty = (fw - tw) // 2, above + FRAME_EDGE // 2 - th // 2
        for y in range(above, above + FRAME_EDGE):            # the gap in the top edge
            for x in range(tx - 1 - NAME_GAP, tx + tw + 1 + NAME_GAP):
                pic[y][x] = None
        for (x, y) in ink:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    pic[ty + y + dy][tx + x + dx] = NAME_OUTLINE
        for (x, y) in ink:
            pic[ty + y][tx + x] = NAME_COLOUR
        out.append(pic)
        colours |= {rgb_to_neo(c) for row in pic for c in row if c is not None}
    colours = sorted(colours)
    if len(colours) > 15:
        raise SystemExit("the frames: %d colours (15 at most)" % len(colours))
    frames = []
    for pic in out:
        cols = []
        for c in range(W):
            col = []
            for r in range(H):
                tile = [[0 if v is None else 1 + colours.index(rgb_to_neo(v)) for v in row[16 * c:16 * c + 16]]
                        for row in pic[16 * r:16 * r + 16]]
                if any(any(row) for row in tile):
                    t = rom.add_sprite_tile(tile, why="1P Plus select: the picked kid's frame", share=True)
                    col.append((t & 0xFFFF, FRAME_PALETTE << 8 | (t >> 16 & 15) << 4))
                else:
                    col.append((0x0080, 0x0000))
            cols.append(col)
        frames.append(cols)
    return frames, colours + [0] * (15 - len(colours)), above


def apply(rom):
    import os
    from png_tiles import read_rgba, rgb_to_neo, neo_to_rgb
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def picture(n):
        p = rom.u32(PICTURES + 4 * n)
        cols, rows = rom.u16(p) + 1, rom.u16(p + 2) + 1
        return [[(rom.u16(p + 4 + 4 * (c * rows + r)), rom.u16(p + 6 + 4 * (c * rows + r))) for r in range(rows)]
                for c in range(cols)]

    # the back layer: picture 92, then its haze (its bottom row's colour) to BACK_ROWS
    back = picture(BACK_PICTURE)
    assert (len(back), len(back[0])) == (28, 8) and back[0][0] == (0x0B8F, 0x6E00) and back[0] == back[27]
    t, a = back[0][7]
    px = rom.sprite_tile(t | (a >> 4 & 15) << 16)
    haze_index = px[15 if not a & 2 else 0][0]
    haze = rom.add_sprite_tile([[haze_index] * 16 for _ in range(16)], why="1P Plus select: the story sky's haze",
                               share=True)
    back = [col + [(haze & 0xFFFF, 0x6E00 | (haze >> 16 & 15) << 4)] * (BACK_ROWS - 8) for col in back]

    # the hills: picture 93's columns from HILLS_X (the chain HILLS_X % 16 px left)
    whole = picture(HILLS_PICTURE)
    assert (len(whole), len(whole[0])) == (32, 14) and whole[0][0][1] >> 8 == 0x6F

    # the loose clouds: picture 93's top 5 rows as (colour, palette) pixels; the clumps of pixels above the hills
    # (2 px gaps bridged) that are small and clear of them
    def tile_px(t, a):                  # a picture cell's pixels as they show (its flips done)
        px = rom.sprite_tile(t | (a >> 4 & 15) << 16)
        return [[px[15 - y if a & 2 else y][15 - x if a & 1 else x] for x in range(16)] for y in range(16)]
    TOP_ROWS, PW = 5, 16 * len(whole)
    sky = [[(0, 0)] * PW for _ in range(16 * TOP_ROWS)]
    for c, col in enumerate(whole):
        for r in range(TOP_ROWS):
            t, a = col[r]
            for y, row in enumerate(tile_px(t, a)):
                for x, v in enumerate(row):
                    sky[16 * r + y][16 * c + x] = (v, a >> 8)
    seen, clumps = set(), []
    for y0 in range(len(sky)):
        for x0 in range(PW):
            if (x0, y0) in seen or not sky[y0][x0][0]:
                continue
            todo, pts = [(x0, y0)], []
            seen.add((x0, y0))
            while todo:
                x, y = todo.pop()
                pts.append((x, y))
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        q = (x + dx, y + dy)
                        if 0 <= q[0] < PW and 0 <= q[1] < len(sky) and q not in seen and sky[q[1]][q[0]][0]:
                            seen.add(q)
                            todo.append(q)
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            if max(ys) < 70 and max(xs) - min(xs) < 48:
                clumps.append((min(xs), min(ys), max(xs), max(ys), set(pts)))
    clumps.sort()
    assert len(clumps) == 6, "picture 93's loose clouds: %d" % len(clumps)
    cloud_px = set().union(*(c[4] for c in clumps))
    clouds = []                         # each: its columns of one (tile, attribute)
    for x0, y0, x1, y1, pts in clumps:
        assert y1 - y0 < 16 and {sky[y][x][1] for x, y in pts} == {0x75}
        cols = []
        for k in range((x1 - x0) // 16 + 1):
            out = [[sky[y0 + y][x0 + 16 * k + x][0] if (x0 + 16 * k + x, y0 + y) in pts else 0 for x in range(16)]
                   for y in range(16)]
            t = rom.add_sprite_tile(out, why="1P Plus select: a floating cloud", share=True)
            cols.append([(t & 0xFFFF, 0x7500 | (t >> 16 & 15) << 4)])
        clouds.append(cols)
    assert sum(len(clouds[n - 1]) for n, _ in CLOUD_PATH) <= HILLS - CLOUDS

    # the hills: picture 93's columns from HILLS_X (the chain HILLS_X % 16 px left), the loose clouds taken out
    hills = []
    for c in range(HILLS_X // 16, HILLS_X // 16 + HILLS_W):
        col = []
        for r, (t, a) in enumerate(whole[c][:HILLS_ROWS]):
            if r < TOP_ROWS and any((16 * c + x, 16 * r + y) in cloud_px for x in range(16) for y in range(16)):
                px = tile_px(t, a)
                out = [[0 if (16 * c + x, 16 * r + y) in cloud_px else px[y][x] for x in range(16)] for y in range(16)]
                if any(any(row) for row in out):
                    n = rom.add_sprite_tile(out, why="1P Plus select: the hills without their loose clouds", share=True)
                    t, a = n & 0xFFFF, (a & 0xFF00) | (n >> 16 & 15) << 4
                else:
                    t, a = 0x0080, 0x0000       # (the game's blank tile)
            col.append((t, a))
        hills.append(col)

    # the ships' shadows: each ship's outline (its black and see-through left out) - how much of it each column has,
    # smoothed - as a flat lens SHADOW_H tall, SHADOW_SCALE as wide; two checkerboards of it (one each frame)
    shadows = []
    for grid in SHIP_TILES:
        mass = [0] * 64
        for k, col in enumerate(grid):
            for r, t in enumerate(col):
                for y, row in enumerate(rom.sprite_tile(t)):
                    for x, v in enumerate(row):
                        if v and v != SHIP_BLACK:
                            mass[16 * k + x] += 1
        mass = [sum(mass[max(0, x - 3):x + 4]) / len(mass[max(0, x - 3):x + 4]) for x in range(64)]
        top = max(mass)
        sizes = []                      # for each bob, -BOB (up) to BOB (down): its two checkerboards
        for b in range(-BOB, BOB + 1):
            grow = 1 + SHADOW_GROW * b
            w, h = round(64 * SHADOW_SCALE * grow), SHADOW_H * grow
            x0 = (64 - w) // 2
            def at(x, y):
                u = x - x0
                return 0 <= u < w and abs(y + 0.5 - 8) < mass[int((u + 0.5) * 64 / w)] / top * h / 2
            phases = []
            for phase in range(2):
                px = [[1 if at(x, y) and (x + y) % 2 == phase else 0 for x in range(64)] for y in range(16)]
                cols = []
                for k in range(4):
                    tile = [row[16 * k:16 * k + 16] for row in px]
                    if any(any(row) for row in tile):
                        t = rom.add_sprite_tile(tile, why="1P Plus select: a ship's shadow", share=True)
                        cols.append((t & 0xFFFF, SHADOW_PALETTE << 8 | (t >> 16 & 15) << 4))
                    else:
                        cols.append((0x0080, 0x0000))
                phases.append(cols)
            sizes.append(phases)
        shadows.append(sizes)

    # the tower: its art in patch 570's palette (the nearest colour where one isn't in it)
    pal = None
    for line in open(os.path.join(root, "art", "ending", "palettes.txt")):
        w = line.split()
        if w and w[0] == "tower" and int(w[1], 16) == TOWER_PALETTE:
            pal = [neo_to_rgb(int(v, 16)) for v in w[2:]]
    assert pal, "art/ending/palettes.txt: tower B5"
    art = read_rgba(os.path.join(root, TOWER_ART))
    nearest = lambda rgb: min(range(1, 16), key=lambda i: sum((rgb[k] - pal[i][k]) ** 2 for k in range(3)))
    tower = []
    for c in range(6):
        col = []
        for r in range(TOWER_ROWS):
            out = [[0] * 16 for _ in range(16)]
            for y in range(16):
                for x in range(16):
                    u, v = 16 * c + x - 8, 16 * r + y
                    if 0 <= u < len(art[0]) and v < len(art) and art[v][u][1] >= 128:
                        out[y][x] = nearest(art[v][u][0])
            if any(any(row) for row in out):
                t = rom.add_sprite_tile(out, why="1P Plus select: the tower", share=True)
                col.append((t & 0xFFFF, TOWER_PALETTE << 8 | (t >> 16 & 15) << 4))
            else:
                col.append((0x0080, 0x0000))     # (the game's blank tile)
        tower.append(col)

    # the meadow: any colours, each 16 px square 15 at most, shared out over MEADOW_PALETTES
    img = read_rgba(os.path.join(root, MEADOW_ART))
    if (len(img[0]), len(img)) != (16 * MEADOW_W, 48):
        raise SystemExit("%s: should be %d x 48 px" % (MEADOW_ART, 16 * MEADOW_W))
    squares = {}
    for c in range(MEADOW_W):
        for r in range(3):
            cs = {rgb_to_neo(p[0]) for row in img[16 * r:16 * r + 16] for p in row[16 * c:16 * c + 16] if p[1] >= 128}
            if len(cs) > 15:
                raise SystemExit("%s: the 16 px square at x %d, y %d has %d colours (15 at most)"
                                 % (MEADOW_ART, 16 * c, 16 * r, len(cs)))
            squares[(c, r)] = cs
    palettes = []
    for key in sorted(squares, key=lambda k: -len(squares[k])):
        cs = squares[key]
        fits = [p for p in palettes if len(set(p) | cs) <= 15]
        if fits:
            p = max(fits, key=lambda p: len(set(p) & cs))
            p += sorted(cs - set(p))
        elif len(palettes) < len(MEADOW_PALETTES):
            palettes.append(sorted(cs))
        else:
            raise SystemExit("%s: too many colours (they fit %d palettes of 15)" % (MEADOW_ART, len(MEADOW_PALETTES)))
    meadow = []
    for c in range(MEADOW_W):
        col = []
        for r in range(3):
            n = next(i for i, p in enumerate(palettes) if squares[(c, r)] <= set(p))
            p = palettes[n]
            out = [[1 + p.index(rgb_to_neo(q[0])) if q[1] >= 128 else 0 for q in row[16 * c:16 * c + 16]]
                   for row in img[16 * r:16 * r + 16]]
            t = rom.add_sprite_tile(out, why="1P Plus select: the meadow", share=True)
            col.append((t & 0xFFFF, MEADOW_PALETTES[n] << 8 | (t >> 16 & 15) << 4))
        meadow.append(col)
    pal_words = [(MEADOW_PALETTES[i], p + [0] * (15 - len(p))) for i, p in enumerate(palettes)]
    pal_words.append((TOWER_PALETTE, [rgb_to_neo(c) for c in pal[1:]]))
    pal_words.append((EDGE_PALETTE, [0x8000]))
    pal_words.append((SHADOW_PALETTE, [rgb_to_neo(SHADOW)]))
    black = rom.add_sprite_tile([[1] * 16 for _ in range(16)], why="1P Plus select: the right edge", share=True)
    banner = make_banner(rom, root, read_rgba, rgb_to_neo)
    frames, frame_pal, frame_above = make_frames(rom, root, read_rgba, rgb_to_neo)
    pal_words.append((FRAME_PALETTE, frame_pal))
    pal_words.append((BANNER_PALETTE, banner[1]))
    tw = lambda t: (t & 0xFFFF, EDGE_PALETTE << 8 | (t >> 16 & 15) << 4)

    # the code
    words = lambda col: ", ".join("0x%04X, 0x%04X" % ta for ta in col)
    fixed = [(HILLS + k, col) for k, col in enumerate(hills)] + [(TOWER + k, col) for k, col in enumerate(tower)]
    fixed += [(MEADOW + k, col) for k, col in enumerate(meadow)]
    fixed += [(EDGE, [tw(black)] * 14)]
    fixed += [(BANNER + k, col) for k, col in enumerate(banner[0])]
    FW, FH = len(frames[0]), len(frames[0][0])
    frame_y = SHIP_TOP + SHIP_DROP + FRAME_BOX[1] - frame_above
    for i in range(2):
        fixed += [(FRAMES + FW * i + k, col) for k, col in enumerate(frames[i])]
    scb3 = lambda y, h: ((496 - y) & 511) << 7 | h
    chains = [(BACK, BACK_W, 0, BACK_ROWS, None), (HILLS, HILLS_W, HILLS_Y, HILLS_ROWS, -(HILLS_X % 16)),
              (TOWER, 6, TOWER_TOP, TOWER_ROWS, TOWER_X), (MEADOW, MEADOW_W, MEADOW_Y, 3, 0),
              (EDGE, 1, 0, 14, EDGE_X),
              (BANNER, len(banner[0]), BANNER_Y, len(banner[0][0]), banner[2])]
    chains += [(FRAMES + FW * i, FW, frame_y, FH, SHIP_X[i] + FRAME_BOX[0]) for i in range(2)]
    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    put = lambda a, v: held(f"    move.w #0x{a:X},(%a4)\n    move.w {v},2(%a4)\n")
    cloud_at = []                       # (first sprite, its place round the loop) each - x set every frame
    s = CLOUDS
    for i, (n, y) in enumerate(CLOUD_PATH):
        cols = clouds[n - 1]
        fixed += [(s + k, col) for k, col in enumerate(cols)]
        chains.append((s, len(cols), y, 1, None))
        cloud_at.append((s, i * CLOUD_LOOP // len(CLOUD_PATH)))
        s += len(cols)
    s = SHADOWS
    shadow_code, shadow_data = "", ""   # each frame: each shadow's tiles - its size by its ship's bob, this
    for i, sizes in enumerate(shadows): # frame's checkerboard
        fixed += [(s + k, [col]) for k, col in enumerate(sizes[BOB][0])]
        chains.append((s, 4, SHADOW_Y - 8, 1, SHIP_X[i]))
        shadow_data += f"shadow{i}:\n" + "".join("    .word %s\n" % ", ".join("0x%04X, 0x%04X" % ta for ta in cols)
                                                for phases in sizes for cols in phases)
        shadow_code += f"""
    moveq #{BOB},%d1                   | shadow {i}: its size - the bob's, if its ship is the highlighted one
    cmp.b #{i},0x{KID_SELECTED:X}
    bne.s 1{i}f
    move.w 0x{BOB_TABLE:X},%d1
    lsr.w #1,%d1
    and.w #31,%d1
    lea bob_size(%pc),%a0
    move.b (%a0,%d1.w),%d1
    and.w #0xFF,%d1
1{i}: add.w %d1,%d1
    btst #0,0x{CLOCK + 1:X}
    beq.s 2{i}f
    addq.w #1,%d1
2{i}: lsl.w #4,%d1
    lea shadow{i}(%pc),%a0
    add.w %d1,%a0
""" + "".join(held(f"    move.w #1,4(%a4)\n    move.w #0x{(s + k) * 64:X},(%a4)\n"
                   "    move.w (%a0)+,2(%a4)\n    move.w (%a0)+,2(%a4)\n") for k in range(4))
        s += 4
    import math
    shadow_data += "bob_size: .byte %s\n    .even\n" % ", ".join(
        str(round(BOB * math.sin(2 * math.pi * n / 32)) + BOB) for n in range(32))
    assert s <= BANNER and BANNER + len(banner[0]) <= FRAMES and FRAMES + 2 * FW <= 0x0F0
    place = ""
    for first, w, y, h, x in chains:
        place += "".join(put(0x8000 + first + k, "#0x0FFF") for k in range(w))
        place += put(0x8200 + first, f"#0x{scb3(y, h):X}") + "".join(put(0x8200 + first + k, "#0x40") for k in range(1, w))
        if x is not None:
            place += put(0x8400 + first, f"#0x{(x & 511) << 7:X}")
    place += put(0x8200 + SKY510, "#0") + put(0x8200 + TOWER510, "#0")
    fix = lambda text, word: "".join(put(0x7000 + (HEADLINE_COLUMN + k) * 32 + HEADLINE_ROW + half, word(ch, half))
                                     for k, ch in enumerate(text) for half in range(2))
    headline = fix(HEADLINE, lambda ch, half: "#0x%04X" % BLANK_FIX)   # (the old headline's place: blank)
    away = "".join(put(0x8200 + s, "#0") for first, w, _, _, _ in chains for s in range(first, first + w))
    away += fix(HEADLINE, lambda ch, half: "#0x%04X" % BLANK_FIX)
    pals = "".join(f"    lea 0x{0x400000 + 32 * n + 2:X},%a1\n" + "".join(f"    move.w #0x{v:X},(%a1)+\n" for v in ws)
                   for n, ws in pal_words)

    # each frame: the clouds' x (moving left round the loop; off the screen, parked at x 400)
    cloud_moves = ""
    for i, (first, start) in enumerate(cloud_at):
        cloud_moves += f"""
    move.w #{start},%d1
    sub.w %d0,%d1
    bpl.s 1{i}f
    add.w #{CLOUD_LOOP},%d1
1{i}: sub.w #48,%d1
    cmp.w #320,%d1
    blt.s 2{i}f
    move.w #400,%d1
2{i}: and.w #511,%d1
    lsl.w #7,%d1
""" + put(0x8400 + first, "%d1")
    # each frame: the kids' poses - hands down, the picked one waving
    # (each pose: its 4 tiles - sprite k, row r at [2 * k + r])
    poses = [[[base + k + 0x10 * r for k in range(2) for r in range(2)] for base in KID_POSES[i]] for i in range(2)]
    ex, ey, ew, eh = EYE
    assert ex // 16 == (ex + ew - 1) // 16 and ey // 16 == (ey + eh - 1) // 16
    slot = 2 * (ex // 16) + ey // 16
    shut, open_ = rom.sprite_tile(poses[0][0][slot]), rom.sprite_tile(poses[0][1][slot])
    for y in range(ey % 16, ey % 16 + eh):
        shut[y][ex % 16:ex % 16 + ew] = open_[y][ex % 16:ex % 16 + ew]
    poses[0][0][slot] = rom.add_sprite_tile(shut, why="1P Plus select: Rod hands down, both eyes open", share=True)
    kids = ""
    for i, s in enumerate(KID_SPRITES):
        write = lambda tiles: "".join(put(s * 64 + 64 * (n // 2) + 2 * (n % 2), f"#0x{t & 0xFFFF:X}") +
                                      put(s * 64 + 64 * (n // 2) + 2 * (n % 2) + 1,
                                          f"#0x{KID_PALETTES[i] << 8 | (t >> 16 & 15) << 4:X}")
                                      for n, t in enumerate(tiles))
        kids += f"""
    tst.w 0x{SELECT_PICKED:X}
    beq.w 3{i}f
    cmp.b #{i},0x{KID_SELECTED:X}
    bne.w 3{i}f
    btst #{KID_WAVE.bit_length() - 1},0x{CLOCK + 1:X}
    beq.w 3{i}f
""" + write(poses[i][1]) + f"""
    bra.w 4{i}f
3{i}:""" + write(poses[i][0]) + f"""
4{i}:"""
    assert KID_WAVE & (KID_WAVE - 1) == 0

    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    movem.l %d0-%d4/%a0-%a1/%a4,-(%sp)
    lea 0x3C0000,%a4
    tst.b 0x{ACTIVE510:X}
    beq.w 80f
    tst.b 0x{MINE:X}                   | the scene's first frame: our layers' tiles, their places
    bne.w 20f
    move.b #1,0x{MINE:X}
    clr.w 0x{CLOCK:X}
    clr.b 0x{SWAPPING:X}               | the time limit: the halfway select's (a kid already picked) or the first's
    clr.b 0x{TIMED:X}
    tst.w 0x{SELECT_PICKED:X}
    beq.w 70f
    move.b #1,0x{SWAPPING:X}
    move.b #1,0x{TIMED:X}
    clr.b 0x{WELL_FADE:X}
    move.w #{round(SWAP_SECONDS * FPS)},0x{SELECT_TIMER:X}
    move.w %sr,-(%sp)                  | (the play screen's text and black strips still on the fix layer: cleared)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w #0x{0x7000 + 32 + 2:X},%d0
    moveq #37,%d1
72: move.w %d0,(%a4)
    moveq #27,%d2
73: move.w #0x{BLANK_FIX:X},2(%a4)
    dbf %d2,73b
    add.w #32,%d0
    dbf %d1,72b
    move.w (%sp)+,%sr
70:
    move.w #-1,0x{LAST_COL:X}
    lea fixed(%pc),%a0
1:  move.w (%a0)+,%d0                  | a column: its first SCB1 word, its rows - 1, then (tile, attribute) a row
    bmi.s 3f
    move.w (%a0)+,%d1
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w %d0,(%a4)
2:  move.w (%a0)+,2(%a4)
    move.w (%a0)+,2(%a4)
    dbra %d1,2b
    move.w (%sp)+,%sr
    bra.s 1b
3:
""" + place + f"""
20: addq.w #1,0x{CLOCK:X}              | every frame: the headline (the game's fix there is written after our
                                       | first frame), the kids, the shadows, the clouds, the back layer's drift
""" + headline + kids + f"""
    tst.b 0x{KID_SELECTED:X}           | the frame: round the highlighted kid's ship only
    bne.w 56f
""" + put(0x8200 + FRAMES, f"#0x{scb3(frame_y, FH):X}") + put(0x8200 + FRAMES + FW, "#0") + """
    bra.w 57f
56:""" + put(0x8200 + FRAMES, "#0") + put(0x8200 + FRAMES + FW, f"#0x{scb3(frame_y, FH):X}") + f"""
57:
""" + shadow_code + f"""
    tst.b 0x{TIMED:X}                  | the first select's time limit, once the game has set its own (320)
    bne.s 53f
    cmp.w #320,0x{SELECT_TIMER:X}
    bne.s 53f
    move.w #{round(SELECT_SECONDS * FPS)},0x{SELECT_TIMER:X}
    move.b #1,0x{TIMED:X}
53:
    tst.b 0x{SWAPPING:X}               | the halfway select: the play screen's panels hidden; the kid who's
    beq.w 59f                          | done hidden (ship, kid, shadow - the ship and kid also moved off the
                                       | screen to x 400: patch 510 shows them again each frame, before this)
""" + "".join(put(0x8200 + n, "#0") for n in SWAP_HIDE) + f"""
    clr.b 0x{WELL_FADE:X}
    btst #4,0x{P1_PRESSED:X}           | (A: on at once)
    beq.s 77f
    cmp.w #1,0x{SELECT_TIMER:X}
    bls.s 77f
    move.w #1,0x{SELECT_TIMER:X}
77:
    move.w %sr,-(%sp)                  | (the fix layer, every frame: the score panel's text, which the game
    ori.w #0x0700,%sr                  | rewrites each frame, and the well's fade-in from black, which the game
    move.w #1,4(%a4)                   | draws there over the next frames)
    move.w #0x{0x7000 + 32 + 2:X},%d0
    moveq #37,%d1
74: move.w %d0,(%a4)
    moveq #27,%d2
75: move.w #0x{BLANK_FIX:X},2(%a4)
    dbf %d2,75b
    add.w #32,%d0
    dbf %d1,74b
    move.w (%sp)+,%sr
    tst.b 0x{KID_SELECTED:X}
    bne.w 58f
""" + "".join(put(0x8200 + n, "#0") for n in (SHIP_SPRITES[1], KID_SPRITES[1], SHADOWS + 4)) + \
    "".join(put(0x8400 + n, "#0xC800") for n in (SHIP_SPRITES[1], KID_SPRITES[1])) + """
    bra.w 59f
58:""" + "".join(put(0x8200 + n, "#0") for n in (SHIP_SPRITES[0], KID_SPRITES[0], SHADOWS)) + \
    "".join(put(0x8400 + n, "#0xC800") for n in (SHIP_SPRITES[0], KID_SPRITES[0])) + """
59:""" + (f"""
    tst.w 0x{SELECT_PICKED:X}          | (for now: no time limit)
    bne.s 52f
    move.w #320,0x{SELECT_TIMER:X}
52:""" if NO_TIME_LIMIT else "") + f"""
    move.w 0x{CLOCK:X},%d0             | the clouds: d0 how far the loop has turned
    and.l #0xFFFF,%d0
    divu #{CLOUD_FRAMES},%d0
    and.l #0xFFFF,%d0
    divu #{CLOUD_LOOP},%d0
    swap %d0
""" + cloud_moves + f"""
""" + (f"""
    move.w 0x{CLOCK:X},%d0
    lsr.w #{DRIFT},%d0
    and.l #0xFFFF,%d0
    divu #448,%d0
    swap %d0""" if DRIFT is not None else f"""
    move.w #{BACK_AT % 448},%d0""") + f"""
                                       | d0: the drift, 0-447 px
    move.w %d0,%d1
    and.w #15,%d1
    neg.w %d1
    and.w #511,%d1
    lsl.w #7,%d1
""" + put(0x8400 + BACK, "%d1") + f"""
    lsr.w #4,%d0                       | its first column: new tiles when it changes
    cmp.w 0x{LAST_COL:X},%d0
    beq.w 90f
    move.w %d0,0x{LAST_COL:X}
    move.w #0x{BACK * 64:X},%d2
    moveq #{BACK_W - 1},%d3
4:  move.w %d0,%d1
    mulu #{4 * BACK_ROWS},%d1
    lea back(%pc),%a0
    add.l %d1,%a0
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w %d2,(%a4)
    moveq #{BACK_ROWS - 1},%d4
5:  move.w (%a0)+,2(%a4)
    move.w (%a0)+,2(%a4)
    dbra %d4,5b
    move.w (%sp)+,%sr
    add.w #64,%d2
    addq.w #1,%d0
    cmp.w #28,%d0
    blo.s 6f
    moveq #0,%d0
6:  dbra %d3,4b
    bra.w 90f
80: tst.b 0x{MINE:X}                   | the scene over: ours put away
    beq.w 90f
    clr.b 0x{MINE:X}
""" + away + f"""
90: movem.l (%sp)+,%d0-%d4/%a0-%a1/%a4
99: rts
    .even
""" + shadow_data + """back:
""" + "".join(f"    .word {words(col)}\n" for col in back) + "fixed:\n" + "".join(
        f"    .word 0x{s * 64:X}, {len(col) - 1}, {words(col)}\n" for s, col in fixed) + "    .word -1\n",
        why="1P Plus character select: the story's world (main loop)")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's game work: the 1P Plus select's world")
    used = {a >> 8 for _, col in fixed for _, a in col} | {a >> 8 for col in back for _, a in col}
    used |= {a >> 8 for sizes in shadows for phases in sizes for cols in phases for _, a in cols}
    used.discard(0)
    colours_in_the_vblank(rom, pals, sorted(used | set(FADE_PALETTES)), dict(pal_words))
    lower_the_ships(rom)
    hits = [h for h in range(0x30600, len(rom.data) - 16, 2)
            if rom.data[h:h + 6] == bytes.fromhex(NO_SWAP_PATTERN) and rom.data[h + 6] == 0x67
            and rom.u32(h + 8) == 0x4EF82662]   # (jmp 0x2662, short address)
    assert len(hits) == 1, hits
    rom.write(hits[0] + 6, b"\x60", expect=b"\x67",
              why="patch 360 undone: the halfway character select back in 1 PLAYER PLUS")
    ending_layout_from_its_first_frame(rom)
    no_whoosh_when_the_build_up_is_skipped(rom)
    name_entry_blocks_dimmed(rom)
    shadows_through_the_name_entry(rom)
    how_to_play_fade_out(rom)
    balloon_colour_in_the_vblank(rom)
    name_entry_underscores(rom)
    options_split(rom)
    level_select_start_black_sooner(rom)
    shadows_through_the_quit(rom)
    title_colours_from_a_frame_start(rom)
    pause_menus_for_release(rom)
    beta_mark(rom)
    mvs_gets_the_new_game(rom)
    mvs_coins(rom)
    mvs_start_without_credits(rom)
    mvs_insert_coin(rom)
    no_old_hold_text(rom)
    original_game_original_text(rom)
    held_piece_hidden_off_the_floor(rom)
    mvs_first_coin(rom)
    bank_clears_only_in_the_vblank(rom)
    colours_never_while_drawn(rom)
    b_keeps_the_title_menu(rom)
    own_game_id(rom)
    continue_scene_till_the_map(rom)
    ending = ending_new_scene(rom, root)
    twinkling_stars(rom, ending)
    title_birds(rom, ending)
    hud_score_as_printed(rom)
    story_birds(rom, ending)
    marathon(rom)
    title_menu_one_line(rom)
    sound_test_music_labels(rom)
    marathon_high_scores(rom)
    level_start_no_how_to_play(rom)
    marathon_start_straight_in(rom)
    marathon_set_up_screen(rom)
    marathon_game_over_no_piece(rom)
    marathon_block_styles(rom)
    marathon_i_parts(rom)
    black = marathon_black_bank(rom)
    title_pick_sound(rom, black)
    marathon_pause_lines(rom)
    marathon_one_game_over(rom)
    original_start_pause(rom)
    select_dot_dissolve(rom)


def held_piece_hidden_off_the_floor(rom):
    """In 1P Plus the held piece showed where it shouldn't (the user, on the Analogue Pocket): a flash at the top
    right at each hold, over the HUD all through CONTINUE, through the brick curtain and CLEAR BONUS, and a flash of
    it at the next floor's start. Two causes:
      * patch 100 draws the hold at P2's old NEXT spot (x 232) - a stand-in: patch 170's runner moves it into its
        frame from the next frame, but only while a floor plays (1P sub-modes 8-15). Its stand-in x is now off
        screen (x 416), so a hold's first frame shows nothing instead of a piece at the top right.
      * patch 100 emptied the hold only at the next floor's first piece, so the finished floor's held piece stayed
        in its sprite through the floor's end, the bonus and the next floor's set-up - while the game's own NEXT is
        emptied as the floor ends. Now the hold is emptied (nothing held, its picture drawn empty) at the same
        moments: a floor won (1P sub-mode 13) and a floor lost (17).
    And patch 100's old HOLD word (blank since no_old_hold_text, but a white tile in the how-to-play's colours) is
    always written to the fix layer's hidden row 31, not row 3."""
    p100 = load_patch("100_one_player_plus.py")
    off = 416 << 7                                      # an x past the screen's right edge
    start = bytes.fromhex("49F9") + p100.HOLD_ENTRY.to_bytes(4, "big") + bytes.fromhex("38BC")
    drawhold = rom.data.find(start, 0x30600)            # patch 100's hold drawing: lea HOLD_ENTRY,a4 ; move.w #..,(a4)
    assert drawhold > 0 and rom.data.find(start, drawhold + 2) < 0, "patch 100's hold drawing"
    for old, what in ((bytes.fromhex("30FC7400"), "the sprite's x"), (bytes.fromhex("397C74000002"), "the entry's x")):
        hit = rom.data.find(old, drawhold, drawhold + 0x80)
        assert hit > 0 and rom.data.find(old, hit + 2, drawhold + 0x80) < 0, what
        rom.write(hit + 2, off.to_bytes(2, "big"), expect=b"\x74\x00",
                  why="patch 100's held piece: its stand-in x off screen (%s, 1P Plus)" % what)
    for at, sub, what in ((0x2030, 13, "won"), (0x2046, 17, "lost")):
        empty = rom.place_code(f"""
    move.b #{sub},108(%a6)
    tst.b 0x{p100.PLUS:X}
    beq.s 9f
    cmpa.l #0x{p100.P1_AREA:X},%a6
    bne.s 9f
    cmp.b #2,0x{p100.USER_MODE:X}
    bne.s 9f
    movem.l %d0-%d7/%a0-%a6,-(%sp)
    clr.b 0x{p100.HELD:X}
    clr.b 0x{p100.HOLD_USED:X}
    jsr 0x{drawhold:X}
    movem.l (%sp)+,%d0-%d7/%a0-%a6
9:  rts
""", why="1P Plus: the hold emptied as a floor is %s" % what)
        rom.write(at, jsr(empty), expect=bytes.fromhex("1D7C%04X006C" % sub),
                  why="a floor %s: the hold emptied, as NEXT is (1P Plus)" % what)
    old = bytes.fromhex("317C00200004" "30BC73A3" "4EB9")
    hit = rom.data.find(old, 0x30600)
    assert hit > 0 and rom.data.find(old, hit + 2) < 0, "patch 580's HOLD label routine"
    rom.write(hit + 8, (0x7000 + 29 * 32 + 31).to_bytes(2, "big"), expect=bytes.fromhex("73A3"),
              why="patch 100's old HOLD word: always to the hidden row 31 (1P Plus)")


COIN_CUT = 0x10CFFC             # spare RAM (between patch 580's KEPT, to 0x10CFFB, and REHEARSE): 1 = the title's
                                # build-up is to be cut (the first coin restarted it)


def mvs_first_coin(rom):
    """MVS: the first coin on the title (no credits before) had no coin sound and started the title over. The BIOS
    then calls the game's coin routine (it sets 0x10054F bit 0: the main loop plays sound 0x7F) and moves the game
    from the attract to the title, calling the game's start again (requests 2 and 3 share it, 0x115C): it clears the
    work RAM, the coin's flag with it, and runs the title from the top. Later coins come while it's already the title,
    so they only play the sound. Now the start keeps the coin's flag across its clear (in d1, which the clear
    doesn't use) and, when it was a coin, cuts the logo's build-up as a button press does (patch 050: straight to
    the finished title, without the whoosh) - a moment's blink to the same title, with the coin's sound."""
    coin_flag, sound, request = 0x10054F, 0x10054C, 0x10FDAE
    before, after = 0x11D0, 0x11F8                      # lea 0x100100,a0 (the clear) / move.b #7,sound (after it)
    keep = rom.place_code(f"""
    move.b 0x{coin_flag:X},%d1
    lea 0x100100,%a0
    rts
""", why="MVS first coin: the coin's flag kept across the start's RAM clear")
    rom.write(before, jsr(keep), expect=bytes.fromhex("41F900100100"), why="the start's RAM clear: the coin's flag kept")
    back = rom.place_code(f"""
    move.b #7,0x{sound:X}
    btst #0,%d1
    beq.s 9f
    cmp.b #3,0x{request:X}              | (the title with credits: the BIOS's request after a coin)
    bne.s 9f
    bset #0,0x{coin_flag:X}
    move.b #1,0x{COIN_CUT:X}
9:  rts
""", why="MVS first coin: the coin's sound, and the build-up cut")
    rom.write(after, jsr(back) + bytes.fromhex("4E71"), expect=bytes.fromhex("13FC00070010054C"),
              why="the start after its RAM clear: the first coin's sound and the build-up cut (MVS)")
    attract = 0x6F98                                    # jsr <patch 050's skip, and the chain before it>
    assert rom.u16(attract) == 0x4EB9
    prev = rom.u32(attract + 2)
    cut = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{COIN_CUT:X}
    beq.s 9f
    cmp.b #4,240(%a6)                   | the build-up: steps 4-8
    blo.s 9f
    clr.b 0x{COIN_CUT:X}
    cmp.b #8,240(%a6)
    bhi.s 9f
    move.b #8,240(%a6)                  | (as patch 050: step 8 with 3 frames left)
    move.w #3,232(%a6)
9:  rts
""", why="MVS first coin: the title's build-up cut")
    rom.write(attract, jsr(cut), expect=jsr(prev), why="attract dispatcher: the build-up cut after the first coin (MVS)")
    whoosh = 0x7328                                     # jsr <no_whoosh_when_the_build_up_is_skipped's code> + nops
    assert rom.u16(whoosh) == 0x4EB9
    prev = rom.u32(whoosh + 2)
    quiet = rom.place_code(f"""
    tst.b 0x{COIN_CUT:X}
    beq.s 9f
    rts                                | (the build-up is about to be cut: no whoosh)
9:  jmp 0x{prev:X}
""", why="MVS first coin: no build-up whoosh")
    rom.write(whoosh, jsr(quiet), expect=jsr(prev), why="attract step 3's whoosh: not before the first coin's cut (MVS)")


def bank_clears_only_in_the_vblank(rom):
    """Seen on the Analogue Pocket: a dotted line across the top of the 1P Plus how-to-play, and its first frames
    washed out. This patch's two second-bank clears (the how-to-play's, a piece a frame through its first 16 frames;
    the halfway select's) have to show that bank while they write it - fine in the vblank, but when a frame's work
    runs long the vblank code runs late (MAME: line 6 of the picture, once, at the how-to-play's start) and the bank's
    leftover colours show on those lines. Each clear now checks the video chip's line counter (0x3C0006, bits 7-15)
    first, and while the picture is being drawn it does nothing this frame ("not done yet" - the next frame does it).
    In the vblank: the counter at 0x1F0 or more, or under 0x108 (the picture starts at 0x110; a piece takes ~5 lines)."""
    for limit, what in ((16, "the how-to-play's"), (8, "the halfway select's")):
        hits = [h for h in range(0x30600, len(rom.data) - 12, 2)
                if rom.u32(h) == 0x70001039 and rom.u16(h + 8) == 0x0C00 and rom.u16(h + 10) == limit
                and rom.data[h + 12] == 0x64 and rom.u32(h + 14) == 0x13C0003A and rom.u16(h + 18) == 0x000F]
        # (moveq #0,d0 ; move.b <count>,d0 ; cmp.b #limit,d0 ; bhs.s ; move.b d0,0x3A000F - the bank shown)
        assert len(hits) == 1, "%s bank clear: %d found" % (what, len(hits))
        at = hits[0]
        count = rom.u32(at + 4)
        guard = rom.place_code(f"""
    move.w 0x3C0006,%d0
    lsr.w #7,%d0
    cmp.w #0x1F0,%d0
    bhs.s 1f
    cmp.w #0x108,%d0
    blo.s 1f
    addq.l #4,%sp                      | the picture's being drawn: back to the clear's caller, "not done yet"
    moveq #1,%d0
    rts
1:  moveq #0,%d0
    move.b 0x{count:X},%d0
    rts
""", why="%s second-bank clear: only in the vblank" % what)
        rom.write(at, jsr(guard) + bytes.fromhex("4E71"), expect=bytes(rom.data[at:at + 8]),
                  why="%s second-bank clear: the line checked first" % what)


def colours_never_while_drawn(rom):
    """Seen on the Analogue Pocket: static near the top of the screen on the 1P Plus how-to-play. Colours written
    while the picture is drawn show as speckles on real hardware (not in MAME). Found in MAME by watching every
    colour write against the line being drawn (0x3C0006), over 10 test recordings:
      * the vblank's colour code (this patch's colours, patch 550's shadow, 580's how-to-play colours, 390's ghost
        and meter, the obstacles' shades) runs late when a frame's work overruns (the how-to-play's start, scene
        changes): picture lines 1-56. Each now checks the line first; late, it waits for the next frame (they're
        all written every frame, or stay pending until done).
      * two one-off writes from the main loop at scene changes (580's how-to-play colours cleared to black at its
        end, 510's select colour): now wait for the vblank, interrupts held off for the few lines they take."""
    LINE_CHECK = """
    move.w 0x3C0006,%d0
    lsr.w #7,%d0
    cmp.w #0x100,%d0                   | the picture: lines 0x110-0x1EF (a margin: the writes take a few lines)
    blo.s 1f
    cmp.w #0x1F0,%d0
    blo.s 2f
"""
    # (a) the starts of this patch's two vblank blocks: tst.b HOME ; bne.w <skip all> -> late: Z clear
    starts = [h for h in range(0x30600, len(rom.data) - 16, 2)
              if rom.u16(h) == 0x4A39 and rom.u32(h + 2) == HOME and rom.u16(h + 6) == 0x6600
              and (rom.data[h + 10:h + 18] == bytes.fromhex("48E7F0F00C39003C")       # the select's / colours
                   or rom.data[h + 10:h + 16] == bytes.fromhex("4A390010C036")          # the how-to-play's end
                   and rom.u32(h + 20) == 0x48E7E0E0 and rom.u16(h + 24) == 0x1039 and rom.u32(h + 26) == HTP_STATE)]
    assert len(starts) == 2, ["%X" % h for h in starts]
    guard = rom.place_code(f"""
    move.l %d0,-(%sp)
{LINE_CHECK}
1:  move.l (%sp)+,%d0
    tst.b 0x{HOME:X}                   | (patch 590's "home console" flag, as the blocks read it)
    rts
2:  move.l (%sp)+,%d0
    move #0,%ccr                       | (Z clear: the block skipped this frame)
    rts
""", why="patch 590's vblank colours: not while the picture's drawn")
    for at in starts:
        rom.write(at, jsr(guard), expect=bytes(rom.data[at:at + 6]), why="patch 590's vblank block: the line first")

    # (b) the obstacles' shades (8 to 15 of the floor's sub-mode): its first move.w #0x2532,0x40020E
    hits = [h for h in range(0x30600, len(rom.data) - 8, 2) if rom.data[h:h + 8] == bytes.fromhex("33FC25320040020E")]
    assert len(hits) == 1, hits
    shades = rom.place_code(f"""
    move.l %d0,-(%sp)
{LINE_CHECK}
1:  move.l (%sp)+,%d0
    move.w #0x2532,0x40020E
    rts
2:  move.l (%sp)+,%d0
    addq.l #4,%sp                      | late: back to its caller (it's written every frame)
    rts
""", why="the obstacles' shades: not while the picture's drawn")
    rom.write(hits[0], jsr(shades) + bytes.fromhex("4E71"), expect=bytes.fromhex("33FC25320040020E"),
              why="the obstacles' shades: the line first")

    # (c) patch 390's ghost / meter colours: tst.b GHOST_PENDING ; beq.s ; ... ; jsr <the shades' routine> -
    # late: straight to that jsr (both stay pending)
    hits = [h for h in range(0x30600, len(rom.data) - 64, 2) if rom.u16(h) == 0x4A39 and rom.u32(h + 2) == GHOST_PENDING
            and rom.data[h + 6] == 0x67 and rom.u16(h + 8) == 0x4239 and rom.u32(h + 10) == GHOST_PENDING]
    assert len(hits) == 1, hits
    at = hits[0]
    calls = [h for h in range(at, at + 0x50, 2) if rom.u16(h) == 0x4EB9 and rom.u16(h + 6) == 0x4EF9]
    assert len(calls) == 1, calls
    ghost = rom.place_code(f"""
    move.l %d0,-(%sp)
{LINE_CHECK}
1:  move.l (%sp)+,%d0
    tst.b 0x{GHOST_PENDING:X}
    rts
2:  move.l (%sp)+,%d0
    addq.l #4,%sp
    jmp 0x{calls[0]:X}                 | late: left pending for the next frame
""", why="patch 390's ghost / meter colours: not while the picture's drawn")
    rom.write(at, jsr(ghost), expect=bytes(rom.data[at:at + 6]), why="patch 390's colours: the line first")

    WAIT = """
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr                  | (interrupts held off: the vblank's own work can't push this into the picture)
7:  move.w 0x3C0006,%d0
    lsr.w #7,%d0
    cmp.w #0x100,%d0
    blo.s 8f
    cmp.w #0x1F0,%d0
    blo.s 7b
8:
"""
    # (d) patch 580's how-to-play end: tst.b DRAWN ; beq.s ; tst.b ; bne.s ; clr.b DRAWN ; lea art_pals(pc),a0 ;
    # 4: move.l (a0)+,d0 ; beq.s 5f ; move.l d0,a1 ; moveq #14,d1 ; clr.w (a1)+ ; addq.l #2,a0 ; dbf ; bra.s 4b ; 5:
    drawn = 0x10CE0C
    hits = [h for h in range(0x30600, len(rom.data) - 32, 2) if rom.u16(h) == 0x4239 and rom.u32(h + 2) == drawn
            and rom.u16(h + 6) == 0x41FA and rom.data[h + 10:h + 18] == bytes.fromhex("2018670E2240720E")]
    assert len(hits) == 1, hits
    at = hits[0]
    table = at + 8 + int.from_bytes(rom.data[at + 8:at + 10], "big", signed=True)
    assert rom.data[at + 18:at + 28] == bytes.fromhex("4259548851C9FFFA60EE")
    blackout = rom.place_code(f"""
    clr.b 0x{drawn:X}
{WAIT}
    lea 0x{table:X},%a0
4:  move.l (%a0)+,%d0
    beq.s 5f
    move.l %d0,%a1
    moveq #14,%d1
6:  clr.w (%a1)+
    addq.l #2,%a0
    dbf %d1,6b
    bra.s 4b
5:  move.w (%sp)+,%sr
    add.l #{at + 28 - (at + 6)},(%sp)   | (past the old loop)
    rts
""", why="patch 580's how-to-play colours cleared: in the vblank")
    rom.write(at, jsr(blackout), expect=bytes(rom.data[at:at + 6]), why="patch 580's colours cleared: in the vblank")

    # (e) patch 510's select colour: move.b #1,<done> ; lea <colours>(pc),a0 ; lea 0x401E62,a1 ; moveq #13,d0 ;
    # 1: move.w (a0)+,(a1)+ ; dbf d0,1b
    hits = [h for h in range(0x30600, len(rom.data) - 32, 2) if rom.u32(h) == 0x13FC0001 and rom.u16(h + 8) == 0x41FA
            and rom.data[h + 12:h + 26] == bytes.fromhex("43F900401E62700D32D851C8FFFC")]
    assert len(hits) == 1, hits
    at = hits[0]
    done = rom.u32(at + 4)
    src = at + 10 + int.from_bytes(rom.data[at + 10:at + 12], "big", signed=True)
    select = rom.place_code(f"""
    move.b #1,0x{done:X}
{WAIT}
    lea 0x{src:X},%a0
    lea 0x401E62,%a1
    moveq #13,%d0
1:  move.w (%a0)+,(%a1)+
    dbf %d0,1b
    move.w (%sp)+,%sr
    add.l #{at + 26 - (at + 6)},(%sp)   | (past the old copy)
    rts
""", why="patch 510's select colour: in the vblank")
    rom.write(at, jsr(select) + bytes.fromhex("4E71"), expect=bytes(rom.data[at:at + 8]),
              why="patch 510's select colour: in the vblank")


def b_keeps_the_title_menu(rom):
    """B closed the title's main menu (back to the blinking PRESS START) - no use to a player, and odd on the arcade
    (the user, 2026-12-06). The main menu's input, in each of its three versions (patches 040, 080, 100 - 100's is the
    one used since 590's "home console" checks; the others kept consistent): btst #5,d1 ; bne.w close ; btst #4,d1 ;
    beq.w draw - each bne.w made two nops. B is still BACK inside OPTIONS; the menu still closes by its time-out."""
    hits = [h for h in range(0x30600, len(rom.data) - 16, 2)
            if rom.u32(h) == 0x08010005 and rom.u16(h + 4) == 0x6600 and rom.u32(h + 8) == 0x08010004
            and rom.u16(h + 12) == 0x6700]
    assert len(hits) == 3, ["%X" % h for h in hits]
    for h in hits:
        rom.write(h + 4, bytes.fromhex("4E714E71"), expect=bytes(rom.data[h + 4:h + 8]),
                  why="the title's main menu: B no longer closes it")


HTP_FADE = False                # the how-to-play's end: True = a fade out to black; False = a clean cut to black
HTP_FADE_STEP_FRAMES = 2        # (the fade) frames per brightness step (16 steps: 2 = about half a second)
HTP_SHOW_AFTER = 2              # frames the black holds once the select is up (its first frame had a black strip)
HTP_STATE = 0x10CDBC            # spare RAM: 0, 1 fading, 2 black (the select being put together)
HTP_COUNT = 0x10CDBD            # spare RAM: frames into the fade (then: frames since the select came up)
HTP_CLEARED = 0x10CDBE          # spare RAM: 512-byte pieces of the second colour bank cleared (16: all)
HTP_HOLD = 0x10CDBF             # spare RAM: frames black (a limit: shown again after 120 whatever happens)


def how_to_play_fade_out(rom):
    """The how-to-play -> character select changeover showed ~4 frames of the screen
    being taken apart and the select put together (the game does it while the picture is drawn) - whether the
    how-to-play was skipped (A) or ran out. Now, as the select's own exit: the how-to-play fades to black, the black
    holds while the game changes over, and the select shows once it's up.
      * The end waits: the how-to-play ends when its timer (238(a6)) is 0 (0x6F3E: tst.w ; bne.w <not yet>) - that
        test made a call that says "not yet" until the fade is black.
      * The fade: the screen's colours (every palette it shows - the game's from its colour table, patch 580's
        pictures', patch 550's shadow), a step darker every HTP_FADE_STEP_FRAMES frames, written into bank 0 (half
        of them each frame, from tables made here) in the vblank, after this patch's own colours.
      * The black: the second colour bank, cleared beforehand a piece a frame while the how-to-play is up, shown
        (the CPU's palette writes go there too meanwhile); then bank 0 again with the faded colours put back and
        the select's game colours (its ships, kids) written there from the table (as the select fades use them).
    Hooked into this patch's own vblank code (its last jump: so after its colours and before the game's vblank
    work). 1P Plus on the AES only (the ORIGINAL GAME's how-to-play as it was)."""
    plus, top_mode, mine = 0x10C036, 0x100546, MINE
    # the palettes the how-to-play shows (measured in MAME through a whole demo) and their colours
    def table(n):
        return [rom.u16(GAME_COLOURS + 32 * n + 2 * c) for c in range(1, 16)]
    sources = {n: table(n) for n in [0x00, 0x07] + list(range(0x10, 0x20)) + [0x23, 0x50, 0x51, 0x52, 0x60, 0x72,
                                                                             0xA0]}
    box580 = 0x400000 + 0x0D * 32 + 2              # patch 580: its boxes' 2 colours in palette 0x0D, its pictures'
    hits = [a for a in range(0x30600, len(rom.data) - 20, 2)   # in a list (lea art_pals(pc) after them)
            if rom.u16(a) == 0x33FC and rom.u32(a + 4) == box580 and rom.u16(a + 8) == 0x33FC
            and rom.u32(a + 12) == box580 + 2 and rom.u16(a + 16) == 0x41FA]
    assert len(hits) == 1, "patch 580's colours: %d found" % len(hits)
    a = hits[0]
    sources[0x0D] = [rom.u16(a + 2), rom.u16(a + 10)] + table(0x0D)[2:]
    p = a + 18 + int.from_bytes(rom.data[a + 18:a + 20], "big", signed=True)
    while rom.u32(p):
        n, rest = divmod(rom.u32(p) - 0x400002, 32)
        assert rest == 0
        sources[n] = [rom.u16(p + 4 + 2 * c) for c in range(15)]
        p += 34
    shown550, first550 = 0x10CE00, 0x400000 + 0xF4 * 32 + 2     # patch 550's shadow colour (590's vblank writes it)
    hits = [h for h in range(0x30600, len(rom.data) - 16, 2) if rom.u16(h) == 0x4A39 and rom.u32(h + 2) == shown550
            and rom.data[h + 6] == 0x60 and rom.u16(h + 8) == 0x0C79 and rom.u32(h + 12) == first550]
    assert len(hits) == 1, hits
    sources[0xF4] = [rom.u16(hits[0] + 10)] * 15
    # a patch's vblank recolour in a 1P Plus floor (sub-modes 8-15: palettes 0x10 / 0x26, after this code each frame):
    # tst.b PLUS ; beq.s ; tst.b SYSTEM_MODE ; bne.s ; cmp.b #8 ; bcs.s ; cmp.b #15 ; bhi.s ; move.w #c,<palette> ...
    gate = bytes.fromhex("4A390010C036") 
    recolour = [h for h in range(0x30600, len(rom.data) - 40, 2) if rom.data[h:h + 6] == gate
                and rom.data[h + 6] == 0x67 and rom.data[h + 8:h + 14] == bytes.fromhex("4A390010FD82")
                and rom.data[h + 16:h + 20] == bytes.fromhex("0C390008") and rom.u16(h + 36) == 0x33FC]
    assert len(recolour) == 1, "the floor's recolour (palettes 0x10 / 0x26): %d found" % len(recolour)
    r = recolour[0] + 36
    while rom.u16(r) == 0x33FC:
        n, c = divmod(rom.u32(r + 4) - 0x400000, 32)
        sources.setdefault(n, table(n))[c // 2 - 1] = rom.u16(r + 2)
        r += 8
    pals = sorted(sources)
    every = [n for n in pals if n in (0x0C, 0x0D, 0x0E, 0x0F, 0xF4) or n >= 0xF8]   # (590's vblank rewrites these
    others = [n for n in pals if n not in every]                                     # each frame, before this)
    halves = (every + others[:len(others) // 2], every + others[len(others) // 2:])
    print("  (the how-to-play fade's palettes: %s)" % " ".join("%02X" % n for n in pals))

    def scaled(c, k):                  # brightness k of 16 (590's fade: the 4-bit channels, no low bits)
        r, g, b = (c >> 8) & 15, (c >> 4) & 15, c & 15
        f = lambda v: (v * k + 8) // 16
        return f(r) << 8 | f(g) << 4 | f(b)
    words = lambda ws: "".join("    .word %s\n" % ", ".join("0x%04X" % w for w in ws[i:i + 15])
                               for i in range(0, len(ws), 15))
    level_data = "".join(f"lv{k}_{h}:\n" + words([scaled(c, k) for n in halves[h] for c in sources[n]])
                         for k in range(1, 16) for h in (0, 1))
    full_data = "".join(f"full_{h}:\n" + words([c for n in halves[h] for c in sources[n]]) for h in (0, 1))
    select_pals = (0x46, 0x47, 0x48, 0x30, 0x32)  # the select's game colours (as its fades use: FADE_PALETTES)
    select_data = "sel:\n" + words([c for n in select_pals for c in table(n)])
    lists = "".join(f"list_{h}:\n" + "".join("    .long 0x%X\n" % (0x400002 + 32 * n) for n in halves[h])
                    + "    .long 0\n" for h in (0, 1))
    lists += "list_sel:\n" + "".join("    .long 0x%X\n" % (0x400002 + 32 * n) for n in select_pals) + "    .long 0\n"
    # brightness for frame d1 of the fade: 15 - d1 / steps (0: black); its tables: lv<k>_<half>
    level_table = "levels:\n" + "".join(f"    .long lv{k}_0, lv{k}_1\n" for k in range(15, 0, -1))
    if not HTP_FADE:                   # (the cut: no fade tables - the code that reads them isn't reached)
        level_data = "".join(f"lv{k}_{h}:\n" for k in range(1, 16) for h in (0, 1))

    # 590's vblank code ends: movem.l (sp)+,d0-d3/a0-a3 ; jmp <the rest of the vblank>
    tail = [h for h in range(0x30600, len(rom.data) - 12, 2) if rom.data[h:h + 6] == bytes.fromhex("4CDF0F0F4EF9")]
    assert len(tail) == 1, "patch 590's vblank code's last jump: %d found" % len(tail)
    rest = rom.u32(tail[0] + 6)
    steps = HTP_FADE_STEP_FRAMES
    vb = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 99f
    tst.b 0x{plus:X}
    beq.w 99f
    movem.l %d0-%d2/%a0-%a2,-(%sp)
    move.b 0x{HTP_STATE:X},%d0
    bne.s 20f
    cmp.b #1,0x{top_mode:X}            | idle: the second bank cleared a piece a frame while the how-to-play's up
    bne.s 10f
    bsr.w clear_piece
    bra.w 90f
10: clr.b 0x{HTP_CLEARED:X}
    bra.w 90f
20: clr.b 0x{METER_PENDING:X}          | (patch 390's colours held off meanwhile)
    clr.b 0x{GHOST_PENDING:X}
    cmp.b #1,%d0
    bne.w 40f
    cmp.b #1,0x{top_mode:X}            | (the how-to-play gone some other way: the colours put back)
    bne.w 41f
    bsr.w clear_piece                  | the fade (once the bank's clear)
    bne.w 90f
{'' if HTP_FADE else '    bra.w 30f                          | (no fade: straight to black)'}
    moveq #0,%d1
    move.b 0x{HTP_COUNT:X},%d1
    addq.b #1,0x{HTP_COUNT:X}
    move.w %d1,%d2
    divu #{steps},%d2
    cmp.w #15,%d2
    bhs.s 30f
    lsl.w #3,%d2
    lea levels(%pc),%a0
    btst #0,%d1
    beq.s 21f
    move.l 4(%a0,%d2.w),%a0
    lea list_1(%pc),%a1
    bra.s 22f
21: move.l (%a0,%d2.w),%a0
    lea list_0(%pc),%a1
22: bsr.w copy
    bra.w 90f
30: move.b #2,0x{HTP_STATE:X}          | black: the second bank shown
    clr.b 0x{HTP_COUNT:X}
    clr.b 0x{HTP_HOLD:X}
    bra.s 45f
40: addq.b #1,0x{HTP_HOLD:X}           | the black: until the select's been up HTP_SHOW_AFTER frames
    cmp.b #120,0x{HTP_HOLD:X}
    bhs.w 41f
    tst.b 0x{mine:X}
    beq.s 45f
    addq.b #1,0x{HTP_COUNT:X}
    cmp.b #{HTP_SHOW_AFTER},0x{HTP_COUNT:X}
    bls.s 45f
41: lea full_0(%pc),%a0                | shown again: bank 0, the colours put back, the select's
    lea list_0(%pc),%a1
    bsr.s copy
    lea full_1(%pc),%a0
    lea list_1(%pc),%a1
    bsr.s copy
    lea sel(%pc),%a0
    lea list_sel(%pc),%a1
    bsr.s copy
    clr.b 0x{HTP_STATE:X}
    clr.b 0x{HTP_CLEARED:X}
    bra.s 90f
45: move.b %d0,0x3A000F
90: movem.l (%sp)+,%d0-%d2/%a0-%a2
99: jmp 0x{rest:X}

copy:                                  | a0: colours, a1: palette list (15 colours each, into bank 0)
    move.l (%a1)+,%d0
    beq.s 9f
    move.l %d0,%a2
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    move.w (%a0)+,(%a2)+
    bra.s copy
9:  rts

clear_piece:                           | the second bank: its next 512 bytes cleared; Z clear while some is left
    moveq #0,%d0
    move.b 0x{HTP_CLEARED:X},%d0
    cmp.b #16,%d0
    bhs.s 2f
    move.b %d0,0x3A000F
    lsl.w #8,%d0
    add.w %d0,%d0
    lea 0x400000,%a0
    add.w %d0,%a0
    moveq #0,%d1
    moveq #15,%d2
1:  move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    dbf %d2,1b
    move.b %d0,0x3A001F
    addq.b #1,0x{HTP_CLEARED:X}
    moveq #1,%d0
    rts
2:  moveq #0,%d0
    rts
    .even
{lists}{level_table}{level_data}{full_data}{select_data}""", why="1P Plus how-to-play: its fade out to black (the vblank)")
    rom.write(tail[0] + 4, bytes.fromhex("4EF9") + vb.to_bytes(4, "big"),
              expect=bytes.fromhex("4EF9") + rest.to_bytes(4, "big"),
              why="patch 590's vblank code: on through the how-to-play's fade")

    # the end waits for the fade: tst.w 238(a6) ; bne.w <not yet> -> jsr <check> ; bne.s <not yet>
    at = 0x6F3E
    old = bytes.fromhex("4A6E00EE" "66000052")
    check = rom.place_code(f"""
    tst.w 238(%a6)
    bne.s 9f                           | (not yet: Z clear)
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 8f
    tst.b 0x{plus:X}
    beq.s 8f
    cmp.b #2,0x{HTP_STATE:X}           | black: on to the select
    beq.s 8f
    tst.b 0x{HTP_STATE:X}
    bne.s 7f
    move.b #1,0x{HTP_STATE:X}          | the fade starts
    clr.b 0x{HTP_COUNT:X}
7:  and.b #0xFB,%ccr                   | (Z clear: not yet)
    rts
8:  or.b #4,%ccr                       | (Z set: the end)
9:  rts
""", why="1P Plus how-to-play: its end waits for the fade out")
    rom.write(at, jsr(check) + bytes.fromhex("6650"), expect=old,
              why="the how-to-play's end: after its fade out (1P Plus)")
    hold = rom.place_code(f"""
    tst.b 0x{HTP_STATE:X}              | (the how-to-play's fade: these two left to it - Z set: skipped)
    bne.s 1f
    tst.b 0x{plus:X}
    rts
1:  or.b #4,%ccr
    rts
""", why="the floor's recolour: not during the how-to-play's fade (1P Plus)")
    rom.write(recolour[0], jsr(hold), expect=gate, why="the floor's recolour: held off during the how-to-play's fade")


NAME_DIM = 0.4                  # 1P Plus name entry after losing a floor: the well's blocks at this brightness (1 = as
                                # they are, 0 = black) so the white letters read over them
NAME_DIM_PALETTES = (0x21, 0x50)   # the well's sprites' palettes then (the grey blocks; 0x50 the other well sprites)
NAME_DIMMED = 0x10CDB0          # spare RAM: 1 while they're dimmed


def name_entry_blocks_dimmed(rom):
    """In 1 PLAYER PLUS the name entry after a lost
    floor (P1 sub-mode 19, not after the ending - patch 530's AFTER_ENDING) is printed over the greyed-out well, and
    the white letters ran into the grey blocks. Their palettes are dimmed while it's up, put back after. Written in
    the vblank (the hook patches 270 / 390 / 590 use); the colours from the game's colour table, never read back
    from the video chip (unreliable on real hardware) - the game never changes these two during the name entry."""
    vblank, p1_sub, plus, after_ending = 0x1308, 0x10066C, 0x10C036, 0x10CC0A

    def dim(c):
        rgb = [((c >> s) & 15) * 2 + ((c >> b) & 1) for s, b in ((8, 14), (4, 13), (0, 12))]   # 5 bits each
        r, g, b = [int(v * NAME_DIM) for v in rgb]
        return (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | (r >> 1) << 8 | (g >> 1) << 4 | (b >> 1)

    normal = [rom.u16(GAME_COLOURS + 32 * p + 2 * c) for p in NAME_DIM_PALETTES for c in range(1, 16)]
    dimmed = [dim(c) for c in normal]
    words = lambda ws: ", ".join("0x%04X" % w for w in ws)
    copies = "".join(f"""
    lea 0x{0x400000 + 32 * p + 2:X},%a1
    moveq #14,%d1
1{i}: move.w (%a0)+,(%a1)+
    dbf %d1,1{i}b""" for i, p in enumerate(NAME_DIM_PALETTES))
    assert rom.u16(vblank) == 0x4EB9
    prev = rom.u32(vblank + 2)
    code = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    tst.b 0x{plus:X}
    beq.s 9f
    movem.l %d0-%d1/%a0-%a1,-(%sp)
    moveq #0,%d0                       | dimmed wanted: the name entry after a lost floor...
    move.b 0x{p1_sub:X},%d1
    cmp.b #19,%d1
    bne.s 1f
    tst.b 0x{after_ending:X}
    bne.s 2f
    moveq #1,%d0
    bra.s 2f
1:  tst.b 0x{NAME_DIMMED:X}            | ...and on through 20-22 (the well stays up a few frames into CONTINUE;
    beq.s 2f                           | nothing CONTINUE shows uses these two)
    cmp.b #20,%d1
    blo.s 2f
    cmp.b #22,%d1
    bhi.s 2f
    moveq #1,%d0
2:  cmp.b 0x{NAME_DIMMED:X},%d0
    beq.s 8f
    move.b %d0,0x{NAME_DIMMED:X}
    lea normal(%pc),%a0
    tst.b %d0
    beq.s 3f
    lea dimmed(%pc),%a0
3:{copies}
8:  movem.l (%sp)+,%d0-%d1/%a0-%a1
9:  rts
normal: .word {words(normal)}
dimmed: .word {words(dimmed)}
""", why="1P Plus name entry: the well's blocks dimmed (the vblank)")
    rom.write(vblank, jsr(code), expect=jsr(prev), why="the vblank: the name entry's dimmed blocks (1P Plus)")
    best_players_flash_in_the_vblank(rom)


FLASH_PENDING = 0x10CDB1        # spare RAM: 1 when the new entry's colours wait for the vblank
FLASH_COLOURS = 0x10CDB2        # spare RAM: those 5 colours (to 0x10CDBB)


def best_players_flash_in_the_vblank(rom):
    """Seen on real hardware: BEST PLAYERS after a game with a new entry showed a static line near
    the top. The new entry's row flashes: the main loop writes 5 colours of palette 0x0A (colours 10-14, 0x400154)
    each frame (0x7868) - mid-screen, lines 27-31 in MAME. In 1 PLAYER PLUS (AES) they go to RAM instead and are
    written in the vblank (the hook above). (ORIGINAL GAME and the MVS as they were.)"""
    vblank, plus, at, colours = 0x1308, 0x10C036, 0x7868, 0x400154
    redirect = rom.place_code(f"""
    lea 0x{colours:X},%a0
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    tst.b 0x{plus:X}
    beq.s 9f
    move.b #1,0x{FLASH_PENDING:X}
    lea 0x{FLASH_COLOURS:X},%a0
9:  rts
""", why="BEST PLAYERS' new entry flash (1P Plus): its colours to RAM, for the vblank")
    rom.write(at, jsr(redirect), expect=bytes.fromhex("41F9") + colours.to_bytes(4, "big"),
              why="BEST PLAYERS' new entry flash: where its colours go (1P Plus: RAM)")
    assert rom.u16(vblank) == 0x4EB9
    prev = rom.u32(vblank + 2)
    code = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{FLASH_PENDING:X}
    beq.s 9f
    clr.b 0x{FLASH_PENDING:X}
    move.l 0x{FLASH_COLOURS:X},0x{colours:X}
    move.l 0x{FLASH_COLOURS + 4:X},0x{colours + 4:X}
    move.w 0x{FLASH_COLOURS + 8:X},0x{colours + 8:X}
9:  rts
""", why="BEST PLAYERS' new entry flash (1P Plus): written in the vblank")
    rom.write(vblank, jsr(code), expect=jsr(prev), why="the vblank: BEST PLAYERS' new entry flash (1P Plus)")


def shadows_through_the_name_entry(rom):
    """The NEXT pieces' drop shadows (patch 550) vanished when the name entry came up - 550
    shows them only in P1 sub-modes 8-12 (in the scenes the game uses NEXT's sprites for the kid). Now also through
    the grey-out and the name entry after a lost floor (17-20, not after the ending - the pieces are put away
    there). 550's check (cmp.b #8 ; blo.s ; cmp.b #12 ; bhi.s ; moveq #1,d3) made one call."""
    p1_sub, after_ending = 0x10066C, 0x10CC0A
    sub = p1_sub.to_bytes(4, "big")
    hits = [h for h in range(0x30600, len(rom.data) - 24, 2)
            if rom.data[h:h + 4] == bytes.fromhex("0C390008") and rom.data[h + 4:h + 8] == sub
            and rom.data[h + 8] == 0x65 and rom.data[h + 10:h + 14] == bytes.fromhex("0C39000C")
            and rom.data[h + 14:h + 18] == sub and rom.data[h + 18] == 0x62 and rom.u16(h + 20) == 0x7601]
    assert len(hits) == 1, "patch 550's floor check: %d found" % len(hits)
    at = hits[0]
    code = rom.place_code(f"""
    cmp.b #8,0x{p1_sub:X}
    blo.s 9f
    cmp.b #12,0x{p1_sub:X}
    bls.s 1f
    cmp.b #17,0x{p1_sub:X}             | the grey-out and the name entry after a lost floor
    blo.s 9f
    cmp.b #20,0x{p1_sub:X}
    bhi.s 9f
    tst.b 0x{after_ending:X}
    bne.s 9f
1:  moveq #1,%d3
9:  rts
""", why="1P Plus: the pieces' shadows through the grey-out and the name entry too")
    rom.write(at, jsr(code) + bytes.fromhex("4E71") * 8, expect=bytes(rom.data[at:at + 22]),
              why="patch 550's floor check: the grey-out and the name entry too (1P Plus)")


def no_whoosh_when_the_build_up_is_skipped(rom):
    """Start during the story, or BACK from OPTIONS, comes back to the finished
    title (patch 050 cuts the logo's build-up), but the build-up's whoosh (sound 0xFD, the sound test's FX #30) still
    played over it: attract step 3 asks for it as it hands over to step 4, and 050 makes its cut only after. Both
    come with patch 040's "open the menu once the title is up" note (PENDING) - with it set, no whoosh. (AES only;
    the title's other ways in - power on, after the high scores or the story - keep it.)"""
    at, pending, sound, queue = 0x7328, 0x10C004, 0x10054C, 0x8BD2
    old = bytes.fromhex("13FC00FD0010054C") + bytes.fromhex("4EBA") + (queue - (at + 10)).to_bytes(2, "big")
    code = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 1f
    tst.b 0x{pending:X}
    beq.s 1f
    rts                                | (the build-up is about to be cut: no whoosh)
1:  move.b #0xFD,0x{sound:X}
    jmp 0x{queue:X}
""", why="the title's build-up whoosh: not when Start / BACK skips the build-up (AES)")
    rom.write(at, jsr(code) + bytes.fromhex("4E714E714E71"), expect=old,
              why="attract step 3's whoosh: through the skip check (AES)")


def ending_layout_from_its_first_frame(rom):
    """The ending's first 2 frames showed the old score panel. On the frame P1's sub-mode
    goes 25 -> 26, patch 290's copy of it (SUB_FRAME, which patches 130 / 170 read) said 26, and patch 500's
    "say 12 in the ending" didn't run until the next frame - so the HUD dropped for a frame and the game's own panel
    text showed. Now the copy itself says 12 in the ending (and the small next pieces are put away, as 500 does).
    Hooked at 290's copy (patch 435's stub, called with jsr + 2 nops)."""
    sub_frame, p1_sub, plus, ready = 0x10C05F, 0x10066C, 0x10C036, 0x10C051
    copy = bytes.fromhex("13F9") + p1_sub.to_bytes(4, "big") + sub_frame.to_bytes(4, "big")
    calls = [a for a in range(0x30600, len(rom.data) - 10, 2)
             if rom.data[a:a + 2] == b"\x4E\xB9" and rom.data[a + 6:a + 10] == bytes.fromhex("4E714E71")
             and copy in rom.data[rom.u32(a + 2):rom.u32(a + 2) + 96]]
    assert len(calls) == 1, "patch 435's stub for the frame's copy of the sub-mode: %d found" % len(calls)
    stub = rom.u32(calls[0] + 2)
    code = rom.place_code(f"""
    jsr 0x{stub:X}
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    tst.b 0x{plus:X}
    beq.s 9f
    cmp.b #26,0x{p1_sub:X}
    bne.s 9f
    move.b #12,0x{sub_frame:X}         | the ending: "a floor" to patches 130 / 170 from its first frame
    clr.b 0x{ready:X}
9:  rts
""", why="1P Plus ending: the new layout from its very first frame")
    rom.write(calls[0], jsr(code), expect=jsr(stub),
              why="patch 290's copy of the sub-mode: the ending says 'a floor' at once (1P Plus)")


def lower_the_ships(rom):
    """SHIP_DROP / NAME_DROP: patch 510's ships' y (move.w #76,d1 ; cmp.b #kid,<KID>) and its names' fix places
    (move.w #<fix address>,(a4) in its code) changed in place - same sizes."""
    old_y, kid = 76, 0x100909
    starts = []
    for i in range(2):
        hits = [h for h in range(0x30600, len(rom.data) - 12, 2)
                if rom.data[h:h + 12] == bytes.fromhex("323C%04X0C39%04X" % (old_y, i)) + kid.to_bytes(4, "big")]
        assert len(hits) == 1, hits
        rom.write(hits[0] + 2, (old_y + SHIP_DROP).to_bytes(2, "big"), expect=old_y.to_bytes(2, "big"),
                  why="patch 510's ship %d: SHIP_DROP px lower" % i)
        starts.append(hits[0])
    if NAME_DROP:
        cells = {0x7000 + (c + k) * 32 + 7 + h for c in (6, 31) for k in range(3) for h in range(2)}
        hits = [h for h in range(min(starts), min(starts) + 0x1000, 2)
                if rom.u16(h) == 0x38BC and rom.u16(h + 2) in cells]
        assert len(hits) == 36, len(hits)
        for h in hits:
            v = rom.u16(h + 2)
            rom.write(h + 2, (v + NAME_DROP).to_bytes(2, "big"), expect=v.to_bytes(2, "big"),
                      why="patch 510's names: NAME_DROP rows lower")
    # patch 510's red names hidden (the frames carry the names now): each letter's word (move.w #word,2(a4)) blank
    cells = {0x7000 + (c + k) * 32 + 7 + NAME_DROP + h for c in (6, 31) for k in range(3) for h in range(2)}
    hits = [h for h in range(min(starts), min(starts) + 0x1000, 2)
            if rom.u16(h) == 0x38BC and rom.u16(h + 2) in cells]
    assert len(hits) == 36, len(hits)
    for h in hits:
        assert rom.u16(h + 4) == 0x397C and rom.u16(h + 8) == 2
        v = rom.u16(h + 6)
        if v != 0x00FF:
            rom.write(h + 6, b"\x00\xFF", expect=v.to_bytes(2, "big"), why="patch 510's names: hidden (the frames)")


def colours_in_the_vblank(rom, pals, fade_palettes, own_colours):
    """Seen on a BackBit: static lines near the top of the screen from the how-to-play on, in play too
    (not in MAME) - colours read or written while the picture is drawn. Three did it, each frame:
      * patch 550's pieces' shadow colour: checked (a read) from the sprite set-up list, which runs on into the
        picture (MAME lines 38-230) - its check skipped, the colour written here instead;
      * patch 580's how-to-play: its boxes' and pictures' colours written from the main loop (lines 27-184) - its
        writes skipped (a jump over them, same size), written here instead while it's up;
      * this patch's own colours (from the main loop) - written here instead while the select is up.
    Here = first thing in the vblank (the hook patches 270 / 390 use), before the game's long vblank work.
    The fades' colours come from the ROM, not read back from bank 0: on real hardware the halfway's fade in climbed
    to white and then jumped to the picture (seen on a BackBit) - its reads of bank 0 came back
    wrong there (not in MAME; the fade out, reading the same way, looked right). Each palette's 15 colours: this
    patch's own (as written each frame), or the game's colour table (GAME_COLOURS) - checked against bank 0 in MAME
    on both selects (every one matched)."""

    # patch 550: tst.b SHOWN ; beq.s 9f ; cmp.w #colour,<palette 0xF4's colour 1> -> the beq made a bra
    shown550, first550 = 0x10CE00, 0x400000 + 0xF4 * 32 + 2
    hits = [h for h in range(0x30600, len(rom.data) - 16, 2) if rom.u16(h) == 0x4A39 and rom.u32(h + 2) == shown550
            and rom.data[h + 6] == 0x67 and rom.u16(h + 8) == 0x0C79 and rom.u32(h + 12) == first550]
    assert len(hits) == 1, hits
    at = hits[0]
    colour550 = rom.u16(at + 10)
    rom.write(at + 6, b"\x60", expect=b"\x67", why="patch 550's shadow colour: written in the vblank instead")

    # patch 580: cmp.w #c0,<palette 0x0D's colour 1> ; beq.s ; move.w #c0,.. ; move.w #c1,.. ; lea art_pals(pc),a0 ;
    # 4: move.l (a0)+,d0 ; beq.s <past the loop> ... -> the cmp made a bra.w past the loop (and 2 nops)
    drawn580, box580 = 0x10CE0C, 0x400000 + 0x0D * 32 + 2
    hits = [h for h in range(0x30600, len(rom.data) - 40, 2)
            if rom.u16(h) == 0x0C79 and rom.u32(h + 4) == box580 and rom.data[h + 8] == 0x67]
    assert len(hits) == 1, hits
    at = hits[0]
    c0 = rom.u16(at + 2)
    assert rom.u16(at + 10) == 0x33FC and rom.u16(at + 12) == c0 and rom.u32(at + 14) == box580
    assert rom.u16(at + 18) == 0x33FC and rom.u32(at + 22) == box580 + 2
    c1 = rom.u16(at + 20)
    lea = at + 26
    assert rom.u16(lea) == 0x41FA
    art_pals = lea + 2 + int.from_bytes(rom.data[lea + 2:lea + 4], "big", signed=True)
    assert rom.u16(lea + 4) == 0x2018 and rom.data[lea + 6] == 0x67
    past = lea + 8 + int.from_bytes(rom.data[lea + 7:lea + 8], "big", signed=True)
    old = bytes(rom.data[at:at + 8])
    rom.write(at, bytes.fromhex("6000") + (past - at - 2).to_bytes(2, "big") + bytes.fromhex("4E714E71"), expect=old,
              why="patch 580's how-to-play colours: written in the vblank instead")

    print("  (the halfway fade's palettes: %s)" % " ".join("%02X" % n for n in fade_palettes))
    half = (len(fade_palettes) + 1) // 2
    def source(n):                     # a palette's 15 colours, as they'll be in bank 0 on the select
        if n in own_colours:
            ws = list(own_colours[n])
            return ws + [0] * (15 - len(ws))
        assert n < 0xBB, "palette %02X: not this patch's, past the game's colour table" % n
        return [rom.u16(GAME_COLOURS + 32 * n + 2 * c) for c in range(1, 16)]
    entry = lambda n: "    .long 0x%X, src_%02X\n" % (0x400000 + 32 * n + 2, n)
    lists = "fade_list:\n" + "".join(entry(n) for n in fade_palettes[:half]) + \
        "    .long 0\nfade_list2:\n" + "".join(entry(n) for n in fade_palettes[half:]) + \
        "    .long 0\n" + "".join("src_%02X:\n    .word %s\n" % (n, ", ".join("0x%X" % w for w in source(n)))
                               for n in fade_palettes) + \
        "fade_levels:\n" + "".join("    .byte %s\n" % ", ".join(str((c * k + 8) // 16) for c in range(16)) for k in range(16))
    VBLANK_START = 0x1308
    assert rom.u16(VBLANK_START) == 0x4EB9
    prev = rom.u32(VBLANK_START + 2)
    out_frames = 16 * FADE_STEP_FRAMES
    code = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    movem.l %d0-%d3/%a0-%a3,-(%sp)
    cmp.b #60,0x{P1_LEVEL:X}           | (the halfway's fade: allowed again once the level is past 60)
    beq.s 22f
    clr.b 0x{FADE_DONE:X}
22: tst.b 0x{PLUS:X}                   | this patch's fades use the second colour bank: cleared to black a piece
    beq.w 30f                          | a frame beforehand (the god scene's last frames, or the select's)
    tst.b 0x{FADE:X}
    bne.w 30f
    tst.b 0x{FADING_OUT:X}
    bne.w 30f
    cmp.b #25,0x{P1_SUB:X}             | the halfway: the god scene ending
    bne.s 24f
    cmp.b #60,0x{P1_LEVEL:X}
    bne.s 24f
    tst.b 0x{FADE_DONE:X}              | (once only)
    bne.s 24f
    bsr.w clear_piece
    bne.s 30f
    cmp.b #16,0x{WELL_FADE:X}          | its last frame (the game moves on when this reaches 15): the fade in starts
    bne.s 30f
{'    move.b #1,0x%X' % FADE if HALFWAY_FADE_IN else '    nop'}
    move.b #1,0x{FADE_DONE:X}
    clr.b 0x{FADE_COUNT:X}
    bra.s 30f
24: tst.b 0x{MINE:X}                   | the select up: the fade out starts in its last frames
    beq.s 21f
""" + ("" if FADE_OUT else "    bra.s 30f\n") + f"""
    bsr.w clear_piece
    bne.s 30f
    tst.w 0x{SELECT_PICKED:X}
    beq.s 30f
    cmp.w #{out_frames},0x{SELECT_TIMER:X}
    bhi.s 30f
    move.b #1,0x{FADING_OUT:X}
    clr.b 0x{OUT_COUNT:X}
    bra.s 30f
21: clr.b 0x{BANK_CLEARED:X}
30: move.b %d0,0x3A001F                | (our colours below: into bank 0)
    tst.b 0x{shown550:X}               | patch 550: the pieces' shadow colour
    beq.s 1f
    lea 0x{first550:X},%a1
    moveq #14,%d0
2:  move.w #0x{colour550:X},(%a1)+
    dbf %d0,2b
1:  tst.b 0x{drawn580:X}               | patch 580: the how-to-play's colours
    beq.s 3f
    move.w #0x{c0:X},0x{box580:X}
    move.w #0x{c1:X},0x{box580 + 2:X}
    lea 0x{art_pals:X},%a0
4:  move.l (%a0)+,%d0
    beq.s 3f
    move.l %d0,%a1
    moveq #14,%d1
5:  move.w (%a0)+,(%a1)+
    dbf %d1,5b
    bra.s 4b
3:
6:  tst.b 0x{MINE:X}                   | this patch: the select's colours
    beq.w 8f
{pals}
8:  tst.b 0x{FADE:X}                   | the fade in: black, then the select's colours copied into bank 1 a step
    beq.w 49f                          | brighter each time
    clr.b 0x{METER_PENDING:X}
    clr.b 0x{GHOST_PENDING:X}
    moveq #0,%d0
    move.b 0x{FADE_COUNT:X},%d0
    addq.b #1,0x{FADE_COUNT:X}
    sub.w #{FADE_BLACK},%d0
    bmi.w {'46f' if FADE_TEST_FULL else '48f'}
    move.w %d0,%d3                     | (d3 bit 0: which half of the palettes)
    divu #{FADE_IN_STEP_FRAMES},%d0
    and.l #0xFFFF,%d0
    addq.w #1,%d0
    cmp.w #16,%d0
    bhs.w 47f
{'46: moveq #16,%d0' + chr(10) + '    move.b 0x' + format(FADE_COUNT, 'X') + ',%d3' if FADE_TEST_FULL else ''}
    bsr.w fade_copy
    bra.s 48f
47: clr.b 0x{FADE:X}                   | full brightness: bank 0 shown again. Bank 1 is not cleared again for the
    move.b %d0,0x3A001F                | fade out (BANK_CLEARED stays 8): the fade in only wrote palettes the fade
    bra.w 59f                          | out rewrites. (A try at fading in bank 0 itself, no switching: the flash
48: move.b %d0,0x3A000F                | stayed and the god scene's last frames broke up.)
    bra.w 59f
49: tst.b 0x{FADING_OUT:X}             | the fade out: the select's colours copied into bank 1 a step darker each
    beq.w 59f                          | time, then black a while (the map coming up), then bank 0 again
    clr.b 0x{METER_PENDING:X}
    clr.b 0x{GHOST_PENDING:X}
    moveq #0,%d0
    move.b 0x{OUT_COUNT:X},%d0
    addq.b #1,0x{OUT_COUNT:X}
    move.w %d0,%d3
    cmp.w #{out_frames + FADE_OUT_HOLD},%d0
    bhs.s 57f
    divu #{FADE_STEP_FRAMES},%d0
    and.l #0xFFFF,%d0
    cmp.w #16,%d0
    bhs.s 58f
    neg.w %d0
    add.w #15,%d0                      | brightness 15 down to 0
    bsr.w fade_copy
    cmp.b #1,0x{OUT_COUNT:X}           | (its first frame copied only half the palettes: bank 0 still shown)
    bne.s 58f
    move.b %d0,0x3A001F
    bra.s 59f
58: move.b %d0,0x3A000F
    bra.s 59f
57: clr.b 0x{FADING_OUT:X}
    clr.b 0x{BANK_CLEARED:X}
    move.b %d0,0x3A001F
59: movem.l (%sp)+,%d0-%d3/%a0-%a3
9:  jmp 0x{prev:X}

clear_piece:                           | bank 1: its next eighth (1 KB) cleared; Z clear while some is left to do
    moveq #0,%d0
    move.b 0x{BANK_CLEARED:X},%d0
    cmp.b #8,%d0
    bhs.s 2f
    move.b %d0,0x3A000F
    moveq #10,%d1
    lsl.l %d1,%d0
    lea 0x400000,%a1
    add.l %d0,%a1
    moveq #0,%d1
    moveq #31,%d2
1:  move.l %d1,(%a1)+
    move.l %d1,(%a1)+
    move.l %d1,(%a1)+
    move.l %d1,(%a1)+
    move.l %d1,(%a1)+
    move.l %d1,(%a1)+
    move.l %d1,(%a1)+
    move.l %d1,(%a1)+
    dbf %d2,1b
    move.b %d0,0x3A001F
    addq.b #1,0x{BANK_CLEARED:X}
    moveq #1,%d0                       | (Z clear: not done yet)
    rts
2:  moveq #0,%d0                       | (Z set: all clear)
    rts

fade_copy:                             | d0: brightness 0-16, d3 bit 0: which half of the palettes - each one's
    move.b %d0,0x3A000F                | colours from the ROM, written into bank 1 at that brightness; 16: the
    lea fade_list(%pc),%a2             | colours exactly (their low bits too)
    btst #0,%d3
    beq.s 5f
    lea fade_list2(%pc),%a2
5:  cmp.w #16,%d0
    beq.s 6f
    lea fade_levels(%pc),%a0
    lsl.w #4,%d0
    add.w %d0,%a0
1:  move.l (%a2)+,%d0
    beq.s 9f
    move.l %d0,%a1
    move.l (%a2)+,%a3
    moveq #14,%d2
3:  move.w (%a3)+,%d1
    moveq #0,%d3
    move.w %d1,%d0
    lsr.w #8,%d0
    and.w #15,%d0
    move.b (%a0,%d0.w),%d3
    lsl.w #4,%d3
    move.w %d1,%d0
    lsr.w #4,%d0
    and.w #15,%d0
    or.b (%a0,%d0.w),%d3
    lsl.w #4,%d3
    move.w %d1,%d0
    and.w #15,%d0
    or.b (%a0,%d0.w),%d3
    move.w %d3,(%a1)+
    dbf %d2,3b
    bra.s 1b
6:  move.l (%a2)+,%d0
    beq.s 9f
    move.l %d0,%a1
    move.l (%a2)+,%a3
    moveq #14,%d2
7:  move.w (%a3)+,(%a1)+
    dbf %d2,7b
    bra.s 6b
9:  rts
    .even
""" + lists, why="the vblank: the shadow, how-to-play and select colours first")
    rom.write(VBLANK_START, jsr(code), expect=jsr(prev), why="the vblank: 1P Plus's colours first (550 / 580 / 590)")


BALLOON_PENDING = 0x10CDC0      # spare RAM: 1 when the balloon's colour 12 waits for the vblank


def balloon_colour_in_the_vblank(rom):
    """Patch 220 (the big balloon, 1P Plus) checks the balloon's colour 12
    (palette 0x22) and sets its dark blue when it's the original brown - from the main loop, now and then
    while the picture is drawn (MAME line 109, a floor clear): colours read or written then can show as a static
    line on real hardware. Its check + write (cmp.w ; bne.s ; move.w - 18 bytes) now just leave a note, and the
    check + write are done in the vblank."""
    colour12, old_colour = 0x400000 + 0x22 * 32 + 12 * 2, 0x3951
    hits = [h for h in range(0x30600, len(rom.data) - 20, 2)
            if rom.u16(h) == 0x0C79 and rom.u16(h + 2) == old_colour and rom.u32(h + 4) == colour12
            and rom.data[h + 8] == 0x66 and rom.u16(h + 10) == 0x33FC and rom.u32(h + 14) == colour12]
    assert len(hits) == 1, "patch 220's colour 12 check: %d found" % len(hits)
    at = hits[0]
    new_colour = rom.u16(at + 12)
    rom.write(at, bytes.fromhex("13FC0001") + BALLOON_PENDING.to_bytes(4, "big") + bytes.fromhex("4E71") * 5,
              expect=bytes(rom.data[at:at + 18]), why="patch 220's balloon colour: a note for the vblank (1P Plus)")
    vblank = 0x1308
    assert rom.u16(vblank) == 0x4EB9
    prev = rom.u32(vblank + 2)
    code = rom.place_code(f"""
    tst.b 0x{BALLOON_PENDING:X}
    beq.s 9f
    clr.b 0x{BALLOON_PENDING:X}
    cmp.w #0x{old_colour:X},0x{colour12:X}
    bne.s 9f
    move.w #0x{new_colour:X},0x{colour12:X}
9:  jmp 0x{prev:X}
""", why="1P Plus: the balloon's colour 12 (the vblank)")
    rom.write(vblank, jsr(code), expect=jsr(prev), why="the vblank: the balloon's colour 12 (1P Plus)")


UNDERSCORES_ON = 0x10CDC1       # spare RAM: 1 while the name entry's underscores are drawn
UNDERSCORE_ROW = 18             # fix row under the letters (row 17 in 1P Plus)
UNDERSCORE_COLS = (18, 19, 20, 21)   # the 4 letter slots once moved one column right (centred under NAME ENTRY)
UNDERSCORE_BLANK = 0x2407       # what that row holds during the name entry (put back after)
UNDERSCORE_LINE = (1, 5)        # the underscore's first and last pixel (0-7): 5 px, shorter than a letter
UNDERSCORE_Y = 1                # its pixel row in the tile (a pixel of shadow under it)
UNDERSCORE_COLOUR, UNDERSCORE_SHADOW = 0xC, 0x1   # the font's own colours (its lower band, its shadow)
USER_MODE, TOP_MODE = 0x10FDAF, 0x100546


def name_entry_underscores(rom):
    """Short underscores, centred on the 4 slots (not END), 1P Plus only: the 1P Plus name entry's 4 letters move one
    column right, so the 4 slots sit centred under NAME ENTRY, and a short underscore marks each slot. Patch 090's
    cursor-spot picker (its lea of patch 530's moved-up spots) and patch 530's B-back lea of its own copy now pick a
    copy one column right in 1P Plus; the vblank draws the underscores (straight to the fix layer) during sub-mode 19 in
    a 1P Plus game, and blanks them after."""
    pattern = bytes.fromhex("41F8244A" "4A390010FD82" "6606" "41F9")
    at = rom.data.find(pattern)
    assert at > 0 and rom.data.find(pattern, at + 2) < 0, "patch 090's spot picker"
    lea = at + len(pattern) - 2
    spots_up = rom.u32(lea + 2)
    old = [rom.u16(spots_up + 2 * i) for i in range(5)]
    plus = [s + 32 for s in old]
    plus_spots = rom.place_code("    dc.w " + ", ".join("0x%04X" % s for s in plus) + "\n",
                                why="1P Plus name entry: the cursor's spots, one column right")
    pick = rom.place_code(f"""
    lea 0x{spots_up:X},%a0
    tst.b 0x{PLUS:X}
    beq.s 9f
    lea 0x{plus_spots:X},%a0
9:  rts
""", why="1P Plus name entry: pick the spots one column right")
    rom.write(lea, jsr(pick), expect=bytes(rom.data[lea:lea + 6]), why="patch 090's spot picker: 1P Plus's spots")
    # patch 530's B-back: add.w d0,d0 ; lea spots(pc),a0 ; move.w (a0,d0.w),d0 ; moveq #36,d1
    words = b"".join(s.to_bytes(2, "big") for s in old)
    hits = []
    for h in range(0x30600, len(rom.data) - 16, 2):
        if rom.u16(h) == 0xD040 and rom.u16(h + 2) == 0x41FA and rom.data[h + 6:h + 12] == bytes.fromhex("303000007224"):
            target = h + 4 + (rom.u16(h + 4) ^ 0x8000) - 0x8000
            if rom.data[target:target + 10] == words:
                hits.append(h)
    assert len(hits) == 1, "patch 530's B-back lea: %d found" % len(hits)
    back = rom.place_code(f"""
    add.w %d0,%d0
    lea 0x{spots_up:X},%a0
    tst.b 0x{PLUS:X}
    beq.s 9f
    lea 0x{plus_spots:X},%a0
9:  rts
""", why="1P Plus name entry: B-back's spots, one column right")
    rom.write(hits[0], jsr(back), expect=bytes(rom.data[hits[0]:hits[0] + 6]),
              why="patch 530's B-back: 1P Plus's spots")

    x0, x1 = UNDERSCORE_LINE
    px = [[0] * 8 for _ in range(8)]
    for x in range(x0, x1 + 1):
        px[UNDERSCORE_Y][x] = UNDERSCORE_COLOUR
        px[UNDERSCORE_Y + 1][x + 1] = UNDERSCORE_SHADOW
    tile = rom.add_fix_tile(px, why="1P Plus name entry: the underscore")
    cells = [0x7000 + c * 32 + UNDERSCORE_ROW for c in UNDERSCORE_COLS]
    draw = lambda word: "".join(f"    move.w #0x{a:X},0x3C0000\n    move.w #0x{word:X},0x3C0002\n" for a in cells)
    vblank = 0x1308
    assert rom.u16(vblank) == 0x4EB9
    prev = rom.u32(vblank + 2)
    code = rom.place_code(f"""
    tst.b 0x{PLUS:X}
    beq.s 1f
    cmp.b #2,0x{USER_MODE:X}
    bne.s 1f
    cmp.b #2,0x{TOP_MODE:X}
    blo.s 1f
    cmp.b #3,0x{TOP_MODE:X}
    bhi.s 1f
    cmp.b #19,0x{P1_SUB:X}
    bne.s 1f
{draw(tile)}    move.b #1,0x{UNDERSCORES_ON:X}
    bra.s 9f
1:  tst.b 0x{UNDERSCORES_ON:X}
    beq.s 9f
    clr.b 0x{UNDERSCORES_ON:X}
{draw(UNDERSCORE_BLANK)}9:  jmp 0x{prev:X}
""", why="1P Plus name entry: the underscores (the vblank)")
    rom.write(vblank, jsr(code), expect=jsr(prev), why="the vblank: the name entry's underscores (1P Plus)")


# OPTIONS split: OPTIONS = LEVEL SELECT / DIFFICULTY / SOUND TEST
# / BACK, and LEVEL SELECT opens a page of its own: GAME ORIGINAL|1P PLUS / LEVEL / TEST / BACK (back to OPTIONS).
import os
RELEASE = os.environ.get("HACK_RELEASE") == "1"   # tools/hackbuild.py --release: the debugging tools left out
LEVEL_SELECT_IN_OPTIONS = not RELEASE   # False (release): OPTIONS is just DIFFICULTY / SOUND TEST / BACK
OPT_LINE = 0x10CDC2             # spare RAM: 16 words, a line being built (to 0x10CDE1)
OPT_PAGE = 0x10CDE2             # spare RAM: 0 OPTIONS, 1 LEVEL SELECT
OPT_CURSOR = 0x10CDE3           # spare RAM: the arrow's line on the page shown
OPT_QUIET = 0x10CDE4            # spare RAM: 1 while the old OPTIONS code runs (its own drawing skipped)
GAME_PLUS = 0x10C06D            # patch 420's: 1 = LEVEL / TEST start 1 PLAYER PLUS


def options_split(rom):
    """The OPTIONS screen as two pages (see the knobs above). The old OPTIONS code (patches 080 / 420 / 460, one
    screen of six lines: LEVEL, TEST, DIFFICULTY, SOUND, GAME, BACK) still does what each line does; this runs in
    front of it: Up / Down, B and the two new lines (LEVEL SELECT, the second BACK) are handled here, the old code's
    arrow is put on the line the shown one stands for, and the old code's drawing of OPTIONS is skipped (three
    same-size hooks) - the page is drawn here instead."""
    m = load_patch("040_title_menu.py")
    at = lambda row, col: 0x7000 + col * 32 + row
    COL, ROW0, GAP = m.OPTIONS_COLUMN, 12, 2          # (patch 080's rows: the lines from 12, the heading at 8)
    head_at = at(ROW0 - 4, COL)

    # 1. patch 080's OPTIONS drawing: lea title0(pc),a1 ; move.w #<heading>,d0 ; moveq #9,d1 ; bsr.w line
    pat = bytes.fromhex("303C%04X72096100" % head_at)
    hits = [h - 4 for h in range(0x30600, len(rom.data) - 8, 2)
            if rom.data[h:h + 8] == pat and rom.u16(h - 4) == 0x43FA]
    assert len(hits) == 1, "patch 080's OPTIONS drawing: %d found" % len(hits)
    draw080 = hits[0]
    title0 = draw080 + 2 + rom.u16(draw080 + 2) - (0x10000 if rom.u16(draw080 + 2) & 0x8000 else 0)
    endpat = bytes.fromhex("303C%04X72056100" % at(ROW0 + 5 * GAP, COL))   # its BACK (patch 420: line 5)
    end = rom.data.find(endpat, draw080)
    assert draw080 < end < draw080 + 400 and rom.u16(end + 10) == 0x4CDF, "patch 080's BACK line / done"
    done080 = end + 10
    skip080 = rom.place_code(f"""
    tst.b 0x{OPT_QUIET:X}
    bne.w 1f
    lea 0x{title0:X},%a1
    move.w #0x{head_at:X},%d0
    rts
1:  addq.l #4,%sp
    jmp 0x{done080:X}
""", why="OPTIONS: patch 080's drawing skipped (the split pages draw it)")
    rom.write(draw080, jsr(skip080) + bytes.fromhex("4E71"), expect=bytes(rom.data[draw080:draw080 + 8]),
              why="patch 080's OPTIONS drawing: skipped while the split pages run")

    # 2. patches 420 (GAME line: cmp.b #2,MENU ; beq.w draw) and 460 (SOUND TEST line: cmp.b #2,MENU ; bne.w skip ;
    #    lea optline) draw after it: their cmp says "not OPTIONS" while the old code runs quiet
    cmp_menu = bytes.fromhex("0C390002") + m.MENU.to_bytes(4, "big")
    shown = rom.place_code(f"""
    tst.b 0x{OPT_QUIET:X}
    bne.w 1f
    cmp.b #2,0x{m.MENU:X}
    rts
1:  andi #0xFB,%ccr                    | (Z clear: not OPTIONS)
    rts
""", why="OPTIONS: patch 420's / 460's lines not drawn (the split pages draw them)")
    h420 = [h for h in range(0x30600, len(rom.data) - 20, 2) if rom.data[h:h + 8] == cmp_menu
            and rom.u16(h + 8) == 0x6700 and rom.data[h + 12:h + 20] == bytes.fromhex("0C390002") + m.USER_MODE.to_bytes(4, "big")]
    h460 = [h for h in range(0x30600, len(rom.data) - 20, 2) if rom.data[h:h + 8] == cmp_menu
            and rom.u16(h + 8) == 0x6600 and rom.u16(h + 12) in (0x43FA, 0x43F9)]
    assert len(h420) == 1 and len(h460) == 1, "patch 420's / 460's OPTIONS line: %d %d" % (len(h420), len(h460))
    for h, who in ((h420[0], "420's GAME"), (h460[0], "460's SOUND TEST")):
        rom.write(h, jsr(shown) + bytes.fromhex("4E71"), expect=cmp_menu, why="patch %s line: not drawn while quiet" % who)

    # 3. the pages, in front of the old code (patch 100's menu hands OPTIONS on with its first jmp)
    menu100 = rom.u32(m.TITLE_WAIT + 2)
    first = next(a for a in range(menu100, menu100 + 128, 2) if rom.u16(a) == 0x4EF9)
    old = rom.u32(first + 2)
    # what each kind of line stands for in the old code (its arrow there), and what it shows
    LSEL, DIFF, SOUND, BACK, GAME, LEVEL, TEST, BACK2 = range(8)
    old_line = [5, 2, 3, 5, 4, 0, 1, 5]
    pages = [([LSEL] if LEVEL_SELECT_IN_OPTIONS else []) + [DIFF, SOUND, BACK], [GAME, LEVEL, TEST, BACK2]]
    W = m.WIDTH
    words = m.words
    tests = ", ".join(words("TEST %s %s" % (name, m.kid(level))) for name, level in m.TESTS)
    sm = m.SMALL
    code = rom.place_code(f"""
    tst.b 0x{m.SYSTEM_MODE:X}
    bne.w 9f
    cmp.b #2,0x{m.MENU:X}
    beq.w 1f
9:  jmp 0x{old:X}
1:  movem.l %d0-%d4/%a0-%a2,-(%sp)
    move.w 0x{m.P1_HELD:X},-(%sp)      | (P1's and P2's held / new presses: put back after)
    move.w 0x{m.P2_HELD:X},-(%sp)
    move.b 0x{OPT_PAGE:X},%d4
    and.w #1,%d4
    lea pages,%a2
    move.b (%a2,%d4.w),%d3             | d3 = the page's last line
    lsl.w #3,%d4
    lea 2(%a2,%d4.w),%a2               | a2 = the page's kinds (8 bytes from pages+2+8*page)
    move.b 0x{m.P1_NEW:X},%d1
    or.b 0x{m.P2_NEW:X},%d1
    tst.b 0x{m.SELECT:X}
    beq.w 2f
    bset #4,%d1                        | (Start = A)
2:  move.b %d1,%d0
    and.b #3,%d0
    beq.w 4f
    clr.w 0x{m.IDLE:X}
    and.b #0xFC,0x{m.P1_NEW:X}         | Up / Down: here, not the old code's
    and.b #0xFC,0x{m.P2_NEW:X}
    btst #0,%d1
    beq.w 3f
    subq.b #1,0x{OPT_CURSOR:X}         | Up (round to the last line)
    bpl.w 5f
    move.b %d3,0x{OPT_CURSOR:X}
    bra.w 5f
3:  addq.b #1,0x{OPT_CURSOR:X}         | Down (round to the first)
    cmp.b 0x{OPT_CURSOR:X},%d3
    bhs.w 5f
    clr.b 0x{OPT_CURSOR:X}
5:  movem.l %d0-%d1/%a0,-(%sp)
    move.b #0x{m.SOUND_MOVE:X},0x{m.SOUND_COMMAND:X}
    jsr 0x{m.QUEUE_SOUND:X}
    movem.l (%sp)+,%d0-%d1/%a0
4:  cmp.b 0x{OPT_CURSOR:X},%d3         | (a page with fewer lines: on its last)
    bhs.w 6f
    move.b %d3,0x{OPT_CURSOR:X}
6:  moveq #0,%d0
    move.b 0x{OPT_CURSOR:X},%d0
    move.b (%a2,%d0.w),%d0             | d0 = the line's kind
    lea oldline,%a0
    move.b (%a0,%d0.w),0x{m.CURSOR:X}  | the old code's arrow on the line it stands for
    cmp.b #{LSEL},%d0
    beq.w 7f
    cmp.b #{BACK2},%d0
    beq.w 8f
    tst.b 0x{OPT_PAGE:X}               | LEVEL SELECT's page: B = its BACK
    beq.w 10f
    btst #5,%d1
    beq.w 10f
    and.b #0xDF,0x{m.P1_NEW:X}
    and.b #0xDF,0x{m.P2_NEW:X}
    bra.w 11f
8:  btst #4,%d1                        | its BACK: to OPTIONS, on LEVEL SELECT
    beq.w 12f
11: clr.b 0x{OPT_PAGE:X}
    clr.b 0x{OPT_CURSOR:X}
    bra.w 13f
7:  btst #4,%d1                        | LEVEL SELECT: its page
    beq.w 12f
    move.b #1,0x{OPT_PAGE:X}
    clr.b 0x{OPT_CURSOR:X}
13: clr.w 0x{m.IDLE:X}
    clr.b 0x{m.SELECT:X}
    and.b #0xCF,0x{m.P1_NEW:X}         | (the old code sees neither A nor B)
    and.b #0xCF,0x{m.P2_NEW:X}
    movem.l %d0-%d1/%a0,-(%sp)
    move.b #0x{m.SOUND_MOVE:X},0x{m.SOUND_COMMAND:X}
    jsr 0x{m.QUEUE_SOUND:X}
    movem.l (%sp)+,%d0-%d1/%a0
    move.b #5,0x{m.CURSOR:X}
    bra.w 10f
12: and.b #0xEF,0x{m.P1_NEW:X}         | (on these two the old code's BACK must not see A)
    and.b #0xEF,0x{m.P2_NEW:X}
    clr.b 0x{m.SELECT:X}
10: move.b #1,0x{OPT_QUIET:X}
    jsr 0x{old:X}
    clr.b 0x{OPT_QUIET:X}
    move.w (%sp)+,0x{m.P2_HELD:X}
    move.w (%sp)+,0x{m.P1_HELD:X}
    cmp.b #3,0x{m.MENU:X}              | the SOUND TEST: back to this page after
    beq.w 90f
    cmp.b #2,0x{m.MENU:X}
    beq.w 20f
    clr.b 0x{OPT_PAGE:X}               | OPTIONS left (BACK, a start, idle): OPTIONS' first line next time
    clr.b 0x{OPT_CURSOR:X}
    bra.w 90f
20: move.b 0x{OPT_PAGE:X},%d4          | draw the page (fresh: it may have just changed)
    and.w #1,%d4
    lea heads,%a1
    move.w %d4,%d0
    mulu #{2 * (W + 1)},%d0
    add.w %d0,%a1
    move.w #0x{head_at:X},%d0
    moveq #-1,%d1
    bsr.w line
    lea pages,%a2
    move.b (%a2,%d4.w),%d3
    lsl.w #3,%d4
    lea 2(%a2,%d4.w),%a2
    moveq #0,%d2                       | d2 = the line
21: cmp.b %d3,%d2
    bhi.w 22f
    moveq #0,%d0
    move.b (%a2,%d2.w),%d0
    bsr.w build                        | a1 = the line's words
    move.w %d2,%d0
    mulu #{GAP},%d0
    add.w #0x{at(ROW0, COL):X},%d0
    move.w %d2,%d1
    bsr.w line
    addq.w #1,%d2
    bra.w 21b
22: cmp.w #5,%d2                       | the rows after: blank
    bhi.w 90f
    lea blanks,%a1
    move.w %d2,%d0
    mulu #{GAP},%d0
    add.w #0x{at(ROW0, COL):X},%d0
    moveq #99,%d1                      | (no arrow)
    bsr.w line
    addq.w #1,%d2
    bra.w 22b
90: movem.l (%sp)+,%d0-%d4/%a0-%a2
    rts

| line: d0 = the arrow's VRAM address, a1 = the words after it ({W + 1} for d1 = -1: the heading), d1 = its line
line:
    lea 0x3C0000,%a0
    move.w #32,4(%a0)
    move.w %d0,(%a0)
    tst.w %d1
    bmi.w 3f
    move.w #0x{m.ARROW:X},%d0
    cmp.b 0x{OPT_CURSOR:X},%d1
    beq.w 1f
    move.w #0x{m.BLANK:X},%d0
1:  move.w %d0,2(%a0)
    moveq #{W - 1},%d0
2:  move.w (%a1)+,2(%a0)
    dbf %d0,2b
    rts
3:  moveq #{W},%d0
    bra.w 2b

| build: d0 = a line's kind -> a1 = its words
build:
    add.w %d0,%d0
    move.w buildjump(%pc,%d0.w),%d0
    jmp buildjump(%pc,%d0.w)
buildjump:
    .word b_lsel-buildjump, b_diff-buildjump, b_sound-buildjump, b_back-buildjump
    .word b_game-buildjump, b_level-buildjump, b_test-buildjump, b_back-buildjump
b_lsel:  lea t_lsel,%a1
    rts
b_sound: lea t_sound,%a1
    rts
b_back:  lea t_back,%a1
    rts
b_game:  lea t_game0,%a1
    tst.b 0x{GAME_PLUS:X}
    beq.w 1f
    lea t_game1,%a1
1:  rts
b_test:  moveq #0,%d0
    move.b 0x{m.TEST:X},%d0
    and.w #3,%d0
    mulu #{2 * W},%d0
    lea tests,%a1
    add.w %d0,%a1
    rts
b_diff:  lea t_diff,%a1                | "DIFFICULTY n"
    bsr.w copy
    lea 0x{OPT_LINE + 22:X},%a0
    moveq #0,%d1
    move.b 0x10FD8C,%d1                 | (the difficulty, 0-7: patch 080's)
    and.w #7,%d1
    addq.w #1,%d1
    bsr.w number
    lea 0x{OPT_LINE:X},%a1
    rts
b_level: lea t_level,%a1               | "LEVEL s-f BOY|GIRL"
    bsr.w copy
    lea 0x{OPT_LINE + 12:X},%a0
    moveq #0,%d0
    move.b 0x{m.LEVEL:X},%d0
    divu #10,%d0
    move.w %d0,%d1
    addq.w #1,%d1
    bsr.w number
    move.w #0x{sm["-"]:X},(%a0)+
    swap %d0
    move.w %d0,%d1
    addq.w #1,%d1
    bsr.w number
    lea t_boy,%a1
    cmp.b #60,0x{m.LEVEL:X}
    blo.w 1f
    lea t_girl,%a1
1:  move.w (%a1)+,%d1
    beq.w 2f
    move.w %d1,(%a0)+
    bra.w 1b
2:  lea 0x{OPT_LINE:X},%a1
    rts
copy:                                  | a1 -> OPT_LINE
    lea 0x{OPT_LINE:X},%a0
    moveq #{W - 1},%d1
1:  move.w (%a1)+,(%a0)+
    dbf %d1,1b
    rts
number:                                | d1 = 1-12 -> its digits at (a0)+
    cmp.w #10,%d1
    blo.w 1f
    move.w #0x{sm["1"]:X},(%a0)+
    sub.w #10,%d1
1:  add.w #0x{sm["0"]:X},%d1
    move.w %d1,(%a0)+
    rts
    .even
oldline: .byte {", ".join(map(str, old_line))}
pages:   .byte {len(pages[0]) - 1}, {len(pages[1]) - 1}
    .byte {", ".join(map(str, (pages[0] + [0] * 8)[:8]))}
    .byte {", ".join(map(str, (pages[1] + [0] * 8)[:8]))}
    .even
heads:   .word {", ".join("0x%04X" % sm[c] for c in "   OPTIONS".ljust(W + 1))}
    .word {", ".join("0x%04X" % sm[c] for c in " LEVEL SELECT".ljust(W + 1))}
blanks:  .word {words("")}
t_lsel:  .word {words("LEVEL SELECT")}
t_sound: .word {words("SOUND TEST")}
t_back:  .word {words("BACK")}
t_game0: .word {words("GAME ORIGINAL")}
t_game1: .word {words("GAME 1P PLUS")}
t_diff:  .word {words("DIFFICULTY")}
t_level: .word {words("LEVEL")}
t_boy:   .word {", ".join("0x%04X" % sm[c] for c in " BOY")}, 0
t_girl:  .word {", ".join("0x%04X" % sm[c] for c in " GIRL")}, 0
tests:   .word {tests}
""", why="OPTIONS split: OPTIONS and LEVEL SELECT pages, in front of the old OPTIONS code")
    rom.write(first, bytes.fromhex("4EF9") + code.to_bytes(4, "big"), expect=bytes.fromhex("4EF9") + old.to_bytes(4, "big"),
              why="title menu: OPTIONS through the split pages (AES)")



OPT_CLEARED = 0x10CDE5          # spare RAM: pieces of the second colour bank cleared while OPTIONS was up (0-16)
OPT_LS = 0x10CDE6               # spare RAM: 1 from a level-select start's how-to-play until the cut's black ends
OPT_WAIT = 0x10CDE7             # spare RAM: frames the stage's map has been up meanwhile


def level_select_start_black_sooner(rom):
    """A LEVEL / TEST start from the level select with GAME
    1P PLUS showed the how-to-play ~17 frames first. Such a start skips the how-to-play, but this patch's
    how-to-play cut first clears the second colour bank (16 frames, a piece a frame, in the vblank) before it can
    go black. Now that bank is cleared while OPTIONS (or the SOUND TEST) is up, a piece a frame in the vblank, and
    a level-select start tells the cut it's done already - the cut goes black at once. Its black then waited for
    the character select (2 s, its limit: a level-select start has none); now it ends once the stage's map is up.
    (A game on the screen: the bank may have been used - cleared again next time OPTIONS is up.)"""
    TEXT_PALETTE = 7                   # the how-to-play's text colours (its first frame's text showed)
    MAP_SUB, MAP_WAIT = 6, 3           # the black ends MAP_WAIT frames into P1 sub-mode 6 (the stage's map)
    menu, level_start, user_mode, top_mode, system = 0x10C002, 0x10C00C, 0x10FDAF, 0x100546, 0x10FD82
    vblank = 0x1308
    assert rom.u16(vblank) == 0x4EB9
    prev = rom.u32(vblank + 2)
    code = rom.place_code(f"""
    tst.b 0x{system:X}
    bne.w 9f
    movem.l %d0-%d2/%a0,-(%sp)
    cmp.b #2,0x{menu:X}
    beq.w 1f
    cmp.b #3,0x{menu:X}
    beq.w 1f
    cmp.b #2,0x{user_mode:X}           | a game
    bne.w 8f
    cmp.b #1,0x{top_mode:X}
    bhi.w 5f                           | (past the how-to-play: the bank may get used)
    tst.b 0x{level_start:X}
    beq.w 8f
    lea 0x{0x400002 + TEXT_PALETTE * 32:X},%a0     | a level-select start: the how-to-play's text colours black
    moveq #14,%d2                      | (its first frame's text showed - the cut puts them back after its black)
3:  clr.w (%a0)+
    dbf %d2,3b
    cmp.b #1,0x{top_mode:X}
    bne.w 8f
    move.b #1,0x{OPT_LS:X}
    clr.b 0x{OPT_WAIT:X}
    move.b 0x{OPT_CLEARED:X},%d0
    cmp.b 0x{HTP_CLEARED:X},%d0
    bls.w 8f
    move.b %d0,0x{HTP_CLEARED:X}
    cmp.b #16,%d0                      | all of it: black now (the CPU's colours go there too, as in the cut's black)
    bne.w 8f
    move.b %d0,0x3A000F
    bra.w 8f
5:  clr.b 0x{OPT_CLEARED:X}
    tst.b 0x{OPT_LS:X}                 | a level-select start: the cut's black ends once the stage's map is up
    beq.w 8f
    cmp.b #2,0x{HTP_STATE:X}
    beq.w 6f
    clr.b 0x{OPT_LS:X}
    bra.w 8f
6:  cmp.b #{MAP_SUB},0x{P1_SUB:X}
    blo.w 8f
    addq.b #1,0x{OPT_WAIT:X}
    cmp.b #{MAP_WAIT},0x{OPT_WAIT:X}
    blo.w 8f
    move.b #119,0x{HTP_HOLD:X}         | (the cut's limit next frame: its colours back, bank 0)
    clr.b 0x{OPT_LS:X}
    bra.w 8f
1:  moveq #0,%d0                       | OPTIONS: the next piece
    move.b 0x{OPT_CLEARED:X},%d0
    cmp.b #16,%d0
    bhs.w 8f
    move.b %d0,0x3A000F                | (bank 1)
    lsl.w #8,%d0
    add.w %d0,%d0
    lea 0x400000,%a0
    add.w %d0,%a0
    moveq #0,%d1
    moveq #15,%d2
2:  move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    move.l %d1,(%a0)+
    dbf %d2,2b
    move.b %d0,0x3A001F                | (bank 0)
    addq.b #1,0x{OPT_CLEARED:X}
8:  movem.l (%sp)+,%d0-%d2/%a0
9:  jmp 0x{prev:X}
""", why="OPTIONS: the second colour bank cleared ahead (the how-to-play cut on a level-select start)")
    rom.write(vblank, jsr(code), expect=jsr(prev), why="the vblank: the second colour bank cleared during OPTIONS")


def shadows_through_the_quit(rom):
    """TITLE from the 1P Plus pause menu made the NEXT pieces' drop shadows
    vanish. The quit goes from the floor straight to P1 sub-mode 24 (GAME OVER over the floor, the pieces still
    up), where patch 550 doesn't show them (this patch's check: 8-12, and 17-20 after a lost floor). Now 24 too
    (not after the ending; after a lost floor the pieces are put away before 24, so nothing shows there)."""
    p1_sub, after_ending = 0x10066C, 0x10CC0A
    first = bytes.fromhex("0C390008") + p1_sub.to_bytes(4, "big")
    hits = [h for h in range(0x30600, len(rom.data) - 24, 2)
            if rom.u16(h) == 0x4EB9 and rom.data[h + 6:h + 22] == bytes.fromhex("4E71") * 8
            and rom.data[rom.u32(h + 2):rom.u32(h + 2) + 8] == first]
    assert len(hits) == 1, "the shadows' check (this patch's): %d found" % len(hits)
    at, old = hits[0], rom.u32(hits[0] + 2)
    code = rom.place_code(f"""
    jsr 0x{old:X}
    cmp.b #24,0x{p1_sub:X}             | GAME OVER after TITLE from the pause menu: the pieces still up
    bne.s 9f
    tst.b 0x{after_ending:X}
    bne.s 9f
    moveq #1,%d3
9:  rts
""", why="1P Plus: the pieces' shadows through the pause menu's GAME OVER too")
    rom.write(at + 2, code.to_bytes(4, "big"), expect=old.to_bytes(4, "big"),
              why="patch 550's floor check: the pause menu's GAME OVER too (1P Plus)")


def title_colours_from_a_frame_start(rom):
    """Seen on a BackBit: Start during the story (to the title) showed static near the bottom of
    the screen for a moment. Attract step 0 (0x7068, the title's start) loads all the game's colours (8 KB from the
    colour table 0x2E51E) in 4 parts, waiting for the next frame after each - but the first part starts at once,
    wherever the picture is: after a skip it lands while lines ~190-215 are drawn (measured in MAME), and palette
    writes then show as static on the console. Now (AES) it waits for a frame's start before the first part too."""
    at, table, system, frame_done, flag = 0x7068, 0x2E51E, 0x10FD82, 0x100549, 0x100544
    old = bytes.fromhex("43F9") + table.to_bytes(4, "big")      # lea <colour table>,a1
    code = rom.place_code(f"""
    tst.b 0x{system:X}
    bne.s 9f
    clr.b 0x{frame_done:X}               | (as the game waits after each part)
    clr.b 0x{flag:X}
1:  tst.b 0x{flag:X}
    beq.s 1b
    clr.b 0x{flag:X}
9:  lea 0x{table:X},%a1
    rts
""", why="the title's colours: their first part from a frame's start too (AES)")
    rom.write(at, jsr(code), expect=old, why="attract step 0: wait for a frame before loading the colours (AES)")


# Pause menus: 1P Plus's reads RESUME / GHOST ON|OFF / (NEXT LEVEL) / RESTART / QUIT; the
# debugging parts go away for the release with one switch.
DEBUG_PAUSE = not RELEASE       # False (release): no NEXT LEVEL in 1P Plus's pause menu, and no pause
                                # menu at all in the ORIGINAL GAME (Start does nothing in play, as in the original)


def pause_menus_for_release(rom):
    """1P Plus's pause menu (patch 200: RESUME, NEXT LEVEL, RESTART, GHOST ON|OFF, TITLE) now shows GHOST under
    RESUME and QUIT for TITLE; NEXT LEVEL only with DEBUG_PAUSE. Its lines are its own (the old order inside):
    the arrow's line is turned into the old line for what A does and what each line shows (two calls), its last
    line number changed in place, and TITLE's words made QUIT (a Q on black added). Without DEBUG_PAUSE the
    ORIGINAL GAME's pause (patch 060's debug menu) isn't reached: a pause request there is dropped."""
    plus, system, paused, pause_req, pcursor = 0x10C036, 0x10FD82, 0x10C100, 0x10C101, 0x10C04F
    RESUME, NEXT, RESTART, GHOST, TITLE = range(5)            # patch 200's lines
    order = [RESUME, GHOST] + ([NEXT] if DEBUG_PAUSE else []) + [RESTART, TITLE]
    last = len(order) - 1
    head = (bytes.fromhex("4A39") + plus.to_bytes(4, "big") + bytes.fromhex("6700"))
    hits = [h for h in range(0x30600, len(rom.data) - 32, 2) if rom.data[h:h + 8] == head
            and rom.data[h + 10:h + 16] == bytes.fromhex("4A39") + system.to_bytes(4, "big")
            and rom.data[h + 20:h + 26] == bytes.fromhex("4A39") + paused.to_bytes(4, "big")]
    assert len(hits) == 1, "patch 200's pause: %d found" % len(hits)
    p200 = hits[0]
    area = lambda pat: [a for a in range(p200, p200 + 0x300, 2) if rom.data[a:a + len(pat)] == pat]
    one = lambda pat, what: (lambda l: (l[0] if len(l) == 1 else (_ for _ in ()).throw(AssertionError(what + ": %d" % len(l)))))(area(pat))

    # the last line (Up from the first, Down from the last, the drawing's loop)
    for pat, what in ((bytes.fromhex("13FC0004") + pcursor.to_bytes(4, "big"), "Up's round"),
                      (bytes.fromhex("0C390004") + pcursor.to_bytes(4, "big"), "Down's round")):
        a = one(pat, what)
        rom.write(a + 3, bytes([last]), expect=b"\x04", why="1P Plus pause: %s - %d lines" % (what, last + 1))
    a = one(bytes.fromhex("0C010004"), "the drawing's last line")
    rom.write(a + 3, bytes([last]), expect=b"\x04", why="1P Plus pause: the drawing - %d lines" % (last + 1))

    table = ", ".join(map(str, order))
    # A: move.b PCURSOR,d0 ; beq.w resume -> the old line for the arrow's
    a = one(bytes.fromhex("1039") + pcursor.to_bytes(4, "big") + bytes.fromhex("6700"), "A's line")
    act = rom.place_code(f"""
    moveq #0,%d0
    move.b 0x{pcursor:X},%d0
    move.b order(%pc,%d0.w),%d0
    tst.b %d0
    rts
order: .byte {table}
    .even
""", why="1P Plus pause: the arrow's line -> what A does")
    rom.write(a, jsr(act), expect=bytes(rom.data[a:a + 6]), why="1P Plus pause: A by the new order")
    # drawing: moveq #0,d0 ; move.b d1,d0 ; cmp.b #3,d0 (GHOST: its OFF words) -> the old line for line d1
    a = one(bytes.fromhex("700010010C000003"), "the drawing's line")
    shown = rom.place_code(f"""
    moveq #0,%d0
    move.b %d1,%d0
    move.b order(%pc,%d0.w),%d0
    cmp.b #3,%d0
    rts
order: .byte {table}
    .even
""", why="1P Plus pause: line d1 -> the words it shows")
    rom.write(a, jsr(shown) + bytes.fromhex("4E71"), expect=bytes.fromhex("700010010C000003"),
              why="1P Plus pause: the lines drawn in the new order")

    # TITLE -> QUIT: the items' words (lea items(pc),a1 after mulu #22,d0); Q on black added (the menu's letters)
    a = one(bytes.fromhex("C0FC001643FA"), "the items' words")
    items = a + 4 + 2 + int.from_bytes(rom.data[a + 6:a + 8], "big", signed=True)
    W = 11
    word = lambda line, i: rom.u16(items + 2 * (line * W + i))
    resume = [word(RESUME, i) for i in range(W)]
    title = [word(TITLE, i) for i in range(W)]
    letter_t, letter_i, black = title[0], title[1], title[W - 1]
    letter_u = resume[3]                                       # R E S U M E
    at = (0x0A00 + 16) * 32                                     # the font's small Q
    q = [[(rom.fix[at + rom.FIX_COLUMN_BYTE[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)] for y in range(8)]
    letter_q = rom.add_fix_tile([[c or 1 for c in row] for row in q], why="pause box: Q")
    quit_words = [letter_q, letter_u, letter_i, letter_t] + [black] * (W - 4)
    rom.write(items + 2 * TITLE * W, b"".join(w.to_bytes(2, "big") for w in quit_words),
              expect=b"".join(w.to_bytes(2, "big") for w in title), why="1P Plus pause: TITLE reads QUIT")

    if not DEBUG_PAUSE:                # the ORIGINAL GAME's pause: none (patch 200's "old: jmp <060's pause>")
        old = p200 + 6 + 2 + int.from_bytes(rom.data[p200 + 8:p200 + 10], "big", signed=True)
        assert rom.u16(old) == 0x4EF9, "patch 200's way to 060's pause"
        none = rom.place_code(f"""
    clr.b 0x{pause_req:X}
    clr.b 0x{paused:X}
    jmp 0x174A
""", why="ORIGINAL GAME (release): no pause menu - its requests dropped")
        rom.write(old, bytes.fromhex("4EF9") + none.to_bytes(4, "big"), expect=bytes(rom.data[old:old + 6]),
                  why="ORIGINAL GAME (release): no pause menu")


BETA_LABEL = "BETA 1"           # the build's name: on the title (top left) and under 1P Plus's pause menu ("" = none)
BETA_TITLE_AT = (4, 4)          # fix column and row of its first letter on the title: top left (inside the CRT-safe area)
BETA_PAUSE_ROW = 22             # the pause box's last row (patch 200's box: rows 10-22, columns 13-26)


def beta_mark(rom):
    """BETA_LABEL on the title and in 1P Plus's pause box, so a copy passed around shows which build it is.
    * The title: drawn in the menus' small font (palette 0, the letters from 0x0A00, digits from 0x0A1A) at
      BETA_TITLE_AT on every frame of attract step 9 (the title with PRESS START / the menu; not OPTIONS or the
      SOUND TEST, which clear it), from the set-up list's hook in the vblank (as patch 340's PLUS logo).
    * The pause box: on its last row, centred, in its letters on black (patch 200's, a 1 added), drawn after the
      frame's game work while paused (patch 200 has saved what's under the box by then and draws the box itself;
      on resume it puts that back before the pause ends, so the label goes with it)."""
    if not BETA_LABEL:
        return
    system, top_mode, step, menu, plus, paused = 0x10FD82, 0x100546, 0x1006F0, 0x10C002, 0x10C036, 0x10C100
    small = lambda ch: 0x0420 if ch == " " else (0x0A1A + int(ch) if ch.isdigit() else 0x0A00 + ord(ch) - 65)
    col, row = BETA_TITLE_AT
    assert 3 <= col and col + len(BETA_LABEL) - 1 <= 36 and 4 <= row <= 28, "the BETA mark: outside the safe area"
    title_words = ", ".join("0x%04X" % small(c) for c in BETA_LABEL)

    # the pause box's letters on black (colour 1 behind them): patch 200's tiles, found by their pixels
    def on_black(n):
        at = n * 32
        t = [[(rom.fix[at + rom.FIX_COLUMN_BYTE[x] + y] >> (0 if x % 2 == 0 else 4)) & 15 for x in range(8)] for y in range(8)]
        return [[c or 1 for c in r] for r in t]
    box = []
    for ch in BETA_LABEL:
        px = [[1] * 8 for _ in range(8)] if ch == " " else on_black(small(ch))
        box.append(rom.add_fix_tile(px, why="pause box: " + (ch if ch != " " else "black"), share=True))
    first_col = 13 + (14 - len(BETA_LABEL)) // 2
    box_at = 0x7000 + first_col * 32 + BETA_PAUSE_ROW

    lst = 0x136A                       # the set-up list's hook (patch 340's chain: the title's PLUS logo)
    assert rom.u16(lst) == 0x4EB9
    prev = rom.u32(lst + 2)
    title = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{top_mode:X}
    bne.s 9f
    tst.b 0x{system:X}
    bne.s 9f
    cmp.b #9,0x{step:X}                | the title, PRESS START or the menu up
    bne.s 9f
    cmp.b #2,0x{menu:X}                | (not OPTIONS / the SOUND TEST)
    bhs.s 9f
    movem.l %d0/%a0-%a1,-(%sp)
    lea 0x3C0000,%a0
    move.w #32,4(%a0)
    move.w #0x{0x7000 + col * 32 + row:X},(%a0)
    lea words(%pc),%a1
    moveq #{len(BETA_LABEL) - 1},%d0
1:  move.w (%a1)+,2(%a0)
    dbf %d0,1b
    move.w #1,4(%a0)                   | (the VRAM step back to 1)
    movem.l (%sp)+,%d0/%a0-%a1
9:  rts
words: .word {title_words}
""", why="the BETA mark on the title")
    rom.write(lst, jsr(title), expect=jsr(prev), why="the set-up list: the BETA mark on the title")

    work = 0x126A                      # the main loop's frame work (patch 200's pause comes through it)
    assert rom.u16(work) == 0x4EB9
    prev = rom.u32(work + 2)
    pause = rom.place_code(f"""
    jsr 0x{prev:X}
    tst.b 0x{paused:X}
    beq.s 9f
    tst.b 0x{plus:X}
    beq.s 9f
    tst.b 0x{system:X}
    bne.s 9f
    movem.l %d0/%a0-%a1,-(%sp)
    lea 0x3C0000,%a0
    move.w #32,4(%a0)
    move.w #0x{box_at:X},(%a0)
    lea words(%pc),%a1
    moveq #{len(BETA_LABEL) - 1},%d0
1:  move.w (%a1)+,2(%a0)
    dbf %d0,1b
    move.w #1,4(%a0)                   | (the VRAM step back to 1)
    movem.l (%sp)+,%d0/%a0-%a1
9:  rts
words: .word {", ".join("0x%04X" % t for t in box)}
""", why="the BETA mark under 1P Plus's pause menu")
    rom.write(work, jsr(pause), expect=jsr(prev), why="the frame work: the BETA mark in the pause box (1P Plus)")


HOME = 0x10CDE8                 # spare RAM, never written: 0 = "the home console" (cleared at every start-up)


def mvs_gets_the_new_game(rom):
    """Beta 1: everything new on the MVS too, for home arcade setups. Every patch checked the BIOS's system mode (tst.b
    0x10FD82: 0 on the AES) and ran the original code on the MVS. Those checks - only the patches', not the game's own -
    now read HOME, always 0, so both machines take the new code. Same-size edits: the patches' code doesn't move."""
    old, new = bytes.fromhex("4A390010FD82"), bytes.fromhex("4A39") + HOME.to_bytes(4, "big")
    at, n = 0, 0
    while True:
        at = rom.data.find(old, at)
        if at < 0:
            break
        if bytes(rom.orig[at:at + 6]) != old:           # a patch's check (the game's own are where they were)
            rom.write(at, new, expect=old, why="a patch's AES check: the new game on the MVS too")
            n += 1
        at += 2
    assert n == 78, "the patches' AES checks: %d, expected 78" % n


SYSTEM_REQUEST = 0x10FDAE       # BIOS: 2 = the attract (no credits), 3 = the title (credits in, MVS)
COMPULSION_TIMER = 0x10FDDA     # BIOS (MVS): the title's countdown, BCD seconds - a start is forced at 0
CREDIT_DEC = 0x10FDB0           # BIOS: credits to take from each player (P1-P4, BCD) for CREDIT_DOWN
CREDIT_DOWN = 0xC00456          # BIOS call: takes the credits in CREDIT_DEC


def mvs_coins(rom):
    """Beta 1, the MVS's coins with the new title menu: coins respected, no countdown.
    With no credits the BIOS never hands the game a Start, so the menu can't open; with a credit, Start opens it
    (patch 040 refuses the BIOS's start, so the BIOS takes nothing). A game started from the menu - the attract loop
    seeing user mode 2 (0x6FC0) - now takes one credit itself (BIOS CREDIT_DOWN; free play takes none). Joining and
    continuing are the BIOS's starts, as in the original. And while the title waits with credits in, the vblank
    holds the BIOS's countdown at 30 (it never reaches 0, so no forced start; it isn't drawn) - done in
    mvs_start_without_credits's vblank code."""
    start = 0x6FC0
    old = bytes.fromhex("7011" "41F90010E000")          # moveq #17,d0 ; lea 0x10E000,a0 (the start's clears)
    take = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    beq.s 9f
    movem.l %d0-%d7/%a0-%a6,-(%sp)
    move.l #0x01000000,0x{CREDIT_DEC:X}
    jsr 0x{CREDIT_DOWN:X}
    clr.l 0x{CREDIT_DEC:X}
    movem.l (%sp)+,%d0-%d7/%a0-%a6
9:  moveq #17,%d0
    lea 0x10E000,%a0
    rts
""", why="MVS: a game started from the title menu takes a credit")
    rom.write(start, jsr(take) + bytes.fromhex("4E71"), expect=old,
              why="the attract loop's game start: a credit on the MVS")
    # (the countdown's hold: in mvs_start_without_credits's vblank code - one hook, the least time on the AES)


START_CHANGE = 0x10FDAD         # BIOS: Start / Select pressed this frame (bit 0: P1 Start)
START_FLAGS = 0x10FDB4          # BIOS: the players whose Start PLAYER_START is given
PLAYER_START = 0x10B2           # the game's PLAYER_START (patches 040 / 060 / 100's chain in front of it)
CREDITS = 0xD00034              # MVS backup RAM: credits, BCD (P1's; P2's at +1 when the sides are kept apart)
HW_DIPS = 0x300001              # MVS hardware DIP switches, low = on: bit 6 = free play


def mvs_start_without_credits(rom):
    """Beta 1, MVS: with no credits the BIOS keeps Start from the game, but the new game uses it during play (the
    pause menu, skipping the how-to-play, ...). So on the MVS, with no credits and not on free play (then the BIOS
    gives every Start itself), a P1 Start while P1 is playing (+0x30A = 1: not at CONTINUE, which is 2) is given to
    PLAYER_START from the vblank, the way the BIOS does it. A player who isn't playing still needs a credit."""
    vblank = 0x1308
    assert rom.u16(vblank) == 0x4EB9
    prev = rom.u32(vblank + 2)
    code = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    beq.s 9f
    cmp.b #1,0x{USER_MODE:X}            | the title waiting with credits in: the countdown held at 30
    bne.s 1f
    cmp.b #3,0x{SYSTEM_REQUEST:X}
    bne.s 9f
    move.b #0x30,0x{COMPULSION_TIMER:X}
    bra.s 9f
1:  cmp.b #2,0x{USER_MODE:X}
    bne.s 9f
    btst #0,0x{START_CHANGE:X}
    beq.s 9f
    cmp.b #1,0x10090A
    bne.s 9f
    tst.w 0x{CREDITS:X}
    bne.s 9f
    btst #6,0x{HW_DIPS:X}
    beq.s 9f
    movem.l %d0-%d7/%a0-%a6,-(%sp)
    move.b #1,0x{START_FLAGS:X}
    jsr 0x{PLAYER_START:X}
    clr.b 0x{START_FLAGS:X}
    movem.l (%sp)+,%d0-%d7/%a0-%a6
9:  jmp 0x{prev:X}
""", why="MVS: the title's countdown held; P1's Start in play with no credits given to the game (the vblank)")
    rom.write(vblank, jsr(code), expect=jsr(prev), why="the vblank: the MVS's countdown hold and P1's Start with no credits")


def mvs_insert_coin(rom):
    """Beta 1, MVS: with no credits (and not on free play) Start does nothing, so the title's blinking PRESS START
    (patch 030) reads INSERT COIN instead - the same 11 letters, in the same place. 030's "on" drawing (11 moves of a
    letter to 2(a0), the fix layer's data port) now calls this, which writes one word or the other, and skips the
    rest of it (same size)."""
    tile = lambda ch: 0x0420 if ch == " " else 0x0A00 + ord(ch) - ord("A")
    press, coin = "PRESS START", "INSERT COIN"
    assert len(press) == len(coin)
    block = b"".join(bytes.fromhex("317C") + tile(c).to_bytes(2, "big") + bytes.fromhex("0002") for c in press)
    at = rom.data.find(block, 0x30600)
    assert at > 0 and rom.data.find(block, at + 2) < 0, "patch 030's PRESS START drawing"
    words = lambda text: "".join(f"    move.w #0x{tile(c):04X},2(%a0)\n" for c in text)
    draw = rom.place_code(f"""
    tst.b 0x{SYSTEM_MODE:X}
    beq.s 1f
    tst.w 0x{CREDITS:X}
    bne.s 1f
    btst #6,0x{HW_DIPS:X}
    beq.s 1f
{words(coin)}    rts
1:
{words(press)}    rts
""", why="title: PRESS START, or INSERT COIN on an MVS with no credits")
    skip = len(block) - 8                               # from after the bra.s to the block's end
    rom.write(at, bytes.fromhex("4EB9") + draw.to_bytes(4, "big") + bytes([0x60, skip]), expect=block[:8],
              why="patch 030's PRESS START: INSERT COIN on an MVS with no credits")


def no_old_hold_text(rom):
    """In 1P Plus, a flicker at the top right just after the wall's collapse at a floor's start: patch 100's old HOLD
    text (the small font, fix row 3, columns 29-32) for one frame. Patch 170 replaced it with the big-font sprite label
    and blanks those fix tiles every frame of a floor, but 100's hold drawing still writes the word each time it runs (a
    floor's first piece, and every hold), and when that comes after 170's blanking the old word shows until the next
    frame. Its 4 letters (data after its empty shape: 16 zero bytes, then the words) are now 170's blank."""
    small = lambda ch: 0x0A00 + ord(ch) - ord("A")
    word = b"".join(small(c).to_bytes(2, "big") for c in "HOLD")
    data = bytes(16) + word
    at = rom.data.find(data, 0x30600)
    assert at > 0 and rom.data.find(data, at + 2) < 0, "patch 100's HOLD label words"
    blank = 0x2407                                      # patch 170's FIX_BLANK
    rom.write(at + 16, blank.to_bytes(2, "big") * 4, expect=word,
              why="patch 100's old HOLD text: blank (no one-frame flash at the top right, 1P Plus)")


def original_game_original_text(rom):
    """Each game its own text: patch 350's rewritten English now shows only in 1 PLAYER PLUS and in the
    story; the original game is back to SNK's English (its how-to-play pages, the gods' dialogue, the ending). The
    story keeps the rewrite (it plays from the title, before a game is chosen). 350's three table
    pickers (lea the original's table ; tst.b <home> ; bne.s 9f ; lea the copy ; 9: rts) get a check of their own in
    place of the tst / bne (same size): the dialogue's and the scene scripts' copies in a 1P Plus game; the story
    table's (the story and the original how-to-play's pages) unless a game is on that isn't 1P Plus."""
    plus, user_mode = 0x10C036, 0x10FDAF
    tables = {0x2C86A: "the dialogue", 0x2C73A: "the scene scripts", 0x2DBE4: "the story / how-to-play"}
    in_plus = rom.place_code(f"""
    tst.b 0x{plus:X}                   | Z clear (the rewrite) in a 1P Plus game
    rts
""", why="text: the rewrite in 1P Plus only")
    story = rom.place_code(f"""
    tst.b 0x{plus:X}
    bne.s 9f                           | 1P Plus: the rewrite
    cmp.b #2,0x{user_mode:X}            | no game on (the story): the rewrite; the original game: SNK's
9:  rts
""", why="text: the story's rewrite, SNK's how-to-play in the original game")
    for orig, what in tables.items():
        for reg in (0x41F9, 0x43F9):                    # lea abs.l,a0 / a1
            pat = reg.to_bytes(2, "big") + orig.to_bytes(4, "big") + bytes.fromhex("4A39") + HOME.to_bytes(4, "big") \
                + bytes.fromhex("6606") + reg.to_bytes(2, "big")
            at = rom.data.find(pat, 0x30600)
            if at > 0:
                break
        assert at > 0 and rom.data.find(pat, at + 2) < 0, "patch 350's picker for %s" % what
        cond = story if orig == 0x2DBE4 else in_plus
        rom.write(at + 6, jsr(cond) + bytes.fromhex("6706"), expect=pat[6:14],
                  why="patch 350's %s: SNK's English in the original game" % what)


def own_game_id(rom):
    """The Plus's own game ID (NGH, the header's word at 0x108): 0x1021 for the original's 0x0021. The BIOS keeps
    each game's soft-dip settings, bookkeeping and memory-card saves under this number, so with the original's the
    Plus and an original cartridge in the same slot share them (and their saves would mix). Official games'
    numbers are all below 0x1000. Nothing in the game or the patches reads it. Old memory-card saves stay under
    the original's number: the Plus starts with none."""
    rom.write(0x108, bytes.fromhex("1021"), expect=bytes.fromhex("0021"), why="the game's ID (NGH): the Plus's own")


SUB_FLOOR, SUB_FRAME = 0x10C05E, 0x10C05F   # patch 290's copies of the sub-mode (read by 130 / 170)
SUB_LAST = 0x10C06B             # patch 400's: P1's sub-mode last frame (set after 290's copies)


def continue_scene_till_the_map(rom):
    """Start on CONTINUE: the kid's flying sprite flashed over the right-hand panel for a frame. After a continue,
    P1's sub-mode goes 22 (CONTINUE) -> 25 ("on to the next floor / restart", one frame) -> 6 (the map). Patch 290's
    copies of the sub-mode said 25 on that frame, and patch 130 counts 25 as a floor's start, so it moved the
    CONTINUE scene's objects to their places in a floor: object 1 (the boy in the scene, NEXT's piece in a floor) to
    NEXT's old spot, x 240. Now 25 straight after CONTINUE (21 / 22) keeps the copies as they were in CONTINUE (22
    for the well's, 12 for the frame's; patch 400's copy for the objects follows the well's), as patch 435 does for
    25 after a god's scene. Through 435's own check in its two copy stubs, which runs only when the sub-mode is 25:
    nothing added to the other frames (a per-frame check moved recorded tests' timing)."""
    head = bytes.fromhex("0C390019") + P1_SUB.to_bytes(4, "big")         # cmp.b #25,P1_SUB ; bne.s ; jsr <god>
    stubs = {}
    at = rom.data.find(head, 0x30600)
    while at > 0:
        j = at + 10
        if rom.data[at + 8] == 0x66 and rom.u16(j) == 0x4EB9 and rom.data[j + 6] == 0x66 \
                and rom.u16(j + 8) == 0x13FC and rom.u16(j + 10) == 16:
            stubs[rom.u32(j + 12)] = j
        at = rom.data.find(head, at + 2)
    assert set(stubs) == {SUB_FLOOR, SUB_FRAME}, "patch 435's copy stubs: %s" % [hex(a) for a in stubs]
    god = rom.u32(stubs[SUB_FLOOR] + 2)
    assert rom.u32(stubs[SUB_FRAME] + 2) == god
    for to, value in ((SUB_FLOOR, 22), (SUB_FRAME, 12)):
        code = rom.place_code(f"""
    jsr 0x{god:X}                       | 25 straight after a god's scene: Z set (the stub then writes 16)
    beq.s 9f
    cmp.b #21,0x{SUB_LAST:X}            | 25 straight after CONTINUE?
    blo.s 8f
    cmp.b #22,0x{SUB_LAST:X}
    bhi.s 8f
    move.b #{value},0x{to:X}            | as in CONTINUE
8:  andi.b #0xFB,%ccr                   | Z clear: the stub keeps what's there
9:  rts
""", why="1P Plus: 25 after CONTINUE seen as CONTINUE (patch 290's copy 0x%X)" % to)
        rom.write(stubs[to], jsr(code), expect=jsr(god),
                  why="patch 435's copy stub: 25 after CONTINUE too (1P Plus)")


# The ending's new scene (the user's, 2026-12-25/26): after PRODUCER, the tower top rumbling in the clouds before it
# lifts off. Its knobs:
SCENE_FRAMES = 239              # its own frames between the dissolves (+15 in, +16 out: 4.5 s on screen)
SCENE_STILL = 15                # frames before the clouds start moving (after the dissolve in)
# the tower's shake (the user's pick, 2026-12-26: slight from the start, calm, building a little): 1 px nudges, left
# and right in turn, each held SHAKE_HOLD frames, every SHAKE_SLOW frames at first, every SHAKE_FAST by frame
# SHAKE_FULL; from SHAKE_BOB_FROM of the way, every SHAKE_BOB_EVERY-th nudge 1 px down too
SHAKE_SLOW, SHAKE_FAST, SHAKE_FULL, SHAKE_HOLD, SHAKE_BOB_FROM, SHAKE_BOB_EVERY = 12, 7, 230, 3, 0.5, 4
# the hills scene after it (the tower lifting off): the same shake, gentler - it's further away (the user, 2026-12-26)
HILLS_SHAKE_SLOW, HILLS_SHAKE_FAST, HILLS_SHAKE_HOLD = 20, 12, 3   # (no bob)
HILLS_FRAMES = 768              # the scene's timer (P1 +0x100) at its start (the lift-off at 576)
HILLS_SHAKE_END = 250          # the scene's frame the shake stops: about 1 s after the lift-off (192) starts (the user: "not
                                # much after it starts to move vertically")
HILLS_TOWER = 0x019             # the lifting tower object's sprite entry: its first sprite - 1 (0x01A)
# the distant flock (the user's: "perfect" - keep them for elsewhere too): specks crossing right to left
BIRDS = [(0, 58, 0), (7, 54, 3), (13, 61, 5), (19, 51, 1), (24, 64, 6), (31, 56, 2), (38, 60, 4), (44, 53, 7),
         (52, 62, 3)]                   # (x after the first, y, flap phase)
BIRD_START, BIRD_SPEED = 236, 0.6       # the first bird's x at the scene's start (under the right panel), px a frame
BIRD_COLOUR = (0x70, 0x84, 0xA4)
BIRD_SHAPES = [[(0, 0), (1, 1), (2, 0)], [(0, 1), (1, 1), (2, 1)], [(0, 1), (1, 0), (2, 1)]]   # v, -, ^
BIRD_FLAP = [0, 1, 2, 1]                # the wings' cycle, a step every BIRD_FLAP_FRAMES (+ phase * 3)
BIRD_FLAP_FRAMES, BIRD_BOB_FRAMES = 5, 23   # (a 1 px bob, on and off, every BIRD_BOB_FRAMES (+ phase * 7))
BIRD_SPRITES = 0x090                    # 9 sprites (behind the clouds and the tower)
CLOUDS_GONE = 208               # frames (from the first move) for the clouds to clear the window
CLOUDS_TRAVEL = 160             # px the clouds travel (each times its own speed)
TOWER_ART_AT = (116, 122)       # where the tower top's art (88 x 102) sits: flush with the screen's bottom
CLOUD_ART = "art/ending/clouds/Sprite-%04d.png"   # the user's clouds (1-3 are Aseprite files with a .png name)
# (cloud, x, y, direction, speed) in drawing order - behind the tower, then in front (later ones in front)
CLOUDS_BEHIND = [(5, 192, 178, 1, 1.0), (1, 92, 184, -1, 0.9), (4, 206, 196, 1, 0.7)]
CLOUDS_FRONT = [(9, 160, 196, 1, 0.9), (3, 104, 200, -1, 1.2), (10, 142, 206, 1, 0.8), (2, 186, 204, 1, 1.1),
                (7, 96, 216, -1, 1.3), (6, 190, 217, 1, 1.3), (8, 168, 190, 1, 0.9), (8, 120, 213, -1, 0.7)]
SCENE_SPRITES = (0x0A0, 0x0B0, 0x0C0)   # the behind clouds, the tower, the front clouds (0x07B-0x10F: never
                                        # written through the ending - VRAM census 2026-12-26)
PANELS, PANEL_COPIES, PANEL_ROWS = 0x00A, 0x0E0, 14   # the side panels (patch 130: P2's wall sprites 0x00A-0x011,
                                        # just after the sky - so in front of nothing new) copied in front of the
                                        # clouds while the scene is up (8 sprites, 14 rows)
CLOUD_PALETTE = 0x9A            # (empty in the game's colour table, which the title loads; no patch uses it)
SCENE_RAM = 0x10D800            # spare RAM (0x10D700 on: never written - a RAM census)
PLUS_SHIFT = 88                 # patch 110: P1's sprite chains (below 0x135) moved right in 1 PLAYER PLUS
SCENE_TOWER = 50                  # the picture (6 x 7, palette B5 - the lifting tower's; never drawn by the game)


def read_art(path):
    """A picture's pixels as rows of ((r, g, b), alpha): a PNG, or an Aseprite file (RGBA, its first frame)."""
    import struct, zlib
    from png_tiles import read_rgba
    data = open(path, "rb").read()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return read_rgba(path)
    assert struct.unpack_from("<H", data, 4)[0] == 0xA5E0, "%s: neither a PNG nor an Aseprite file" % path
    w, h, depth = struct.unpack_from("<HHH", data, 8)
    assert depth == 32, "%s: an RGBA Aseprite file, please" % path
    img = [[((0, 0, 0), 0) for _ in range(w)] for _ in range(h)]
    off = 128
    _, _, oldn, _, _, newn = struct.unpack_from("<IHHH2sI", data, off)
    c = off + 16
    for _ in range(newn or oldn):
        size, kind = struct.unpack_from("<IH", data, c)
        if kind == 0x2005:                                  # a cel: x, y, then its pixels (raw or zlib)
            _, x0, y0, _, ct = struct.unpack_from("<HhhBH", data, c + 6)
            if ct in (0, 2):
                cw, ch = struct.unpack_from("<HH", data, c + 22)
                px = data[c + 26:c + size]
                if ct == 2:
                    px = zlib.decompress(px)
                for j in range(ch):
                    for i in range(cw):
                        r, g, b, a = px[(j * cw + i) * 4:(j * cw + i) * 4 + 4]
                        if a and 0 <= x0 + i < w and 0 <= y0 + j < h:
                            img[y0 + j][x0 + i] = ((r, g, b), a)
        c += size
    return img


def ending_new_scene(rom, root):
    """The ending in 1 PLAYER PLUS, in the user's new order (2026-12-26): the balloons, PRODUCER, the NEW scene,
    PLANNER, PROGRAMER, the tower on the hills, DESIGNER, SOUND, the tower in the sky, SPECIAL THANKS, PLUS VERSION,
    the night sky... The ending (P1 sub-mode 26) runs a list of steps (0x90A4: P1 +0x102 the step): a scene's set-up,
    its run, which ends it with the dissolve (+0x79 = 31: 16 frames of dots in, the next step run once, 15 out - the
    game held meanwhile); a credits break's black (0x94DC), then a page a step (256 frames each, the message number
    +0x104 counting up 2 a page - so the pages keep their order; 0x950A goes on to the next page, 0x9584 ends the
    break with the dissolve). Here the dispatcher (0x9096) takes a longer list of our own in 1 PLAYER PLUS - from the
    ending's first step on (a flag), so a save from the middle of an old ending carries on with the old list.
    The new scene: the sky (picture 105, as the hills scene draws it), the tower top (picture 50) and the user's
    clouds on sprites the ending never touches; each frame its positions go through the game's own sprite set-up
    list (0x100100: written in the vblank), as the game's scenes do theirs. The clouds' colours: palette 0x9A, empty
    in the game's colour table - put there, so the title's start (0x7068: all 256 palettes from the table) loads them
    with the rest; nothing runs each frame (a per-frame check moved recorded tests' timing). A save from before this
    build hasn't been through that title: a flag set at the title's start says the colours are in, and without it the
    scene's set-up writes them itself (under the dissolve's black). See the knobs above."""
    import os
    from patchlib import jmp
    from png_tiles import rgb_to_neo
    DISPATCH, OLD_STEPS = 0x9096, 0x90A4
    assert bytes(rom.data[DISPATCH:DISPATCH + 14]) == bytes.fromhex("7000102E0102E548207B00044ED0"), "dispatcher"
    old = [rom.u32(OLD_STEPS + 4 * i) for i in range(18)]
    assert old[:14] + old[15:] == [0x90EC, 0x9182, 0x94DC, 0x950A, 0x9584, 0x919A, 0x9222, 0x94DC, 0x950A, 0x9584,
                                   0x9284, 0x9318, 0x94DC, 0x950A, 0x9344, 0x93A6, 0x949C], "the ending's steps"
    plus_version = old[14]                  # patch 520's: SPECIAL THANKS, then the PLUS VERSION page
    NEW, LOADED, RUN, HOFF = SCENE_RAM, SCENE_RAM + 1, SCENE_RAM + 2, SCENE_RAM + 4

    # the tower top: where its art is in the picture (6 x 7 squares)
    p = rom.u32(PICTURES + 4 * SCENE_TOWER)
    cols, rows = rom.u16(p) + 1, rom.u16(p + 2) + 1
    assert (cols, rows) == (6, 7), "picture %d: %dx%d" % (SCENE_TOWER, cols, rows)
    xs, ys = [], []
    for c in range(cols):
        for r in range(rows):
            t, a = rom.u16(p + 4 + 4 * (c * rows + r)), rom.u16(p + 6 + 4 * (c * rows + r))
            if t == 0x00FF and not a:
                continue
            px = rom.sprite_tile(t | (a >> 4 & 15) << 16)
            for y in range(16):
                for x in range(16):
                    if px[15 - y if a & 2 else y][15 - x if a & 1 else x]:
                        xs.append(c * 16 + x)
                        ys.append(r * 16 + y)
    assert (max(xs) - min(xs) + 1, max(ys) - min(ys) + 1) == (88, 102), "the tower top's art"
    tower_x, tower_y = TOWER_ART_AT[0] - min(xs), TOWER_ART_AT[1] - min(ys)

    # the clouds' tiles and colours
    arts, colours = {}, []
    for n in sorted({c[0] for c in CLOUDS_BEHIND + CLOUDS_FRONT}):
        arts[n] = read_art(os.path.join(root, CLOUD_ART % n))
        for row in arts[n]:
            for rgb, a in row:
                if a and rgb not in colours:
                    colours.append(rgb)
    for c in [BIRD_COLOUR] + [c for s in TWINKLES for c in s["colours"]]:   # (the twinkles' too: same palette)
        if c not in colours:
            colours.append(c)
    assert len(colours) <= 15, "the clouds, birds and twinkles: %d colours (15 at most)" % len(colours)
    bird_tiles = []
    for shape in BIRD_SHAPES:
        px = [[0] * 16 for _ in range(16)]
        for x, y in shape:
            px[y][x] = colours.index(BIRD_COLOUR) + 1
        t_ = rom.add_sprite_tile(px, why="the ending's new scene: a distant bird")
        bird_tiles.append((t_ & 0xFFFF, CLOUD_PALETTE << 8 | (t_ >> 16 & 15) << 4))
    palette = [rgb_to_neo(c) for c in colours] + [0] * (15 - len(colours))
    chains, tiles = [], []                  # (first sprite, count, rows, x, y, direction, speed * 64, width)
    for group, first in ((CLOUDS_BEHIND, SCENE_SPRITES[0]), (CLOUDS_FRONT, SCENE_SPRITES[2])):
        for n, x, y, d, v in group:
            art = arts[n]
            w, h = len(art[0]), len(art)
            count, crows = (w + 15) // 16, (h + 15) // 16
            for c in range(count):
                words = []
                for r in range(crows):
                    px = [[(colours.index(art[r * 16 + j][c * 16 + i][0]) + 1
                            if r * 16 + j < h and c * 16 + i < w and art[r * 16 + j][c * 16 + i][1] else 0)
                           for i in range(16)] for j in range(16)]
                    t = rom.add_sprite_tile(px, why="the ending's new scene: cloud %d" % n, share=True)
                    words += [t & 0xFFFF, CLOUD_PALETTE << 8 | (t >> 16 & 15) << 4]
                tiles.append(((first + c) * 64, words))
            chains.append((first, count, crows, x, y, d, round(v * 64), w))
            first += count
    assert chains[len(CLOUDS_BEHIND) - 1][0] + chains[len(CLOUDS_BEHIND) - 1][1] <= SCENE_SPRITES[1]
    assert chains[-1][0] + chains[-1][1] <= PANEL_COPIES and PANEL_COPIES + 8 <= 0x10F

    # each frame of the run: the tower's shake, how far the clouds have gone, the birds (as the mock-up: its frame n
    # is the run's r + 15 - the dissolve in shows the run's first frame)
    shake, n, k = [(0, 0)] * (SCENE_FRAMES + 31), 0, 0
    while n < len(shake):
        f_ = min(1.0, n / SHAKE_FULL)
        bob = 1 if f_ > SHAKE_BOB_FROM and k % SHAKE_BOB_EVERY == SHAKE_BOB_EVERY - 1 else 0
        for j in range(SHAKE_HOLD):
            if n + j < len(shake):
                shake[n + j] = (1 if k % 2 == 0 else -1, bob)
        n += round(SHAKE_SLOW - (SHAKE_SLOW - SHAKE_FAST) * f_)
        k += 1
    frames = []
    for r in range(SCENE_FRAMES):
        n = r + 15
        dx, dy = shake[n]
        t = min(max(0, r - SCENE_STILL), CLOUDS_GONE)
        row = [dx & 255, dy, int(CLOUDS_TRAVEL * (t / CLOUDS_GONE) ** 1.7), int(n * BIRD_SPEED)]
        for _, _, ph in BIRDS:
            row.append(BIRD_FLAP[((n + ph * 3) // BIRD_FLAP_FRAMES) % 4] | (((n + ph * 7) // BIRD_BOB_FRAMES) % 2) << 2)
        frames.append(tuple(row))
    ROW = len(frames[0])
    hills, n, k = [0] * HILLS_FRAMES, 0, 0
    while n < HILLS_SHAKE_END:
        for j in range(HILLS_SHAKE_HOLD):
            if n + j < HILLS_SHAKE_END:
                hills[n + j] = (1 if k % 2 == 0 else -1) & 255
        n += round(HILLS_SHAKE_SLOW - (HILLS_SHAKE_SLOW - HILLS_SHAKE_FAST) * min(1.0, n / HILLS_FRAMES))
        k += 1
    hills_s = "".join("    .byte %s\n" % ", ".join(str(b) for b in hills[i:i + 16]) for i in range(0, HILLS_FRAMES, 16))

    pos = lambda y: "((496 - %d) & 0x1FF) << 7" % y
    steps = [old[0], old[1], old[2], old[4], "setup", "run", "hide", old[3], old[4], "hills_setup", "hills_run",
             old[7], old[8], old[9], old[10], old[11], old[12], plus_version, old[15], old[16], old[17]]
    LIST_ENTRY = 0x2790                     # a0 = the sprite set-up list's next entry (d0 used)
    steps_s = "".join("    .long %s\n" % (s if isinstance(s, str) else "0x%X" % s) for s in steps)
    chains_s = "".join("    .word 0x%X, %d, %d, %d, %d, %d, %d, %d\n" % c for c in chains)
    tiles_s = "".join("    .word 0x%X, %d, %s\n" % (a, len(ws) - 1, ", ".join("0x%X" % x for x in ws))
                      for a, ws in tiles)
    frames_s = "".join("    .byte %s\n" % ", ".join(str(b) for b in f) for f in frames)
    birds_s = "".join("    .word %d, %d\n" % (BIRD_START + ox - PLUS_SHIFT, 496 - y) for ox, y, _ in BIRDS)
    bird_tiles_s = "".join("    .word 0x%X, 0x%X\n" % bt for bt in bird_tiles)
    code = rom.place_code(f"""
dispatch:                              | the ending's steps (0x9096): ours in 1 PLAYER PLUS
    moveq #0,%d0
    move.b 0x102(%a6),%d0
    tst.b 0x{PLUS:X}
    beq.s 8f
    tst.b %d0
    bne.s 1f
    move.b #1,0x{NEW:X}                | the ending's first step: the new order from here on
1:  tst.b 0x{NEW:X}
    beq.s 8f
    lsl.w #2,%d0
    lea steps(%pc),%a0
    move.l (%a0,%d0.w),%a0
    jmp (%a0)
8:  lsl.w #2,%d0
    lea 0x{OLD_STEPS:X},%a0
    move.l (%a0,%d0.w),%a0
    jmp (%a0)

setup:                                 | the new scene's set-up (in the dissolve, under its black)
    moveq #88,%d0                      | the frame round the scene, the sky (as the hills scene)
    moveq #2,%d1
    jsr 0x8E7C
    moveq #105,%d0
    moveq #6,%d1
    jsr 0x8E7C
    lea 0x3C0000,%a4                   | the side panels' copies in front (their tiles, then SCB2-4)
    move.w #1,4(%a4)
    move.w #{PANELS * 64},%d4
    move.w #{PANEL_COPIES * 64},%d5
    moveq #7,%d6
10: move.w %d4,%d2
    move.w %d5,%d3
    moveq #{PANEL_ROWS * 2 - 1},%d7
11: bsr copy_word
    dbf %d7,11b
    add.w #64,%d4
    add.w #64,%d5
    dbf %d6,10b
    move.w #0x{0x8000 + PANELS:X},%d4
    move.w #0x{0x8000 + PANEL_COPIES:X},%d5
    moveq #2,%d6
12: move.w %d4,%d2
    move.w %d5,%d3
    moveq #7,%d7
13: bsr copy_word
    dbf %d7,13b
    add.w #0x200,%d4
    add.w #0x200,%d5
    dbf %d6,12b
    moveq #{SCENE_TOWER},%d0             | the tower top
    move.w #{SCENE_SPRITES[1] * 64},%d1
    jsr 0x8EBA
    lea 0x3C0000,%a4                   | the clouds' tiles
    move.w #1,4(%a4)
    lea cloud_tiles(%pc),%a0
2:  move.w (%a0)+,%d0
    beq.s 4f
    move.w (%a0)+,%d7
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d0,(%a4)
    nop
    nop
3:  move.w (%a0)+,2(%a4)
    nop
    dbf %d7,3b
    move.w (%sp)+,%sr
    bra.s 2b
4:  clr.w 0x{RUN:X}
    tst.b 0x{LOADED:X}                 | the clouds' colours: loaded with the title's (a save from before: here)
    bne.s 5f
    lea 0x{0x400000 + CLOUD_PALETTE * 32 + 2:X},%a0
    lea colours(%pc),%a1
    moveq #14,%d0
6:  move.w (%a1)+,(%a0)+
    dbf %d0,6b
5:  bsr.w place
    addq.b #1,0x102(%a6)
    rts

hills_setup:                           | the hills scene: its tower's shake from nothing
    clr.w 0x{HOFF:X}
    jmp 0x{old[5]:X}
hills_run:                             | the hills scene's step, then its tower's x nudged (by the change only)
    jsr 0x{old[6]:X}
    movem.l %d0-%d2/%a0-%a1,-(%sp)
    move.w #{HILLS_FRAMES},%d0
    sub.w 0x100(%a6),%d0
    bcs.s 9f
    cmp.w #{HILLS_FRAMES},%d0
    bhs.s 9f
    lea hills_shake(%pc),%a0
    move.b (%a0,%d0.w),%d1
    ext.w %d1
    move.l 0x38(%a6),%a1               | the tower's object (of the 6)
    moveq #5,%d2
1:  move.l (%a1),%a0
    cmp.w #{HILLS_TOWER},(%a0)
    beq.s 2f
    lea 0x100(%a1),%a1
    dbf %d2,1b
    bra.s 9f
2:  move.w %d1,%d0
    sub.w 0x{HOFF:X},%d0
    add.w %d0,0x0C(%a1)
    move.w %d1,0x{HOFF:X}
9:  movem.l (%sp)+,%d0-%d2/%a0-%a1
    rts

copy_word:                             | VRAM d2 -> d3 (both moved on 1)
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d2,(%a4)
    nop
    nop
    nop
    move.w 2(%a4),%d0
    move.w %d3,(%a4)
    nop
    nop
    move.w %d0,2(%a4)
    move.w (%sp)+,%sr
    addq.w #1,%d2
    addq.w #1,%d3
    rts

run:                                   | each frame
    addq.w #1,0x{RUN:X}
    cmp.w #{SCENE_FRAMES},0x{RUN:X}
    blo.w place
    move.b #31,0x79(%a6)               | the end: the dissolve, as each scene
    addq.b #1,0x102(%a6)
    rts

place:                                 | this frame's positions, through the sprite set-up list
    movem.l %d0-%d7/%a0-%a3,-(%sp)
    move.w 0x{RUN:X},%d0
    mulu #{ROW},%d0
    lea frames(%pc),%a2
    adda.w %d0,%a2
    move.l %a2,-(%sp)
    move.b (%a2)+,%d4
    ext.w %d4
    move.b (%a2)+,%d5
    ext.w %d5
    moveq #0,%d3
    move.b (%a2),%d3                   | how far the clouds have gone
    jsr 0x{LIST_ENTRY:X}               | the tower top
    move.w #{SCENE_SPRITES[1] - 1},(%a0)+
    move.w #0x0FFF,(%a0)+
    move.w #5,(%a0)+
    move.w #{tower_x - PLUS_SHIFT},%d0       | (patch 110 moves P1's chains right 88 px)
    add.w %d4,%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    move.w %d0,(%a0)+
    move.w #{496 - tower_y},%d0
    sub.w %d5,%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    or.w #7,%d0
    move.w %d0,(%a0)+
    lea chains(%pc),%a3
    moveq #{len(chains) - 1},%d7
5:  move.w %d3,%d4                     | the cloud's way: x out, y up an 8th as much
    mulu 12(%a3),%d4
    lsr.l #6,%d4
    move.w %d4,%d5
    lsr.w #3,%d5
    tst.w 10(%a3)
    bpl.s 6f
    neg.w %d4
6:  add.w 6(%a3),%d4
    neg.w %d5
    add.w 8(%a3),%d5
    jsr 0x{LIST_ENTRY:X}
    move.w (%a3),%d0
    subq.w #1,%d0
    move.w %d0,(%a0)+
    move.w #0x0FFF,(%a0)+
    move.w 2(%a3),%d0
    subq.w #1,%d0
    move.w %d0,(%a0)+
    move.w %d4,%d0                     | out of the window: hidden
    add.w 14(%a3),%d0
    cmp.w #92,%d0
    ble.s 7f
    cmp.w #228,%d4
    bge.s 7f
    sub.w #{PLUS_SHIFT},%d4
    and.w #0x1FF,%d4
    lsl.w #7,%d4
    move.w %d4,(%a0)+
    move.w #496,%d0
    sub.w %d5,%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    or.w 4(%a3),%d0
    move.w %d0,(%a0)+
    bra.s 8f
7:  clr.l (%a0)+
8:  lea 16(%a3),%a3
    dbf %d7,5b
    move.l (%sp)+,%a2                  | the birds: x from the flock's way, each its wings and bob
    moveq #0,%d5                       | (the wings from the frame before: they reach the screen at once, the
    tst.w 0x{RUN:X}                    | places only with the next vblank's list - in step, as the mock-up)
    beq.s 1f
    moveq #-{ROW},%d5
1:  moveq #0,%d3
    move.b 3(%a2),%d3
    addq.l #4,%a2
    lea birds(%pc),%a3
    lea 0x3C0000,%a4
    move.w #1,4(%a4)
    move.w #{BIRD_SPRITES * 64},%d6
    moveq #{len(BIRDS) - 1},%d7
9:  jsr 0x{LIST_ENTRY:X}
    move.w %d6,%d0
    lsr.w #6,%d0
    subq.w #1,%d0
    move.w %d0,(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    move.w (%a3)+,%d0
    sub.w %d3,%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    move.w %d0,(%a0)+
    moveq #0,%d1
    move.b (%a2)+,%d1
    move.w %d1,%d2
    lsr.w #2,%d2                       | (the bob)
    move.w (%a3)+,%d0
    sub.w %d2,%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    or.w #1,%d0
    move.w %d0,(%a0)+
    move.b -1(%a2,%d5.w),%d1           | the wings: the sprite's tile
    and.w #3,%d1
    lsl.w #2,%d1
    lea bird_tiles(%pc),%a1
    adda.w %d1,%a1
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d6,(%a4)
    nop
    nop
    move.w (%a1)+,2(%a4)
    nop
    move.w (%a1),2(%a4)
    move.w (%sp)+,%sr
    add.w #64,%d6
    dbf %d7,9b
    movem.l (%sp)+,%d0-%d7/%a0-%a3
    rts

hide:                                  | after the scene (in the dissolve): its sprites hidden, then the black
    jsr 0x{LIST_ENTRY:X}
    move.w #{SCENE_SPRITES[1] - 1},(%a0)+
    move.w #0x0FFF,(%a0)+
    move.w #5,(%a0)+
    clr.l (%a0)+
    lea chains(%pc),%a3
    moveq #{len(chains) - 1},%d7
1:  jsr 0x{LIST_ENTRY:X}
    move.w (%a3),%d0
    subq.w #1,%d0
    move.w %d0,(%a0)+
    move.w #0x0FFF,(%a0)+
    move.w 2(%a3),%d0
    subq.w #1,%d0
    move.w %d0,(%a0)+
    clr.l (%a0)+
    lea 16(%a3),%a3
    dbf %d7,1b
    moveq #{len(BIRDS) - 1},%d7        | the birds
    move.w #{BIRD_SPRITES - 1},%d1
3:  jsr 0x{LIST_ENTRY:X}
    move.w %d1,(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    clr.l (%a0)+
    addq.w #1,%d1
    dbf %d7,3b
    moveq #1,%d7                       | the panels' copies
    move.w #{PANEL_COPIES - 1},%d1
2:  jsr 0x{LIST_ENTRY:X}
    move.w %d1,(%a0)+
    move.w #0x0FFF,(%a0)+
    move.w #3,(%a0)+
    clr.l (%a0)+
    addq.w #4,%d1
    dbf %d7,2b
    jmp 0x94DC

    .even
steps:
{steps_s}
chains:                                | first sprite, count, rows, x, y, direction, speed * 64, width
{chains_s}
cloud_tiles:                           | VRAM address, words - 1, the words (tile, attributes)
{tiles_s}
    .word 0
colours:
    .word {", ".join("0x%04X" % w for w in palette)}
birds:                                 | x at the start (less patch 110's shift), the SCB3 y
{birds_s}
hills_shake:                           | the hills scene's tower: x, each frame of its timer
{hills_s}
    .even
bird_tiles:                            | v, -, ^ (tile, attributes)
{bird_tiles_s}
frames:                                | each frame: the tower's x, y shake, the clouds' way
{frames_s}
    .even
""", why="1P Plus ending: the new order, the new scene (the tower top rumbling in the clouds)")
    dispatch = code
    rom.write(DISPATCH, jmp(dispatch), expect=bytes.fromhex("7000102E0102"),
              why="the ending's steps: the new order and scene (1P Plus)")

    rom.write(GAME_COLOURS + 32 * CLOUD_PALETTE + 2, b"".join(w.to_bytes(2, "big") for w in palette),
              expect=bytes(30), why="the game's colour table: the ending's new scene's clouds (an empty palette)")
    TITLE_START = 0x7068                    # jsr <an earlier patch's> (attract step 0: all the colours loaded)
    assert rom.u16(TITLE_START) == 0x4EB9
    prev = rom.u32(TITLE_START + 2)
    loaded = rom.place_code(f"""
    move.b #1,0x{LOADED:X}             | the colour table loaded (the clouds' colours with it)
    jmp 0x{prev:X}
""", why="1P Plus ending, the new scene: the clouds' colours known to be loaded")
    rom.write(TITLE_START, jsr(loaded), expect=jsr(prev), why="the title's start: the clouds' colours loaded")
    return dispatch, colours, palette


# Twinkling stars (the user's, 2026-12-26, from mock-ups): now and then a star in a night sky sparkles - its centre
# white, the cross bright, then a pixel longer each way, and back. Its knobs:
TWINKLE = [0] * 6 + [1] * 11 + [0] * 6  # a twinkle, frame by frame: 0 the small sparkle, 1 the bigger (the user's pick)
TWINKLE_SPRITE = 0x0F8          # (free in the god's scene and the ending - VRAM census; in front of the skies)
TWINKLES = [
    # the Sun God's scene with both kids (level 120): its night sky's stars, one at a time, 1.5-3 s apart, never the
    # same twice running; the schedule repeats while the god talks
    dict(stars=[(112, 54), (220, 61), (103, 77), (210, 45)],       # (x, y on screen: the star's centre)
         colours=[(255, 255, 255), (176, 216, 255), (65, 152, 247)],   # centre, arms, the bigger frame's tips
         events=[(30, 0), (150, 1), (260, 2), (420, 3), (520, 0), (680, 2), (790, 1), (940, 3)],   # (frame, star)
         repeat=1080),
    # the ending's night sky panning down to the desert: stars as they are before the pan (they move up with it); the
    # frames count from the pan step's start (the sky starts moving at 64: 1 px every 2 frames), the first just
    # before it moves, the last as the low star leaves the top
    dict(stars=[(126, 82), (196, 180), (192, 74), (127, 212)],
         colours=[(255, 255, 255), (211, 211, 255), (169, 169, 255)],
         events=[(48, 0), (118, 1), (198, 2), (308, 1), (446, 3)],
         repeat=0),
]


def twinkling_stars(rom, ending):
    """The twinkles (see the knobs above), on one sprite in front of the sky, its place through the sprite set-up
    list. Its colours are in the clouds' palette (0x9A - see ending_new_scene: loaded with the title's; a save from
    before that loads them itself). The god's scene: sub-mode 16's handler (the table 0x19F6) is wrapped - the
    sparkle runs only in 1 PLAYER PLUS at level 120 while the god talks (its state +0x7A = 3), and is put away when
    that ends. The ending's pan: its two steps (the night's set-up, the pan) in our step list wrapped, the stars'
    height following the pan's scroll (P1 +0x5C: 496 at the start, + 1 a px)."""
    from patchlib import jmp
    dispatch, colours, palette = ending
    LOADED = SCENE_RAM + 1
    T_GOD, T_PAN, SHOWN = SCENE_RAM + 8, SCENE_RAM + 10, SCENE_RAM + 12
    LIST_ENTRY, SUB_TABLE, LEVEL, SUB, STATE, SCROLL = 0x2790, 0x19F6, 0x100906, 0x10066C, 0x10067A, 0x10065C
    GOD_SCENE, NIGHT_SETUP, NIGHT_PAN = 0x5C0A, 0x9344, 0x93A6
    assert rom.u32(SUB_TABLE + 4 * 16) == GOD_SCENE

    tiles = []
    for s in TWINKLES:
        centre, arm, tip = (colours.index(c) + 1 for c in s["colours"])
        for big in (0, 1):
            px = [[0] * 16 for _ in range(16)]
            px[2][2] = centre
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px[2 + dy][2 + dx] = arm
                if big:
                    px[2 + 2 * dy][2 + 2 * dx] = tip
            t = rom.add_sprite_tile(px, why="twinkling stars: a sparkle")
            tiles.append((t & 0xFFFF, CLOUD_PALETTE << 8 | (t >> 16 & 15) << 4))
    tables = ""
    for n, s in enumerate(TWINKLES):
        assert all(a < b for (a, _), (b, _) in zip(s["events"], s["events"][1:])), "twinkles in order, please"
        assert all(b - a >= len(TWINKLE) for (a, _), (b, _) in zip(s["events"], s["events"][1:])), "one at a time"
        tables += "events_%d:\n" % n + "".join("    .word %d, %d\n" % (t, 4 * k) for t, k in s["events"]) + \
            "    .word 0xFFFF\n"
        tables += "stars_%d:\n" % n + "".join("    .word 0x%X, %d\n" % (((x - 2 - PLUS_SHIFT) & 0x1FF) << 7, y - 2)
                                             for x, y in s["stars"])
        tables += "tiles_%d:\n" % n + "".join("    .word 0x%X, 0x%X\n" % tiles[2 * n + b] for b in (0, 1))
    seq_s = ", ".join(str(b) for b in TWINKLE)
    code = rom.place_code(f"""
    bra.w god                          | (the entries: +0, +4, +8)
    bra.w night_setup
    bra.w night_pan
god:                                   | sub-mode 16 (a god's scene), then the Sun God's twinkles
    jsr 0x{GOD_SCENE:X}
    movem.l %d0-%d4/%a0-%a4,-(%sp)
    tst.b 0x{PLUS:X}
    beq.s 9f
    cmp.b #120,0x{LEVEL:X}
    bne.s 9f
    move.w #0xFFFF,%d4                 | (no twinkle: put away)
    cmp.b #16,0x{SUB:X}
    bne.s 2f
    cmp.b #3,0x{STATE:X}
    bne.s 1f
    tst.b 0x{LOADED:X}                 | the colours (a save from before the title loaded them: here)
    bne.s 3f
    move.b #1,0x{LOADED:X}
    lea 0x{0x400000 + CLOUD_PALETTE * 32 + 2:X},%a0
    lea colours(%pc),%a1
    moveq #14,%d0
4:  move.w (%a1)+,(%a0)+
    dbf %d0,4b
3:  move.w 0x{T_GOD:X},%d4
    addq.w #1,0x{T_GOD:X}
    cmp.w #{TWINKLES[0]["repeat"]},0x{T_GOD:X}
    blo.s 2f
1:  clr.w 0x{T_GOD:X}
2:  move.w #496,%d3
    lea events_0(%pc),%a1
    lea stars_0(%pc),%a2
    lea tiles_0(%pc),%a3
    bsr sparkle
9:  movem.l (%sp)+,%d0-%d4/%a0-%a4
    rts

night_setup:                           | the ending's night sky: the twinkles' count from nothing
    clr.w 0x{T_PAN:X}
    jmp 0x{NIGHT_SETUP:X}
night_pan:                             | the pan's step, then its twinkles
    jsr 0x{NIGHT_PAN:X}
    movem.l %d0-%d4/%a0-%a4,-(%sp)
    move.w 0x{T_PAN:X},%d4
    addq.w #1,0x{T_PAN:X}
    move.w 0x{SCROLL:X},%d3
    lea events_1(%pc),%a1
    lea stars_1(%pc),%a2
    lea tiles_1(%pc),%a3
    bsr sparkle
    movem.l (%sp)+,%d0-%d4/%a0-%a4
    rts

sparkle:                               | d4 the frame, d3 the scroll (496 still), a1-a3 the scene's tables
1:  move.w (%a1)+,%d0
    cmp.w #0xFFFF,%d0
    beq.s 8f
    move.w (%a1)+,%d1
    move.w %d4,%d2
    sub.w %d0,%d2
    cmp.w #{len(TWINKLE)},%d2
    bhs.s 1b
    lea seq(%pc),%a0                   | a twinkle: this frame's sparkle
    moveq #0,%d0
    move.b (%a0,%d2.w),%d0
    lsl.w #2,%d0
    adda.w %d0,%a3
    jsr 0x{LIST_ENTRY:X}
    move.w #{TWINKLE_SPRITE - 1},(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    move.w (%a2,%d1.w),(%a0)+
    move.w %d3,%d0
    sub.w 2(%a2,%d1.w),%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    or.w #1,%d0
    move.w %d0,(%a0)+
    lea 0x3C0000,%a4
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w #{TWINKLE_SPRITE * 64},(%a4)
    nop
    nop
    move.w (%a3)+,2(%a4)
    nop
    move.w (%a3),2(%a4)
    move.w (%sp)+,%sr
    move.b #1,0x{SHOWN:X}
    rts
8:  tst.b 0x{SHOWN:X}                  | none: put away (once)
    beq.s 9f
    clr.b 0x{SHOWN:X}
    jsr 0x{LIST_ENTRY:X}
    move.w #{TWINKLE_SPRITE - 1},(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    clr.l (%a0)+
9:  rts

    .even
colours:
    .word {", ".join("0x%04X" % w for w in palette)}
seq:
    .byte {seq_s}
    .even
{tables}
""", why="twinkling stars: the Sun God's scene, the ending's night sky (1P Plus)")
    rom.write(SUB_TABLE + 4 * 16, code.to_bytes(4, "big"), expect=GOD_SCENE.to_bytes(4, "big"),
              why="sub-mode 16 (a god's scene): the Sun God's twinkles")
    steps = rom.data.find(b"".join(a.to_bytes(4, "big") for a in (0x90EC, 0x9182, 0x94DC, 0x9584)), dispatch)
    assert steps > 0 and rom.data.find(rom.data[steps:steps + 16], steps + 1) < 0, "our ending's step list"
    for n, (old, new) in enumerate(((NIGHT_SETUP, code + 4), (NIGHT_PAN, code + 8))):
        rom.write(steps + 4 * (18 + n), new.to_bytes(4, "big"), expect=old.to_bytes(4, "big"),
                  why="the ending's night sky (our step list): its twinkles")


# The title's birds (the user's, 2026-12-26, from mock-ups - "the left version"): on the star's last sound (the
# logo's flash, sound 0x47), a distant flock - the ending's specks - bursts from the tower and flies off left, as if
# the sound frightened them. Its knobs (each bird: frames after the sound it starts, its heading in degrees -
# 180 straight left, 90 up -, its speed at the start and later in px a frame, and where it starts by the tower top):
TITLE_BIRDS = [(0, 165, 2.0, 0.9, -2, 0), (1, 140, 2.2, 1.0, 0, -2), (2, 175, 2.0, 0.9, 2, 0), (3, 185, 1.8, 0.8, -3, 2),
               (4, 125, 2.1, 1.0, 1, -1), (5, 155, 1.8, 0.8, 3, 2), (6, 170, 1.9, 0.85, -1, 1), (7, 148, 1.9, 0.9, 2, 1),
               (9, 160, 1.7, 0.8, 0, 0)]
TITLE_BIRDS_FROM = (240, 58)            # the tower top, on screen
TITLE_BIRDS_EASE = 45                   # frames to slow from the start speed to the later
TITLE_BIRDS_CURVE = 6                   # degrees they turn upwards (over about a second)
TITLE_BIRDS_FLAP = (2, 40, 4)           # frames a wing step while startled, for how long, then frames a step
TITLE_BIRDS_SPRITES = 0x060             # 9 sprites (0x042-0x081 never shown in the title - VRAM census): behind
                                        # the logo and the star (0x082 on), in front of the sky (0x002)


def title_birds(rom, ending):
    """The title's birds (see the knobs above). The attract's step 8 (0x74DA) flashes the logo and plays sound 0x47
    when its count (+0xE8) is 3: that frame starts the flock. Steps 8 and 9 (the title up) are wrapped: each frame
    the birds' places (worked out here, as the mock-up) go through the sprite set-up list, their wings by their
    tile; once all are gone, the sprites are put away. The colours: the ending's palette 0x9A (loaded at the title's
    start; a save from before that writes them itself)."""
    import math
    dispatch, colours, palette = ending
    LOADED, T = SCENE_RAM + 1, SCENE_RAM + 14
    ATTRACT_STEPS, FLASH, TITLE_UP, COUNT = 0x7018, 0x74DA, 0x75AA, 0x1006E8
    assert rom.u32(ATTRACT_STEPS + 4 * 8) == FLASH and rom.u32(ATTRACT_STEPS + 4 * 9) == TITLE_UP
    assert bytes(rom.data[FLASH:FLASH + 6]) == bytes.fromhex("0C6E000300E8"), "the flash's check (count 3)"
    colour = colours.index(BIRD_COLOUR) + 1
    tiles = []
    for shape in BIRD_SHAPES:
        px = [[0] * 16 for _ in range(16)]
        for x, y in shape:
            px[y][x] = colour
        t = rom.add_sprite_tile(px, why="the title's birds", share=True)
        tiles.append((t & 0xFFFF, CLOUD_PALETTE << 8 | (t >> 16 & 15) << 4))
    fast, startled, slow = TITLE_BIRDS_FLAP
    frames, n = [], 0
    while True:
        row, any_ = [], False
        for k, (delay, heading, v0, v1, ox, oy) in enumerate(TITLE_BIRDS):
            t = n - delay
            if t < 0:
                row.append((0, 0, 0))
                continue
            dist = v1 * t + (v0 - v1) * TITLE_BIRDS_EASE * (1 - math.exp(-t / TITLE_BIRDS_EASE))
            a = math.radians(heading - TITLE_BIRDS_CURVE * (1 - math.exp(-t / 60)))
            x = TITLE_BIRDS_FROM[0] + ox + dist * math.cos(a)
            y = TITLE_BIRDS_FROM[1] + oy - dist * math.sin(a) - 0.15 * dist * (1 - math.exp(-t / 60))
            bx, by = int(round(x)) - 1, int(round(y))
            if -3 < bx < 320 and -2 < by < 224:
                shape = BIRD_FLAP[((t + k * 3) // (fast if t < startled else slow)) % 4]
                row.append((((bx & 0x1FF) << 7), ((496 - by) & 0x1FF) << 7 | 1, 4 * shape))
                any_ = True
            else:
                row.append((0, 0, 0))
        if not any_ and n > max(b[0] for b in TITLE_BIRDS):
            break
        frames.append(row)
        n += 1
    frames_s = "".join("    .word %s\n" % ", ".join("0x%X" % w for b in row for w in b) for row in frames)
    tiles_s = "".join("    .word 0x%X, 0x%X\n" % t_ for t_ in tiles)
    code = rom.place_code(f"""
    bra.w flash                        | (the entries: +0 step 8, +4 step 9)
    bra.w up
flash:                                 | the attract's step 8: the logo's flash - the birds start with its sound
    cmp.w #3,0x{COUNT:X}
    beq.s 3f
    bls.s 1f
    clr.w 0x{T:X}                      | (before it: none - a flock cut short by a game's start is forgotten)
    bra.s 1f
3:  move.w #1,0x{T:X}
    tst.b 0x{LOADED:X}                 | the colours (a save from before the title loaded them: here)
    bne.s 1f
    move.b #1,0x{LOADED:X}
    movem.l %d0/%a0-%a1,-(%sp)
    lea 0x{0x400000 + CLOUD_PALETTE * 32 + 2:X},%a0
    lea colours(%pc),%a1
    moveq #14,%d0
2:  move.w (%a1)+,(%a0)+
    dbf %d0,2b
    movem.l (%sp)+,%d0/%a0-%a1
1:  jsr 0x{FLASH:X}
    bra.s birds
up:                                    | the attract's step 9: the title up
    jsr 0x{TITLE_UP:X}
birds:
    tst.w 0x{T:X}
    beq.w 9f
    movem.l %d0-%d4/%a0-%a4,-(%sp)
    move.w 0x{T:X},%d3
    subq.w #1,%d3
    addq.w #1,0x{T:X}
    cmp.w #{len(frames)},%d3
    blo.s 1f
    clr.w 0x{T:X}                      | all gone: put away
    moveq #{len(TITLE_BIRDS) - 1},%d4
    move.w #{TITLE_BIRDS_SPRITES - 1},%d1
2:  jsr 0x2790
    move.w %d1,(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    clr.l (%a0)+
    addq.w #1,%d1
    dbf %d4,2b
    bra.s 8f
1:  moveq #0,%d2                       | (the wings from the frame before: they reach the screen at once, the
    tst.w %d3                          | places only with the next vblank's list - in step, as the mock-up)
    beq.s 4f
    moveq #{-6 * len(TITLE_BIRDS)},%d2
4:  mulu #{6 * len(TITLE_BIRDS)},%d3
    lea frames(%pc),%a2
    adda.l %d3,%a2
    lea 0x3C0000,%a4
    move.w #{TITLE_BIRDS_SPRITES},%d1
    moveq #{len(TITLE_BIRDS) - 1},%d4
3:  jsr 0x2790                         | a bird: its place (height 0: not shown), then its wings' tile
    move.w %d1,%d0
    subq.w #1,%d0
    move.w %d0,(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    move.w (%a2)+,(%a0)+
    move.w (%a2)+,(%a0)+
    move.w (%a2,%d2.w),%d0
    addq.l #2,%a2
    lea tiles(%pc),%a3
    adda.w %d0,%a3
    move.w %d1,%d0
    lsl.w #6,%d0
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w %d0,(%a4)
    nop
    nop
    move.w (%a3)+,2(%a4)
    nop
    move.w (%a3),2(%a4)
    move.w (%sp)+,%sr
    addq.w #1,%d1
    dbf %d4,3b
8:  movem.l (%sp)+,%d0-%d4/%a0-%a4
9:  rts

    .even
colours:
    .word {", ".join("0x%04X" % w for w in palette)}
tiles:                                 | v, -, ^ (tile, attributes)
{tiles_s}
frames:                                | each frame, each bird: SCB4 (x), SCB3 (y, height), its tile * 4
{frames_s}
""", why="the title's birds: scattering from the tower at the logo's flash")
    for n, (old, new) in enumerate(((FLASH, code), (TITLE_UP, code + 4))):
        rom.write(ATTRACT_STEPS + 4 * (8 + n), new.to_bytes(4, "big"), expect=old.to_bytes(4, "big"),
                  why="the attract's step %d: the title's birds" % (8 + n))


def hud_score_as_printed(rom):
    """CONTINUE -> the map showed a junk score (9872350) for 2 frames. The game's own trick: to have the score
    printed again it sets it to one less (-1 after a CONTINUE) and leaves 1 point waiting (P1 +0x4A), added and
    printed on its next pass (0x198A) - so its own print never sees the -1. Patch 170's HUD reads the score in
    between (its digits, and its print when it gives the panel back); both now add the points still waiting when
    the score is below 0 - only then: other points wait longer at times (a floor's end), and showing those early
    would change the HUD elsewhere."""
    for reg, what in ((0, "the HUD's digits"), (1, "the panel's print when the HUD goes")):
        old = bytes.fromhex("2%d3900100900" % (2 * reg))          # patch 170: move.l P1_SCORE,d0 / d1
        at = rom.data.find(old, 0x30600)
        assert at > 0 and rom.data.find(old, at + 2) < 0, "patch 170's score read: " + what
        code = rom.place_code(f"""
    move.l 0x100900,%d{reg}
    bpl.s 1f
    move.l %d{1 - reg},-(%sp)
    moveq #0,%d{1 - reg}
    move.w 0x10064A,%d{1 - reg}
    add.l %d{1 - reg},%d{reg}
    move.l (%sp)+,%d{1 - reg}
    tst.l %d{reg}
1:  rts
""", why="the HUD's score: plus the points waiting to be added (%s)" % what)
        rom.write(at, bytes.fromhex("4EB9") + code.to_bytes(4, "big"), expect=old,
                  why="the HUD's score read: as the game will print it (%s)" % what)


# The story's birds (the user's, 2026-12-26, from mock-ups - "story_birds_v2"): while the story's cards show, the
# ending's flock (BIRDS - the same birds, mirrored) flies left to right across the sky, hidden by the cards as it
# passes behind them - the birds that later scatter from the tower on the title. Its knobs:
STORY_BIRDS_START = 567                 # the story's time (card x 232 - its countdown) the lead bird is at the left (a frame early: the list shows a frame late)
STORY_BIRDS_LEFT = 8                    # the lead bird's x then (the screen's left edge)
STORY_BIRDS_RAISE = 20                  # px higher than in the ending (in the open sky on both sides of the cards)
STORY_BIRDS_SPRITES = 0x056             # 9 sprites: above the story's 3 backgrounds (0x002-0x055), below its card
                                        # (0x062 on) - free in the story (VRAM census)


def story_birds(rom, ending):
    """The story's birds (see the knobs above). The attract's step 2 (0x7196, the story) is wrapped: each frame the
    birds' places are worked out from the story's own time (its card +0xE8 and countdown +0xE9 - so a save from
    the middle of the story has them where they'd be), as the mock-up: x = left + 0.6 px a frame (rounded), the
    ending's wing and bob cycles; through the sprite set-up list, the wings by their tile (from the frame before,
    as the title's). Before and after the flock the sprites are put away (once)."""
    dispatch, colours, palette = ending
    LOADED, SHOWN = SCENE_RAM + 1, SCENE_RAM + 16
    ATTRACT_STEPS, STORY, CARD, COUNTDOWN = 0x7018, 0x7196, 0x1006E8, 0x1006E9
    assert rom.u32(ATTRACT_STEPS + 4 * 2) == STORY
    assert BIRD_SPEED == 0.6, "the code's 3/5 px a frame"
    colour = colours.index(BIRD_COLOUR) + 1
    tiles = []
    for shape in BIRD_SHAPES:
        px = [[0] * 16 for _ in range(16)]
        for x, y in shape:
            px[y][x] = colour
        t = rom.add_sprite_tile(px, why="the story's birds", share=True)
        tiles.append((t & 0xFFFF, CLOUD_PALETTE << 8 | (t >> 16 & 15) << 4))
    sprite_x = lambda t, dx: STORY_BIRDS_LEFT - 1 + (3 * t + 2) // 5 - dx
    end = 0
    while any(sprite_x(end, dx) < 320 for dx, _, _ in BIRDS):
        end += 1
    birds_s = "".join("    .word %d, %d, %d, %d\n" % (dx, y - STORY_BIRDS_RAISE, ph * 3, ph * 7) for dx, y, ph in BIRDS)
    tiles_s = "".join("    .word 0x%X, 0x%X\n" % t_ for t_ in tiles)
    code = rom.place_code(f"""
    jsr 0x{STORY:X}
    movem.l %d0-%d5/%a0-%a4,-(%sp)
    moveq #0,%d3                       | the story's time, from the lead bird's start
    move.b 0x{CARD:X},%d3
    mulu #232,%d3
    moveq #0,%d0
    move.b 0x{COUNTDOWN:X},%d0
    sub.w %d0,%d3
    sub.w #{STORY_BIRDS_START},%d3
    bmi.w 7f
    cmp.w #{end},%d3
    bge.w 7f
    tst.b 0x{LOADED:X}                 | the colours (a save from before the title loaded them: here)
    bne.s 1f
    move.b #1,0x{LOADED:X}
    lea 0x{0x400000 + CLOUD_PALETTE * 32 + 2:X},%a0
    lea colours(%pc),%a1
    moveq #14,%d0
2:  move.w (%a1)+,(%a0)+
    dbf %d0,2b
1:  move.b #1,0x{SHOWN:X}
    lea birds(%pc),%a2
    lea 0x3C0000,%a4
    move.w #{STORY_BIRDS_SPRITES},%d1
    moveq #{len(BIRDS) - 1},%d4
3:  jsr 0x2790                         | a bird: its place in the list (0 high: not shown)
    move.w %d1,%d0
    subq.w #1,%d0
    move.w %d0,(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    moveq #0,%d0                       | x: left + 3/5 px a frame (rounded) - its place after the lead bird
    move.w %d3,%d0
    mulu #3,%d0
    addq.l #2,%d0
    divu #5,%d0
    add.w #{STORY_BIRDS_LEFT - 1},%d0
    sub.w (%a2),%d0
    cmp.w #-3,%d0
    ble.s 5f
    cmp.w #320,%d0
    bge.s 5f
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    move.w %d0,(%a0)+
    moveq #0,%d5                       | y: its height, and a 1 px bob on and off every 23 frames
    move.w %d3,%d5
    add.w 6(%a2),%d5
    divu #23,%d5
    and.w #1,%d5
    add.w 2(%a2),%d5
    move.w #496,%d0
    sub.w %d5,%d0
    and.w #0x1FF,%d0
    lsl.w #7,%d0
    addq.w #1,%d0
    move.w %d0,(%a0)+
    moveq #0,%d5                       | the wings: a step every 5 frames (the frame before's: it reaches the
    move.w %d3,%d5                     | screen at once, the place with the next vblank's list)
    beq.s 4f
    subq.w #1,%d5
4:  add.w 4(%a2),%d5
    divu #5,%d5
    and.w #3,%d5
    move.b flap(%pc,%d5.w),%d5
    lea tiles(%pc),%a3
    adda.w %d5,%a3
    move.w %d1,%d0
    lsl.w #6,%d0
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w #1,4(%a4)
    move.w %d0,(%a4)
    nop
    nop
    move.w (%a3)+,2(%a4)
    nop
    move.w (%a3),2(%a4)
    move.w (%sp)+,%sr
    bra.s 6f
5:  clr.l (%a0)+                       | off the screen: not shown
6:  addq.l #8,%a2
    addq.w #1,%d1
    dbf %d4,3b
    bra.s 9f
7:  tst.b 0x{SHOWN:X}                  | before or after the flock: the sprites put away, once
    beq.s 9f
    clr.b 0x{SHOWN:X}
    moveq #{len(BIRDS) - 1},%d4
    move.w #{STORY_BIRDS_SPRITES - 1},%d1
8:  jsr 0x2790
    move.w %d1,(%a0)+
    move.w #0x0FFF,(%a0)+
    clr.w (%a0)+
    clr.l (%a0)+
    addq.w #1,%d1
    dbf %d4,8b
9:  movem.l (%sp)+,%d0-%d5/%a0-%a4
    rts

flap:                                  | v - ^ - (a tile's offset)
    .byte {", ".join(str(4 * f) for f in BIRD_FLAP)}
    .even
colours:
    .word {", ".join("0x%04X" % w for w in palette)}
tiles:                                 | v, -, ^ (tile, attributes)
{tiles_s}
birds:                                 | each bird: its x after the lead bird, y, wing and bob phases
{birds_s}
""", why="the story's birds: a flock crossing behind the story's cards")
    rom.write(ATTRACT_STEPS + 4 * 2, code.to_bytes(4, "big"), expect=STORY.to_bytes(4, "big"),
              why="the attract's step 2: the story's birds")


# Marathon (the user's, 2026-12-26 - for Beta 2): an endless 1 Player Plus game in an empty well - no balloon, rows
# cleared as in Tetris (the rows above shift down; nothing collapses). Its picks: a level every 10 rows, faster each
# level; more points for more rows at once, times the level; its own high scores. Built in steps (TODO.md); for now
# it starts from OPTIONS > LEVEL SELECT's GAME line (development builds), which goes ORIGINAL > 1P PLUS > MARATHON.
MARATHON = 0x10D900             # spare RAM (word): MARATHON_ON in a Marathon game (power-on RAM is random: a mark)
MARATHON_ON = 0x4D52
MARATHON_LEVEL = 0              # the floor whose look (background, music) Marathon borrows - to pick (mock-ups)
MARATHON_ROWS_A_LEVEL = 10      # rows cleared for the next level
# How fast the pieces fall at each level: frames to fall one row (60 = a second). The original game starts a floor at
# 32 (stage 1, difficulty normal) and speeds up over time, to its fastest, ~1 (the same as holding Down). After the
# last level here, it stays at the last speed.
MARATHON_FRAMES_A_ROW = [24, 20, 17, 14, 12, 10, 8, 7, 6, 5, 4, 3, 2, 1]   # (the user: 32 at the start "a little slow")
MARATHON_POINTS = [100, 300, 500, 800]  # for 1, 2, 3, 4 rows at once - times the level
# The sounds when the rows above drop into place (the user: "when a row clears we need some kind of sound"): the
# ones the game plays when its collapse lands (0x18, then 0x40 - or 0x41 for a big one), for 1, 2, 3, 4 rows.
MARATHON_DROP_SOUNDS = [(0x18, 0x40), (0x18, 0x40), (0x18, 0x41), (0x18, 0x41)]
MARATHON_ROWS = MARATHON + 2    # spare RAM (word): rows cleared this game
MARATHON_FLAG = MARATHON + 24   # spare RAM (byte): 1 in a Marathon game too (cleared at the title's start, before any
                                # game - for the checks in busy places, where a word's compare cost a dropped frame)
MARATHON_LEVEL_NOW = MARATHON + 4   # spare RAM (word): the level (from 1)
MARATHON_RANDOM = MARATHON + 6  # spare RAM (long): the pieces' random numbers (the user: "random, all equal")
# The wallpaper: each level the next stage's (1-6, then round again), with a transition - a different one into
# each (the user: "use different ones for each level"; from the mock-ups wall_transitions.mp4). For the stage it
# goes to (1-6): wipe down / up, dissolve, diagonal (from the top left / top right), fade (through dark - its
# colours are the two stages' own palettes, so it's kept off stage 1's, which the well's frame shares).
MARATHON_TRANSITIONS = {1: "diagonal_back", 2: "dissolve", 3: "diagonal", 4: "wipe_down", 5: "fade", 6: "wipe_up"}
MARATHON_TRANSITION_FRAMES = 42 # how long one takes (60 = a second)
MARATHON_TX = MARATHON + 10     # spare RAM (word): the transition's frame (0 = none running)
MARATHON_TX_STAGE = MARATHON + 12   # spare RAM (word): the stage it goes to (0-5)
MARATHON_PAL_PTR = MARATHON + 14    # spare RAM (long): 15 colours for the next vblank to write...
MARATHON_PAL_TO = MARATHON + 18     # spare RAM (long): ...to there (0 = nothing waiting)


def marathon(rom):
    """Marathon, so far: the GAME line's third choice (patch 420's toggle, its start, 590's label); the well empty
    and no objects (the balloon) at the floor's load; a cleared row shifts the rows above it down (the piece state
    5, the collapse, replaced). The mark is cleared at the title's start (attract step 0)."""
    m = load_patch("040_title_menu.py")
    PLUS, P1_AREA, USER_MODE = 0x10C036, 0x100600, 0x10FDAF
    is_marathon = f"""
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.s 0f
    tst.b 0x{PLUS:X}
    beq.s 0f
    cmpa.l #0x{P1_AREA:X},%a6
0:"""                                   # Z set: Marathon's P1

    # the GAME line: ORIGINAL > 1P PLUS > MARATHON (patch 420's eor.b #1,GAME_PLUS)
    old = bytes.fromhex("0A390001") + GAME_PLUS.to_bytes(4, "big")
    at = rom.data.find(old, 0x30600)
    assert at > 0 and rom.data.find(old, at + 2) < 0, "patch 420's GAME toggle"
    cycle = rom.place_code(f"""
    addq.b #1,0x{GAME_PLUS:X}
    cmp.b #3,0x{GAME_PLUS:X}
    blo.s 1f
    clr.b 0x{GAME_PLUS:X}
1:  rts
""", why="Marathon: the GAME line's three choices")
    rom.write(at, jsr(cycle) + bytes.fromhex("4E71"), expect=old, why="the GAME line: ORIGINAL / 1P PLUS / MARATHON")
    # its start (patch 420's move.b GAME_PLUS,PLUS)
    old = bytes.fromhex("13F9") + GAME_PLUS.to_bytes(4, "big") + PLUS.to_bytes(4, "big")
    at = rom.data.find(old, 0x30600)
    assert at > 0 and rom.data.find(old, at + 2) < 0, "patch 420's start"
    start = rom.place_code(f"""
    clr.w 0x{MARATHON:X}
    clr.b 0x{MARATHON_FLAG:X}
    clr.b 0x{PLUS:X}
    tst.b 0x{GAME_PLUS:X}
    beq.s 1f
    move.b #1,0x{PLUS:X}
    cmp.b #2,0x{GAME_PLUS:X}
    bne.s 1f
    move.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    move.b #1,0x{MARATHON_FLAG:X}
1:  rts
""", why="Marathon: a start from LEVEL SELECT")
    rom.write(at, jsr(start) + bytes.fromhex("4E714E71"), expect=old, why="LEVEL SELECT's start: Marathon too")
    # its label (590's: tst.b GAME_PLUS ; beq.w 1f ; lea t_game1(pc),a1 ; 1: rts)
    old = bytes.fromhex("4A39") + GAME_PLUS.to_bytes(4, "big") + bytes.fromhex("6700000643FA")
    hits = [h for h in range(0x30600, len(rom.data) - 16, 2) if rom.data[h:h + 12] == old and rom.u16(h + 14) == 0x4E75]
    assert len(hits) == 1, "590's GAME label (patch 420's own has no rts after it)"
    at = hits[0]
    game1 = at + 12 + rom.u16(at + 12)
    label = rom.place_code(f"""
    tst.b 0x{GAME_PLUS:X}
    beq.s 1f
    lea 0x{game1:X},%a1
    cmp.b #2,0x{GAME_PLUS:X}
    bne.s 1f
    lea t_marathon(%pc),%a1
1:  rts
t_marathon: .word {m.words("GAME MARATHON")}
""", why="Marathon: the GAME line's label")
    rom.write(at, bytes.fromhex("4EF9") + label.to_bytes(4, "big") + bytes.fromhex("4E714E714E71"), expect=old[:14],
              why="the GAME line's label: MARATHON too")
    # the mark cleared at the title's start
    TITLE_START = 0x7068
    assert rom.u16(TITLE_START) == 0x4EB9
    prev = rom.u32(TITLE_START + 2)
    code = rom.place_code(f"""
    clr.w 0x{MARATHON:X}
    clr.b 0x{MARATHON_FLAG:X}
    jmp 0x{prev:X}
""", why="Marathon: no longer after the title's start")
    rom.write(TITLE_START, jsr(code), expect=jsr(prev), why="the title's start: Marathon's mark cleared")

    # the floor's load: an empty well, no objects (0x1EC2: jsr 0x3382, the objects - after the grid's copy)
    grid = b"".join((b"\x01\x01" + bytes(12) + b"\x01\x01") if r < 26 else b"\x01" * 16 for r in range(32))
    LOAD_OBJECTS, OBJECTS_FROM_A0 = 0x1EC2, 0x3394
    assert rom.data[0x3382:0x3394] == bytes.fromhex("41F90000BA9A7000102E0306C0FC0018D0C0")
    code = rom.place_code(f"""
{is_marathon}
    bne.s 9f
    lea grid(%pc),%a0                  | Marathon: the well empty...
    lea 0x100(%a6),%a1
    move.w #127,%d0
1:  move.l (%a0)+,(%a1)+
    dbf %d0,1b
    move.l 0x10FE88,%d0                | (a new game: the pieces' random numbers from the BIOS's frame count,
    or.w #1,%d0                        | no rows yet, level 1)
    move.l %d0,0x{MARATHON_RANDOM:X}
    clr.w 0x{MARATHON_ROWS:X}
    move.w #1,0x{MARATHON_LEVEL_NOW:X}
    clr.w 0x{MARATHON_TX:X}
    clr.l 0x{MARATHON_PAL_TO:X}
    lea none(%pc),%a0                  | ...and no objects (the balloon)
    jmp 0x{OBJECTS_FROM_A0:X}
9:  jmp 0x3382
none:
    .long 0, 0, 0, 0, 0, 0
grid:
    .byte {", ".join(str(b) for b in grid)}
""", why="Marathon: the floor's load - an empty well, no balloon")
    rom.write(LOAD_OBJECTS, jsr(code), expect=jsr(0x3382), why="the floor's load: Marathon's empty well")

    # a cleared row: the rows above shift down (piece state 5 = the collapse, 0x32A8 - table 0x2AEE)
    STATES = 0x2AEE
    assert rom.u32(STATES + 4 * 5) == 0x32A8
    code = rom.place_code(f"""
{is_marathon}
    bne.w 9f
    movem.l %d0-%d2/%a0-%a2,-(%sp)
    lea 0x30(%a6),%a2                  | the cleared rows (top to bottom, up to 4)
    moveq #3,%d2
1:  moveq #0,%d0
    move.b (%a2)+,%d0
    beq.s 4f
    addq.w #1,0x{MARATHON_ROWS:X}      | counted: the level from the rows
    move.w %d0,%d1                     | each row above it down one (columns 2-13), from the row itself up
    lsl.w #4,%d1
    add.w #0x102,%d1
    lea (%a6,%d1.w),%a0
    subq.w #1,%d0
    bmi.s 3f
2:  move.l -16(%a0),(%a0)
    move.l -12(%a0),4(%a0)
    move.l -8(%a0),8(%a0)
    lea -16(%a0),%a0
    dbf %d0,2b
3:  clr.l (%a0)                        | the top row empty
    clr.l 4(%a0)
    clr.l 8(%a0)
    dbf %d2,1b
4:  moveq #0,%d0
    move.w 0x{MARATHON_ROWS:X},%d0
    divu #{MARATHON_ROWS_A_LEVEL},%d0
    addq.w #1,%d0
    cmp.w 0x{MARATHON_LEVEL_NOW:X},%d0
    beq.s 4f
    move.w %d0,0x{MARATHON_LEVEL_NOW:X}
    subq.w #1,%d0                      | a new level: the next stage's wallpaper (its transition from the next
    ext.l %d0                          | frame)
    divu #6,%d0
    swap %d0
    move.w %d0,0x{MARATHON_TX_STAGE:X}
    move.w #1,0x{MARATHON_TX:X}
4:
    lea 0x16(%a6),%a0                  | the well's rows redrawn (as the collapse does)
    moveq #9,%d0
5:  move.w #0x0101,(%a0)+
    dbf %d0,5b
    moveq #-1,%d0                      | the sounds: by the rows cleared
    lea 0x30(%a6),%a0
    moveq #3,%d1
6:  tst.b (%a0)+
    beq.s 7f
    addq.w #1,%d0
    dbf %d1,6b
7:  tst.w %d0
    bmi.s 8f
    add.w %d0,%d0
    lea drop_sounds(%pc),%a0
    adda.w %d0,%a0
    move.b (%a0)+,0x10054C             | (the game's sound call may change d1 / a0)
    move.l %a0,-(%sp)
    jsr 0x8BD2
    move.l (%sp)+,%a0
    move.b (%a0),0x10054C
    jsr 0x8BD2
8:  movem.l (%sp)+,%d0-%d2/%a0-%a2
    move.b #6,0x6D(%a6)                | done: on as the collapse's end (state 6 - it finds no new full row)
    move.w #176,0x3E(%a6)
    move.w #128,0x3C(%a6)
    clr.b 0x88(%a6)
    rts
9:  jmp 0x32A8
drop_sounds:
    .byte {", ".join("0x%X, 0x%X" % p for p in MARATHON_DROP_SOUNDS)}
""", why="Marathon: a cleared row - the rows above shift down (Tetris)")
    rom.write(STATES + 4 * 5, code.to_bytes(4, "big"), expect=(0x32A8).to_bytes(4, "big"),
              why="the piece's state 5: Marathon's row shift")

    # the speed: by the level (the falling state, 0x2D60 - its own speed-up every 2048 frames held off)
    speeds = [min(1792, round(2048 / n)) for n in MARATHON_FRAMES_A_ROW]
    assert rom.u32(STATES + 4 * 2) == 0x2D60
    code = rom.place_code(f"""
{is_marathon}
    bne.s 9f
    move.w #1,0x42(%a6)                | (its frame count: never at a speed-up)
    move.w 0x{MARATHON_LEVEL_NOW:X},%d0
    cmp.w #{len(speeds)},%d0
    bls.s 1f
    move.w #{len(speeds)},%d0
1:  add.w %d0,%d0
    move.w speeds-2(%pc,%d0.w),0x40(%a6)
9:  jmp 0x2D60
speeds:
    .word {", ".join(str(v) for v in speeds)}
""", why="Marathon: the falling speed by the level")
    rom.write(STATES + 4 * 2, code.to_bytes(4, "big"), expect=(0x2D60).to_bytes(4, "big"),
              why="the piece's state 2: Marathon's speed")

    # the points: by the rows at once, times the level (the row clear's move.w 0x31EE(pc,d1.w),74(a6))
    POINTS_AT = 0x31B0
    old = bytes.fromhex("3D7B103C004A")
    assert rom.data[POINTS_AT:POINTS_AT + 6] == old
    code = rom.place_code(f"""
{is_marathon}
    beq.s 1f
    move.l %a0,-(%sp)                  | (not Marathon: the game's own)
    lea 0x31EE,%a0
    move.w (%a0,%d1.w),0x4A(%a6)
    move.l (%sp)+,%a0
    rts
1:  move.l %d0,-(%sp)
    move.w points(%pc,%d1.w),%d0       | (the score is kept without its last 0)
    mulu 0x{MARATHON_LEVEL_NOW:X},%d0
    move.w %d0,0x4A(%a6)
    move.l (%sp)+,%d0
    rts
points:
    .word 0, {", ".join(str(p // 10) for p in MARATHON_POINTS)}
""", why="Marathon: the points for rows, times the level")
    rom.write(POINTS_AT, jsr(code), expect=old, why="the row clear's points: Marathon's")

    # no Lightning Ball: the row clear doesn't fill its meter (move.w 0x31F8(pc,d1.w),78(a6))
    METER_AT = 0x31B6
    old = bytes.fromhex("3D7B1040004E")
    assert rom.data[METER_AT:METER_AT + 6] == old
    code = rom.place_code(f"""
{is_marathon}
    bne.s 1f
    clr.w 0x4E(%a6)                    | Marathon: nothing for the meter
    rts
1:  move.l %a0,-(%sp)
    lea 0x31F8,%a0
    move.w (%a0,%d1.w),0x4E(%a6)
    move.l (%sp)+,%a0
    rts
""", why="Marathon: no Lightning Ball - the meter not filled")
    rom.write(METER_AT, jsr(code), expect=old, why="the row clear's meter: none in Marathon")

    # the pieces: each a random shape, all 7 equally likely (the game's own: hand-made runs of 16 picked by the
    # floor's time - the long piece ~1 in 20 early on). Both copies of its choice: the game's (0x2C58) and patch
    # 250's queue's - lea 0xA52A,a0 ; move.b (a0,d0.w),d0
    old = bytes.fromhex("41F90000A52A10300000")
    sites = [h for h in range(0, len(rom.data) - 10, 2) if rom.data[h:h + 10] == old]
    assert len(sites) == 2 and sites[0] == 0x2C58, "the piece choices: %s" % [hex(h) for h in sites]
    code = rom.place_code(f"""
{is_marathon}
    beq.s 1f
    lea 0xA52A,%a0                     | not Marathon: the game's runs
    move.b (%a0,%d0.w),%d0
    rts
1:  move.l %d1,-(%sp)                  | Marathon: xorshift (13, 17, 5)
    move.l 0x{MARATHON_RANDOM:X},%d0
    bne.s 2f
    moveq #1,%d0
2:  move.l %d0,%d1
    lsl.l #8,%d1
    lsl.l #5,%d1
    eor.l %d1,%d0
    move.l %d0,%d1
    clr.w %d1
    swap %d1
    lsr.l #1,%d1
    eor.l %d1,%d0
    move.l %d0,%d1
    lsl.l #5,%d1
    eor.l %d1,%d0
    move.l %d0,0x{MARATHON_RANDOM:X}
    clr.w %d0                          | its top half x 7 / 65536: 0-6
    swap %d0
    mulu #7,%d0
    clr.w %d0
    swap %d0
    move.l (%sp)+,%d1
    rts
""", why="Marathon: the pieces random, all shapes equally likely")
    for h in sites:
        rom.write(h, jsr(code) + bytes.fromhex("4E714E71"), expect=old, why="the piece choice: Marathon's random")

    marathon_wallpapers(rom, is_marathon)
    marathon_hud(rom, is_marathon)


# Marathon's HUD (the user's pick of the mock-ups, "A", 2026-12-26 - "instead of Rows it should say Lines"): SCORE as
# it is; STAGE n -> LEVEL n, its floor dots -> the lines into this level (0-9 of the 10); LIGHTNING and its meter ->
# LINES and the lines cleared. The gold font has no V, I or N: drawn here in its style (its colours 10-15, 2).
MARATHON_GLYPHS = {
    "V": ["E     E ",
          "EF    EF",
          "DF    DF",
          ":D:  :DF",
          " CF  CF ",
          " :B:B:F ",
          "  :AA:F ",
          "   FFF  "],
    "I": [" EEEEE  ",
          "  FEFFF ",
          "   DF   ",
          "   DF   ",
          "   CF   ",
          "   BF   ",
          " AAAAA  ",
          "  FFFFF "],
    "N": ["EE    E ",
          "EFE   EF",
          "DFDF  DF",
          "DF DF DF",
          "CF  DFCF",
          "BF   BBF",
          "AF    AF",
          " F     F"],
}


MARATHON_HUD_SPRITES = 0x100        # 5 sprites: the lines' digits (4) and the level's second (free in a Marathon floor)


def marathon_hud(rom, is_marathon):
    """Marathon's HUD (see the knobs above). Patch 170's right-hand panel (sprites 0x110 on, rewritten each frame of
    a floor by its routine) is followed, in Marathon, by this: the STAGE word's tiles -> LEVEL, its digit -> the
    level (from 10: two digits, the word 3 px left), the dots -> the lines into the level, LIGHTNING -> LINES, and
    the meter's six sprites -> the lines' digits (up to 4, centred) and the level's second digit."""
    p170 = load_patch("170_hud.py")
    HUD, left, TEXT_PALETTE, DIGIT_PALETTE, METER_PALETTE = p170.HUD, p170.HUD_X - 24, 0, 9, 3
    s = {"stage": HUD + 10, "stage_digit": HUD + 13, "dots": HUD + 14, "lightning": HUD + 17, "meter": HUD + 20,
         "fill": HUD + 23}
    yfield = lambda y: (((496 - y) & 0x1FF) << 7) | 1
    key = {" ": 0, ":": 2, "A": 10, "B": 11, "C": 12, "D": 13, "E": 14, "F": 15}
    BIG = dict(p170.BIG, L=0xAE7)

    def glyph(ch):
        if ch in MARATHON_GLYPHS:
            return [[key[c] for c in row.ljust(8)] for row in MARATHON_GLYPHS[ch]]
        return p170.fix_tile(rom, BIG[ch])

    def word(text, at):
        px = [[0] * 48 for _ in range(8)]
        for i, ch in enumerate(text):
            for y, row in enumerate(glyph(ch)):
                for x, v in enumerate(row):
                    if v:
                        px[y][at + 8 * i + x] = v
        return p170.sprite_tiles(rom, px, "HUD: Marathon's %s" % text)
    level_word, lines_word = word("LEVEL", 0), word("LINES", 4)
    assert 0x80 not in level_word + lines_word
    digits = []                                 # the same tiles as patch 170's (shared)
    for t in p170.DIGIT_TILES:
        g = p170.fix_tile(rom, t)
        digits += p170.sprite_tiles(rom, [[row[x // 2] for x in range(16)] for row in g], "HUD: a digit")
    dots = []
    for n in range(10):
        px = [[0] * 48 for _ in range(3)]
        for i in range(10):
            c = p170.GOLD if i < n else p170.WHITE if i == n else p170.DARK
            for y in range(3):
                for x in range(3):
                    px[y][4 + 4 * i + x] = c
        dots += p170.sprite_tiles(rom, px, "HUD: the floor dots")

    # patch 170's routine (movem ; lea 0x3C0000,a4 ; move.w #1,4(a4) ; move.w #0x8110,(a4)) and its one call
    head = bytes.fromhex("48E7F8C849F9003C0000397C0001000438BC") + (0x8000 + HUD).to_bytes(2, "big")
    at = rom.data.find(head, 0x30600)
    assert at > 0 and rom.data.find(head, at + 2) < 0, "patch 170's HUD routine"
    calls = [h for h in range(0x30600, len(rom.data) - 6, 2) if rom.data[h:h + 6] == jsr(at)]
    assert len(calls) == 1, "patch 170's HUD routine's call"
    tile_w = lambda n, t, pal: (f"    move.w #0x{n * 64:X},(%a4)\n    move.w #0x{t:X},2(%a4)\n"
                                f"    move.w #0x{pal << 8:X},2(%a4)\n")
    scb = lambda n, base, v: f"    move.w #0x{base + n:X},(%a4)\n    move.w {v},2(%a4)\n"
    words_s = "".join(tile_w(s["stage"] + k, level_word[k], TEXT_PALETTE) for k in range(3)) + \
        "".join(tile_w(s["lightning"] + k, lines_word[k], TEXT_PALETTE) for k in range(3))
    # the lines' digits and the level's second: free sprites in a Marathon floor (a VRAM census; patch 260 draws
    # the meter's fill on 170's fill sprites from the set-up list, so not those); the meter's frame not shown
    OWN = MARATHON_HUD_SPRITES
    line_sprites = [OWN, OWN + 1, OWN + 2, OWN + 3]
    second = OWN + 4
    tail = rom.data[calls[0] + 6:calls[0] + 12]      # (its caller's end: movem.l (sp)+,... ; rts)
    assert tail[:2] == bytes.fromhex("4CDF") and tail[4:] == bytes.fromhex("4E75"), "patch 170's HUD call's tail"
    code = rom.place_code(f"""
    jsr 0x{at:X}                       | (the caller's end taken over: no call of our own - the frame's start is
    .word 0x4CDF, 0x{rom.u16(calls[0] + 8):X}   | busy, a few cycles more there tipped a floor's start into a dropped frame)
    tst.b 0x{MARATHON_FLAG:X}            | (P1's panel: Marathon's game - a byte: the cheapest check)
    beq.w 99f
    tst.b 0x10C036
    beq.w 99f
    movem.l %d0-%d4/%a0-%a1/%a4,-(%sp)
    lea 0x3C0000,%a4
    move.w #1,4(%a4)
{words_s}
    lea digit_tiles(%pc),%a1
    move.w 0x{MARATHON_LEVEL_NOW:X},%d0     | the level: one digit after LEVEL, or (from 10) two, the word 3 px left
    cmp.w #99,%d0
    bls.s 1f
    moveq #99,%d0
1:  cmp.w #10,%d0
    bhs.s 2f
{scb(s["stage"], 0x8400, "#0x%X" % (left << 7))}
    add.w %d0,%d0
{tile_w(s["stage_digit"], 0, DIGIT_PALETTE).replace("#0x0,2(%a4)", "(%a1,%d0.w),2(%a4)")}
{scb(s["stage_digit"], 0x8400, "#0x%X" % ((left + 40) << 7))}
{scb(second, 0x8200, "#0")}
    bra.s 3f
2:  ext.l %d0
    divu #10,%d0
    move.w %d0,%d1                     | (tens)
    swap %d0                           | (units)
{scb(s["stage"], 0x8400, "#0x%X" % ((left - 3) << 7))}
    add.w %d1,%d1
{tile_w(s["stage_digit"], 0, DIGIT_PALETTE).replace("#0x0,2(%a4)", "(%a1,%d1.w),2(%a4)")}
{scb(s["stage_digit"], 0x8400, "#0x%X" % ((left + 37) << 7))}
    add.w %d0,%d0
{tile_w(second, 0, DIGIT_PALETTE).replace("#0x0,2(%a4)", "(%a1,%d0.w),2(%a4)")}
{scb(second, 0x8000, "#0x07FF")}
{scb(second, 0x8200, "#0x%X" % yfield(p170.STAGE_Y))}
{scb(second, 0x8400, "#0x%X" % ((left + 44) << 7))}
3:  moveq #0,%d0                       | the dots: the lines into this level
    move.w 0x{MARATHON_ROWS:X},%d0
    divu #{MARATHON_ROWS_A_LEVEL},%d0
    swap %d0
    cmp.w #9,%d0
    bls.s 4f
    moveq #9,%d0
4:  move.w %d0,%d1
    add.w %d0,%d0
    add.w %d1,%d0
    add.w %d0,%d0
    lea dot_tiles(%pc),%a0
    adda.w %d0,%a0
    move.w #0x{s["dots"] * 64:X},%d2
    moveq #2,%d4
5:  move.w %d2,(%a4)
    move.w (%a0)+,2(%a4)
    move.w #0x{METER_PALETTE << 8:X},2(%a4)
    add.w #64,%d2
    dbf %d4,5b
    moveq #0,%d0                       | the lines: their digits into a buffer, right to left
    move.w 0x{MARATHON_ROWS:X},%d0
    cmp.w #9999,%d0
    bls.s 6f
    move.w #9999,%d0
6:  lea 0x{MARATHON + 32:X},%a0        | (spare RAM: MARATHON + 28 - 31)
    moveq #0,%d3                       | d3: how many
7:  divu #10,%d0
    swap %d0
    move.b %d0,-(%a0)
    clr.w %d0
    swap %d0
    addq.w #1,%d3
    tst.w %d0
    bne.s 7b
    move.w #{p170.HUD_X},%d2           | d2: the first's x (centred: 4 px a digit to the left)
    move.w %d3,%d0
    lsl.w #2,%d0
    sub.w %d0,%d2
    lea line_sprites(%pc),%a1
    moveq #3,%d4
8:  move.w (%a1)+,%d1                  | each of the 4 sprites: a digit, or not shown
    tst.w %d3
    beq.s 9f
    subq.w #1,%d3
    move.w %d1,%d0
    lsl.w #6,%d0
    move.w %d0,(%a4)
    moveq #0,%d0
    move.b (%a0)+,%d0
    add.w %d0,%d0
    move.l %a1,-(%sp)
    lea digit_tiles(%pc),%a1
    move.w (%a1,%d0.w),2(%a4)
    move.l (%sp)+,%a1
    move.w #0x{DIGIT_PALETTE << 8:X},2(%a4)
    move.w %d1,%d0
    add.w #0x8000,%d0
    move.w %d0,(%a4)
    move.w #0x07FF,2(%a4)
    add.w #0x200,%d0
    move.w %d0,(%a4)
    move.w #0x{yfield(p170.METER_Y):X},2(%a4)
    add.w #0x200,%d0
    move.w %d0,(%a4)
    move.w %d2,%d0
    lsl.w #7,%d0
    move.w %d0,2(%a4)
    addq.w #8,%d2
    bra.s 10f
9:  add.w #0x8200,%d1
    move.w %d1,(%a4)
    clr.w 2(%a4)
10: dbf %d4,8b
{"".join(scb(s["meter"] + k, 0x8200, "#0") for k in range(3))}
    movem.l (%sp)+,%d0-%d4/%a0-%a1/%a4
99: rts
digit_tiles:
    .word {", ".join("0x%X" % t for t in digits)}
dot_tiles:
    .word {", ".join("0x%X" % t for t in dots)}
line_sprites:
    .word {", ".join("0x%X" % n for n in line_sprites)}
""", why="Marathon: the HUD - LEVEL and its lines, LINES")
    rom.write(calls[0], bytes.fromhex("4EF9") + code.to_bytes(4, "big") + bytes.fromhex("4E714E714E71"),
              expect=jsr(at) + tail, why="patch 170's HUD: Marathon's after it (its caller's end taken over)")
    # when the HUD goes (patch 170's hide: move.l a4,-(sp) ; lea 0x3C0000,a4 ; move.w #1,4(a4) ; SCB3 of 0x110 = 0):
    # Marathon's own sprites too
    head = bytes.fromhex("2F0C49F9003C0000397C0001000438BC") + (0x8200 + HUD).to_bytes(2, "big")
    hide = rom.data.find(head, 0x30600)
    assert hide > 0 and rom.data.find(head, hide + 2) < 0, "patch 170's HUD hide"
    calls = [h for h in range(0x30600, len(rom.data) - 6, 2) if rom.data[h:h + 6] == jsr(hide)]
    assert calls, "patch 170's HUD hide's calls"
    code = rom.place_code(f"""
    jsr 0x{hide:X}
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.s 9f
    move.l %a4,-(%sp)
    lea 0x3C0000,%a4
    move.w #1,4(%a4)
{"".join(scb(OWN + k, 0x8200, "#0") for k in range(5))}
    move.l (%sp)+,%a4
9:  rts
""", why="Marathon: its HUD sprites hidden with the HUD")
    for h in calls:
        rom.write(h, jsr(code), expect=jsr(hide), why="patch 170's HUD hide: Marathon's sprites too")


def marathon_wallpapers(rom, is_marathon):
    """Marathon's wallpaper transitions (see the knobs above). Patch 130 draws 1P Plus's wall (sprites 0x002-0x009,
    14 tiles each) from its own table for the stage (8 x 14 (tile, attr), palette 0x60 + stage - set at power-on,
    never changed); a transition writes the new stage's tiles over the old one's, each at its own frame (a table per
    kind), from P1's play (sub-mode 12, after the game's own). The fade dims the old stage's palette, swaps every
    tile while it's dark, and brings the new one's up from black (its colours written first thing in the vblank -
    real hardware streaks otherwise - by the patch's vblank hook below); the old palette is put back after. At the
    end the stage byte is set to it (so a redraw of the wall shows it)."""
    import random
    p130 = load_patch("130_big_blocks.py")
    STAGE, WALL, DUR = 0x100907, 0x002, MARATHON_TRANSITION_FRAMES
    GHOST_PENDING = 0x10C066        # patch 390's: 1 = the vblank writes the ghost's colour (and so the fade's)
    hits = [h for h in range(0x30600, len(rom.data) - 12, 2)
            if rom.data[h:h + 4] == bytes.fromhex("E54841F9") and rom.data[h + 8:h + 12] == bytes.fromhex("20300000")]
    assert len(hits) == 1, "patch 130's wall table"
    walls = rom.u32(hits[0] + 4)
    assert all(rom.u32(walls + 4 * k) for k in range(6)), "patch 130: a wall picture for every stage"
    # each kind: the frame (0 - DUR-1) each tile (sprite k, row r) changes at
    order = [(k, r) for k in range(8) for r in range(14)]
    rnd = order[:]
    random.Random(7).shuffle(rnd)
    when = {
        "wipe_down": lambda k, r: r * DUR // 14,
        "wipe_up": lambda k, r: (13 - r) * DUR // 14,
        "dissolve": lambda k, r: rnd.index((k, r)) * DUR // len(order),
        "diagonal": lambda k, r: (k + r) * DUR // 21,
        "diagonal_back": lambda k, r: (7 - k + r) * DUR // 21,
        "fade": lambda k, r: DUR // 2,
    }
    kinds = sorted(set(MARATHON_TRANSITIONS.values()))
    tables = "".join("kind_%s:\n    .byte %s\n" % (kd, ", ".join(str(min(DUR - 1, when[kd](k, r))) for k, r in order))
                     for kd in kinds)
    by_stage = "    .long %s\n" % ", ".join("kind_" + MARATHON_TRANSITIONS[st + 1] for st in range(6))
    fades = "    .long %s\n" % ", ".join(("fade_%d" % st) if MARATHON_TRANSITIONS[st + 1] == "fade" else "0"
                                         for st in range(6))
    assert MARATHON_TRANSITIONS[1] != "fade" and MARATHON_TRANSITIONS[2] != "fade", "the fade: not on palette 0x60"

    def scaled(word, s):
        if s >= 1:
            return word
        ch = [((word >> sh) & 15) << 1 | (word >> lo) & 1 for sh, lo in ((8, 14), (4, 13), (0, 12))]
        r, g, b = (int(c * s + 0.5) for c in ch)
        return (r & 1) << 14 | (g & 1) << 13 | (b & 1) << 12 | (r >> 1) << 8 | (g >> 1) << 4 | (b >> 1)
    # a fade's colours, each vblank 1 - DUR+1: (palette, 15 colours)
    fade_s = ""
    half = DUR // 2
    for st in range(6):
        if MARATHON_TRANSITIONS[st + 1] != "fade":
            continue
        old_st = (st - 1) % 6
        cols = lambda stg: [int(w, 16) for w in p130.WALL_PALETTES[stg].split()][1:16]
        rows = []
        for v in range(1, DUR + 2):           # vblank v (the main loop of frame v - 1 asks for it)
            if v <= half - 1:
                s_ = 1 - v / (half - 1)
                rows.append((0x60 + old_st, [scaled(w, round(s_ * 16) / 16) for w in cols(old_st)]))
            elif v == half:
                rows.append((0x60 + st, [0] * 15))
            elif v <= DUR:
                s_ = (v - half) / (DUR - half)
                rows.append((0x60 + st, [scaled(w, round(s_ * 16) / 16) for w in cols(st)]))
            else:
                rows.append((0x60 + old_st, cols(old_st)))
        fade_s += "fade_%d:\n" % st + "".join("    .long 0x%X\n    .word %s\n" % (0x400000 + 32 * pal + 2, ", ".join(
            "0x%X" % w for w in c)) for pal, c in rows)
    PLAY = 0x1FCA
    slot = 0x19F6 + 4 * 12
    assert rom.u32(slot) == PLAY
    code = rom.place_code(f"""
    jsr 0x{PLAY:X}
{is_marathon}
    bne.w 9f
    tst.w 0x{MARATHON_TX:X}
    beq.w 9f
    movem.l %d0-%d5/%a0-%a4,-(%sp)
    move.w 0x{MARATHON_TX:X},%d3       | d3: this frame (0 on)
    subq.w #1,%d3
    move.w 0x{MARATHON_TX_STAGE:X},%d4
    lsl.w #2,%d4
    lea 0x{walls:X},%a0
    movea.l (%a0,%d4.w),%a1            | a1: the new wall's (tile, attr), sprite by sprite
    lea by_stage(%pc),%a0
    movea.l (%a0,%d4.w),%a2            | a2: when each tile changes
    lea fades(%pc),%a0
    move.l (%a0,%d4.w),%d0             | a fade: the next vblank's colours
    beq.s 1f
    movea.l %d0,%a0
    move.w %d3,%d0
    mulu #34,%d0
    adda.l %d0,%a0
    move.l %a0,0x{MARATHON_PAL_PTR:X}
    addq.l #4,0x{MARATHON_PAL_PTR:X}
    move.l (%a0),0x{MARATHON_PAL_TO:X}
    move.b #1,0x{GHOST_PENDING:X}      | (written by the vblank's ghost branch)
1:  lea 0x3C0000,%a4
    move.w #1,4(%a4)
    move.w #{WALL * 64},%d1            | d1: the tile's place in VRAM
    moveq #7,%d4
2:  moveq #13,%d5
3:  cmp.b (%a2)+,%d3
    bne.s 4f
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d1,(%a4)
    nop
    move.w (%a1),2(%a4)
    nop
    move.w 2(%a1),2(%a4)
    move.w (%sp)+,%sr
4:  addq.l #4,%a1
    addq.w #2,%d1
    dbf %d5,3b
    add.w #64-28,%d1
    dbf %d4,2b
    addq.w #1,0x{MARATHON_TX:X}
    cmp.w #{DUR + 1},0x{MARATHON_TX:X}
    bls.s 8f
    clr.w 0x{MARATHON_TX:X}            | done: the stage byte follows (a redraw of the wall shows this one)
    move.b 0x{MARATHON_TX_STAGE + 1:X},0x{STAGE:X}
8:  movem.l (%sp)+,%d0-%d5/%a0-%a4
9:  rts
by_stage:
{by_stage}fades:
{fades}{tables}    .even
{fade_s}""", why="Marathon: the wallpaper's transitions")
    rom.write(slot, code.to_bytes(4, "big"), expect=PLAY.to_bytes(4, "big"), why="P1's play: Marathon's wallpapers")
    # the vblank: a fade's colours, first thing - with the ghost's colour (patch 390's vblank, its ghost branch: only
    # when the ghost's colour waits, so nothing more for the rest of the game - a check there each frame shifted the
    # busy how-to-play's timing); a fade's colours set the ghost's flag too
    GHOST_PENDING, GHOST_VALUE, GHOST_COLOUR = 0x10C066, 0x10C068, 0x401E02
    old = bytes.fromhex("33F9") + GHOST_VALUE.to_bytes(4, "big") + GHOST_COLOUR.to_bytes(4, "big")
    hits = [h for h in range(0x30600, len(rom.data) - 10, 2) if rom.data[h:h + 10] == old]
    assert len(hits) == 1 and rom.data[hits[0] - 6:hits[0]] == bytes.fromhex("4239") + GHOST_PENDING.to_bytes(4, "big"), \
        "patch 390's vblank: the ghost's colour"
    code = rom.place_code(f"""
    move.w 0x{GHOST_VALUE:X},0x{GHOST_COLOUR:X}
    tst.l 0x{MARATHON_PAL_TO:X}
    beq.s 9f
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}   | (power-on RAM is random: only in Marathon)
    bne.s 9f
    movem.l %d0/%a0-%a1,-(%sp)
    movea.l 0x{MARATHON_PAL_PTR:X},%a0
    movea.l 0x{MARATHON_PAL_TO:X},%a1
    clr.l 0x{MARATHON_PAL_TO:X}
    moveq #14,%d0
1:  move.w (%a0)+,(%a1)+
    dbf %d0,1b
    movem.l (%sp)+,%d0/%a0-%a1
9:  rts
""", why="the vblank: Marathon's wallpaper fade colours (with the ghost's)")
    rom.write(hits[0], jsr(code) + bytes.fromhex("4E714E71"), expect=old,
              why="the vblank's ghost colour: Marathon's fade colours with it")



# The title's main menu on one line (the user, 2026-12-27: "keep it to one line with arrows pointing left and right"):
#       <  1 PLAYER PLUS  >        Left / Right go round 1 PLAYER PLUS, ORIGINAL GAME, MARATHON, OPTIONS (wrapping)
# The arrows stay put and the name changes between them (mock-up A, the user's pick). It opens on 1 PLAYER PLUS
# (back from OPTIONS: on OPTIONS). Up / Down do nothing. A (or Start) picks, as before; B does nothing (as since
# b_keeps_the_title_menu); the menu still closes by its time-out.
TITLE_MENU = ["1 PLAYER PLUS", "ORIGINAL GAME", "MARATHON", "OPTIONS"]
TITLE_MENU_ROW = 25             # the line (the old menu's middle row; rows 24 and 26 kept clear)
TITLE_MENU_ARROWS = "art/title_menu/arrows.png"   # the two arrows (32 x 8: 16 px each), the user's to draw
TITLE_MENU_COLOURS = [0x0000, 0x0000, 0x0888, 0x7AAA, 0x0EEE, 0x6A50, 0x6D10, 0x0BBB, 0x6A3C, 0x4FB1, 0x3A9F,
                      0x1BAF, 0x3CBF, 0x7DCF, 0x7FFF, 0x0000]   # fix palette 0 on the title (the menu's text)
TITLE_MENU_LEFT = 11            # the left arrow's column; the name in 13 columns from 2 after it, then the right arrow


def title_menu_one_line(rom):
    """Patch 100's main menu (the title's wait jumps to it) is replaced while it's open: the title's wait now comes
    here first. Closed, OPTIONS (MENU 2) and the sound test go on to patch 100's code as before (it hands them on).
    MARATHON starts like LEVEL SELECT's level 1 in 1 PLAYER PLUS with Marathon's mark (no story or how-to-play)."""
    m = load_patch("040_title_menu.py")
    p100 = load_patch("100_one_player_plus.py")
    hud = load_patch("170_hud.py")
    assert rom.u16(m.TITLE_WAIT) == 0x4EF9
    menu100 = rom.u32(m.TITLE_WAIT + 2)
    assert rom.u16(menu100) == 0x4A39 and rom.u32(menu100 + 2) == HOME, "patch 100's main menu"
    # the arrows: art/title_menu/arrows.png (32 x 8: the left arrow in 16 px - its column and the space after it, so a
    # shadow can spill over - then the right one in 16 px: the space before it and its column; the title text's
    # colours - fix palette 0). An empty half-column is the font's space; the right arrow, unchanged (or left
    # empty), is the font's own
    from png_tiles import read_indices, neo_to_rgb
    colours = [neo_to_rgb(w) for w in TITLE_MENU_COLOURS]
    colours[1] = (255, 0, 254)                         # (index 1 is black too: the font's black is 15)
    px = read_indices(TITLE_MENU_ARROWS, colours)
    if (len(px), len(px[0])) != (8, 32):
        raise SystemExit(TITLE_MENU_ARROWS + ": should be 32 x 8 pixels")
    cell = lambda k: [row[8 * k:8 * k + 8] for row in px]
    space = m.SMALL[" "]
    def tile(k, why):
        t = cell(k)
        if not any(map(any, t)):
            return space
        if k == 3 and t == hud.fix_tile(rom, m.ARROW & 0xFFF):
            return m.ARROW
        return rom.add_fix_tile(t, why=why)
    ends = [tile(0, "title menu: the left arrow"), tile(1, "title menu: the left arrow's right edge"),
            tile(2, "title menu: the right arrow's left edge"), tile(3, "title menu: the right arrow")]
    if ends[3] == space and ends[2] == space:
        ends[3] = m.ARROW
    lines = []
    for name in TITLE_MENU:
        pad = (13 - len(name)) // 2
        text = (" " * pad + name).ljust(13)
        lines.append(ends[:2] + [m.SMALL[c] for c in text] + ends[2:])
    at = lambda row, col: 0x7000 + col * 32 + row
    sound = (f"    movem.l %d1/%a0,-(%sp)\n    move.b #0x{m.SOUND_MOVE:X},0x{m.SOUND_COMMAND:X}\n"
             f"    jsr 0x{m.QUEUE_SOUND:X}\n    movem.l (%sp)+,%d1/%a0\n")
    fix_clear = rom.u32(m.FIX_CLEAR_CALL + 2)
    n = len(TITLE_MENU)
    code = rom.place_code(f"""
    tst.b 0x{HOME:X}
    bne.w old
    moveq #0,%d0
    move.b 0x{m.PENDING:X},%d0
    beq.w 1f
    clr.b 0x{m.PENDING:X}              | open the menu: on 1 PLAYER PLUS, or back from OPTIONS on OPTIONS
    moveq #0,%d1
    cmp.b #2,%d0
    bne.w 2f
    moveq #3,%d1
2:  move.b %d1,0x{m.CURSOR:X}
    move.b #1,0x{m.MENU:X}
    clr.w 0x{m.IDLE:X}
    clr.b 0x{p100.PLUS:X}
1:  cmp.b #1,0x{m.MENU:X}
    beq.w menu
old:
    jmp 0x{menu100:X}                  | closed, OPTIONS ...: patch 100's code, as before
menu:
    move.w #60,232(%a6)                | keep the title step going
    movem.l %d0-%d3/%a0-%a1,-(%sp)
    move.b 0x{m.P1_NEW:X},%d1
    or.b 0x{m.P2_NEW:X},%d1
    tst.b 0x{m.SELECT:X}
    beq.w 2f
    clr.b 0x{m.SELECT:X}
    bset #4,%d1                        | Start = A
2:  tst.b %d1
    beq.w 3f
    clr.w 0x{m.IDLE:X}
    bra.w 4f
3:  addq.w #1,0x{m.IDLE:X}
    cmp.w #{m.MENU_IDLE_FRAMES},0x{m.IDLE:X}
    bhs.w idle
4:  btst #2,%d1                        | Left (round to the last)
    beq.w 2f
    subq.b #1,0x{m.CURSOR:X}
    bpl.w 3f
    move.b #{n - 1},0x{m.CURSOR:X}
    bra.w 3f
2:  btst #3,%d1                        | Right (round to the first)
    beq.w 5f
    addq.b #1,0x{m.CURSOR:X}
    cmp.b #{n - 1},0x{m.CURSOR:X}
    bls.w 3f
    clr.b 0x{m.CURSOR:X}
3:
{sound}
5:  btst #4,%d1
    beq.w draw
    move.b 0x{m.CURSOR:X},%d0
    cmp.b #3,%d0
    beq.w options
    clr.w 0x{MARATHON:X}
    clr.b 0x{MARATHON_FLAG:X}
    clr.b 0x{m.LEVEL_START:X}          | 1 PLAYER PLUS / ORIGINAL GAME: a game from the start
    move.b #1,0x{p100.PLUS:X}
    tst.b %d0
    beq.w 6f
    clr.b 0x{p100.PLUS:X}
    cmp.b #2,%d0
    bne.w 6f
    move.b #1,0x{p100.PLUS:X}          | MARATHON: 1 PLAYER PLUS from level 1 (as LEVEL SELECT starts it), marked
    clr.b 0x{m.START_AT:X}
    move.b #1,0x{m.LEVEL_START:X}
    move.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    move.b #1,0x{MARATHON_FLAG:X}
6:  move.b #2,0x{m.USER_MODE:X}        | (started as PLAYER_START would)
    move.b #1,0x{m.P1_PLAYING:X}
    clr.b 0x{m.MENU:X}
    bra.w blank
options:
    move.b #2,0x{m.MENU:X}             | OPTIONS: patch 080's (and the later pages) from the next frame
    clr.b 0x{m.CURSOR:X}
    movem.l %d0-%d7/%a0-%a5,-(%sp)
    lea 0x10E000,%a0
    moveq #17,%d0
1:  clr.w (%a0)
    lea 128(%a0),%a0
    dbf %d0,1b
    jsr 0x12A4
    jsr 0x{fix_clear:X}
    jsr 0x1278
    movem.l (%sp)+,%d0-%d7/%a0-%a5
    bra.w done
idle:
    clr.b 0x{m.PENDING:X}
    clr.b 0x{m.MENU:X}
    move.w #{m.TITLE_AFTER_MENU},232(%a6)
blank:
    bsr.w clear
    bra.w done
draw:
    bsr.w clear
    move.w #0x{at(TITLE_MENU_ROW, TITLE_MENU_LEFT):X},(%a0)
    moveq #0,%d0
    move.b 0x{m.CURSOR:X},%d0
    mulu #34,%d0
    lea lines,%a1
    add.w %d0,%a1
    moveq #16,%d0
1:  move.w (%a1)+,2(%a0)
    dbf %d0,1b
done:
    movem.l (%sp)+,%d0-%d3/%a0-%a1
    rts
| clear: the old menu's three rows (columns 11-29) blank; a0 = the VRAM port (step 32)
clear:
    lea 0x3C0000,%a0
    move.w #32,4(%a0)
    move.w #0x{at(24, TITLE_MENU_LEFT):X},%d2
    moveq #2,%d3
1:  move.w %d2,(%a0)
    moveq #18,%d0
2:  move.w #0x{m.BLANK:X},2(%a0)
    dbf %d0,2b
    addq.w #1,%d2
    dbf %d3,1b
    rts
    .even
lines:
""" + "".join("    .word " + ", ".join("0x%04X" % t for t in ln) + "\n" for ln in lines),
        why="the title's main menu on one line: < 1 PLAYER PLUS / ORIGINAL GAME / MARATHON / OPTIONS >")
    rom.write(m.TITLE_WAIT, bytes.fromhex("4EF9") + code.to_bytes(4, "big"),
              expect=bytes.fromhex("4EF9") + menu100.to_bytes(4, "big"), why="the title's wait: the one-line menu first")


# The SOUND TEST's music: each song labelled by where it plays, the list in the labels' alphabetical order (the user,
# 2026-12-27 - their labels, from docs/sound_test_labels.xlsx: "where it plays" there worked out from the game's
# music table 0x18B0 and checked in saves). MUSIC's line: MUSIC, the song's place (01-41), its label - no
# count or sound number (the user); VOICE and SOUND FX the same (their labels below); the lines centred.
SOUND_TEST_MUSIC = [   # (song, label) - in the order the list shows them
    (0x25, "CHARACTER SELECT"), (0x28, "CLIMB THE WELL"), (0x42, "CONTINUE"),
    (0x23, "ENDING"), (0x02, "EYE CATCHER"), (0x2E, "FLOOR CLEAR"), (0x2D, "GAME OVER"),
    (0x30, "GOD GIVES THE KEY"), (0x2F, "GOD SCENE"),
    (0x27, "HURRY!"), (0x2C, "HURRY EVEN MORE!"), (0x2B, "HURRY MORE!"),
    (0x26, "STAGE 1"), (0x29, "STAGE 1 FASTER"), (0x2A, "STAGE 1 FASTEST"),
    (0x46, "STAGE 1B"), (0x45, "STAGE 1B FASTER"), (0x48, "STAGE 1B FASTEST"),
    (0x33, "STAGE 2"), (0x37, "STAGE 2 FASTER"), (0x38, "STAGE 2 FASTEST"),
    (0x34, "STAGE 3"), (0x39, "STAGE 3 FASTER"), (0x3A, "STAGE 3 FASTEST"),
    (0x36, "STAGE 4"), (0x3B, "STAGE 4 FASTER"), (0x3C, "STAGE 4 FASTEST"),
    (0x44, "STAGE 4B"), (0x49, "STAGE 4B FASTER"), (0x4A, "STAGE 4B FASTEST"),
    (0x32, "STAGE 5"), (0x3D, "STAGE 5 FASTER"), (0x3E, "STAGE 5 FASTEST"),
    (0x35, "STAGE 6"), (0x3F, "STAGE 6 FASTER"), (0x40, "STAGE 6 FASTEST"),
    (0x4F, "STAGE 6B"), (0x4C, "STAGE 6B FASTER"), (0x4D, "STAGE 6B FASTEST"),
    (0x41, "SUN GOD"), (0x43, "TITLE"),
]
SOUND_TEST_VOICE = [   # (sound, label) - the user's (docs/sound_test_voice_fx_labels.xlsx), alphabetical
    (0xF1, "AMY - JAPANESE"), (0xEB, "AMY - OH BOY!"), (0xE8, "ROD - COOL MAN!"), (0xEE, "ROD - JAPANESE"),
]
SOUND_TEST_FX = [
    (0xDB, "BALLOON BUMP"), (0x60, "CHARACTER CHOSEN"), (0x7F, "COIN"), (0x62, "CONTINUE TICK"), (0xE2, "FALLING"),
    (0xDC, "FENCE 1"), (0xDD, "FENCE 2"), (0xE5, "FLOOR CRUMBLE"), (0xE1, "JUMP"), (0xF4, "L-BALL 1"),
    (0xF5, "L-BALL 2"), (0xF6, "L-BALL 3"), (0xF3, "L-BALL FIRED"), (0x47, "LOGO FLASH"), (0xFD, "LOGO WHOOSH"),
    (0xDA, "LOSE"), (0x64, "MAP SCREEN TICK"), (0xE3, "PIECE LANDS"), (0xFE, "PUZZLED INTRO"), (0xD7, "ROTATE"),
    (0xD9, "ROW CLEAR"), (0xE6, "SLAM"), (0x61, "SOUND 61"), (0x65, "SOUND 65"), (0xDE, "SOUND DE"),
    (0xE7, "SPLASH"), (0xE0, "TIME WARNING"), (0x63, "TITLE SCREEN STAR"), (0xE4, "TYPING"), (0xD8, "UNUSED D8"),
    (0xDF, "WALL CRUMBLE"),
]
SOUND_TEST_COLUMN = 4           # the lines' arrow column - each line (arrow, MUSIC / VOICE / SOUND FX, the place
                                # 01-41, the label) centred: columns 4-34; BACK lined up with them
SOUND_TEST_LABEL_WIDTH = 18     # letters a label holds


def sound_test_music_labels(rom):
    """Patch 460's SOUND TEST, its three lists labelled (the user's labels, each list alphabetical) - same-size edits:
    the lists (bytes) re-ordered in place, the lists' line addresses moved to the fix layer's row 31 (never shown:
    patch 460 still draws them there) and BACK's moved to the new column. Its screen code (reached from patch 100's
    menu through the OPTIONS pages' wrapper, patch 100's first jmp) is now called from here: after it, on the SOUND
    TEST, the three lines are drawn anew, once a frame: <arrow> MUSIC 01 <label> (no count, no sound number)."""
    m = load_patch("040_title_menu.py")
    p460 = load_patch("460_sound_test.py")
    lists = [SOUND_TEST_MUSIC, SOUND_TEST_VOICE, SOUND_TEST_FX]
    font = dict(m.SMALL, **{"!": 0x0A24})
    for new, old in zip(lists, (p460.MUSIC, p460.VOICE, p460.SOUND_FX)):
        assert sorted(n for n, _ in new) == sorted(old), "the labels' sounds: patch 460's list"
        assert all(len(t) <= SOUND_TEST_LABEL_WIDTH and set(t) <= set(font) for _, t in new), "a label"
        at = rom.data.find(bytes(old), 0x30600)
        assert at > 0 and rom.data.find(bytes(old), at + 1) < 0, "patch 460's list"
        rom.write(at, bytes(n for n, _ in new), expect=bytes(old), why="the SOUND TEST: a list in its labels' order")
    pos = lambda row, col: 0x7000 + col * 32 + row
    old = b"".join(pos(r, m.OPTIONS_COLUMN).to_bytes(2, "big") for r in p460.ROWS)
    rows = rom.data.find(old, 0x30600)
    assert rows > 0 and rom.data.find(old, rows + 2) < 0, "patch 460's rows"
    new = b"".join(pos(31, m.OPTIONS_COLUMN).to_bytes(2, "big") for _ in range(3)) + \
        pos(p460.ROWS[3], SOUND_TEST_COLUMN).to_bytes(2, "big")
    rom.write(rows, new, expect=old, why="the SOUND TEST: patch 460's list lines on row 31 (never shown), BACK moved")
    menu100 = rom.u32(m.TITLE_WAIT + 2)       # (the one-line menu's code: it hands on to patch 100's)
    menu100 = rom.u32(next(a for a in range(menu100, menu100 + 160, 2) if rom.u16(a) == 0x4EF9) + 2)
    assert rom.u16(menu100) == 0x4A39 and rom.u32(menu100 + 2) == HOME, "patch 100's main menu"
    first = next(a for a in range(menu100, menu100 + 128, 2) if rom.u16(a) == 0x4EF9)
    pages = rom.u32(first + 2)
    W = SOUND_TEST_LABEL_WIDTH
    tiles = lambda t, w: ", ".join("0x%04X" % font[c] for c in t.ljust(w))
    data = ""
    for k, lst in enumerate(lists):
        data += f"words{k}: .word {tiles(p460.LABELS[k], 9)}\nlabels{k}:\n"
        data += "".join(f"    .word {tiles(t, W)}\n" for _, t in lst)
    code = rom.place_code(f"""
    jsr 0x{pages:X}
    cmp.b #{p460.SOUND_MENU},0x{m.MENU:X}
    bne.w 9f
    movem.l %d0-%d3/%a0-%a2,-(%sp)
    lea 0x3C0000,%a0
    move.w #32,4(%a0)
    moveq #0,%d3                       | the three lines: d3 = which
1:  lea addrs,%a1
    move.w %d3,%d0
    add.w %d0,%d0
    move.w (%a1,%d0.w),(%a0)
    move.w #0x{m.ARROW:X},%d0
    cmp.b 0x{p460.SCURSOR:X},%d3
    beq.w 2f
    move.w #0x{m.BLANK:X},%d0
2:  move.w %d0,2(%a0)
    move.w %d3,%d0
    lsl.w #3,%d0
    lea tables,%a1
    move.l (%a1,%d0.w),%a2             | a2 = the word, then the labels
    moveq #8,%d1
3:  move.w (%a2)+,2(%a0)
    dbf %d1,3b
    move.l 4(%a1,%d0.w),%d2            | d2 = how many
    lea 0x{p460.SINDEX:X},%a1
    moveq #0,%d0
    move.b (%a1,%d3.w),%d0
    cmp.w %d2,%d0
    bhs.w 8f
    move.w %d0,%d1
    addq.w #1,%d1
    ext.l %d1
    divu #10,%d1
    add.w #0x{font["0"]:X},%d1
    move.w %d1,2(%a0)
    swap %d1
    add.w #0x{font["0"]:X},%d1
    move.w %d1,2(%a0)
    move.w #0x{font[" "]:X},2(%a0)
    mulu #{2 * W},%d0
    add.w %d0,%a2
    moveq #{W - 1},%d1
4:  move.w (%a2)+,2(%a0)
    dbf %d1,4b
8:  addq.w #1,%d3
    cmp.w #3,%d3
    blo.w 1b
    movem.l (%sp)+,%d0-%d3/%a0-%a2
9:  rts
    .even
addrs:  .word {", ".join("0x%04X" % pos(r, SOUND_TEST_COLUMN) for r in p460.ROWS[:3])}
tables: .long words0, {len(lists[0])}, words1, {len(lists[1])}, words2, {len(lists[2])}
{data}""", why="the SOUND TEST: its three lines - MUSIC / VOICE / SOUND FX, the place and the label")
    rom.write(first, bytes.fromhex("4EF9") + code.to_bytes(4, "big"), expect=bytes.fromhex("4EF9") + pages.to_bytes(4, "big"),
              why="the title menu's hand-on: the SOUND TEST's lines after it")


# ---- Marathon's game over and its own high scores (the user's picks, 2026-12-27) ----
# GAME OVER with no CONTINUE; a name entry when the score makes the top 10 (the game's own screen, into Marathon's
# own table); the MARATHON table after every Marathon game, and in the attract loop right after BEST PLAYERS. Its
# columns RANK / NAME / SCORE / LINES, ranked by score. The table sits just after BEST PLAYERS' in the only memory the
# game never wipes (0x100000-0x1000FF): kept till the power goes off on the AES - and on the MVS it is the cart's
# battery-backed block, so kept for good there, like BEST PLAYERS.
MARATHON_TABLE_DEFAULTS = [     # (the points, the lines) of its first entries - their names BEST PLAYERS' (SNK, NEO...)
    (20000, 50), (15000, 40), (12000, 35), (10000, 30), (8000, 25), (6000, 20), (4000, 15), (3000, 10), (2000, 8),
    (1000, 5)]
MARATHON_HEADING = "art/marathon/heading.png"   # the big gold MARATHON (192 x 32: the picture's columns 4-15,
                                                # rows 0-1) - drawn in the BEST PLAYERS picture's own colours
MARATHON_HEADING_COLOURS = [(255, 0, 255), (64, 64, 64), (255, 241, 0), (255, 211, 0), (247, 176, 0),
                            (217, 160, 0), (182, 117, 0), (160, 95, 0), (117, 79, 0), (255, 255, 0), (176, 0, 0),
                            (225, 86, 0), (96, 96, 96), (138, 0, 0), (103, 0, 0), (38, 38, 117)]
MT_NAMES = 0x1000A0         # Marathon's table, after BEST PLAYERS' (0x100000-0x10009F): 10 names (4 bytes each),
MT_LINES = MT_NAMES + 40    # 10 line counts (words),
MT_SCORES = MT_LINES + 20   # 10 scores (3 bytes each, in tens: byte by byte),
MT_MARK = MT_SCORES + 30    # (word) 0x4D54 once the table is filled - to 0x1000FC
M_AFTER = 0x10DAA2          # spare RAM (byte): a Marathon game has just ended - its table next
M_SHOW = M_AFTER + 1        # (byte) the high-score screen shows Marathon's table
M_HIGH = M_AFTER + 2        # (byte) Marathon's new entry (its rank + 1), to flash
M_SAVE = M_AFTER + 3        # (byte) BEST PLAYERS' own new entry, while Marathon's flashes
M_ROW = 0x10DAB0            # (29 words) a row being put together


def marathon_high_scores(rom):
    from png_tiles import read_indices
    assert MT_MARK + 2 <= 0x100100
    names, lines, scores = b"", b"", b""
    for k, (points, n) in enumerate(MARATHON_TABLE_DEFAULTS):        # (BEST PLAYERS' first entries: 0x1044, 10 bytes)
        assert points % 10 == 0
        names += bytes(rom.data[0x1044 + 10 * k:0x1044 + 10 * k + 4])
        lines += n.to_bytes(2, "big")
        scores += (points // 10).to_bytes(3, "big")
    defaults = names + lines + scores
    data = lambda b: ", ".join("0x%04X" % int.from_bytes(b[i:i + 2], "big") for i in range(0, len(b), 2))

    # the table filled the first time it is needed (the power on - or new battery memory on the MVS)
    init = rom.place_code(f"""
    cmp.w #0x4D54,0x{MT_MARK:X}
    beq.s 9f
    movem.l %d0/%a0-%a1,-(%sp)
    lea defaults(%pc),%a0
    lea 0x{MT_NAMES:X},%a1
    move.w #{len(defaults) // 2 - 1},%d0
1:  move.w (%a0)+,(%a1)+
    dbf %d0,1b
    move.w #0x4D54,0x{MT_MARK:X}
    movem.l (%sp)+,%d0/%a0-%a1
9:  rts
defaults: .word {data(defaults)}
""", why="Marathon's table: its first entries")
    # BEST PLAYERS' own new entry back (after Marathon's table showed)
    restore = rom.place_code(f"""
    tst.b 0x{M_SHOW:X}
    beq.s 9f
    clr.b 0x{M_SHOW:X}
    move.b 0x{M_SAVE:X},0x10054E
9:  rts
""", why="Marathon's table: BEST PLAYERS' own again")
    show = rom.place_code(f"""
    move.b #1,0x{M_SHOW:X}
    move.b 0x10054E,0x{M_SAVE:X}
    move.b 0x{M_HIGH:X},0x10054E
    rts
""", why="Marathon's table next: its new entry to flash")

    # the name entry's check (0x233A: clr.b 0x10054E; 0x2344: lea 0x100000,a0 - then the 10 scores compared)
    code = rom.place_code(f"""
    jsr 0x{restore:X}
    tst.b 0x{MARATHON_FLAG:X}
    bne.s 1f
    clr.b 0x10054E
    rts
1:  clr.b 0x{M_HIGH:X}
    rts
""", why="Marathon's name entry: its own new entry")
    rom.write(0x233A, jsr(code), expect=bytes.fromhex("42390010054E"), why="the name entry's check: Marathon's own")
    code = rom.place_code(f"""
    tst.b 0x{MARATHON_FLAG:X}
    bne.s 1f
    lea 0x100000,%a0
    jmp 0x234A
1:  jsr 0x{init:X}
    lea 0x{MT_SCORES:X},%a0
    moveq #0,%d1
2:  moveq #0,%d6
    move.b (%a0)+,%d6
    swap %d6
    move.b (%a0)+,%d6
    lsl.w #8,%d6
    move.b (%a0)+,%d6
    cmp.l %d6,%d0
    bhs.s 3f
    addq.w #1,%d1
    cmp.w #10,%d1
    blo.s 2b
    jmp 0x2394
3:  jmp 0x2362
""", why="Marathon's name entry: its own table's scores")
    rom.write(0x2344, bytes.fromhex("4EF9") + code.to_bytes(4, "big"), expect=bytes.fromhex("41F900100000"),
              why="the name entry's check: Marathon's table")
    # the insert (0x2454: lea 0x1000A0,a0 ; lea 0x100090,a1 - then the entries below moved down, the new one in)
    code = rom.place_code(f"""
    tst.b 0x{MARATHON_FLAG:X}
    bne.s 1f
    lea 0x1000A0,%a0
    lea 0x100090,%a1
    jmp 0x2460
1:  moveq #0,%d0
    move.b 262(%a6),%d0
    moveq #8,%d1
2:  cmp.w %d0,%d1
    blt.s 3f
    move.w %d1,%d2
    lsl.w #2,%d2
    lea 0x{MT_NAMES:X},%a0
    move.l (%a0,%d2.w),4(%a0,%d2.w)
    move.w %d1,%d2
    add.w %d2,%d2
    lea 0x{MT_LINES:X},%a0
    move.w (%a0,%d2.w),2(%a0,%d2.w)
    move.w %d1,%d2
    mulu #3,%d2
    lea 0x{MT_SCORES:X},%a0
    add.w %d2,%a0
    move.b (%a0),3(%a0)
    move.b 1(%a0),4(%a0)
    move.b 2(%a0),5(%a0)
    subq.w #1,%d1
    bra.s 2b
3:  move.w %d0,%d2
    lsl.w #2,%d2
    lea 0x{MT_NAMES:X},%a0
    move.l 256(%a6),(%a0,%d2.w)
    move.w %d0,%d2
    add.w %d2,%d2
    lea 0x{MT_LINES:X},%a0
    move.w 0x{MARATHON_ROWS:X},(%a0,%d2.w)
    move.w %d0,%d2
    mulu #3,%d2
    lea 0x{MT_SCORES:X},%a0
    add.w %d2,%a0
    move.l 768(%a6),%d1
    cmp.l #0xFFFFFF,%d1
    bls.s 4f
    move.l #0xFFFFFF,%d1
4:  move.b %d1,2(%a0)
    lsr.l #8,%d1
    move.b %d1,1(%a0)
    lsr.l #8,%d1
    move.b %d1,(%a0)
    addq.b #1,%d0
    move.b %d0,0x{M_HIGH:X}
    addq.b #1,108(%a6)
    move.b #1,123(%a6)
    rts
""", why="Marathon's name entry: into its own table - the name, the score, the lines")
    rom.write(0x2454, bytes.fromhex("4EF9") + code.to_bytes(4, "big") + bytes.fromhex("4E714E714E71"),
              expect=bytes.fromhex("41F9001000A043F900100090"), why="the high score's insert: Marathon's table")

    # no CONTINUE (0x24A4: cmpi.b #100,780(a6)): the way the game goes with no credits left
    code = rom.place_code(f"""
    tst.b 0x{MARATHON_FLAG:X}
    bne.s 1f
    cmpi.b #100,780(%a6)
    beq.s 2f
    jmp 0x24AE
2:  jmp 0x24C6
1:  clr.b 132(%a6)
    move.b #24,108(%a6)
    move.b #1,0x{M_AFTER:X}
    rts
""", why="Marathon: GAME OVER, no CONTINUE")
    rom.write(0x24A4, bytes.fromhex("4EF9") + code.to_bytes(4, "big"), expect=bytes.fromhex("0C2E0064030C"),
              why="the continue: none in Marathon")
    # the game's end (0x17C0: tst.b 0x10054E - a new high score: the table next): after Marathon, its table
    code = rom.place_code(f"""
    jsr 0x{restore:X}
    tst.b 0x{M_AFTER:X}
    beq.s 1f
    clr.b 0x{M_AFTER:X}
    jsr 0x{init:X}
    jsr 0x{show:X}
    moveq #1,%d0
    rts
1:  tst.b 0x10054E
    rts
""", why="Marathon: its table after the game")
    rom.write(0x17C0, jsr(code), expect=bytes.fromhex("4A390010054E"), why="the game's end: Marathon's table")
    # the title's start: BEST PLAYERS' own new entry back, if a game started in Marathon's table
    TITLE_START = 0x7068
    prev = rom.u32(TITLE_START + 2)
    code = rom.place_code(f"""
    clr.b 0x{M_AFTER:X}
    jsr 0x{restore:X}
    jmp 0x{prev:X}
""", why="Marathon's table: not after the title's start")
    rom.write(TITLE_START, jsr(code), expect=jsr(prev), why="the title's start: Marathon's table off")

    # the screen: steps 14-16 of the attract (0x7756 the picture, 0x7792 a row a frame, 0x7850 the wait)
    STEPS = 0x7018
    pic = rom.u32(0x1BB0A + 0x67 * 4)
    cols, rows = rom.u16(pic) + 1, rom.u16(pic + 2) + 1
    words = [rom.u16(pic + 4 + 2 * i) for i in range(cols * rows * 2)]
    px = read_indices(MARATHON_HEADING, MARATHON_HEADING_COLOURS)
    assert len(px) == 32 and len(px[0]) == 192, "the heading is 192 x 32"
    for c in range(12):
        for r in range(2):
            tile = [row[c * 16:c * 16 + 16] for row in px[r * 16:r * 16 + 16]]
            t = rom.add_sprite_tile(tile, why="the MARATHON heading", share=True)
            at = ((c + 4) * rows + r) * 2
            words[at] = t & 0xFFFF
            words[at + 1] = (words[at + 1] & 0xFF0F) | ((t >> 16) << 4)
    msg = rom.u32(0x2A5DE + 54 * 4)
    head = []
    a = msg
    while rom.u16(a):
        n = rom.data[a + 3] + 1
        head += [rom.u16(a), rom.u16(a + 2)] + [rom.u16(a + 4 + 2 * i) for i in range(n)]
        a += 4 + 2 * n
    i = head.index(0x73C7)
    assert head[i + 2:i + 7] == [0x0A12, 0x0A13, 0x0A00, 0x0A06, 0x0A04], "the header's STAGE"
    head[i + 2:i + 7] = [0x0A00 + ord(c) - 65 for c in "LINES"]
    head.append(0)
    code = rom.place_code(f"""
    tst.b 0x{M_SHOW:X}
    bne.s 1f
    jmp 0x{rom.u32(STEPS + 14 * 4):X}
1:  jsr 0x{init:X}
    clr.b 0x100547
    jsr 0x75C6
    lea picture(%pc),%a0
    move.w #0x3480,%d1
    jsr 0x8EC6
    jsr 0x2790
    move.w #0xD1,(%a0)+
    move.w #0x0FFF,(%a0)+
    move.w #0x13,(%a0)+
    move.w #0,(%a0)+
    move.w #0xF80E,(%a0)+
    moveq #0,%d2
    lea header(%pc),%a0
    jsr 0x8CFA
    clr.b 247(%a6)
    addq.b #1,240(%a6)
    rts
    .even
header: .word {", ".join("0x%04X" % w for w in head)}
picture: .word {cols - 1}, {rows - 1}, {", ".join("0x%04X" % w for w in words)}
""", why="Marathon's table: its picture (the MARATHON heading) and its header (LINES)")
    rom.write(STEPS + 14 * 4, code.to_bytes(4, "big"), expect=(0x7756).to_bytes(4, "big"), why="the table: Marathon's")
    code = rom.place_code(f"""
    tst.b 0x{M_SHOW:X}
    bne.s 1f
    jmp 0x{rom.u32(STEPS + 15 * 4):X}
1:  movem.l %d3-%d7/%a2-%a5,-(%sp)
    lea 0x{M_ROW:X},%a3
    moveq #28,%d0
2:  move.w #0x0420,(%a3)+
    dbf %d0,2b
    lea 0x2B4D2,%a4
    lea 0x{M_ROW:X},%a3
    moveq #0,%d5
    move.b 247(%a6),%d5
    move.w %d5,%d3
    addq.w #1,%d3
    cmp.w #10,%d3
    bne.s 3f
    move.w 2(%a4),0(%a3)
    moveq #0,%d3
3:  add.w %d3,%d3
    move.w (%a4,%d3.w),2(%a3)
    move.w %d5,%d3
    lsl.w #2,%d3
    lea 0x{MT_NAMES:X},%a5
    add.w %d3,%a5
    moveq #3,%d4
    lea 14(%a3),%a2
4:  moveq #0,%d1
    move.b (%a5)+,%d1
    add.w %d1,%d1
    move.w (%a4,%d1.w),(%a2)+
    dbf %d4,4b
    move.w (%a4),38(%a3)
    move.w %d5,%d3
    mulu #3,%d3
    lea 0x{MT_SCORES:X},%a5
    add.w %d3,%a5
    moveq #0,%d6
    move.b (%a5)+,%d6
    swap %d6
    move.b (%a5)+,%d6
    lsl.w #8,%d6
    move.b (%a5)+,%d6
    cmp.l #999999,%d6
    bls.s 5f
    move.l #999999,%d6
5:  lea 38(%a3),%a2
    bsr.s number
    move.w %d5,%d3
    add.w %d3,%d3
    lea 0x{MT_LINES:X},%a5
    moveq #0,%d6
    move.w (%a5,%d3.w),%d6
    lea 58(%a3),%a2
    bsr.s number
    move.l 0x100300,%a1
    move.w %d5,%d0
    add.w %d0,%d0
    lea 0x783C,%a0
    move.w (%a0,%d0.w),%d0
    sub.w #32,%d0
    move.w %d0,(%a1)+
    move.w #28,(%a1)+
    moveq #28,%d0
6:  move.w (%a3)+,(%a1)+
    dbf %d0,6b
    move.l %a1,0x100300
    clr.w (%a1)
    movem.l (%sp)+,%d3-%d7/%a2-%a5
    addq.b #1,247(%a6)
    cmpi.b #10,247(%a6)
    bne.s 9f
    move.w #320,232(%a6)
    addq.b #1,240(%a6)
9:  rts
number:                 | d6.l: the value - its digits right to left, before a2
    move.l %d6,%d2
    clr.w %d2
    swap %d2
    divu #10,%d2
    move.l %d2,%d7
    move.w %d6,%d2
    divu #10,%d2
    swap %d7
    move.w %d2,%d7
    swap %d2
    add.w %d2,%d2
    move.w (%a4,%d2.w),-(%a2)
    move.l %d7,%d6
    bne.s number
    rts
""", why="Marathon's table: a row a frame - the rank, the name, the score (7 digits), the lines")
    rom.write(STEPS + 15 * 4, code.to_bytes(4, "big"), expect=(0x7792).to_bytes(4, "big"), why="the table's rows: Marathon's")
    code = rom.place_code(f"""
    tst.w 232(%a6)
    bne.s 1f
    tst.b 0x{M_SHOW:X}
    bne.s 1f
    jsr 0x{init:X}
    jsr 0x{show:X}
    move.b #14,240(%a6)
    rts
1:  tst.w 232(%a6)
    bne.s 2f
    jsr 0x{restore:X}
2:  jmp 0x{rom.u32(STEPS + 16 * 4):X}
""", why="BEST PLAYERS, then Marathon's table")
    rom.write(STEPS + 16 * 4, code.to_bytes(4, "big"), expect=(0x7850).to_bytes(4, "big"), why="the table's end: Marathon's next")


def level_start_no_how_to_play(rom):
    """A MARATHON (or LEVEL SELECT) start showed ~20 frames of the how-to-play (the user, 2026-12-27): the game
    always sets the how-to-play up (top mode 0: 0x6F98 - at a game's start: 0x10FDAF 2 and no new high score) and
    only then sees it is to be skipped (mode 1: 0x6D46 - patch 040 counts a level-select start as A pressed), so it
    was drawn and faded out. Now a 1P Plus level-select start goes from mode 0 straight to the how-to-play's own end
    (0x6F46: the scores cleared, both players set up, the fix layer cleared, on to mode 2) after mode 0's own clears
    (the objects, the sprites) - nothing of it drawn - with the screen black at once: the second colour bank cleared
    here and shown, as the how-to-play's fade leaves it (HTP_STATE 2: its vblank code holds the black till the next
    screen is up, then puts bank 0 back) - so the select isn't seen either.
    Also: mode 0 is the attract too when there's a new high score (0x10054E) - else, after a game, a game's start;
    while Marathon's table shows (its new entry, often none, in 0x10054E) it's the attract whatever."""
    LEVEL_START = load_patch("040_title_menu.py").LEVEL_START
    TOP_MODES = 0x175A
    first = rom.u32(TOP_MODES)
    assert first == 0x6F98
    assert rom.u16(0x6FC0) == 0x4EB9, "mvs_coins's credit at the game's start"
    take = rom.u32(0x6FC2)                 # (it ends: moveq #17,d0 ; lea 0x10E000,a0 ; rts)
    code = rom.place_code(f"""
    tst.b 0x{M_SHOW:X}
    beq.s 1f
    lea 0x100600,%a6                   | Marathon's table: the attract (as 0x6F98-0x6FB0 with a high score)
    tst.w 232(%a6)
    beq.s 0f
    subq.w #1,232(%a6)
0:  jmp 0x700A
1:  tst.b 0x{LEVEL_START:X}
    beq.s 8f
    tst.b 0x{HOME:X}                   | (the home console: both machines)
    bne.s 8f
    tst.b 0x10C036
    beq.s 8f
    tst.b 0x10054E
    bne.s 8f
    cmpi.b #2,0x10FDAF
    bne.s 8f
    move.b %d0,0x3A000F                | black: the second bank, cleared, shown
    lea 0x400000,%a0
    moveq #0,%d1
    move.w #2047,%d0
3:  move.l %d1,(%a0)+
    dbf %d0,3b
    move.b #16,0x{HTP_CLEARED:X}
    clr.b 0x{HTP_COUNT:X}
    clr.b 0x{HTP_HOLD:X}
    move.b #2,0x{HTP_STATE:X}
    jsr 0x{take:X}                     | mode 0's clears (0x6FC0-0x6FD8) - first mvs_coins's credit (the MVS)
4:  clr.w (%a0)
    add.w #128,%a0
    dbf %d0,4b
    jsr 0x12A4
    jsr 0x1278
    move.b #1,0x100546
    jmp 0x6F46
8:  jmp 0x{first:X}
""", why="a 1P Plus level-select start (MARATHON too): no how-to-play, black till the next screen")
    rom.write(TOP_MODES, code.to_bytes(4, "big"), expect=first.to_bytes(4, "big"),
              why="the how-to-play: none on a level-select start")


def marathon_start_straight_in(rom):
    """Marathon's start (the user, 2026-12-27): no tower map before the game, and READY alone (no STAGE 1 /
    FLOOR 1 above it).
      * The map: player sub-mode 5 (0x1C80) draws it and its markers (after the HUD's text: 0x2800), sub-mode 6 waits
        256 frames on it (or A), then the HUD's song cleared (132), 121 = 31, on to 7 (the well's frame). In Marathon
        sub-mode 5 now does the HUD's text, blanks the map's sprites (the select's picture was left in them, seen
        under the bricks' build) and goes on to 7 as 6 would.
      * The floor's start (sub-mode 11, its timer out: 0x1F54) prints STAGE n, FLOOR n, READY - in Marathon READY."""
    SUBS = 0x19F6
    five = rom.u32(SUBS + 5 * 4)
    assert five == 0x1C80
    code = rom.place_code(f"""
    tst.b 0x{MARATHON_FLAG:X}
    bne.s 1f
    jmp 0x{five:X}
1:  jsr 0x2800
    lea blank(%pc),%a0                 | the map's sprites (slot 4: 0x0480, 8 x 14) blank - the select's picture
    move.w #0x0480,%d1                 | was still in them
    jsr 0x8EC6
    clr.w 72(%a6)
    clr.b 132(%a6)
    move.b #7,108(%a6)
    move.b #31,121(%a6)
    rts
    .even
blank: .word 7, 13{", 0x00FF, 0x0000" * (8 * 14)}
""", why="Marathon: no map before the game")
    rom.write(SUBS + 5 * 4, code.to_bytes(4, "big"), expect=five.to_bytes(4, "big"), why="sub-mode 5: Marathon skips the map")
    old = bytes.fromhex("7000D02E03074EBA6D7C" "705BD02E03084EBA6D72")
    code = rom.place_code(f"""
    tst.b 0x{MARATHON_FLAG:X}
    bne.s 9f
    moveq #0,%d0
    add.b 775(%a6),%d0
    jsr 0x8CD8
    moveq #91,%d0
    add.b 776(%a6),%d0
    jsr 0x8CD8
9:  rts
""", why="Marathon: READY alone at the start")
    rom.write(0x1F54, jsr(code) + bytes.fromhex("4E71") * 7, expect=old, why="the floor's start text: Marathon's READY alone")


# Marathon's way in (the user, 2026-12-28: "after selecting Marathon we should find a way to transition to the brick
# screen. there should be an overlay on the brick screen for some selections like level ... with ready? at the top"):
# MARATHON on the title dissolves the title to black; the game sets up out of sight; the full brick wall dissolves
# in with a box over the well - READY? (picked at first: A starts) and LEVEL < 1 > (Left / Right: the level to start
# on). A: the box goes, the wall crumbles, the game starts on that level. B: back to the title, on MARATHON. Their
# picks: a solid box (dark brown, gold edge), no SPEED (the level sets it), a dissolve both ways.
MSU_DISSOLVE_FRAMES = 24        # how long each dissolve takes (60 = a second)
MSU_LEVELS = 15                 # LEVEL goes 1 - this (and round)
MSU_BOX_LEFT, MSU_BOX_TOP = 12, 7   # the box's top-left corner (text-layer column, row): 16 columns x 11 rows
# MUSIC (the user, 2026-12-28: "the regular stage music for each level, not the faster hurry versions ... default on
# MIX, which will change the music to each levels track when you advance to that level and the background changes";
# their pick: A, the name on the line - MUSIC < 4B >). Each: (its name, at most 3 letters; the song table's number)
MSU_MUSIC_CHOICES = [("MIX", None), ("1", 0x02), ("1B", 0x14), ("2", 0x05), ("3", 0x08), ("4", 0x0B), ("4B", 0x1D),
                     ("5", 0x0E), ("6", 0x11), ("6B", 0x23)]
MSU_MIX = [0x02, 0x05, 0x08, 0x0B, 0x0E, 0x11,     # MIX: levels 1-6 stages 1-6 (as their wallpapers),
           0x14, 0x05, 0x08, 0x1D, 0x0E, 0x23]     # 7-12 the second half's (1B 2 3 4B 5 6B: the game's own), round
MSU_STAGE_SONGS = (0x02, 0x25)  # the song table's stage songs (and their faster ones): the ones MUSIC replaces
MSU_FILL = (48, 36, 32)         # the box's colours: its inside, its edge's outer line, its inner (gold) line
MSU_EDGE_DARK = (40, 24, 16)
MSU_EDGE_GOLD = (214, 182, 96)
MSU = 0x10DB00                  # spare RAM (to 0x10DBFF - seen untouched from the title to Marathon's play):
MSU_STATE = MSU                 # (byte) 0 none yet, 1 the wall's coming, 2 the wall's up (the black let go next),
                                # 3 the dissolve in, 4 the box, 5 B: the dissolve out, 6 started, 7 given up
MSU_FRAME = MSU + 1             # (byte) a dissolve's frame
MSU_CURSOR = MSU + 2            # (byte) 0 READY?, 1 LEVEL, 2 MUSIC, 3 BLOCK
MSU_LEVEL = MSU + 3             # (byte) the level picked
MSU_TITLE = MSU + 4             # (byte) the title's dissolve: its frame (1 on; 0xFF: done, the game starting)
MSU_PALS_BACK = MSU + 5         # (byte) 1: palettes 4 and 5 put back after the box
MSU_START = MSU + 6             # (word) the level the game started on (the next level after 10 lines more...)
MSU_SAVED = MSU + 8             # (word) text-layer cells kept (under the black)
MSU_HELD = MSU + 10             # (word) frames the black's been held
MSU_STOPPED = MSU + 12          # (byte) 1: the title's song stopped (at the start's song pick)
MSU_MUSIC = MSU + 13            # (byte) MUSIC's pick (MSU_MUSIC_CHOICES: 0 MIX)
MSU_BLOCKS = MSU + 14           # (byte) the block style (0: 1P Plus's own; then art/marathon/blocks_*.png)
MSU_PALS = MSU + 0x10           # (64 bytes) palettes 4 and 5 as they were
MSU_LIST = MSU + 0x50           # (44 x (place, tile)) the text layer's cells that show something, under the black
MSU_LIST_MAX = 44
MSU_PEND_N = MSU + 0xA8         # (byte) colours found in the hidden bank, waiting for the next vblank to go to bank 0
MSU_CLEAN = MSU + 0xA9          # (byte) 1: the last look through the hidden bank found nothing
MSU_PEND = MSU + 0xAA           # (14 x (place word, colour long)) those colours (ends at 0x10DBFE)
MSU_PEND_MAX = 14
MSU_HOLD = MSU_PEND                # (byte) 1: the black held - marathon_black_bank's (the search above is unused now)
MSU_CLEARED = MSU_PEND + 1         # (byte) the second bank's quarters cleared in the title's dissolve (4: all)
MSU_BACK = 0x1000FC             # the backup block's free end (kept through the game's restart): 0xB5 = B was pressed,
MSU_LAST_LEVEL = 0x1000FD       # the title's menu opens on MARATHON; and the level last picked
MSU_LAST_MUSIC = 0x1000FE       # MUSIC last picked, + 1 (0: never - MIX); seen untouched by the game
MSU_LAST_BLOCKS = 0x1000FF      # the block style last used, + 1 (0: never - the first)
# BLOCK (the user, 2026-12-28: "change the block style in marathon when pressing select ... a few styles that can be
# cycled"; their picks: NOW, RING, SQUARE for now, more to draw; Select in play + a BLOCK line in the box; Marathon
# only). Each style past the first: art/marathon/blocks_<n>_<name>.png, 70 x 10 - the 7 blocks (I T L J S Z O) side
# by side, each in its own colours (magenta: see-through), as the well shows them; in file-name order
MSU_BLOCK_ART = "art/marathon/blocks_*.png"
# BLOCK's row (the user, 2027-01-01: "the 7 blocks with no gaps, like they look in libresprite", the number kept):
# under BLOCK's line the style's 7 blocks side by side - sprites (the well's own tiles and shrink, the style's
# colours) behind a window in the box (the text layer: too few free tiles for every style's row drawn in it, or
# even for the window's edges: its cells are blank, the sprites draw the box's colour round the blocks)
MSU_ROW_SPRITES = 370             # the row's 9 sprites (this and the 8 after: a margin, the 7 blocks, a margin; free
                                  # while the box is up - play's from 372 on come after it)
MSU_ROW_DROP = 3                  # the row's top: this many pixels under BLOCK's line
def msu_block_files():
    """The block styles' files, in name order (not the I's parts: blocks_<n>_<name>_I.png)."""
    import glob
    return sorted(f for f in glob.glob(MSU_BLOCK_ART) if not f.endswith("_I.png"))


MSU_FALLING_LIGHTER = 0.3       # a style's own colours: the falling piece's are this much nearer white (0 - 1)


def marathon_set_up_screen(rom):
    """Marathon's set-up screen (see the knobs above). How:
      * The title: MARATHON's A (or Start) starts a dissolve instead - the text layer covered a random cell at a time
        with tile 0 (solid; the title's fix palette 0 colour 1: black) - then the menu's own start runs (as if A were
        pressed again), the cover kept up while the title's still called.
      * The set-up, out of sight: the start's black (the second colour bank, level_start_no_how_to_play) is held -
        the how-to-play fade's release counters kept at 0 - and each vblank any colour the game wrote into it (the
        CPU writes the bank on show) is moved to bank 0 and cleared, so it stays black. The bricks' rise (sub-modes
        9 - 10: 32 frames) is skipped: the wall's three columns set where they end (sub 9 then straight to 11).
      * The wall (sub-mode 11, before its timer runs): the text layer read - cells that show something kept in a
        list - and covered; next vblank bank 0 is shown (black under the cover), palettes 4 and 5 (free then) saved
        and the box's written; then the dissolve in (cells uncovered in random order: the box's, or as they were).
      * The box: Up / Down move between READY? and LEVEL (gold = picked), Left / Right change the level (the HUD's
        LEVEL shows it). A: the box's cells put back, the level set (and kept for next time), the wallpaper of that
        level's stage, the crumble's sound (the bricks' rise asked for it), on with sub-mode 11. B: a dissolve out,
        then back to the BIOS the way a game's end goes (0x17DA) with MSU_BACK set - on the MVS (not free play) the
        start's credit given back first (the credits, BCD, in the backup RAM): the title's start opens the menu on
        MARATHON (patch 040's PENDING, 3 here).
      * The levels: the level-up's "lines / 10 + 1" is "+ the start level"."""
    import random
    from png_tiles import read_indices, neo_to_rgb, rgb_to_neo
    m = load_patch("040_title_menu.py")
    hud = load_patch("170_hud.py")
    p100 = load_patch("100_one_player_plus.py")
    F, BW, BH, C0, R0 = MSU_DISSOLVE_FRAMES, 16, 13, MSU_BOX_LEFT, MSU_BOX_TOP
    import glob
    n_styles = 1 + len(msu_block_files())
    assert n_styles <= 9, "at most 8 block styles' files (one digit)"
    P_W, P_G = 4, 5                       # the box's fix palettes (white text, gold text)
    PLUS, P1_AREA, LEVEL_NOW, STAGE, WALL = 0x10C036, 0x100600, MARATHON_LEVEL_NOW, 0x100907, 0x002
    GAME_END_RETURN = 0x17DA              # a game's end: jmp to SYSTEM_RETURN (0xC00444), by way of any hook there
    is_marathon = f"""
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.s 0f
    tst.b 0x{PLUS:X}
    beq.s 0f
    cmpa.l #0x{P1_AREA:X},%a6
0:"""                                     # Z set: Marathon's P1

    # the tiles: the font's letters (and a ?, the font has none) and the title's arrows, their see-through pixels
    # the box's inside; its edges
    glyphs = {ch: hud.fix_tile(rom, m.SMALL[ch] & 0xFFF) for ch in "READYLVMUSICXBOK0123456789"}
    key = {".": 0, "1": 1, "A": 10, "C": 12, "D": 13, "E": 14}
    glyphs["?"] = [[key[c] for c in r] for r in [".EEEEE..", "EE111EE.", ".1..EEE1", "...DDD11",
                                                  "..CC111.", "...11...", "..AA1...", "...11..."]]
    colours = [neo_to_rgb(w) for w in TITLE_MENU_COLOURS]
    colours[1] = (255, 0, 254)
    px = read_indices(TITLE_MENU_ARROWS, colours)
    arrows = [[row[8 * k:8 * k + 8] for row in px] for k in range(4)]
    if not any(map(any, arrows[3])) and not any(map(any, arrows[2])):
        arrows[3] = hud.fix_tile(rom, m.ARROW & 0xFFF)
    used = {v for t in list(glyphs.values()) + arrows for r in t for v in r}
    free = [i for i in range(2, 15) if i not in used]
    assert len(free) >= 3, "the box's colours: no free colour numbers (%s used)" % sorted(used)
    FILL, DARK, GOLD = free[:3]
    def boxed(t):
        return [[v or FILL for v in r] for r in t]
    def edge(top, bottom, left, right):
        out = []
        for y in range(8):
            row = []
            for x in range(8):
                d = (top and y == 0) or (bottom and y == 7) or (left and x == 0) or (right and x == 7)
                g = (top and y == 1) or (bottom and y == 6) or (left and x == 1) or (right and x == 6)
                row.append(DARK if d else GOLD if g else FILL)
            out.append(row)
        return out
    T = {}
    for name, t in [("fill", edge(0, 0, 0, 0)), ("t", edge(1, 0, 0, 0)), ("b", edge(0, 1, 0, 0)),
                    ("l", edge(0, 0, 1, 0)), ("r", edge(0, 0, 0, 1)), ("tl", edge(1, 0, 1, 0)),
                    ("tr", edge(1, 0, 0, 1)), ("bl", edge(0, 1, 1, 0)), ("br", edge(0, 1, 0, 1))]:
        T[name] = rom.add_fix_tile(t, why="Marathon's set-up box: " + name)
    for ch, t in glyphs.items():
        T[ch] = rom.add_fix_tile(boxed(t), why="Marathon's set-up box: " + ch)
    for k in range(4):
        T["arrow%d" % k] = rom.add_fix_tile(boxed(arrows[k]), why="Marathon's set-up box: the arrows")
    # the box: each cell's tile, its kind in bits 12-15 (0 the box's colours, 1 READY?'s line, 2 LEVEL's line, 3 the
    # level's tens, 4 its units, 5 MUSIC's line, 6-8 its pick's 3 letters, 9 BLOCK's line, 10 its style's number)
    inner = BW - 2
    def line(cells):
        assert len(cells) == inner, cells
        return [(T["l"], 0)] + cells + [(T["r"], 0)]
    fill = (T["fill"], 0)
    ready = [(T[c], 1) for c in "READY?"]
    pad = (inner - 6) // 2
    level = ([fill] + [(T[c], 2) for c in "LEVEL"] + [fill]
             + [(T["arrow0"], 2), (T["arrow1"], 2), (T["fill"], 2), (T["fill"], 3), (T["0"], 4),
                (T["arrow2"], 2), (T["arrow3"], 2)])
    music = ([fill] + [(T[c], 5) for c in "MUSIC"] + [fill]
             + [(T["arrow0"], 5), (T["arrow1"], 5), (T["fill"], 6), (T["fill"], 7), (T["fill"], 8),
                (T["arrow2"], 5), (T["arrow3"], 5)])
    blocks = ([fill] + [(T[c], 9) for c in "BLOCK"] + [fill]
              + [(T["arrow0"], 9), (T["arrow1"], 9), (T["fill"], 9), (T["fill"], 9), (T["1"], 10),
                 (T["arrow2"], 9), (T["arrow3"], 9)])
    assert len(level) == len(music) == len(blocks) == inner
    # BLOCK's row: a window in the box (see-through where the 7 blocks go: 70 x 10, centred), 2 lines tall
    X = (BW * 8 - 70) // 2                # the row's left edge (pixels from the box's)
    BLANK = 0x0FF                         # the game's blank text tile (see-through)
    assert not any(map(any, hud.fix_tile(rom, BLANK)))
    window = range(X // 8, (X + 69) // 8 + 1)
    def row_line(r):
        return [(T["l"], 0)] + [(BLANK, 0) if c in window else fill for c in range(1, BW - 1)] + [(T["r"], 0)]
    solid = rom.add_sprite_tile([[FILL] * 16 for _ in range(16)], why="Marathon's set-up box: its colour, as a sprite",
                                share=True)
    row_x = 8 * C0 + X                    # the blocks' place on screen (each sprite: the box's colour, the block,
    row_y = 8 * (R0 + 9 - 2) + MSU_ROW_DROP   # the box's colour - 10 lines each)
    # style 0's tiles: patch 150's (its well code's cell table: cells 1-7); the others' come from
    # marathon_block_styles (its table's address written into this code, +24)
    key = bytes.fromhex("BDFC") + P1_AREA.to_bytes(4, "big") + bytes.fromhex("6600")
    hits = [h for h in range(0x30600, len(rom.data) - 16, 2)
            if rom.data[h:h + 8] == key and rom.data[h + 10:h + 12] == bytes.fromhex("41F9")
            and rom.data[h + 16:h + 18] == bytes.fromhex("4E75")]
    assert len(hits) == 1, "patch 150's well code: %d found" % len(hits)
    cell_table = rom.u32(hits[0] + 12)
    own_tiles = [rom.u16(cell_table + 4 * v) for v in range(1, 8)]
    landed = load_patch("150_blocks.py").LANDED
    rows = ([[(T["tl"], 0)] + [(T["t"], 0)] * inner + [(T["tr"], 0)]]
            + [line([fill] * inner)]
            + [line([fill] * pad + ready + [fill] * (inner - pad - 6))]
            + [line([fill] * inner)]
            + [line(level)]
            + [line([fill] * inner)]
            + [line(music)]
            + [line([fill] * inner)]
            + [line(blocks)]
            + [row_line(0), row_line(1)]
            + [line([fill] * inner)]
            + [[(T["bl"], 0)] + [(T["b"], 0)] * inner + [(T["br"], 0)]])
    assert len(rows) == BH
    tmpl = [(t | kind << 12) for c in range(BW) for t, kind in (rows[r][c] for r in range(BH))]   # column by column
    digits = [T[str(d)] for d in range(10)]
    assert all(len(n) <= 3 and set(n) <= set(T) for n, _ in MSU_MUSIC_CHOICES)
    names = [T[c] if c != " " else T["fill"] for n, _ in MSU_MUSIC_CHOICES for c in n.rjust(3)]
    assert all(t < 0x1000 for t in T.values())
    # the colours: the title text's (fix palette 0 there), the box's in its free numbers; gold: the same light
    def gold(w):
        r, g, b = neo_to_rgb(w)
        l = (r + g + b) / 3 / 255
        return w if (r, g, b) == (0, 0, 0) else rgb_to_neo((255, int(140 + 115 * l ** 2), int(255 * l ** 6)))
    white = list(TITLE_MENU_COLOURS)
    for i, c in ((FILL, MSU_FILL), (DARK, MSU_EDGE_DARK), (GOLD, MSU_EDGE_GOLD)):
        white[i] = rgb_to_neo(c)
    golden = [w if i in (0, FILL, DARK, GOLD) else gold(w) for i, w in enumerate(white)]
    # the dissolve's order: every cell of the screen (columns 0-39, rows 2-29), shuffled
    cells = [0x7000 + col * 32 + row for col in range(40) for row in range(2, 30)]
    random.Random(11).shuffle(cells)
    N = len(cells)
    # patch 130's walls (as marathon_wallpapers finds them)
    hits = [h for h in range(0x30600, len(rom.data) - 12, 2)
            if rom.data[h:h + 4] == bytes.fromhex("E54841F9") and rom.data[h + 8:h + 12] == bytes.fromhex("20300000")]
    assert len(hits) == 1, "patch 130's wall table"
    walls = rom.u32(hits[0] + 4)
    # where it hooks
    assert rom.u16(m.TITLE_WAIT) == 0x4EF9
    menu = rom.u32(m.TITLE_WAIT + 2)              # title_menu_one_line's code
    tail = [h for h in range(0x30600, len(rom.data) - 12, 2) if rom.data[h:h + 6] == bytes.fromhex("4CDF0F0F4EF9")]
    assert len(tail) == 1, "patch 590's vblank code's last jump: %d found" % len(tail)
    vb_next = rom.u32(tail[0] + 6)
    SUBS = 0x19F6
    assert rom.u32(SUBS + 9 * 4) == 0x1ECE and rom.u32(SUBS + 11 * 4) == 0x1F4C
    up_old = bytes.fromhex("80FC%04X" % MARATHON_ROWS_A_LEVEL) + bytes.fromhex("5240B079") + LEVEL_NOW.to_bytes(4, "big")
    up_at = rom.data.find(up_old, 0x30600)
    assert up_at > 0 and rom.data.find(up_old, up_at + 2) < 0, "Marathon's level-up"
    TITLE_START = 0x7068
    assert rom.u16(TITLE_START) == 0x4EB9
    title_prev = rom.u32(TITLE_START + 2)

    def vw(a, v):                         # a VRAM write (place a, value v), the vblank kept off meanwhile
        return f"""    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w {a},(%a4)
    move.w {v},2(%a4)
    move.w (%sp)+,%sr
"""
    sound = lambda n: f"""    movem.l %d0-%d2/%a0-%a1,-(%sp)
    move.b #0x{n:X},0x{m.SOUND_COMMAND:X}
    jsr 0x{m.QUEUE_SOUND:X}
    movem.l (%sp)+,%d0-%d2/%a0-%a1
"""
    box_first = 0x7000 + C0 * 32 + R0
    code = rom.place_code(f"""
    bra.w title_wait                   | +0
    bra.w vblank                       | +4
    bra.w sub9                         | +8
    bra.w sub11                        | +12
    bra.w level_up                     | +16
    bra.w title_start                  | +20
styles_ptr:                            | +24: marathon_block_styles's tiles (styles 1 on, 7 each)
    .long 0

| the title's wait: MARATHON's A starts the dissolve; the dissolve; back from B: the menu on MARATHON
title_wait:
    tst.b 0x{MSU_TITLE:X}
    bne.w 20f
    move.b 0x{m.PENDING:X},%d0
    cmp.b #3,%d0
    bne.s 1f
    clr.b 0x{m.PENDING:X}              | back from Marathon's B: the menu open on MARATHON
    move.b #2,0x{m.CURSOR:X}
    move.b #1,0x{m.MENU:X}
    clr.w 0x{m.IDLE:X}
    clr.b 0x{PLUS:X}
    jmp 0x{menu:X}
1:  tst.b %d0
    bne.s 8f
    cmp.b #1,0x{m.MENU:X}
    bne.s 8f
    cmp.b #2,0x{m.CURSOR:X}
    bne.s 8f
    move.b 0x{m.P1_NEW:X},%d0
    or.b 0x{m.P2_NEW:X},%d0
    tst.b 0x{m.SELECT:X}
    beq.s 2f
    bset #4,%d0
2:  btst #4,%d0
    beq.s 8f
    clr.b 0x{m.SELECT:X}               | MARATHON picked: the dissolve first
    move.b #1,0x{MSU_TITLE:X}
    move.w #60,232(%a6)
    rts
8:  jmp 0x{menu:X}
20: move.w #60,232(%a6)                | (the title kept going)
    movem.l %d0-%d4/%a0-%a1/%a4,-(%sp)
    move.b 0x{MSU_TITLE:X},%d0
    cmp.b #0xFF,%d0
    bne.s 21f
    move.w #{N},%d0                    | the game starting: the cover kept up
    bsr.w cover
    bra.s 29f
21: and.w #0xFF,%d0
    mulu #{N},%d0
    divu #{F},%d0
    bsr.w cover
    addq.b #1,0x{MSU_TITLE:X}
    cmp.b #{F + 1},0x{MSU_TITLE:X}
    bne.s 29f
    move.b #0xFF,0x{MSU_TITLE:X}       | black: the menu's own start (as A on MARATHON)
    clr.b 0x{MSU_STATE:X}
    clr.b 0x{MSU_STOPPED:X}
    clr.w 0x{MSU_HELD:X}
    clr.w 0x{MSU_PEND_N:X}             | (and MSU_CLEAN)
    move.b #1,0x{m.SELECT:X}
    move.b #2,0x{m.CURSOR:X}
    movem.l (%sp)+,%d0-%d4/%a0-%a1/%a4
    jsr 0x{menu:X}
    movem.l %d0-%d4/%a0-%a1/%a4,-(%sp)
    move.w #{N},%d0                    | (its menu clear wrote over the cover)
    bsr.w cover
29: movem.l (%sp)+,%d0-%d4/%a0-%a1/%a4
    rts

| cover: the first d0 cells of the order covered (tile 0: solid, colour 1 - black)
cover:
    lea 0x3C0000,%a4
    lea order(%pc),%a0
    moveq #0,%d1
    subq.w #1,%d0
    bmi.s 9f
1:  move.w (%a0)+,%d2
{vw("%d2", "%d1")}    dbf %d0,1b
9:  rts

| the title's start: the set-up's state cleared; back from B: the menu to open on MARATHON
title_start:
    clr.b 0x{MSU_STATE:X}
    clr.b 0x{MSU_TITLE:X}
    cmp.b #0xB5,0x{MSU_BACK:X}
    bne.s 1f
    clr.b 0x{MSU_BACK:X}
    move.b #3,0x{m.PENDING:X}
1:  jmp 0x{title_prev:X}

| the vblank (before the how-to-play fade's): the black held while the wall comes; then let go
vblank:
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.w 99f
    movem.l %d0-%d3/%a0-%a2,-(%sp)
    move.b 0x{MSU_STATE:X},%d0
    cmp.b #2,%d0
    beq.s 20f
    cmp.b #6,%d0
    beq.w 30f
    cmp.b #1,%d0
    bhi.w 90f
    cmp.b #2,0x{HTP_STATE:X}
    bne.w 90f
    addq.w #1,0x{MSU_HELD:X}           | the black held (15 seconds at most: then let it go its own way)
    cmp.w #900,0x{MSU_HELD:X}
    blo.s 1f
    move.b #7,0x{MSU_STATE:X}
    clr.b 0x{MSU_HOLD:X}
    move.b %d0,0x3A001F
    bra.w 90f
1:  clr.b 0x{HTP_HOLD:X}
    clr.b 0x{HTP_COUNT:X}
    move.b #1,0x{MSU_HOLD:X}           | (marathon_black_bank: each vblank's colours to bank 0, then the black
    move.b %d0,0x3A001F                |  back on show before the well's drawing - still in the vblank)
    bra.w 90f
20: nop                                | the wall's up (covered): bank 0, the box's colours
22: clr.b 0x{MSU_HOLD:X}
    move.b %d0,0x3A001F
    lea 0x{0x400000 + 32 * P_W:X},%a0
    lea 0x{MSU_PALS:X},%a1
    lea box_colours(%pc),%a2
    moveq #15,%d1
2:  move.l (%a0),(%a1)+
    move.l (%a2)+,(%a0)+
    dbf %d1,2b
    clr.b 0x{HTP_STATE:X}
    clr.b 0x{HTP_CLEARED:X}
    clr.b 0x{MSU_FRAME:X}
    move.b #3,0x{MSU_STATE:X}
    bra.s 90f
30: tst.b 0x{MSU_PALS_BACK:X}          | started: palettes 4 and 5 put back
    bne.s 90f
    move.b #1,0x{MSU_PALS_BACK:X}
    lea 0x{0x400000 + 32 * P_W:X},%a0
    lea 0x{MSU_PALS:X},%a1
    moveq #15,%d1
3:  move.l (%a1)+,(%a0)+
    dbf %d1,3b
90: movem.l (%sp)+,%d0-%d3/%a0-%a2
99: jmp 0x{vb_next:X}
| scrub: the second bank is on show (all black). First, at the vblank's start, the colours found last time go
| to bank 0 (bank 0 shown only for a moment, off screen); then a look through the second bank, which runs on into
| the picture: each colour found is cleared there and kept for the next vblank - so bank 0 is never on show
| while the picture is drawn (it was: one line of the title showed through the black)
scrub:
    moveq #0,%d1
    move.b 0x{MSU_PEND_N:X},%d1
    beq.s 5f
    lea 0x{MSU_PEND:X},%a1
    lea 0x400000,%a0
    subq.w #1,%d1
    move.b %d0,0x3A001F
4:  move.w (%a1)+,%d2
    move.l (%a1)+,0(%a0,%d2.w)
    dbf %d1,4b
    move.b %d0,0x3A000F
    clr.b 0x{MSU_PEND_N:X}
5:  lea 0x400000,%a0
    lea 0x{MSU_PEND:X},%a1
    moveq #0,%d2
    move.w #2047,%d1
1:  move.l (%a0)+,%d0
    bne.s 3f
2:  dbf %d1,1b
    bra.s 6f
3:  clr.l -4(%a0)
    move.w %a0,%d3
    subq.w #4,%d3
    move.w %d3,(%a1)+
    move.l %d0,(%a1)+
    addq.b #1,%d2
    cmp.b #{MSU_PEND_MAX},%d2
    blo.s 2b
6:  move.b %d2,0x{MSU_PEND_N:X}
    seq 0x{MSU_CLEAN:X}
    rts

| sub-mode 9 (the bricks' rise set up): in Marathon the wall straight up - as sub-mode 10's 32 frames leave it
sub9:
    jsr 0x1ECE
{is_marathon}
    bne.s 9f
    move.w #1,0x{MSU_START:X}
    tst.b 0x{MSU_STATE:X}
    bne.s 9f
    sub.w #256,92(%a6)
    sub.w #256,94(%a6)
    sub.w #256,96(%a6)
    add.w #32,80(%a6)
    add.w #32,82(%a6)
    add.w #32,84(%a6)
    move.b #11,108(%a6)
    move.w #87,72(%a6)
    move.b #1,0x{MSU_STATE:X}
9:  rts

| sub-mode 11 (the crumble, READY): in Marathon first the set-up
sub11:
{is_marathon}
    bne.w 0f
    move.b 0x{MSU_STATE:X},%d0
    beq.w 0f
    cmp.b #6,%d0
    bhs.w 0f
    movem.l %d0-%d7/%a0-%a5,-(%sp)
    move.w #87,72(%a6)                 | (the crumble's timer held till the box goes)
    lea 0x3C0000,%a4
    cmp.b #1,%d0
    beq.s st1
    cmp.b #3,%d0
    beq.w st3
    cmp.b #4,%d0
    beq.w st4
    cmp.b #5,%d0
    beq.w st5
90: movem.l (%sp)+,%d0-%d7/%a0-%a5
    rts
0:  jmp 0x1F4C

st1:                                   | the wall's up: the level, the text layer kept and covered
    moveq #0,%d0
    move.b 0x{MSU_LAST_LEVEL:X},%d0
    beq.s 1f
    cmp.b #{MSU_LEVELS},%d0
    bls.s 2f
1:  moveq #1,%d0
2:  move.b %d0,0x{MSU_LEVEL:X}
    move.w %d0,0x{LEVEL_NOW:X}
    move.b 0x{MSU_LAST_MUSIC:X},%d0    | MUSIC: as last picked (+ 1; 0 never: MIX)
    beq.s 1f
    subq.b #1,%d0
    cmp.b #{len(MSU_MUSIC_CHOICES)},%d0
    blo.s 2f
1:  moveq #0,%d0
2:  move.b %d0,0x{MSU_MUSIC:X}
    move.b 0x{MSU_LAST_BLOCKS:X},%d0   | BLOCK: as last used (+ 1; 0 never: the first)
    beq.s 1f
    subq.b #1,%d0
    cmp.b #{n_styles},%d0
    blo.s 2f
1:  moveq #0,%d0
2:  move.b %d0,0x{MSU_BLOCKS:X}
    clr.b 0x{MSU_CURSOR:X}
    clr.b 0x{MSU_PALS_BACK:X}
    clr.w 0x{MSU_SAVED:X}
    lea order(%pc),%a0
    lea 0x{MSU_LIST:X},%a1
    move.w #{N - 1},%d7
3:  move.w (%a0)+,%d2
    cmp.w #0x7020,%d2                  | (column 0: the game's black edge - left as it is)
    blo.s 6f
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
    move.w %d2,(%a4)
    nop
    nop
    move.w 2(%a4),%d1
    move.w (%sp)+,%sr
    move.w %d1,%d3
    and.w #0x0FFF,%d3
    cmp.w #0x0FF,%d3
    beq.s 5f
    cmp.w #0x407,%d3
    beq.s 5f
    cmp.w #{MSU_LIST_MAX},0x{MSU_SAVED:X}
    bhs.s 5f
    move.w %d2,(%a1)+
    move.w %d1,(%a1)+
    addq.w #1,0x{MSU_SAVED:X}
5:  moveq #0,%d1
{vw("%d2", "%d1")}6:  dbf %d7,3b
    move.b #2,0x{MSU_STATE:X}
    bra.w 90b

| row_on: BLOCK's row's sprites - a margin, the 7 blocks (the style's tiles, the landed pieces' colours), a margin;
| each 10 wide (the well's shrink) and 2 tiles tall: the box's colour, the block, the box's colour
row_on:
    moveq #0,%d0
    move.b 0x{MSU_BLOCKS:X},%d0
    lea own_tiles(%pc),%a0
    tst.b %d0
    beq.s 1f
    movea.l styles_ptr(%pc),%a0
    subq.w #1,%d0
    mulu #14,%d0
    adda.w %d0,%a0
1:  lea landed_pals(%pc),%a1
    move.w #{MSU_ROW_SPRITES * 64},%d2
    move.w #{MSU_ROW_SPRITES},%d3
    move.w #{(row_x - 10) << 7},%d4
    moveq #8,%d5
2:  move.w #0x{solid:X},%d1            | its tiles: the box's colour, the block (or the box's colour), ...
    move.w #0x{P_W << 8:X},%d6
{vw("%d2", "%d1")}    addq.w #1,%d2
{vw("%d2", "%d6")}    addq.w #1,%d2
    cmp.w #8,%d5
    beq.s 3f
    tst.w %d5
    beq.s 3f
    move.w (%a0)+,%d1
    move.w (%a1)+,%d6
3:
{vw("%d2", "%d1")}    addq.w #1,%d2
{vw("%d2", "%d6")}    addq.w #1,%d2
    move.w #0x{solid:X},%d1
    move.w #0x{P_W << 8:X},%d6
{vw("%d2", "%d1")}    addq.w #1,%d2
{vw("%d2", "%d6")}    addq.w #1,%d2
    move.w #0x80,%d1
{vw("%d2", "%d1")}    add.w #58,%d2
    move.w %d3,%d1                     | its shrink, place and height, x
    add.w #0x8000,%d1
    move.w #0x099F,%d6
{vw("%d1", "%d6")}    add.w #0x200,%d1
    move.w #{(496 - (row_y - 10)) << 7 | 2},%d6
{vw("%d1", "%d6")}    add.w #0x200,%d1
{vw("%d1", "%d4")}    add.w #{10 << 7},%d4
    addq.w #1,%d3
    dbf %d5,2b
    rts
| row_off: the row's sprites hidden
row_off:
    move.w #{0x8200 + MSU_ROW_SPRITES},%d2
    moveq #0,%d1
    moveq #8,%d5
1:
{vw("%d2", "%d1")}    addq.w #1,%d2
    dbf %d5,1b
    rts

st3:                                   | the dissolve in
    bsr.w row_on
    moveq #0,%d5
    move.b 0x{MSU_FRAME:X},%d5
    move.w %d5,%d6
    addq.w #1,%d6
    mulu #{N},%d5
    divu #{F},%d5                      | d5: cells shown before; d6: after this frame
    mulu #{N},%d6
    divu #{F},%d6
    lea order(%pc),%a0
    move.w %d5,%d0
    add.w %d0,%d0
    add.w %d0,%a0
    move.w #{N - 1},%d7
    sub.w %d5,%d7
1:  move.w (%a0)+,%d2
    cmp.w #0x7020,%d2
    blo.s 3f
    moveq #0,%d1                       | (still covered: again - the game's text could have been written there)
    cmp.w %d6,%d5
    bhs.s 2f
    bsr.w reveal
2:
{vw("%d2", "%d1")}3:  addq.w #1,%d5
    dbf %d7,1b
    addq.b #1,0x{MSU_FRAME:X}
    cmp.b #{F},0x{MSU_FRAME:X}
    blo.w 90b
    move.b #4,0x{MSU_STATE:X}
    bra.w 90b

st4:                                   | the box: Up / Down, Left / Right (on LEVEL, MUSIC), A, B
    bsr.w row_on
    move.b 0x{m.P1_NEW:X},%d1
    btst #0,%d1
    beq.w 1f
    subq.b #1,0x{MSU_CURSOR:X}         | Up (round)
    bpl.w 6f
    move.b #3,0x{MSU_CURSOR:X}
    bra.w 6f
1:  btst #1,%d1
    beq.w 2f
    addq.b #1,0x{MSU_CURSOR:X}         | Down (round)
    cmp.b #4,0x{MSU_CURSOR:X}
    blo.w 6f
    clr.b 0x{MSU_CURSOR:X}
    bra.w 6f
2:  tst.b 0x{MSU_CURSOR:X}
    beq.s 4f
    cmp.b #2,0x{MSU_CURSOR:X}
    beq.w mus
    cmp.b #3,0x{MSU_CURSOR:X}
    beq.w blk
    btst #2,%d1
    beq.s 3f
    subq.b #1,0x{MSU_LEVEL:X}
    bne.s 5f
    move.b #{MSU_LEVELS},0x{MSU_LEVEL:X}
    bra.s 5f
3:  btst #3,%d1
    beq.s 4f
    addq.b #1,0x{MSU_LEVEL:X}
    cmp.b #{MSU_LEVELS},0x{MSU_LEVEL:X}
    bls.s 5f
    move.b #1,0x{MSU_LEVEL:X}
5:  moveq #0,%d0
    move.b 0x{MSU_LEVEL:X},%d0
    move.w %d0,0x{LEVEL_NOW:X}
6:
{sound(m.SOUND_MOVE)}    bsr.w redraw
    bra.w 90b
4:
ab: btst #4,%d1
    bne.s go
    btst #5,%d1
    beq.w 90b
    move.b #5,0x{MSU_STATE:X}          | B: the dissolve out
    clr.b 0x{MSU_FRAME:X}
    bra.w 90b
go: bsr.w row_off
    move.w #0x{box_first:X},%d5        | A: the box's cells as they were
    moveq #{BW - 1},%d6
1:  move.w %d5,%d2
    moveq #{BH - 1},%d7
2:  bsr.w unbox
{vw("%d2", "%d1")}    addq.w #1,%d2
    dbf %d7,2b
    add.w #32,%d5
    dbf %d6,1b
    moveq #0,%d0
    move.b 0x{MSU_LEVEL:X},%d0
    move.w %d0,0x{LEVEL_NOW:X}
    move.w %d0,0x{MSU_START:X}
    move.b %d0,0x{MSU_LAST_LEVEL:X}
    move.b 0x{MSU_MUSIC:X},%d1         | (MUSIC kept for next time too)
    addq.b #1,%d1
    move.b %d1,0x{MSU_LAST_MUSIC:X}
    move.b 0x{MSU_BLOCKS:X},%d1        | (and BLOCK)
    addq.b #1,%d1
    move.b %d1,0x{MSU_LAST_BLOCKS:X}
    subq.w #1,%d0                      | the level's stage's wallpaper (as its transition leaves it)
    divu #6,%d0
    swap %d0
    cmp.b 0x{STAGE:X},%d0
    beq.s 4f
    move.b %d0,0x{STAGE:X}
    lsl.w #2,%d0
    lea 0x{walls:X},%a0
    movea.l (%a0,%d0.w),%a1
    move.w #{WALL * 64},%d1
    moveq #7,%d4
1:  moveq #13,%d5
2:  move.w (%a1)+,%d3
{vw("%d1", "%d3")}    addq.w #1,%d1
    move.w (%a1)+,%d3
{vw("%d1", "%d3")}    addq.w #1,%d1
    dbf %d5,2b
    add.w #64-28,%d1
    dbf %d4,1b
4:  tst.b 776(%a6)                     | the crumble's sound (asked for at the bricks' rise's end)
    bne.s 5f
{sound(0xDF)}5:  move.b #6,0x{MSU_STATE:X}
    bra.w 90b

mus:                                   | MUSIC: Left / Right (round)
    btst #2,%d1
    beq.s 1f
    subq.b #1,0x{MSU_MUSIC:X}
    bpl.s 3f
    move.b #{len(MSU_MUSIC_CHOICES) - 1},0x{MSU_MUSIC:X}
    bra.s 3f
1:  btst #3,%d1
    beq.w ab
    addq.b #1,0x{MSU_MUSIC:X}
    cmp.b #{len(MSU_MUSIC_CHOICES)},0x{MSU_MUSIC:X}
    blo.s 3f
    clr.b 0x{MSU_MUSIC:X}
3:
{sound(m.SOUND_MOVE)}    bsr.w redraw
    bra.w 90b

blk:                                   | BLOCK: Left / Right (round)
    btst #2,%d1
    beq.s 1f
    subq.b #1,0x{MSU_BLOCKS:X}
    bpl.s 3f
    move.b #{n_styles - 1},0x{MSU_BLOCKS:X}
    bra.s 3f
1:  btst #3,%d1
    beq.w ab
    addq.b #1,0x{MSU_BLOCKS:X}
    cmp.b #{n_styles},0x{MSU_BLOCKS:X}
    blo.s 3f
    clr.b 0x{MSU_BLOCKS:X}
3:
{sound(m.SOUND_MOVE)}    bsr.w redraw
    bra.w 90b

st5:                                   | B: the dissolve out, then back to the title (on MARATHON)
    bsr.w row_off
    addq.b #1,0x{MSU_FRAME:X}
    moveq #0,%d0
    move.b 0x{MSU_FRAME:X},%d0
    mulu #{N},%d0
    divu #{F},%d0
    bsr.w cover
    cmp.b #{F},0x{MSU_FRAME:X}
    blo.w 90b
    move.b #0xB5,0x{MSU_BACK:X}
    tst.b 0x{SYSTEM_MODE:X}            | the MVS (not on free play): the start's credit given back
    beq.s 1f
    btst #6,0x{HW_DIPS:X}
    beq.s 1f
    move.b %d0,0x3A001D                | (the backup RAM unlocked)
    move.b 0x{CREDITS:X},%d0
    moveq #1,%d1
    move #0,%ccr
    abcd %d1,%d0
    bcs.s 2f                           | (99 already)
    move.b %d0,0x{CREDITS:X}
2:  move.b %d0,0x3A000D
1:  jmp 0x{GAME_END_RETURN:X}              | back to the BIOS as a game's end does (so no notice first)

| reveal: cell d2's tile into d1 - the box's, or as it was (d3, d4, a1 used)
reveal:
    bsr.w boxcell
    bcc.s 9f
unbox:
    lea 0x{MSU_LIST:X},%a1
    move.w 0x{MSU_SAVED:X},%d3
    subq.w #1,%d3
    bmi.s 7f
1:  cmp.w (%a1)+,%d2
    beq.s 6f
    addq.l #2,%a1
    dbf %d3,1b
7:  move.w #0x00FF,%d1
9:  rts
6:  move.w (%a1),%d1
    rts
| boxcell: d2's tile in the box into d1 (C clear) - C set: not in the box
boxcell:
    move.w %d2,%d3
    sub.w #0x7000,%d3
    move.w %d3,%d4
    lsr.w #5,%d3
    and.w #31,%d4
    sub.w #{C0},%d3
    cmp.w #{BW},%d3
    bhs.w 8f
    sub.w #{R0},%d4
    cmp.w #{BH},%d4
    bhs.w 8f
    mulu #{BH},%d3
    add.w %d4,%d3
    add.w %d3,%d3
    lea box(%pc),%a1
    move.w (%a1,%d3.w),%d1
    move.w %d1,%d3
    and.w #0x0FFF,%d1
    lsr.w #8,%d3
    lsr.w #4,%d3                       | d3: its kind
    cmp.w #3,%d3
    blo.s 3f
    cmp.w #9,%d3
    beq.s 10f
    cmp.w #10,%d3
    bne.s 11f
    moveq #0,%d4                       | BLOCK's number
    move.b 0x{MSU_BLOCKS:X},%d4
    addq.w #1,%d4
    add.w %d4,%d4
    lea digits(%pc),%a1
    move.w (%a1,%d4.w),%d1
10: moveq #4,%d3
    bra.s 3f
11: cmp.w #5,%d3
    blo.s 7f
    beq.s 6f
    moveq #0,%d4                       | MUSIC's pick's letters
    move.b 0x{MSU_MUSIC:X},%d4
    mulu #3,%d4
    add.w %d3,%d4
    subq.w #6,%d4
    add.w %d4,%d4
    lea names(%pc),%a1
    move.w (%a1,%d4.w),%d1
6:  moveq #3,%d3
    bra.s 3f
7:  moveq #0,%d4                       | the level's digits
    move.b 0x{MSU_LEVEL:X},%d4
    divu #10,%d4
    cmp.w #3,%d3
    bne.s 1f
    tst.w %d4
    beq.s 2f
    bra.s 4f
1:  swap %d4
4:  add.w %d4,%d4
    lea digits(%pc),%a1
    move.w (%a1,%d4.w),%d1
2:  moveq #2,%d3
3:  tst.w %d3                          | the colours: gold on the picked line
    beq.s 5f
    subq.w #1,%d3
    cmp.b 0x{MSU_CURSOR:X},%d3
    bne.s 5f
    or.w #0x{P_G << 12:X},%d1
    and.b #0xFE,%ccr
    rts
5:  or.w #0x{P_W << 12:X},%d1
    and.b #0xFE,%ccr
    rts
8:  or.b #1,%ccr
    rts
| redraw: the box again
redraw:
    move.w #0x{box_first:X},%d5
    moveq #{BW - 1},%d6
1:  move.w %d5,%d2
    moveq #{BH - 1},%d7
2:  bsr.w boxcell
{vw("%d2", "%d1")}    addq.w #1,%d2
    dbf %d7,2b
    add.w #32,%d5
    dbf %d6,1b
    rts

| the level-up: lines / 10 + the level started on
level_up:
    add.w 0x{MSU_START:X},%d0
    cmp.w 0x{LEVEL_NOW:X},%d0
    rts

    .even
box_colours:
    .word {", ".join("0x%04X" % w for w in white)}
    .word {", ".join("0x%04X" % w for w in golden)}
digits:
    .word {", ".join("0x%03X" % t for t in digits)}
own_tiles:
    .word {", ".join("0x%X" % t for t in own_tiles)}
landed_pals:
    .word {", ".join("0x%X" % (n << 8) for n in landed)}
names:
    .word {", ".join("0x%03X" % t for t in names)}
box:
""" + "".join("    .word %s\n" % ", ".join("0x%04X" % w for w in tmpl[i:i + BH]) for i in range(0, len(tmpl), BH))
      + "order:\n" + "".join("    .word %s\n" % ", ".join("0x%04X" % a for a in cells[i:i + 16])
                             for i in range(0, N, 16)),
        why="Marathon's set-up screen: the dissolves, the black held, the box (READY? / LEVEL / MUSIC / BLOCK)")
    global MSU_SET_UP_CODE
    MSU_SET_UP_CODE = code
    rom.write(m.TITLE_WAIT + 2, (code + 0).to_bytes(4, "big"), expect=menu.to_bytes(4, "big"),
              why="the title's wait: MARATHON's dissolve first")
    rom.write(tail[0] + 6, (code + 4).to_bytes(4, "big"), expect=vb_next.to_bytes(4, "big"),
              why="patch 590's vblank code: Marathon's black held")
    rom.write(SUBS + 9 * 4, (code + 8).to_bytes(4, "big"), expect=(0x1ECE).to_bytes(4, "big"),
              why="sub-mode 9: Marathon's wall straight up")
    rom.write(SUBS + 11 * 4, (code + 12).to_bytes(4, "big"), expect=(0x1F4C).to_bytes(4, "big"),
              why="sub-mode 11: Marathon's set-up box first")
    rom.write(up_at + 4, jsr(code + 16) + bytes.fromhex("4E71"), expect=up_old[4:],
              why="Marathon's level-up: from the level started on")
    rom.write(TITLE_START, jsr(code + 20), expect=jsr(title_prev), why="the title's start: Marathon's set-up cleared")
    # the song: at the start the game picks the character select's (P1's +0x84 = 1, sub-mode 4) - Marathon's sub-mode 5
    # clears it two frames on, so its first note was heard (the user). In Marathon that pick is song 0 at once (the
    # stop the clear sent, sent once: the title's song ends there)
    SONG_AT = 0x17E0
    old = bytes.fromhex("10390010") + (0x0684).to_bytes(2, "big")
    song = rom.place_code(f"""
    move.b 0x100684,%d0
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.s 9f
    tst.b 0x{MARATHON_FLAG:X}
    beq.s 9f
    cmp.b #1,%d0
    beq.s 5f
    cmp.b #6,0x{MSU_STATE:X}           | MUSIC (once started): a stage's song - the pick's, or MIX's for the level
    bne.s 9f
    cmp.b #0x{MSU_STAGE_SONGS[0]:X},%d0
    blo.s 9f
    cmp.b #0x{MSU_STAGE_SONGS[1]:X},%d0
    bhi.s 9f
    moveq #0,%d1                       | (d1: free - the caller loads it next)
    move.b 0x{MSU_MUSIC:X},%d1
    beq.s 3f
    move.b picks-1(%pc,%d1.w),%d0
    rts
3:  move.w 0x{LEVEL_NOW:X},%d1
    subq.w #1,%d1
    and.l #0xFFFF,%d1
    divu #{len(MSU_MIX)},%d1
    swap %d1
    move.b mix(%pc,%d1.w),%d0
    rts
5:  moveq #0,%d0                       | (song 0: the stop the clear sent; once - as if the select's were on)
    tst.b 0x{MSU_STOPPED:X}
    bne.s 9f
    move.b #1,0x{MSU_STOPPED:X}
    move.b #1,0x10054D
9:  rts
picks:
    .byte {", ".join("0x%02X" % n for _, n in MSU_MUSIC_CHOICES[1:])}
mix:
    .byte {", ".join("0x%02X" % n for n in MSU_MIX)}
    .even
""", why="Marathon: no character select song at the start; MUSIC's song")
    rom.write(SONG_AT, jsr(song), expect=old, why="the song pick: none of the select's in Marathon")


def marathon_game_over_no_piece(rom):
    """Marathon's GAME OVER: the next piece showed at the top of the well (the user, recording marathon_over.inp).
    The HUD's NEXT puts the next piece in its box only while the sub-mode (patch 290's copy) says play (8 - 15);
    otherwise the piece is where the game itself keeps it - the top of the well. In 1P Plus CONTINUE (22 / 23) takes
    it away first; Marathon goes from the name entry (19) straight on to GAME OVER (24), so after the name entry the
    piece came back at the top. Now, in Marathon from 20 on, it's off the screen (as CONTINUE leaves it: NEXT empty).
    """
    # the HUD's NEXT x (tst.b PLUS ; beq ; cmp.b #8,SUB_FLOOR ; bcs ; cmp.b #15,SUB_FLOOR) - and its one call
    head = (bytes.fromhex("4A39") + PLUS.to_bytes(4, "big") + bytes.fromhex("6764 0C390008") +
            SUB_FLOOR.to_bytes(4, "big") + bytes.fromhex("655A 0C39000F") + SUB_FLOOR.to_bytes(4, "big"))
    at = rom.data.find(head, 0x30600)
    assert at > 0 and rom.data.find(head, at + 1) < 0, "the HUD's NEXT x"
    call = jsr(at)
    site = rom.data.find(call, 0x30600)
    assert site > 0 and rom.data.find(call, site + 1) < 0, "the HUD's NEXT x: its call"
    NEXT_PIECE = 0x10E080           # P1's next piece (the routine's other piece: P2's)
    OFF_SCREEN = 416 << 7           # x 416: right of the screen
    code = rom.place_code(f"""
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.s 1f
    tst.b 0x{PLUS:X}
    beq.s 1f
    cmpa.l #0x{NEXT_PIECE:X},%a5
    bne.s 1f
    cmp.b #20,0x10066C
    blo.s 1f
    cmp.b #24,0x10066C
    bhi.s 1f
    move.w #0x{OFF_SCREEN:X},2(%a4)
    rts
1:  jmp 0x{at:X}
""", why="Marathon's GAME OVER: no next piece at the top of the well")
    rom.write(site, jsr(code), expect=call, why="the HUD's NEXT x: Marathon's GAME OVER without it")


def marathon_block_styles(rom):
    """Marathon's block styles (the knobs by MSU_BLOCK_ART): style 0 is 1P Plus's own blocks (patch 150); each file
    is one more. Select during play goes to the next (round), as does BLOCK in the set-up box. How: patch 150 draws
    the well from its cell table (cells 1-7 on its tiles) and a piece's blocks (falling, NEXT, HOLD) with its tile by
    the piece's colour - here, in Marathon with a style past the first, the well from that style's own copy of the
    table and the piece's tile swapped for the style's; a change marks every row of the well to be drawn again.
    A style may bring its own colours (the user, 2026-12-28: "can we have different colors for different styles?"):
    a block whose colours aren't all its piece's own has up to 6 shades of its own - the piece's landed palette's
    colours 1-6 are them and its falling palette's a brighter twin, written each vblank while Marathon plays (the
    style's, or the game's own for a style without any)."""
    import glob
    from png_tiles import read_rgba
    p150 = load_patch("150_blocks.py")
    eb = load_tool("export_blocks.py")
    files = msu_block_files()
    n_styles = 1 + len(files)
    PLUS, P1_AREA, P1_SUB, PLAY = 0x10C036, 0x100600, 0x10066C, 12
    SELECT_P1 = 1                         # START_CHANGE's bit: P1's Select pressed
    REG_STATUS_B = 0x380000               # the buttons themselves (bit 1: P1's Select, 0 = held) - on an MVS its BIOS
                                          # doesn't pass Select on to START_CHANGE (the user's CMVS, 2026-12-29)
    SEL_HELD, SEL_NEW = MSU + 15, 0x10DBFE   # (bytes) Select held last frame; Select pressed this frame
    REG_STATUS_A = 0x320001               # (an MVS: bit 0 coin 1, 0 = in) - the user's CMVS sends Select as coin 1
                                          # (2026-12-29); read only on an MVS (bit 7 of REG_STATUS_B): an AES reads 0
    REDRAW_ALL = 0x26CC                   # (a6) +0x10: every row of the well marked to be drawn
    assert rom.data[REDRAW_ALL:REDRAW_ALL + 6] == bytes.fromhex("700C41F80010")
    # patch 150's well code (... cmpa.l #P1_AREA,a6 ; bne.w ; lea <its cell table>,a0 ; rts) and its tiles
    key = bytes.fromhex("BDFC") + P1_AREA.to_bytes(4, "big") + bytes.fromhex("6600")
    hits = [h for h in range(0x30600, len(rom.data) - 16, 2)
            if rom.data[h:h + 8] == key and rom.data[h + 10:h + 12] == bytes.fromhex("41F9")
            and rom.data[h + 16:h + 18] == bytes.fromhex("4E75")]
    assert len(hits) == 1, "patch 150's well code: %d found" % len(hits)
    table = rom.u32(hits[0] + 12)
    words = [rom.u16(table + 2 * i) for i in range(0x200)]
    own = [words[2 * v] for v in range(1, 8)]                  # 1P Plus's 7 block tiles (I T L J S Z O)
    # each style's tiles: its file's 7 blocks, each read in its own colours
    styles, colours = [], []
    for path in files:
        px = read_rgba(path)
        if (len(px), len(px[0])) != (10, 70):
            raise SystemExit("%s: should be 70 x 10 pixels (7 blocks of 10 x 10)" % path)
        tiles, own_colours = [], []
        for i, piece in enumerate(p150.PIECES):
            pal = eb.palette(p150.LANDED[i])
            seen = sorted({tuple(px[y][10 * i + x][0]) for y in range(10) for x in range(10)
                           if px[y][10 * i + x][1] and tuple(px[y][10 * i + x][0]) != (255, 0, 255)})
            if all(c in pal[1:7] for c in seen):          # the piece's own colours
                shades = pal[1:7]
                own_colours.append(None)
            else:                                         # its own: up to 6, dark to light
                if len(seen) > 6:
                    raise SystemExit("%s: block %s (%s) has %d colours - 6 at most"
                                     % (path, i + 1, piece, len(seen)))
                shades = sorted(seen, key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])
                own_colours.append(shades + [shades[-1]] * (6 - len(shades)))
            def index(rgb, a):
                if a == 0 or tuple(rgb) == (255, 0, 255):
                    return 0
                return 1 + min(range(len(shades)), key=lambda k: sum((rgb[j] - shades[k][j]) ** 2 for j in range(3)))
            block = [[index(*px[y][10 * i + x]) for x in range(10)] for y in range(10)]
            tiles.append(rom.add_sprite_tile(p150.tile16(block), why="Marathon's block style %s: %s"
                                             % (os.path.basename(path), piece), share=True))
        styles.append(tiles)
        colours.append(own_colours)
    # the styles' cell tables (patch 150's, cells 1-7 on the style's tiles) and the piece tiles' swaps
    tables = []
    for tiles in styles:
        w = list(words)
        for v in range(1, 8):
            w[2 * v] = tiles[v - 1]
        tables.append(rom.place_code("    dc.w " + ",".join("0x%X" % x for x in w) + "\n",
                                     why="Marathon's block styles: a style's cell table"))
    is_marathon = f"""    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
"""
    # the well: the style's table
    GRID_ROWS = p150.GRID_ROWS
    assert rom.u16(GRID_ROWS) == 0x4EB9
    rows_prev = rom.u32(GRID_ROWS + 2)
    well = rom.place_code(f"""
    jsr 0x{rows_prev:X}
{is_marathon}    cmpa.l #0x{P1_AREA:X},%a6
    bne.s 9f
    move.l %d0,-(%sp)
    moveq #0,%d0
    move.b 0x{MSU_BLOCKS:X},%d0
    beq.s 8f
    cmp.b #{n_styles},%d0
    bhs.s 8f
    lsl.w #2,%d0
    movea.l tables-4(%pc,%d0.w),%a0
8:  move.l (%sp)+,%d0
9:  rts
    .even
tables:
    .long {", ".join("0x%X" % t for t in tables) or "0"}
""", why="Marathon's block styles: the well from the style's table")
    rom.write(GRID_ROWS, jsr(well), expect=jsr(rows_prev), why="the well's drawing: Marathon's block style")
    # a piece's blocks (falling, NEXT, HOLD): 1P Plus's tile -> the style's
    PIECE_TILE = p150.PIECE_TILE
    assert rom.u16(PIECE_TILE) == 0x4EB9
    piece_prev = rom.u32(PIECE_TILE + 2)
    swap = "".join(f"    cmp.w #0x{own[i]:X},%d1\n    bne.s 1{i}f\n    move.w {i * 2}(%a0),%d1\n    bra.w 8f\n1{i}:\n"
                   for i in range(7))
    piece = rom.place_code(f"""
    jsr 0x{piece_prev:X}
{is_marathon}    move.l %a0,-(%sp)
    move.l %d0,-(%sp)
    moveq #0,%d0
    move.b 0x{MSU_BLOCKS:X},%d0
    beq.w 8f
    cmp.b #{n_styles},%d0
    bhs.w 8f
    subq.w #1,%d0
    mulu #14,%d0
    lea style_tiles(%pc),%a0
    adda.w %d0,%a0
{swap}8:  move.l (%sp)+,%d0
    movea.l (%sp)+,%a0
9:  rts
    .even
style_tiles:
    .word {", ".join("0x%X" % t for tiles in styles for t in tiles) or "0"}
""", why="Marathon's block styles: a piece's tile")
    rom.write(PIECE_TILE, jsr(piece), expect=jsr(piece_prev), why="a piece's block tile: Marathon's block style")
    if styles:                            # the set-up box's BLOCK row: where the styles' tiles are
        at = rom.data.find(bytes.fromhex("".join("%04X" % t for tiles in styles for t in tiles)), piece)
        assert at > 0
        rom.write(MSU_SET_UP_CODE + 24, at.to_bytes(4, "big"), expect=bytes(4),
                  why="Marathon's set-up box: BLOCK's row's tiles")
    # Select in play: the next style, the well drawn again
    FRAME_WORK = 0x126A
    assert rom.u16(FRAME_WORK) == 0x4EB9
    frame_prev = rom.u32(FRAME_WORK + 2)
    sound = load_patch("040_title_menu.py")
    p100 = load_patch("100_one_player_plus.py")
    DRAW_PIECE, DRAW_NEXT = 0x310C, 0x2CE0          # (a6): the falling piece's sprite; NEXT's (its type, +0x73)
    assert rom.data[DRAW_PIECE:DRAW_PIECE + 4] == bytes.fromhex("2A6E0034")
    assert rom.data[DRAW_NEXT:DRAW_NEXT + 8] == bytes.fromhex("2A6E0034DAFC0080")
    start = bytes.fromhex("49F9") + p100.HOLD_ENTRY.to_bytes(4, "big") + bytes.fromhex("38BC")
    drawhold = rom.data.find(start, 0x30600)            # patch 100's hold drawing
    assert drawhold > 0 and rom.data.find(start, drawhold + 2) < 0, "patch 100's hold drawing"
    code = rom.place_code(f"""
    jsr 0x{frame_prev:X}
    movem.l %d0-%d1,-(%sp)             | Select: the BIOS's (AES) or the button itself (an MVS's BIOS keeps it)
    move.b 0x{REG_STATUS_B:X},%d0
    bpl.s 0f                           | (bit 7: an MVS) - and there coin 1 too: a CMVS's Select is often its coin
    move.b 0x{REG_STATUS_A:X},%d1
    not.b %d1
    and.b #1,%d1
    add.b %d1,%d1                      | (as Select's bit)
    not.b %d1
    and.b %d1,%d0
0:  not.b %d0
    and.b #{1 << SELECT_P1},%d0                 | (held now)
    move.b 0x{SEL_HELD:X},%d1
    move.b %d0,0x{SEL_HELD:X}
    not.b %d1
    and.b %d1,%d0                      | (pressed this frame)
    or.b 0x{START_CHANGE:X},%d0
    move.b %d0,0x{SEL_NEW:X}
    movem.l (%sp)+,%d0-%d1
{is_marathon}    cmp.b #6,0x{MSU_STATE:X}
    bne.s 9f
    cmp.b #{PLAY},0x{P1_SUB:X}
    bne.s 9f
    btst #{SELECT_P1},0x{SEL_NEW:X}
    beq.s 9f
    movem.l %d0-%d7/%a0-%a6,-(%sp)
    addq.b #1,0x{MSU_BLOCKS:X}
    cmp.b #{n_styles},0x{MSU_BLOCKS:X}
    blo.s 1f
    clr.b 0x{MSU_BLOCKS:X}
1:  move.b 0x{MSU_BLOCKS:X},%d0
    addq.b #1,%d0
    move.b %d0,0x{MSU_LAST_BLOCKS:X}
    lea 0x{P1_AREA:X},%a6
    jsr 0x{REDRAW_ALL:X}
    cmp.b #2,109(%a6)                  | the falling piece, NEXT and HOLD drawn again
    bne.s 2f
    jsr 0x{DRAW_PIECE:X}
2:  jsr 0x{DRAW_NEXT:X}
    jsr 0x{drawhold:X}
    move.b #0x{sound.SOUND_MOVE:X},0x{sound.SOUND_COMMAND:X}
    jsr 0x{sound.QUEUE_SOUND:X}
    movem.l (%sp)+,%d0-%d7/%a0-%a6
9:  rts
""", why="Marathon: Select in play - the next block style")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(frame_prev), why="the frame's work: Marathon's Select")
    # the original game's Select pause (during play: Select turns PAUSE on / off) - not in Marathon, Select's the
    # blocks' there (0x1910: btst d0,START_CHANGE ; beq <no pause>)
    SELECT_PAUSE = 0x1910
    old = bytes.fromhex("01390010FDAD")
    code = rom.place_code(f"""
{is_marathon}    ori #4,%ccr                        | Marathon: as if not pressed (Z set)
    rts
9:  btst %d0,0x{START_CHANGE:X}
    rts
""", why="Marathon: no Select pause (Select changes the blocks)")
    rom.write(SELECT_PAUSE, jsr(code), expect=old, why="the Select pause: not in Marathon")
    # the styles' colours, each vblank in Marathon's play: per style 14 palettes' colours 1-6 (the landed 7, then the
    # falling 7) - the game's own (export_blocks.PALETTES, checked against the game's palette data) or the style's
    from png_tiles import rgb_to_neo
    def game(n):
        return [int(w, 16) for w in eb.PALETTES[n].split()[1:7]]
    def brighter(c):
        return tuple(min(255, int(v + (255 - v) * MSU_FALLING_LIGHTER)) for v in c)
    rows = []
    for mine in [[None] * 7] + colours:
        landed = [game(p150.LANDED[i]) if mine[i] is None else [rgb_to_neo(c) for c in mine[i]] for i in range(7)]
        falling = [game(p150.FALLING[i]) if mine[i] is None else [rgb_to_neo(brighter(c)) for c in mine[i]]
                   for i in range(7)]
        rows.append(landed + falling)
    targets = [0x400000 + 32 * n + 2 for n in list(p150.LANDED) + list(p150.FALLING)]
    tail = [h for h in range(0x30600, len(rom.data) - 12, 2) if rom.data[h:h + 6] == bytes.fromhex("4CDF0F0F4EF9")]
    assert len(tail) == 1, "patch 590's vblank code's last jump"
    vb_prev = rom.u32(tail[0] + 6)
    code = rom.place_code(f"""
{is_marathon}    cmp.b #6,0x{MSU_STATE:X}
    beq.s 0f
    cmp.b #3,0x{MSU_STATE:X}           | (and while the set-up box is up: BLOCK's row)
    blo.s 9f
    cmp.b #4,0x{MSU_STATE:X}
    bhi.s 9f
0:  movem.l %d0-%d1/%a0-%a2,-(%sp)
    moveq #0,%d0
    move.b 0x{MSU_BLOCKS:X},%d0
    cmp.b #{n_styles},%d0
    bhs.s 8f
    mulu #{14 * 12},%d0
    lea colours(%pc),%a0
    adda.w %d0,%a0
    lea targets(%pc),%a1
    moveq #13,%d1
1:  movea.l (%a1)+,%a2
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    move.l (%a0)+,(%a2)+
    dbf %d1,1b
8:  movem.l (%sp)+,%d0-%d1/%a0-%a2
9:  jmp 0x{vb_prev:X}
    .even
targets:
    .long {", ".join("0x%X" % a for a in targets)}
colours:
""" + "".join("    .word %s\n" % ", ".join("0x%04X" % w for w in pal) for row in rows for pal in row),
        why="Marathon's block styles: their colours, each vblank")
    rom.write(tail[0] + 6, code.to_bytes(4, "big"), expect=vb_prev.to_bytes(4, "big"),
              why="patch 590's vblank code: Marathon's block colours")


# The I in one piece (the user, 2026-12-29, of their Game Boy tribute: "the I piece on gameboy does not have separate
# blocks"): a style's blocks_<n>_<name>_I.png (60 x 10) - six 10 x 10 parts in the I's colours: lying flat its left
# end, middle, right end; standing its top end, middle, bottom end. Each I cell is drawn as its part; a bar cut by a
# cleared row stays as it was (the user: "DONT CLOSE THE CUT ENDS").
I_PARTS = 0x10A000              # spare RAM (0x200 bytes, as the well's grid: +0x100 of the player's area): each landed
                                # I cell's part (1-6; 0 none)


def marathon_i_parts(rom):
    """The I's parts (see above). How: a cell's part comes from its neighbours in the piece's 4 x 4 pattern (flat:
    a neighbour left or right; standing: above or below). The falling piece, NEXT and HOLD: patch 150's tile for an
    I block (after the block style's swap) made the part's. Landing (0x3066, the pattern into the grid): each I cell's
    part kept in I_PARTS where the grid has it; a cleared row (Marathon's row shift) shifts I_PARTS the same way;
    the well's drawing (0x15FA: a cell's tile and colours by its value) draws a value-1 cell (the I's) by its part."""
    from png_tiles import read_rgba
    p150 = load_patch("150_blocks.py")
    eb = load_tool("export_blocks.py")
    files = msu_block_files()
    n_styles = 1 + len(files)
    PLUS, P1_AREA = 0x10C036, 0x100600
    parts = [0] * (6 * n_styles)          # per style: its 6 parts' tiles (0: none - the I as blocks)
    for k, path in enumerate(files):
        ipath = path[:-4] + "_I.png"
        if not os.path.exists(ipath):
            continue
        px = read_rgba(ipath)
        if (len(px), len(px[0])) != (10, 60):
            raise SystemExit("%s: should be 60 x 10 pixels (6 parts of 10 x 10)" % ipath)
        block = read_rgba(path)
        seen = {tuple(px[y][x][0]) for y in range(10) for x in range(60)
                if px[y][x][1] and tuple(px[y][x][0]) != (255, 0, 255)}
        seen |= {tuple(block[y][x][0]) for y in range(10) for x in range(10)
                 if block[y][x][1] and tuple(block[y][x][0]) != (255, 0, 255)}
        pal = eb.palette(p150.LANDED[0])
        if all(c in pal[1:7] for c in seen):
            shades = pal[1:7]
        else:                             # (as marathon_block_styles orders the I's own colours)
            shades = sorted({tuple(block[y][x][0]) for y in range(10) for x in range(10)
                             if block[y][x][1] and tuple(block[y][x][0]) != (255, 0, 255)},
                            key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])
            missing = [c for c in seen if c not in shades]
            if missing:
                raise SystemExit("%s: colours not in its style's I block: %s" % (ipath, missing))
        def index(rgb, a):
            if a == 0 or tuple(rgb) == (255, 0, 255):
                return 0
            return 1 + min(range(len(shades)), key=lambda j: sum((rgb[i] - shades[j][i]) ** 2 for i in range(3)))
        for n in range(6):
            pic = [[index(*px[y][10 * n + x]) for x in range(10)] for y in range(10)]
            parts[6 * (k + 1) + n] = rom.add_sprite_tile(p150.tile16(pic), why="Marathon's I parts (%s): %d"
                                                         % (os.path.basename(ipath), n + 1), share=True)
    if not any(parts):
        return
    is_marathon = f"""    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.w 99f
    tst.b 0x{PLUS:X}
    beq.w 99f
"""
    LOCK = 0x3066
    assert rom.data[LOCK:LOCK + 6] == bytes.fromhex("302E003CE648")
    GRID_ROWS = p150.GRID_ROWS             # the well's drawing (0x1588): in Marathon, with I parts, a copy of it
    assert rom.u16(GRID_ROWS) == 0x4EB9 and rom.u16(0x158E) == 0x43F8 and rom.u16(0x1640) == 0x4E75
    rows_prev = rom.u32(GRID_ROWS + 2)
    STATES = 0x2AEE
    shift_prev = rom.u32(STATES + 4 * 5)
    PIECE_TILE = p150.PIECE_TILE
    assert rom.u16(PIECE_TILE) == 0x4EB9
    piece_prev = rom.u32(PIECE_TILE + 2)
    code = rom.place_code(f"""
    bra.w lock                         | +0
    bra.w cell                         | +4
    bra.w shift                        | +8
    bra.w piece                        | +12
    bra.w rows                         | +16

| partof: a2 a cell of a 4 x 4 pattern (rows 4 bytes apart), d6 its column, d7 its row -> d5 its part (0: alone)
partof:
    moveq #0,%d5
    moveq #0,%d4                       | bits: 0 left, 1 right, 2 above, 3 below
    tst.w %d6
    beq.s 1f
    tst.b -1(%a2)
    beq.s 1f
    bset #0,%d4
1:  cmp.w #3,%d6
    beq.s 2f
    tst.b 1(%a2)
    beq.s 2f
    bset #1,%d4
2:  tst.w %d7
    beq.s 3f
    tst.b -4(%a2)
    beq.s 3f
    bset #2,%d4
3:  cmp.w #3,%d7
    beq.s 4f
    tst.b 4(%a2)
    beq.s 4f
    bset #3,%d4
4:  move.b parts_by(%pc,%d4.w),%d5
    rts
parts_by:                              | (by the bits above: flat 1 2 3, standing 4 5 6)
    .byte 0, 3, 1, 2, 6, 0, 0, 0, 4, 0, 0, 0, 5, 0, 0, 0
    .even

| style_parts: a0 the style's 6 part tiles (Z clear), or Z set: none
style_parts:
    moveq #0,%d4
    move.b 0x{MSU_BLOCKS:X},%d4
    cmp.b #{n_styles},%d4
    bhs.s 8f
    mulu #12,%d4
    lea part_tiles(%pc),%a0
    adda.w %d4,%a0
    tst.w (%a0)
    rts
8:  ori #4,%ccr
    rts

| landing: the I's cells' parts kept
lock:
{is_marathon}    tst.b 110(%a6)                     | (the I: type 0)
    bne.w 99f
    movem.l %d0-%d7/%a0-%a2,-(%sp)
    move.w 60(%a6),%d0                 | the grid place, as 0x3066 works it out
    lsr.w #3,%d0
    move.w 62(%a6),%d1
    and.w #0xF8,%d1
    lsl.w #1,%d1
    or.w %d1,%d0
    lea 0x{I_PARTS:X},%a1
    adda.w %d0,%a1
    lea 0(%a6),%a2
    moveq #0,%d7
1:  moveq #0,%d6
2:  tst.b (%a2)
    beq.s 3f
    bsr.w partof
    move.w %d7,%d0
    lsl.w #4,%d0
    add.w %d6,%d0
    move.b %d5,(%a1,%d0.w)
3:  addq.l #1,%a2
    addq.w #1,%d6
    cmp.w #4,%d6
    blo.s 2b
    addq.w #1,%d7
    cmp.w #4,%d7
    blo.s 1b
    movem.l (%sp)+,%d0-%d7/%a0-%a2
99: move.w 60(%a6),%d0
    lsr.w #3,%d0
    rts

| the well's drawing (0x1588): in Marathon (player 1) with a style that has I parts, this copy of it instead, so
| the other modes keep the game's own (no time lost per cell)
rows:
    jsr 0x{rows_prev:X}
{is_marathon}    cmpa.l #0x{P1_AREA:X},%a6
    bne.w 99f
    movem.l %d4/%a0,-(%sp)
    bsr.w style_parts
    movem.l (%sp)+,%d4/%a0
    beq.w 99f
    addq.l #4,%sp                      | (not back to 0x158E: the copy ends as 0x1640 does)
    lea 0x2F2,%a1
    lea 0x30,%a2
    adda.l %a6,%a1
    adda.l %a6,%a2
    moveq #31,%d5
r1: tst.b -(%a2)
    beq.w r9
    clr.b (%a2)
    movea.l %a1,%a3
    move.w %d5,%d0
    lsl.w #1,%d0
    add.w %d4,%d0
    move.w %d0,(%a4)
    moveq #11,%d6
r2: move.b (%a3)+,%d0
    move.b 118(%a6),%d1
    beq.w r5
    cmp.b #32,%d0
    bne.w r3
    and.w #0xFE,%d1
    lsl.w #1,%d1
    lea 0x16AA,%a5
    move.w (%a5,%d1.w),%d0
    move.w 2(%a5,%d1.w),%d1
    bra.w r7
r3: cmp.b #33,%d0
    bne.w r5
    and.w #0xFE,%d1
    lsl.w #1,%d1
    lea 0x16DA,%a5
    move.w (%a5,%d1.w),%d0
    move.w 2(%a5,%d1.w),%d1
    bra.w r7
r5: bsr.w cell
    tst.b 119(%a6)
    beq.s r6
    move.w #0x2100,%d1
r6: tst.b 129(%a6)
    beq.s r7
    move.w #0x200,%d1
r7: jsr 0x33430
    dbf %d6,r2
r9: suba.w #16,%a1
    dbf %d5,r1
    rts
99: rts
| a cell's tile (d0) and colours (d1), as 0x15FA - an I cell's part
cell:
    and.w #0xFF,%d0
    cmp.b #1,%d0
    bne.w 9f
    movem.l %d4-%d5/%a0-%a1,-(%sp)
    move.w 6(%a0),%d1                  | (its colours: the I's)
    bsr.w style_parts
    beq.s 8f
    move.l %a3,%d5                     | the cell: a3 - 1 (the grid at +0x100)
    subq.l #1,%d5
    sub.l %a6,%d5
    sub.w #0x100,%d5
    lea 0x{I_PARTS:X},%a1
    moveq #0,%d4
    move.b (%a1,%d5.w),%d4
    beq.s 8f
    cmp.b #6,%d4
    bhi.s 8f
    subq.w #1,%d4
    add.w %d4,%d4
    move.w (%a0,%d4.w),%d0
    movem.l (%sp)+,%d4-%d5/%a0-%a1
    rts
8:  movem.l (%sp)+,%d4-%d5/%a0-%a1
99:
9:  lsl.w #2,%d0
    move.w 2(%a0,%d0.w),%d1
    move.w 0(%a0,%d0.w),%d0
    rts

| a cleared row (Marathon's row shift): I_PARTS shifted as the grid is
shift:
{is_marathon}    movem.l %d0-%d2/%a0-%a2,-(%sp)
    lea 0x30(%a6),%a2
    moveq #3,%d2
1:  moveq #0,%d0
    move.b (%a2)+,%d0
    beq.s 4f
    move.w %d0,%d1
    lsl.w #4,%d1
    addq.w #2,%d1
    lea 0x{I_PARTS:X},%a0
    adda.w %d1,%a0
    subq.w #1,%d0
    bmi.s 3f
2:  move.l -16(%a0),(%a0)
    move.l -12(%a0),4(%a0)
    move.l -8(%a0),8(%a0)
    lea -16(%a0),%a0
    dbf %d0,2b
3:  clr.l (%a0)
    clr.l 4(%a0)
    clr.l 8(%a0)
    dbf %d2,1b
4:  movem.l (%sp)+,%d0-%d2/%a0-%a2
99: jmp 0x{shift_prev:X}

| a piece's block (falling, NEXT, HOLD): an I block -> its part (d0 / d2: 0x310C's row / column counters, 3 - n)
piece:
    jsr 0x{piece_prev:X}
{is_marathon}    movem.l %d4-%d7/%a0,-(%sp)
    bsr.w style_parts
    beq.s 8f
    cmp.w #0x{p150.FALLING[0] << 8:X},%d3      | the I's colours (falling / landed)
    beq.s 1f
    cmp.w #0x{p150.LANDED[0] << 8:X},%d3
    bne.s 8f
1:  tst.b (%a2)
    beq.s 8f
    moveq #3,%d6
    sub.w %d2,%d6
    moveq #3,%d7
    sub.w %d0,%d7
    move.l %a0,-(%sp)
    bsr.w partof
    movea.l (%sp)+,%a0
    tst.w %d5
    beq.s 8f
    subq.w #1,%d5
    add.w %d5,%d5
    move.w (%a0,%d5.w),%d1
8:  movem.l (%sp)+,%d4-%d7/%a0
99: rts

    .even
part_tiles:
    .word {", ".join("0x%X" % t for t in parts)}
""", why="Marathon: the I in one piece (a style's I parts)")
    rom.write(LOCK, jsr(code + 0), expect=bytes.fromhex("302E003CE648"), why="landing: Marathon's I parts kept")
    rom.write(GRID_ROWS, jsr(code + 16), expect=jsr(rows_prev), why="the well's drawing: Marathon's I parts")
    rom.write(STATES + 4 * 5, (code + 8).to_bytes(4, "big"), expect=shift_prev.to_bytes(4, "big"),
              why="Marathon's row shift: the I parts too")
    rom.write(PIECE_TILE, jsr(code + 12), expect=jsr(piece_prev), why="a piece's block tile: Marathon's I parts")


def marathon_black_bank(rom):
    """The black before Marathon's wall (the user, 2026-12-29, the BackBit on a CMVS: "a horizontal line of
    static"; MAME showed nothing). Two things touched the colours while the picture was drawn, which real hardware
    shows as snow: the black's start (the second bank shown, then cleared - holding power-on leftovers on hardware)
    and, every frame of the black, a search of the shown bank for colours the game had put there (~1,200 reads a
    frame, TV lines 16-66). Now:
      * the second bank is cleared in the title's dissolve, a quarter in each of its first frames, at the vblank's
        start (shown only then: title_pick_sound's code, the title's wait), so the black's start just shows it;
      * while the black is held, the set-up screen's vblank code (before the game's colour work, all of it in the
        vblank's first part) puts bank 0 on show - the colours land where they belong - and the black bank goes
        back before the well's drawing (or the vblank's short way round, 0x144E), still in the vblank. Nothing
        searched. (Nothing at the vblank's very start: a cost every frame in every mode moves 1P Plus's pieces.)"""
    WELL_AT = 0x130E                      # move.w #0x480,d4 ; jsr 0x1588(pc)
    assert rom.data[WELL_AT:WELL_AT + 8] == bytes.fromhex("383C04804EBA0274")
    SHORT = 0x144E                        # lea 0x100600,a0 (the vblank with 0x100549 set)
    assert rom.data[SHORT:SHORT + 6] == bytes.fromhex("41F900100600")
    start_old = bytes.fromhex("13C0003A000F" "41F900400000" "7200" "303C07FF" "20C1" "51C8FFFC")
    start_at = rom.data.find(start_old, 0x30600)
    assert start_at > 0 and rom.data.find(start_old, start_at + 2) < 0, "the black's start (level_start_no_how_to_play)"
    wait = """
    move.w %sr,-(%sp)
    ori.w #0x0700,%sr
7:  move.w 0x3C0006,%d0
    lsr.w #7,%d0
    cmp.w #0x100,%d0
    blo.s 8f
    cmp.w #0x1F0,%d0
    blo.s 7b
8:
"""
    code = rom.place_code(f"""
    bra.w clear                        | +0 the title's dissolve: a quarter of the second bank
    bra.w well                         | +4 before the well's drawing
    bra.w short                        | +8 the vblank's short way
    bra.w black                        | +12 the black's start
clear:
    tst.b 0x{MSU_TITLE:X}
    bne.s 2f
    clr.b 0x{MSU_CLEARED:X}
    rts
2:  cmp.b #4,0x{MSU_CLEARED:X}
    bhs.s 9f
    cmp.b #0xFF,0x{MSU_TITLE:X}
    beq.s 9f
    movem.l %d0-%d7/%a0-%a4,-(%sp)
{wait}
    moveq #0,%d0
    move.b 0x{MSU_CLEARED:X},%d0
    moveq #11,%d1
    lsl.l %d1,%d0                      | (x 2 KB)
    lea 0x400800,%a0
    adda.l %d0,%a0
    moveq #0,%d0
    moveq #0,%d1
    moveq #0,%d2
    moveq #0,%d3
    moveq #0,%d4
    moveq #0,%d5
    moveq #0,%d6
    moveq #0,%d7
    movea.l %d0,%a1
    movea.l %d0,%a2
    movea.l %d0,%a3
    movea.l %d0,%a4
    move.b %d0,0x3A000F
    moveq #31,%d0                      | (2 KB: 32 x 64 bytes)
3:  movem.l %d1-%d7/%a1-%a4,-(%a0)     | (44 bytes)
    movem.l %d1-%d5,-(%a0)             | (+ 20)
    dbf %d0,3b
    move.b %d0,0x3A001F
    move.w (%sp)+,%sr
    addq.b #1,0x{MSU_CLEARED:X}
    movem.l (%sp)+,%d0-%d7/%a0-%a4
9:  rts
well:
    tst.b 0x{MSU_HOLD:X}
    beq.s 1f
    move.b %d0,0x3A000F                | the black back on show
1:  move.w #0x480,%d4
    jmp 0x1588
short:
    tst.b 0x{MSU_HOLD:X}
    beq.s 1f
    move.b %d0,0x3A000F
1:  lea 0x100600,%a0
    rts
black:
    move.b %d0,0x3A000F                | black: the second bank shown - cleared already in Marathon's dissolve
    cmp.b #4,0x{MSU_CLEARED:X}
    beq.s 9f
    lea 0x400000,%a0                   | (else - a LEVEL SELECT start - cleared now, as before)
    moveq #0,%d1
    move.w #2047,%d0
3:  move.l %d1,(%a0)+
    dbf %d0,3b
9:  rts
""", why="Marathon: the black - the second bank cleared in the dissolve; the colours to bank 0 in each vblank")
    rom.write(WELL_AT, jsr(code + 4) + bytes.fromhex("4E71"), expect=bytes.fromhex("383C04804EBA0274"),
              why="the vblank: Marathon's black back before the well's drawing")
    rom.write(SHORT, jsr(code + 8), expect=bytes.fromhex("41F900100600"), why="the vblank's short way: the same")
    rom.write(start_at, jsr(code + 12) + bytes.fromhex("6010") + bytes(16), expect=start_old,
              why="the black's start: no clear while the picture's drawn (Marathon)")
    # patch 510's select colour (fixed_colours_in_the_vblank's (e)): its own wait for the vblank, then 14 colours -
    # before the vblank's start, so into the black bank: while the black's held, into bank 0
    sel_old = bytes.fromhex("43F900401E62700D32D851C8FFFC")
    sel_at = rom.data.find(sel_old + bytes.fromhex("46DF"), 0x30600)     # (the copy in the vblank: then its sr back -
    assert sel_at > 0 and rom.data.find(sel_old + bytes.fromhex("46DF"), sel_at + 2) < 0, \
        "patch 510's select colour (in the vblank)"                       #  patch 510's own, skipped, stays)
    sel = rom.place_code(f"""
    lea 0x401E62,%a1
    tst.b 0x{MSU_HOLD:X}
    beq.s 1f
    move.b %d0,0x3A001F
1:  moveq #13,%d0
2:  move.w (%a0)+,(%a1)+
    dbf %d0,2b
    tst.b 0x{MSU_HOLD:X}
    beq.s 3f
    move.b %d0,0x3A000F
3:  rts
""", why="patch 510's select colour: into bank 0 while Marathon's black is held")
    rom.write(sel_at, jsr(sel) + bytes.fromhex("4E71") * 4, expect=sel_old,
              why="patch 510's select colour: Marathon's black")
    return code


TITLE_PICK_SOUND = 0x47         # the title menu: an option picked (A or Start) - the sound test's SOUND FX 14,
                                # LOGO FLASH (the user, 2026-12-29)


def title_pick_sound(rom, black):
    """The title's one-line menu: picking an option (A, or Start) plays TITLE_PICK_SOUND - before the menu's own
    code and MARATHON's dissolve (which picks MARATHON itself at the dissolve's end: no second sound)."""
    m = load_patch("040_title_menu.py")
    assert rom.u16(m.TITLE_WAIT) == 0x4EF9
    prev = rom.u32(m.TITLE_WAIT + 2)              # marathon_set_up_screen's (MARATHON's dissolve), then the menu
    code = rom.place_code(f"""
    jsr 0x{black:X}                    | (marathon_black_bank: MARATHON's dissolve clears the second bank)
    cmp.b #1,0x{m.MENU:X}
    bne.s 9f
    tst.b 0x{MSU_TITLE:X}
    bne.s 9f
    movem.l %d0-%d1/%a0,-(%sp)
    move.b 0x{m.P1_NEW:X},%d1
    or.b 0x{m.P2_NEW:X},%d1
    tst.b 0x{m.SELECT:X}
    beq.s 1f
    bset #4,%d1
1:  btst #4,%d1
    beq.s 8f
    move.b #0x{TITLE_PICK_SOUND:X},0x{m.SOUND_COMMAND:X}
    jsr 0x{m.QUEUE_SOUND:X}
8:  movem.l (%sp)+,%d0-%d1/%a0
9:  jmp 0x{prev:X}
""", why="the title menu: an option picked - its sound")
    rom.write(m.TITLE_WAIT + 2, code.to_bytes(4, "big"), expect=prev.to_bytes(4, "big"),
              why="the title's wait: the pick's sound first")


def marathon_pause_lines(rom):
    """Marathon's pause menu: no NEXT LEVEL (the user, 2026-12-29) - only a development build has it (DEBUG_PAUSE), and
    in Marathon it would clear a floor Marathon doesn't have. pause_menus_for_release's lines (its order tables and
    patch 200's last-line numbers) given Marathon's own: RESUME, GHOST, RESTART, QUIT."""
    if not DEBUG_PAUSE:
        return                                    # (the release: no NEXT LEVEL anywhere)
    PCURSOR = 0x10C04F
    RESUME, NEXT, RESTART, GHOST, TITLE = range(5)
    mine = [RESUME, GHOST, RESTART, TITLE]
    find1 = lambda pat, what: (lambda l: l[0] if len(l) == 1 else (_ for _ in ()).throw(AssertionError(what)))(
        [a for a in range(0x30600, len(rom.data) - len(pat), 2) if rom.data[a:a + len(pat)] == pat])
    up = find1(bytes.fromhex("13FC0004") + PCURSOR.to_bytes(4, "big"), "pause: Up's round")
    down = find1(bytes.fromhex("0C390004") + PCURSOR.to_bytes(4, "big") + bytes.fromhex("6300"), "pause: Down's round")
    draw = find1(bytes.fromhex("0C0100046300"), "pause: the drawing's last line")
    draw_to = draw + 4 + 2 + int.from_bytes(rom.data[draw + 6:draw + 8], "big", signed=True)
    assert -128 <= draw_to - (draw + 8) < 0
    act = find1(bytes.fromhex("70001039") + PCURSOR.to_bytes(4, "big") + bytes.fromhex("103B00064A004E75"), "pause: A's line")
    shown = find1(bytes.fromhex("70001001103B00080C0000034E75"), "pause: a line's words")
    act_at = find1(bytes.fromhex("4EB9") + act.to_bytes(4, "big"), "pause: A's call")
    shown_at = find1(bytes.fromhex("4EB9") + shown.to_bytes(4, "big"), "pause: the drawing's call")
    code = rom.place_code(f"""
    bra.w up                           | +0
    bra.w down                         | +4
    bra.w draw                         | +8
    bra.w act                          | +12
    bra.w shown                        | +16
| Z set: Marathon
marathon:
    cmp.w #0x{MARATHON_ON:X},0x{MARATHON:X}
    bne.s 9f
    tst.b 0x10C036
    beq.s 8f
    ori #4,%ccr
    rts
8:  andi #0xFB,%ccr
9:  rts
up: bsr.s marathon
    bne.s 1f
    move.b #{len(mine) - 1},0x{PCURSOR:X}
    rts
1:  move.b #4,0x{PCURSOR:X}
    rts
down:
    bsr.s marathon
    bne.s 1f
    cmp.b #{len(mine) - 1},0x{PCURSOR:X}
    rts
1:  cmp.b #4,0x{PCURSOR:X}
    rts
draw:
    bsr.s marathon
    bne.s 1f
    cmp.b #{len(mine) - 1},%d1
    rts
1:  cmp.b #4,%d1
    rts
act:
    bsr.s marathon
    bne.s 1f
    moveq #0,%d0
    move.b 0x{PCURSOR:X},%d0
    move.b order(%pc,%d0.w),%d0
    tst.b %d0
    rts
1:  jmp 0x{act:X}
shown:
    bsr.s marathon
    bne.s 1f
    moveq #0,%d0
    move.b %d1,%d0
    move.b order(%pc,%d0.w),%d0
    cmp.b #3,%d0
    rts
1:  jmp 0x{shown:X}
order: .byte {", ".join(map(str, mine))}
    .even
""", why="Marathon's pause menu: RESUME, GHOST, RESTART, QUIT (no NEXT LEVEL)")
    rom.write(up, jsr(code + 0) + bytes.fromhex("4E71"), expect=bytes(rom.data[up:up + 8]), why="pause: Up's round (Marathon)")
    rom.write(down, jsr(code + 4) + bytes.fromhex("4E71"), expect=bytes(rom.data[down:down + 8]),
              why="pause: Down's round (Marathon)")
    rom.write(draw, jsr(code + 8) + bytes([0x63, (draw_to - (draw + 8)) & 0xFF]), expect=bytes(rom.data[draw:draw + 8]),
              why="pause: the drawing's lines (Marathon)")
    rom.write(act_at + 2, (code + 12).to_bytes(4, "big"), expect=act.to_bytes(4, "big"), why="pause: A (Marathon)")
    rom.write(shown_at + 2, (code + 16).to_bytes(4, "big"), expect=shown.to_bytes(4, "big"),
              why="pause: the lines' words (Marathon)")


def marathon_one_game_over(rom):
    """Marathon's end showed GAME OVER (and its jingle) twice (the user, 2026-12-29): sub-mode 17's, then - after the
    name entry - sub-mode 24's (the game over with no credits: its step 8 shows GAME OVER and plays the jingle as its
    180-frame wait starts, then the player's cleared - the game's end). Marathon's no-CONTINUE code (marathon_table)
    sent it to sub-mode 24 from its start; now to step 8 with 1 frame of the wait left: no second GAME OVER."""
    old = bytes.fromhex("422E0084" "1D7C0018006C")           # clr.b 132(a6) ; move.b #24,108(a6)
    at = rom.data.find(old, 0x30600)
    assert at > 0 and rom.data.find(old, at + 2) < 0, "Marathon's no-CONTINUE code"
    code = rom.place_code("""
    clr.b 132(%a6)
    move.b #24,108(%a6)
    move.b #8,133(%a6)                 | (sub-mode 24's last step: its wait, then the game's end)
    move.b #1,123(%a6)
    move.w #1,72(%a6)
    rts
""", why="Marathon: one GAME OVER - after the name entry, straight to the game's end")
    rom.write(at, jsr(code) + bytes.fromhex("4E714E71"), expect=old, why="Marathon's no-CONTINUE: one GAME OVER")


# The ORIGINAL GAME's pause in a release (the user, 2026-12-29): no pause menu - Start shows PAUSE and pauses only
# that player's side, the PAUSE on their side. The original game has that pause already, on Select (0x18E2, the
# player's frame: Select in play turns its +0x89 on / off; while on, PAUSE blinks on its side and the side stands
# still) - only on the AES (its system mode check). Here: that check reads HOME (both machines); and in a release,
# outside 1P Plus / Marathon, the player's Start counts as their Select (the Start bit beside it in START_CHANGE).
# Development builds keep the debug menu on Start (DEBUG_PAUSE).
def original_start_pause(rom):
    SIDE_PAUSE, PRESSED = 0x18E2, 0x1910
    PLUS = 0x10C036
    rom.write(SIDE_PAUSE, bytes.fromhex("4A39") + HOME.to_bytes(4, "big"),
              expect=bytes.fromhex("4A390010FD82"), why="the side pause (Select / Start): on the MVS too")
    if DEBUG_PAUSE:
        return
    assert rom.u16(PRESSED) == 0x4EB9
    prev = rom.u32(PRESSED + 2)
    code = rom.place_code(f"""
    jsr 0x{prev:X}                      | Select (Z clear: pressed)
    bne.s 9f
    tst.b 0x{PLUS:X}                   | 1P Plus, Marathon: Start is their pause menu's
    bne.s 8f
    move.l %d1,-(%sp)
    move.b %d0,%d1
    subq.b #1,%d1                      | (the player's Start: the bit below their Select's)
    btst %d1,0x{START_CHANGE:X}
    movem.l (%sp)+,%d1                 | (Z kept)
9:  rts
8:  ori #4,%ccr
    rts
""", why="ORIGINAL GAME (release): Start pauses the player's side, as Select does")
    rom.write(PRESSED, jsr(code), expect=jsr(prev), why="the side pause: Start too (ORIGINAL GAME, release)")


# After 1P Plus's character select (the user, 2027-01-01: "i dont like that fade" - of the mock-ups they picked the
# original game's own dissolve, its dots): the select's palette fade out (FADE_OUT) replaced by the game's dot fade
# (the fix layer's tiles 0x400-0x407, solid to clear - its fade into a god's scene), over the whole screen: the dots
# grow over the select's last frames, the screen black while the map comes up, then they shrink away over the map.
DOT_STEP_FRAMES = 2             # frames per dot step (7 steps each way: 2 = about a quarter of a second)
DOT_MAP_WAIT = 6                # the map's frames kept black before the dots go (it writes its text in its first 4)
DOT_HOLD_MAX = 90               # (the black held at most this long, whatever happens)
DOT_SHADOW = 0x109000           # spare RAM (never written - checked on both selects): the text layer as the game has
                                # it, columns 1-39 x rows 2-29 (the dots go over it; put back after)
DOT_STATE, DOT_COUNT = 0x1098F0, 0x1098F1   # (bytes) 0 none, 1 growing, 2 black, 3 shrinking; its frames
DOT_LAST = 0x1098F2             # (word) the tile the dots left last frame (a cell not showing it: the game wrote it)
DOT_BANK = 0x1098F4             # (byte) 1 once the black bank's been asked for (the select gone)


def select_dot_dissolve(rom):
    """How: the old fade out's start (its "cmp.w #frames,SELECT_TIMER ; bhi") made a bra - it never starts. After
    each frame's game work (0x126A): with the select picked and its last 7 x DOT_STEP_FRAMES frames to go, the dots
    start. Each frame then every cell is read - one not showing the last frame's dot tile was written by the game
    (the select, the map's text): kept in DOT_SHADOW - and the frame's dot tile written over it (palette 0: colour 1
    black on both screens). Black held until the map's been up DOT_MAP_WAIT frames (its countdown, SELECT_TIMER,
    from 256); then the dots shrink and the kept cells go back."""
    frames = 7 * DOT_STEP_FRAMES
    # patch 430's half copies of the dots (columns 11 and 28 kept in step with 12 and 27): the dots' own doing, not
    # the game's - never kept
    halves = sorted(n for h in load_patch("450_collapse_art.py").fade_halves(rom) for n in h if n != 0xFF)
    lo, hi = halves[0], halves[-1]
    assert hi - lo + 1 == len(halves) == 14, halves
    old = bytes.fromhex("0C79%04X" % (16 * FADE_STEP_FRAMES)) + SELECT_TIMER.to_bytes(4, "big") + b"\x62"
    at = rom.data.find(old, 0x30600)
    assert at > 0 and rom.data.find(old, at + 2) < 0, "the select's fade out's start"
    rom.write(at + 8, b"\x60", expect=b"\x62", why="the select's palette fade out: never (the dots instead)")
    FRAME_WORK = 0x126A
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    code = rom.place_code(f"""
    jsr 0x{prev:X}
    movem.l %d0-%d7/%a0-%a4,-(%sp)
    move.b 0x{DOT_STATE:X},%d0
    bne.s 10f
    tst.b 0x{MINE:X}                   | the select up, picked, its last frames: the dots start
    beq.w 99f
    tst.w 0x{SELECT_PICKED:X}
    beq.w 99f
    move.w 0x{SELECT_TIMER:X},%d1
    beq.w 99f
    cmp.w #{frames},%d1
    bhi.w 99f
    move.b #1,0x{DOT_STATE:X}
    clr.b 0x{DOT_COUNT:X}
    move.w #0xFFFF,0x{DOT_LAST:X}
    clr.b 0x{DOT_BANK:X}
    moveq #1,%d0
10: moveq #0,%d2
    move.b 0x{DOT_COUNT:X},%d2
    addq.b #1,0x{DOT_COUNT:X}
    cmp.b #1,%d0
    bne.s 20f
    divu #{DOT_STEP_FRAMES},%d2        | growing: 0x406 down to 0x400
    move.w #0x406,%d3
    sub.w %d2,%d3
    cmp.w #0x400,%d3
    bhi.w 50f
    move.w #0x400,%d3
    move.b #2,0x{DOT_STATE:X}
    clr.b 0x{DOT_COUNT:X}
    move.b #1,0x{DOT_BANK:X}           | black: the old fade's black too (the second bank, all black) held
    move.b #{16 * FADE_STEP_FRAMES},0x{OUT_COUNT:X}   | FADE_OUT_HOLD frames - the map comes up under it (its
    move.b #1,0x{FADING_OUT:X}         | text, its panels: they'd show before the dots go over them)
    bra.w 50f
20: cmp.b #2,%d0
    bne.s 30f
    move.w #0x400,%d3                  | black: till the map's been up a while
    cmp.b #{DOT_HOLD_MAX},%d2
    bhs.s 21f
    tst.b 0x{MINE:X}
    bne.w 50f

    cmp.b #6,0x{P1_SUB:X}
    bne.w 50f
    cmp.w #{256 - DOT_MAP_WAIT},0x{SELECT_TIMER:X}
    bhi.w 50f
21: move.b #3,0x{DOT_STATE:X}
    clr.b 0x{DOT_COUNT:X}
    bra.w 50f
30: divu #{DOT_STEP_FRAMES},%d2        | shrinking: 0x401 up to 0x406, then the cells put back
    move.w #0x401,%d3
    add.w %d2,%d3
    cmp.w #0x406,%d3
    bls.w 50f
    moveq #-1,%d3                      | (put back)
    clr.b 0x{DOT_STATE:X}
50: lea 0x3C0000,%a4                   | every cell: the dots (kept first, if the game wrote it: only on the first
    move.w 0x{DOT_LAST:X},%d4          | frame and while black - the map writing its text; otherwise no reads, it's
    tst.w %d3                          | too slow); at the end what's kept
    bmi.w 70f
    cmp.w #0xFFFF,%d4
    beq.s 60f
    cmp.b #2,0x{DOT_STATE:X}           | (read while black with the select gone: the map writing)
    bne.s 55f
    tst.b 0x{MINE:X}
    beq.s 60f
55:
    lea 0x{DOT_SHADOW:X},%a0
    move.w #0x7022,%d5                 | (row 2, column 1: row by row, top down - ahead of the beam)
    moveq #{28 - 1},%d6
51: move.w %d5,%d2
    moveq #{39 - 1},%d7
52: move.w %sr,%d0
    ori.w #0x0700,%sr
    move.w %d2,(%a4)
    move.w %d3,2(%a4)
    move.w %d0,%sr
    addq.l #2,%a0
    add.w #32,%d2
    dbf %d7,52b
    addq.w #1,%d5
    dbf %d6,51b
    bra.w 80f
60:
    lea 0x{DOT_SHADOW:X},%a0
    move.w #0x7022,%d5                 | (row 2, column 1: row by row, top down - ahead of the beam)
    moveq #{28 - 1},%d6
61: move.w %d5,%d2
    moveq #{39 - 1},%d7
62: move.w %sr,%d0
    ori.w #0x0700,%sr
    move.w %d2,(%a4)
    nop
    nop
    move.w 2(%a4),%d1
    cmp.w %d4,%d1
    beq.s 63f
    cmp.w #0x{lo:X},%d1
    blo.s 64f
    cmp.w #0x{hi:X},%d1
    bls.s 63f
64: move.w %d1,(%a0)
63: move.w %d3,2(%a4)
    move.w %d0,%sr
    addq.l #2,%a0
    add.w #32,%d2
    dbf %d7,62b
    addq.w #1,%d5
    dbf %d6,61b
    bra.s 80f
70:
    lea 0x{DOT_SHADOW:X},%a0
    move.w #0x7022,%d5                 | (row 2, column 1: row by row, top down - ahead of the beam)
    moveq #{28 - 1},%d6
71: move.w %d5,%d2
    moveq #{39 - 1},%d7
72: move.w %sr,%d0
    ori.w #0x0700,%sr
    move.w %d2,(%a4)
    move.w (%a0),2(%a4)
    move.w %d0,%sr
    addq.l #2,%a0
    add.w #32,%d2
    dbf %d7,72b
    addq.w #1,%d5
    dbf %d6,71b
80: move.w %d3,0x{DOT_LAST:X}
99: movem.l (%sp)+,%d0-%d7/%a0-%a4
    rts
""", why="1P Plus: the character select's end - the game's dot fade out and in")
    rom.write(FRAME_WORK, jsr(code), expect=jsr(prev), why="the frame's work: the select's dot fade")
