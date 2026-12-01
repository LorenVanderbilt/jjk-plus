NAME = "plus-how-to-play"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - its own how-to-play (step 1: played by the 1P Plus game, the well at the left)"

# The user (2026-11-28): a new how-to-play for 1 PLAYER PLUS - the well hugging the left side of the screen, the right
# side the stick and buttons with the kids pressing them (as the original's), the written explanations under them
# (mock-up: art/how_to_play/mock_a.png). Step 1, this: the demo is played by the 1P Plus game, the well at the left.
#  * Patch 110 set 1P Plus aside during the how-to-play (top mode 1) so its demo played the original way: no more -
#    PLUS stays on (its "clr.b PLUS" there: nops), and 110's layout ("is the screen moved now?") counts top mode 1 too.
#    The demo's scripted presses (docs/code_map.md, how-to-play) go through the same input byte the 1P Plus controls
#    read, so the demo plays with them.
#  * The 1P Plus screen's sprites then move SHIFT px left (1P Plus how-to-play only), each marked as moved (SCB4's
#    bit 0 - unused by the hardware) so it isn't moved twice; one that would land outside the well is parked off
#    screen (x PARK_X), its x kept (sprites in RANGES) so it gets it back after. Every sprite of that screen is placed
#    in the vblank, but the vblank's work runs on into the top of the picture (the set-up list's hooks at lines
#    13-47 - measured), so a sprite rewritten each frame has to be moved where it's written, or its top shows at the
#    old place: the set-up list's entries are moved before the list is run; the object runner's x (lines ~246, not
#    shown) is moved as it's written; the well's sprites written straight by patches' list hooks (the 10 px blocks'
#    rows, the ghost, the balloon) are moved right after those hooks (low on the screen: nothing shows); and the
#    patches that draw the side panels each frame (170's HUD, 250's small pieces, 260's meter) don't, in the
#    how-to-play - their "1P Plus?" test reads PANELS (1P Plus and not the how-to-play) instead. A last pass at the
#    vblank's end moves anything else (sprites written once). After the how-to-play every moved sprite goes back
#    and every parked one gets its x again, hidden (if the game hasn't rewritten it): all of them are placed again,
#    height and all, by whatever shows them (the demo's queue pieces otherwise showed on the character select). (Our own sprites for the right side -
#    step 2 - will be written marked, so they stay.)
#  * The fix layer: patch 110's address remap - in the how-to-play the well's columns move 2 (not 11), the panel's
#    and P2's go off screen (row 31).
SHIFT = 72                      # px left of the 1P Plus screen: the well (x 92-227) at 20-155 (a multiple of 8: text)
KEEP = (16, 156)                # x kept after the shift (else parked)
NEVER_PARKED = [(0x02E, 0x038), (0x03E, 0x042)]   # the ghost, the falling piece: their 4 x 4 box can hang past the
                                                  # well's left edge (an upright I against the wall - the user saw it
                                                  # vanish), so they're only ever moved; and the L-BALL's sphere
                                                  # (0x032-0x037, 6 wide: parked, only its flash showed - the user,
                                                  # 2026-11-30)
PARK_X = 320                    # off screen (a chain up to 12 sprites wide stays off: 320-511)
PARKED = (PARK_X << 7) | 1
RANGES = [(0x001, 0x080), (0x100, 0x178)]   # sprites whose x is kept when parked (a word each)
PASS = [(0x110, 0x17D), (0x001, 0x080)]     # the last pass's sprites (0x080-0x10F: none on the 1P Plus screen)
WELL_WRITTEN = [(0x022, 0x032), (0x046, 0x049)]   # written straight by list hooks each frame: 130's rows, 190's ghost,
                                                  # 220's balloon
PANEL_HOOKS = ["HUD: the right-hand tall frame, the NEXT / HOLD labels",      # 170 (its list hook)
               "1P Plus: the two small pieces under NEXT",                    # 250
               "1P Plus: the LIGHTNING meter"]                                # 260
SYSTEM_MODE = 0x10FD82
TOP_MODE = 0x100546
PLUS = 0x10C036
SETUP_LIST = 0x100100
# The brick wall behind the well (chain 0x002, list "first - 1" 1): the how-to-play's own set-up gives it 13 rows
# (0xF80D) - its bottom 8 px showed black above the well's floor; a floor gives it 33 (0xF821, the wall all the way).
WALL_KEY, WALL_SHORT, WALL_FULL = 0x0001, 0xF80D, 0xF821
# Patch 130's lower half of the well (chain 0x022) gets its x written straight in its list hook each frame
# (move.w #0x3200,2(a4) - x 100): moved after the hooks, a frame whose list hooks ran late showed its unmoved
# 10th sprite in the caption box for a few lines (the user: glitching there). Written moved in the first place.
HALF_X_WRITE = bytes.fromhex("38BC8422" "397C32000002")      # move.w #0x8422,(a4) ; move.w #0x3200,2(a4)
LIST = 0x136A
RUNNER_X = 0x1542               # jsr <the chain> (an object's x: (a4) set, 2(a5) the x)
FRAME_WORK = 0x126A
VBLANK_END = 0x1448             # clr.w 0x100304 (the text queue's end; then the inputs, the BIOS)
MOVED = 0x10CE0A                # spare RAM (past patch 570's 0x10CE09): 1 while moved
PANELS = 0x10CE0B               # 1: the side panels drawn (1P Plus, not the how-to-play)
QUEUE_READY = 0x10C051          # patch 250's: 1 once its queue is filled (this floor) - the demo's left it set, so
                                # its small pieces showed on the character select
KEPT = 0x10CE0E                 # words, RANGES' sprites in turn (0: none; else the x | 1) - to 0x10CFFB

# Step 2 (the user, 2026-11-28 - mock-up A, no pillars): the right side. Two boxes (fix layer, a 2 px gold line):
# the top one with the stick and the buttons A-D, the kid (the boy in the first demo, the girl in the second) hopping
# onto each button as the demo's script presses it; the bottom one with the captions. The game's own sprites as
# placeholders (the user may redraw the stick / buttons, and pick other kid poses later); C and D are B with its
# letter redrawn. The kid and buttons follow the demo's press script itself (0x7B3A[mode - 1]: (frame, directions,
# buttons) entries, the frame count at P1 +0xEA): the kid hops onto the next button over the HOP frames before its
# press, lands on it and presses it; the stick leans and an arrow blinks for a direction (Up: the down arrow
# flipped, above the stick). Drawn after the objects in the vblank (lines ~250: off the picture), on sprites the
# 1P Plus screen never uses (0x090-0x099).
BOXES = [(20, 3, 38, 13), (20, 14, 38, 28)]     # fix columns / rows (first, last): x 160-311, y 8-95 / 96-215
BOX_PALETTE = 0x0D                               # (fix palettes 0x0C-0x0F unused here)
BOX_COLOURS = [(214, 181, 99), (60, 44, 30)]     # the line, its shadow inside
BOX_LINES = False                                # the boxes' gold lines (the user, 2026-11-30: none - just black)
CAPTION_AT = (21, 15)                            # the captions' first letter (column, row): x 168, y 104
CAPTION_OLD = 0x732C                             # where the original's caption side puts them
STICK_AT = (172, 32)                             # top left of the stick (2 x 3 tiles)
BUTTONS_AT = [(212, 72), (236, 72), (260, 72), (284, 72)]   # A, B, C, D
KID_DY = -26                                     # the kid's top above a button's (stood on it)
HOP, HOP_HEIGHT = 20, 18                         # frames of a hop to a button, its height
PRESS_SHOW = 10                                  # frames a press shows (the button down, the kid crouched)
BUTTON_SINK = 2                                  # px a pressed button (and the kid on it) dips
# The kids (the user, 2026-11-30): the boy on A, the girl on B, both there all along; the girl presses C, the boy D.
# A kid stays on the last button pressed until their next press. A move to the next button over is a hop; a longer
# one (the boy, A <-> D) a pop: he vanishes in sparkles and pops back in above the button (the game's own pop-in
# frames, as the original's girl appears), then drops onto it. POP: (frames before the press, frame, where, dy) -
# frames 3 dot, 4 ring, 5 sparkling kid, 2 in the air; -1 hidden; where 0 the old button, 1 the new.
POP = [(34, 5, 0, 0), (30, 4, 0, 0), (26, 3, 0, 0), (22, -1, 0, 0), (18, 3, 1, -24), (14, 4, 1, -24),
       (10, 5, 1, -24), (6, 2, 1, -24)]          # (from 6 frames out: falling onto it)
# The captions' button letters in the buttons' colours: write them in lower case in CUES (a b c d). (Tried
# 2026-11-30; the user: not working - none used now.)
LETTER_COLOURS = [[(255, 120, 120), (230, 40, 40), (140, 0, 0)],      # A red (the font's light, middle, dark)
                  [(255, 240, 120), (240, 200, 0), (150, 110, 0)],     # B yellow
                  [(130, 255, 130), (30, 200, 30), (0, 110, 0)],       # C green
                  [(130, 200, 255), (30, 130, 240), (0, 60, 150)]]     # D blue
# The ship's putter (sound 0xDB, every ~0.6 s while it's in the well - the user, 2026-11-30: "terrible", quieter in
# the how-to-play only): a copy at SHIP_SOUND_COPY (0xE9 - one of the game's never-played copies of 0xE4) with its
# level lowered, played instead of 0xDB in the 1P Plus how-to-play. The sound ROM's ADPCM-A table: 11 bytes a
# command from 0xC0 at M1 ADPCM_A_TABLE - start, end (little-endian, 256-byte units), 0 0 0, ff ff, pan | level
# (0x1F loudest, 0.75 dB a step), ? (checked against the sound chip's registers as each plays); 0xDB's:
# 89 02 97 02 00 00 00 ff ff CC 0C (level 0x0C).
SHIP_SOUND, SHIP_SOUND_COPY = 0xDB, 0xE9
SHIP_SOUND_LEVEL = 0x04                          # (0xDB's own: 0x0C; 8 steps = 6 dB quieter)
ADPCM_A_TABLE = 0xBB2A
QUEUE_SOUND = 0x8BD2                             # moveq #0,d1 ; move.b 0x10054A,d1 (queue 0x10054C's command)
LETTER_PALETTE = 0x0F           # (the captions' routine ORs palette 7 into each letter: 0x0F is the one that survives)
LEAN_SHOW = 8                                    # frames the stick leans after a direction
ARROWS_AT = {"down": (8, 40), "left": (-8, 24), "right": (24, 24), "up": (8, -16)}   # from the stick's top left
# The pictures (the user, 2026-11-30: to be redrawn): art/how_to_play/controls/*.png - stick (centre, down, left,
# right, up: 32 x 48 each), arrows (rows up, down, left, right; 3 blink colours across: 16 x 16), buttons (rows A-D;
# up, pressed across), boy / girl (pressing, standing, in the air: 32 x 32). Painted freely: any colours, see-through
# where nothing is; each 16 px square at most 15 colours, all of them together at most 15 x len(ART_PALETTES).
# Without the files: the game's own pictures (CONTROLS_EXPORT=1 python3 tools/hackbuild.py writes them out).
ART_DIR = "art/how_to_play/controls"
ART_PALETTES = [0x0C, 0x0E, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD]   # palettes free (0xF0-0xF4: patches; as many as
                                                # the pictures need; set back to empty after it)
SPRITE = 0x090                                   # stick 0x090-0x091, arrow 0x092, buttons 0x093-0x096, boy 0x097-0x098,
                                                 # girl 0x099-0x09A (0x09B: kept unchained)
DRAWN = 0x10CE0C                                 # spare RAM: 1 while the right side is drawn
# A black backdrop behind the right side (the user, 2026-11-29: glitching where the captions are - a block of the
# well's showed there for a frame now and then: in a slow frame the vblank's work, the move left with it, is
# skipped; on a floor that spot is under the right-hand panel). Sprites 0x080-0x089, one chain of solid black tiles
# (colour 3 of BOX_PALETTE: black), x 160-319, y 8-215 - above the game's sprites, below ours (and the fix layer).
BACKDROP, BACKDROP_W, BACKDROP_ROWS, BACKDROP_AT = 0x080, 10, 13, (160, 8)
OBJECTS_DONE = 0x1364                            # move.w #1,4(a4) (after the objects, before the set-up list)
CAPTION_READ = 0x8FAE                            # move.w (a0)+,d3 ; move.w (a0)+,0x100530 (the English captions)
P1_MODE, P1_FRAME = 0x1006F8, 0x1006EA
SCRIPTS = 0x7B3A

# Step 3 (the user, 2026-11-28: A / B rotating different ways, C hold, D the L-BALL, Up the quick drop; then, after
# separate lessons were tried, 2026-11-28/29: one level of the user's that shows every lesson in turn).
# Captions: CAPTION_WIDTH letters a line, up to CAPTION_ROWS lines, "/" between lines (the font: A-Z 0-9 , . ? ! ' and space).
CAPTION_WIDTH = 17
CAPTION_ROWS = 10                                # rows a caption clears (from the first)
# A cue whose text starts with "+" goes under the one before it, a blank line between (the user, 2026-11-30: the
# A / B message under the first) - the next cue without "+" clears both.
METER_FULL = 0x0C00                              # (patch 260's meter: its high byte, 12 steps full - D fires)
# The lesson level (the user, 2026-11-28: one level showing every lesson in turn, no new well for each): the user
# paints the well (art/how_to_play/lesson_well.png, a copy of well_template.png - tools/lesson_level.py) and lists
# the pieces (lesson.txt), then rehearses it - plays it with the pad in the how-to-play itself (the same piece
# speed, the same well): tools/probes/rehearse.lua sets REHEARSE, and at the next frame P1 restarts on the lesson
# level, the press script skipped (the pad's presses stand), the timer held. A recording of it (MAME's -record)
# played back with LESSON_LOG set becomes the demo's script (lesson_script.txt).
LESSON_WELL = "art/how_to_play/lesson_well.png"
LESSON_WELL_FALLBACK = "art/how_to_play/well_demo1.png"
LESSON_TEXT = "art/how_to_play/lesson.txt"
REHEARSE_CAPTION = "REHEARSAL. / PLAY THE LESSON / LEVEL WITH THE / PAD."
REHEARSE = 0x10CFFE                              # spare RAM (past KEPT): ASKED (by the Lua), REHEARSING
LEVEL_ON = 0x10CFFF                              # STARTED once the lesson level has started (this how-to-play)
ASKED, REHEARSING, STARTED = 0x5A, 0xA5, 0xC3    # (values a save from before - this RAM was KEPT's - won't hold)
# The how-to-play is the lesson level (the user's, 2026-11-30: take 7, on their reworked well and pieces -
# art/how_to_play/lesson_take7.inp, its presses in lesson_script.txt; the earlier takes kept): it starts as the
# how-to-play does (P1 on it straight away) and runs LEVEL_END frames (the balloon escapes at 2100, then ~2.5 s);
# the captions change at CUES (P1's frame count +0xEA - lined up with the take: the first moves, the rotations (A
# at 460, B at 534), C at 869 and 1222, Up at 1572, D at 1822, the balloon rising from ~2018 and out at 2100). It
# replaces the original's two demos (the first never shows, the second's step is skipped: P2 jumps to the last).
LESSON_SCRIPT = "art/how_to_play/lesson_script.txt"
LEVEL_END = 2254                                 # (the balloon escapes at 2100; then ~2.5 s - the user)
CUES = [
    (1, "CONTROL THE / FALLING BLOCKS TO / CLEAR AWAY ROWS. / / A AND B ROTATE / THE BLOCK."),
    (815, "C HOLDS A BLOCK / FOR LATER. / / PRESS C AGAIN TO / SWAP IT BACK IN."),
    (1495, "PUSH UP TO DROP A / BLOCK STRAIGHT / DOWN!"),
    (1760, "IN A PINCH, PRESS / D FOR THE / LIGHTNING BALL! / WATCH ITS METER."),
    (1990, "WHEN THE BALLOON / REACHES THE TOP, / YOU CLEAR THE / STAGE."),
]
WELL_LEA = 0x7AAE                                # lea 0xB29A,a0 (the demo's starting well, by mode)
PIECES_LEA = 0x2CCC                              # lea 0xB25A,a0 (the demo's pieces, by mode)
SCRIPT_RUN = 0x7AD0                              # addq.w #1,234(fp) ; moveq #0,d0 (the demo's script, each frame)
SCRIPT_END = 0x7B2E                              # (its end: the presses set)
WELLS, PIECE_LISTS = 0xB29A, 0xB25A
SKIP_TEST = 0x6D5C                               # btst #4,d0 ; beq.w 0x6D6E (A skips the how-to-play - not while
SKIP_GO, SKIP_NOT = 0x6D64, 0x6D6E               # rehearsing: there A rotates)
P2_STEP, P2_TIMER = 0x100A0A, 0x1009FE
SCRIPT_LEA = 0x7AEE                              # lea 0x7B3A,a0 (the demo's press scripts, by mode)
P1_AREA = 0x100600
P1_CLEAR = 0x269E                                # (fp = a player's area: cleared)
P1_METER = 0x100904                              # the L-BALL's meter (patch 260's P1_METER)
P1_SECOND = 0x10064E                             # (the original's second step sets it to 0x1200 - the level too)


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    slots = sum(b - a for a, b in RANGES)
    assert KEPT + 2 * slots <= 0x10D000

    # patch 110's how-to-play set-aside: PLUS kept on; its layout on in top mode 1 too
    aside = bytes.fromhex("42390010C036" "13FC00010010C03A")
    at = rom.data.find(aside, 0x30600)
    assert at > 0 and rom.data.find(aside, at + 2) < 0, "patch 110's set-aside"
    rom.write(at, bytes.fromhex("4E714E714E71"), expect=aside[:6], why="1P Plus how-to-play: PLUS kept on (110's set-aside)")
    top2 = bytes.fromhex("0C39000200100546")
    at = rom.data.find(top2, 0x30600)
    assert at > 0 and rom.data.find(top2, at + 2) < 0, "patch 110's top-mode test"
    rom.write(at + 2, bytes.fromhex("0001"), expect=bytes.fromhex("0002"), why="1P Plus layout: the how-to-play too (110)")

    # the side panels' patches: their "1P Plus?" test reads PANELS
    tst_plus = bytes.fromhex("4A39") + PLUS.to_bytes(4, "big")
    for why in PANEL_HOOKS:
        hits = [int(l.split()[0], 16) for l in rom.log if l.endswith("of new code  " + why)]
        assert len(hits) == 1, why
        at = rom.data.find(tst_plus, hits[0], hits[0] + 16)
        assert at > 0, why
        rom.write(at, bytes.fromhex("4A39") + PANELS.to_bytes(4, "big"), expect=tst_plus,
                  why="1P Plus how-to-play: no side panels (%s)" % why)
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    flag = rom.place_code(f"""
    jsr 0x{prev:X}
    clr.b 0x{PANELS:X}
    tst.b 0x{PLUS:X}
    beq.s 9f
    cmp.b #1,0x{TOP_MODE:X}
    beq.s 9f
    move.b #1,0x{PANELS:X}
9:  rts
""", why="1P Plus how-to-play: the side panels' flag")
    rom.write(FRAME_WORK, jsr(flag), expect=jsr(prev), why="the frame's game work: the side panels' flag (how-to-play)")

    # the fix layer: 110's remap, its how-to-play columns
    fix = bytes.fromhex("0C407000" "6536" "0C407500")
    fixmap = rom.data.find(fix, 0x30600)
    assert fixmap > 0 and rom.data.find(fix, fixmap + 2) < 0, "patch 110's fixmap"
    newfix = rom.place_code(f"""
    cmp.w #0x7000,%d0
    blo.s 9f
    cmp.b #1,0x{TOP_MODE:X}
    beq.s 1f
    jmp 0x{fixmap + 6:X}               | (110's, on from its next test)
1:  cmp.w #0x7500,%d0
    bhs.s 9f
    move.w %d1,-(%sp)
    move.w %d0,%d1
    sub.w #0x7000,%d1
    lsr.w #5,%d1                       | the column
    beq.s 8f
    cmp.w #15,%d1
    bhi.s 2f
    add.w #0x{(88 - SHIFT) // 8 * 32:X},%d0      | the well's
    bra.s 8f
2:  cmp.w #38,%d1
    bhi.s 8f
    or.w #31,%d0                       | the panel's, P2's: row 31, off screen
8:  move.w (%sp)+,%d1
9:  rts
""", why="1P Plus how-to-play: the fix layer's columns")
    rom.write(fixmap, bytes.fromhex("4EF9") + newfix.to_bytes(4, "big"), expect=fix[:6],
              why="patch 110's fixmap: the how-to-play's columns")

    # the shared code (a4 = 0x3C0000; all from the vblank)
    slot = "".join(f"""
    cmp.w #0x{a:X},%d3
    blo.s 6{i}f
    cmp.w #0x{b:X},%d3
    bhs.s 6{i}f
    move.w %d3,%d2
    sub.w #0x{a - sum(bb - aa for aa, bb in RANGES[:i]):X},%d2
    bra.s 69f
6{i}:""" for i, (a, b) in enumerate(RANGES)) + "\n    moveq #-1,%d2\n69:"
    shared = rom.place_code(f"""
on: tst.b 0x{SYSTEM_MODE:X}            | Z clear in the 1P Plus how-to-play
    bne.s 1f
    tst.b 0x{PLUS:X}
    beq.s 9f
    cmp.b #1,0x{TOP_MODE:X}
    bne.s 1f
    move.b #1,0x{MOVED:X}
    rts                                | (Z clear: the move.b's 1)
1:  moveq #0,%d0                       | (Z set)
9:  rts

where:                                 | d1 = an x word (unmarked), d3 = its sprite -> d1 = where it goes (marked)
    move.w %d2,-(%sp)
    move.w %d1,%d2
    lsr.w #7,%d2
    sub.w #{SHIFT},%d2
    and.w #511,%d2
""" + "".join(f"""    cmp.w #0x{a:X},%d3
    blo.s 1{i}f
    cmp.w #0x{b:X},%d3
    blo.s 2f
1{i}:
""" for i, (a, b) in enumerate(NEVER_PARKED)) + f"""    cmp.w #{KEEP[0]},%d2
    blo.s 3f
    cmp.w #{KEEP[1]},%d2
    bhs.s 3f
2:  lsl.w #7,%d2
    or.w #1,%d2
    move.w %d2,%d1
    move.w (%sp)+,%d2
    rts
3:""" + slot + f"""
    tst.w %d2                          | parked: its x kept
    bmi.s 4f
    add.w %d2,%d2
    move.l %a0,-(%sp)
    lea 0x{KEPT:X},%a0
    or.w #1,%d1
    move.w %d1,(%a0,%d2.w)
    move.l (%sp)+,%a0
4:  move.w #0x{PARKED:X},%d1
    move.w (%sp)+,%d2
    rts

one:                                   | d3 = a sprite: its x moved if not yet
    move.w %d3,%d0
    add.w #0x8400,%d0
    move.w %d0,(%a4)
    nop
    nop
    move.w 2(%a4),%d1
    btst #0,%d1
    bne.s 9f
    bsr.w where
    move.w %d0,(%a4)
    move.w %d1,2(%a4)
9:  rts

some:                                  | a1 = ranges (first, end), -1 after
1:  move.w (%a1)+,%d3
    bmi.s 9f
2:  bsr.w one
    addq.w #1,%d3
    cmp.w (%a1),%d3
    blo.s 2b
    addq.l #2,%a1
    bra.s 1b
9:  rts

back:                                  | after the how-to-play: everything back
    tst.b 0x{MOVED:X}
    beq.w 9f
    clr.b 0x{MOVED:X}
    clr.b 0x{QUEUE_READY:X}           | (patch 250's queue: filled again at the floor's start)
    moveq #1,%d3
1:  move.w %d3,%d0
    add.w #0x8400,%d0
    move.w %d0,(%a4)
    nop
    nop
    move.w 2(%a4),%d1
    btst #0,%d1
    beq.w 5f
    cmp.w #0x{PARKED:X},%d1
    bne.s 3f
""" + slot + f"""
    tst.w %d2
    bmi.s 5f
    add.w %d2,%d2
    lea 0x{KEPT:X},%a0
    move.w (%a0,%d2.w),%d1
    beq.s 5f
    and.w #0xFF80,%d1
    move.w %d0,(%a4)
    move.w %d1,2(%a4)
    move.w %d3,%d0                     | (and hidden: whatever shows it again places it again)
    add.w #0x8200,%d0
    move.w %d0,(%a4)
    clr.w 2(%a4)
    bra.s 5f
3:  add.w #{SHIFT << 7},%d1
    and.w #0xFF80,%d1
    move.w %d0,(%a4)
    move.w %d1,2(%a4)
5:  addq.w #1,%d3
    cmp.w #381,%d3
    blo.w 1b
    lea 0x{KEPT:X},%a0                 | (the kept x's cleared)
    move.w #{slots - 1},%d0
6:  clr.w (%a0)+
    dbf %d0,6b
9:  rts

well_written: .word {", ".join("0x%X, 0x%X" % r for r in WELL_WRITTEN)}, -1
last_pass: .word {", ".join("0x%X, 0x%X" % r for r in PASS)}, -1
""", why="1P Plus how-to-play: the sprites moved left (shared)")
    code_on, code_where, code_one, code_some, code_back, ww, lp = find_labels(rom, shared)

    # the set-up list: its entries moved before it's run; then the well's sprites the list hooks wrote
    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
    movem.l %d0-%d3/%a0-%a1/%a4,-(%sp)
    jsr 0x{code_on:X}
    beq.s 9f
    lea 0x3C0000,%a4
    lea 0x{SETUP_LIST:X},%a0
    move.w (%a0)+,%d0
    beq.s 5f
1:  cmp.w #0x{WALL_KEY:X},(%a0)            | the brick wall behind the well: full height, as on a floor
    bne.s 3f
    cmp.w #0x{WALL_SHORT:X},8(%a0)
    bne.s 3f
    move.w #0x{WALL_FULL:X},8(%a0)
3:  move.w 6(%a0),%d1
    btst #0,%d1
    bne.s 2f
    move.w (%a0),%d3
    addq.w #1,%d3
    move.l %d0,-(%sp)
    jsr 0x{code_where:X}
    move.l (%sp)+,%d0
    move.w %d1,6(%a0)
2:  lea 10(%a0),%a0
    sub.w #10,%d0
    bhi.s 1b
5:  lea 0x{ww:X},%a1
    jsr 0x{code_some:X}
9:  movem.l (%sp)+,%d0-%d3/%a0-%a1/%a4
    rts
""", why="1P Plus how-to-play: the set-up list's entries moved")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="set-up list: the 1P Plus how-to-play's sprites")

    # patch 130's lower half: its x written moved (in the 1P Plus how-to-play)
    at = rom.data.find(HALF_X_WRITE, 0x30600)
    assert at > 0 and rom.data.find(HALF_X_WRITE, at + 2) < 0, "patch 130's lower half's x"
    half = rom.place_code(f"""
    move.l %d0,-(%sp)
    jsr 0x{code_on:X}
    movem.l (%sp)+,%d0
    bne.s 1f
    move.w #0x3200,2(%a4)
    rts
1:  move.w #0x{((100 - SHIFT) << 7) | 1:X},2(%a4)
    rts
""", why="1P Plus how-to-play: patch 130's lower half written moved")
    rom.write(at + 4, jsr(half), expect=HALF_X_WRITE[4:], why="patch 130's lower half's x: moved (1P Plus how-to-play)")

    # the object runner's x: moved as it's written
    assert rom.u16(RUNNER_X) == 0x4EB9
    prev_x = rom.u32(RUNNER_X + 2)
    runx = rom.place_code(f"""
    jsr 0x{prev_x:X}
    movem.l %d0-%d3/%a0,-(%sp)
    jsr 0x{code_on:X}
    beq.s 9f
    move.w (%a5),%d3
    addq.w #1,%d3
    jsr 0x{code_one:X}
9:  movem.l (%sp)+,%d0-%d3/%a0
    rts
""", why="1P Plus how-to-play: objects' x moved")
    rom.write(RUNNER_X, jsr(runx), expect=jsr(prev_x), why="object x: the 1P Plus how-to-play")

    step2(rom, code_on)

    # the vblank's end: the last pass (or, after the how-to-play, everything back)
    end = rom.place_code(f"""
    clr.w 0x100304
    movem.l %d0-%d3/%a0-%a1,-(%sp)
    jsr 0x{code_on:X}
    beq.s 5f
    lea 0x{lp:X},%a1
    jsr 0x{code_some:X}
    bra.s 9f
5:  tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    jsr 0x{code_back:X}
9:  movem.l (%sp)+,%d0-%d3/%a0-%a1
    rts
""", why="1P Plus how-to-play: the sprites moved left (the vblank's end)")
    rom.write(VBLANK_END, jsr(end), expect=bytes.fromhex("427900100304"),
              why="vblank: the 1P Plus how-to-play's sprites moved left")


def find_labels(rom, shared):
    """The shared block's entry points, found by their first instructions (place_code gives the block's start)."""
    def find(pattern, start):
        at = rom.data.find(bytes.fromhex(pattern), start)
        assert at >= 0, pattern
        return at
    on = shared
    where = find("3F02" "3401" "EE4A", shared)               # move.w d2,-(sp) ; move.w d1,d2 ; lsr.w #7,d2
    one = find("3003" "06408400", shared)                    # move.w d3,d0 ; add.w #0x8400,d0
    some = find("36196B", shared)                            # move.w (a1)+,d3 ; bmi.s
    back = find("4A39" + MOVED.to_bytes(4, "big").hex() + "6700", shared)
    ww = find("".join("%04X%04X" % r for r in WELL_WRITTEN) + "FFFF", shared)
    lp = find("".join("%04X%04X" % r for r in PASS) + "FFFF", shared)
    return on, where, one, some, back, ww, lp


def step2(rom, code_on):
    """The right side: the boxes, the captions' place, the stick / buttons / kid."""
    from png_tiles import rgb_to_neo
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    scripts_sel = step3(rom, code_on)
    st = lambda f: (f << 7) & 0xFFFF

    # the boxes' fix tiles: (top, bottom, left, right) sides as 2 px lines, colour 1 outside, 2 inside
    def box_tile(top, bottom, left, right):
        px = [[0] * 8 for _ in range(8)]
        for y in range(8):
            for x in range(8):
                if (top and y == 0) or (bottom and y == 7) or (left and x == 0) or (right and x == 7):
                    px[y][x] = 1
                elif (top and y == 1) or (bottom and y == 6) or (left and x == 1) or (right and x == 6):
                    px[y][x] = 2
        return rom.add_fix_tile(px, why="1P Plus how-to-play: the boxes' line", share=True)
    cells = []
    for c0, r0, c1, r1 in (BOXES if BOX_LINES else []):
        for c in range(c0, c1 + 1):
            for r in range(r0, r1 + 1):
                sides = (r == r0, r == r1, c == c0, c == c1)
                if any(sides):
                    cells.append((0x7000 + 32 * c + r, BOX_PALETTE << 12 | box_tile(*sides)))
    # patch 100's HOLD label (fix row 3, columns 29-32: written at a floor's start) - in the top box here; cleared
    # each frame (the user, 2026-11-30)
    cells += [(0x7000 + 32 * c + 3, 0x0420) for c in range(29, 33)]
    clear_lo = 0x7000 + 32 * BOXES[0][0]
    black = rom.add_sprite_tile([[3] * 16 for _ in range(16)], why="1P Plus how-to-play: the right side's backdrop")
    black_attr = BOX_PALETTE << 8 | (black >> 16 & 15) << 4
    black &= 0xFFFF
    colours = [rgb_to_neo(c) for c in BOX_COLOURS]
    pal_at = 0x400000 + BOX_PALETTE * 32 + 2

    # the sprites' frames, from the game's objects (0x44F2: type -> speed, tiles a frame, frames of (tile, attr))
    def frames(kind, n):
        a = rom.u32(0x44F2 + 4 * kind)
        assert rom.u16(a + 2) == n
        return [[(rom.u16(a + 4 + 4 * (n * k + i)), rom.u16(a + 6 + 4 * (n * k + i))) for i in range(n)]
                for k in range(12 if kind == 15 else 6 if kind in (16, 18) else 4 if kind == 14 else 2)]
    stick = frames(14, 6)
    arrows = frames(15, 1)                       # 0-2 none, 3-5 down, 6-8 left, 9-11 right (3 colours)
    boy, girl = frames(16, 4), frames(18, 4)
    a_btn, b_btn = frames(17, 1), frames(19, 1)
    # C and D: B with its letter redrawn (colour 1 on the button's red, 9)
    made = {}
    letters = {"C": [".11111.", "11.....", "11.....", "11.....", ".11111."],
               "D": ["11111..", "11..11.", "11..11.", "11..11.", "11111.."]}
    def lettered(tile, attr, ch, top):
        px = [list(r) for r in rom.sprite_tile(tile | (attr >> 4 & 15) << 16)]
        for y in range(16):
            for x in range(16):
                if px[y][x] == 1:
                    px[y][x] = 9
        for y, row in enumerate(letters[ch]):
            for x, v in enumerate(row):
                if v == "1":
                    px[top + y][4 + x] = 1
        t = rom.add_sprite_tile(px, why="1P Plus how-to-play: the %s button" % ch, share=True)
        made[t] = px
        return t & 0xFFFF, (attr & 0xFF0F) | (t >> 16 & 15) << 4
    buttons = [a_btn, b_btn] + [[[lettered(*b_btn[k][0], ch, 4 + k)] for k in range(2)] for ch in "CD"]
    stick = stick + [list(stick[0])]                   # up: (the game's has no up lean) the centre
    arrows = arrows + [[(t, a ^ 2) for t, a in f] for f in arrows[3:6]]   # up: (the game's) the down, flipped
    stick, arrows, buttons, boy, girl, art_pals = controls_art(rom, made, stick, arrows, buttons, boy, girl)
    art_pals.append((LETTER_PALETTE, [0, 0, 0] + [rgb_to_neo(c) for cs in LETTER_COLOURS for c in cs]))

    words = lambda fr: ", ".join("0x%04X, 0x%04X" % ta for ta in fr)
    data = "    .even\n"
    data += "stick_f: " + "".join(f"    .word {words(f)}\n" for f in stick)
    data += "arrow_f: " + "".join(f"    .word {words(f)}\n" for f in arrows)
    data += "button_f: " + "".join(f"    .word {words(f)}\n" for b in buttons for f in b)
    data += "kid_f: " + "".join(f"    .word {words(k[i])}\n" for k in (boy, girl) for i in (3, 4, 5, 0, 1, 2))
    data += kid_moves(root_entries())
    tab = []
    for t in range(POP[0][0] + 1):
        _, fr, wh, dy = next(e for e in reversed(POP) if e[0] >= t)
        if fr == 2:
            dy = round(POP[-1][3] * t / POP[-1][0])
        tab.append((fr, wh, dy))
    data += "pop_tab: " + "".join("    .word %d, %d, %d\n" % e for e in tab)
    data += "spots: " + "".join(f"    .word {x - 8}, {y + KID_DY}\n" for x, y in BUTTONS_AT)
    data += "arc: .word " + ", ".join(str(round(HOP_HEIGHT * 4 * (t / HOP) * (1 - t / HOP))) for t in range(HOP + 1)) + "\n"
    old_c, old_r = (CAPTION_OLD - 0x7000) // 32, (CAPTION_OLD - 0x7000) % 32
    stale = [0x7000 + 32 * c + r for c in range(old_c, old_c + 12) for r in range(old_r, old_r + 12)
             if not (CAPTION_AT[0] <= c < CAPTION_AT[0] + 12 and CAPTION_AT[1] <= r < CAPTION_AT[1] + 12)]
    data += "stale: .word " + ", ".join("0x%X" % a for a in stale) + ", 0\n"
    data += "art_pals: " + "".join("    .long 0x%X\n    .word %s\n" % (0x400000 + 32 * n + 2, ", ".join("0x%X" % w for w in ws))
                                   for n, ws in art_pals) + "    .long 0\n"
    data += "cells: " + "".join(f"    .word 0x{a:X}, 0x{v:X}\n" for a, v in cells) + "    .word 0\n"

    held = lambda b: b      # (all from the vblank: no interrupts to hold off)
    put = lambda addr, val: f"    move.w {addr},(%a4)\n    move.w {val},2(%a4)\n"
    sx, sy = STICK_AT
    code = rom.place_code(f"""
    move.w #1,4(%a4)
    movem.l %d0-%d7/%a0-%a3,-(%sp)
    jsr 0x{code_on:X}
    beq.w 80f
    tst.b 0x{DRAWN:X}                           | the first frame: the old captions' place cleared (a save made
    bne.s 91f                                   | before this patch has them there)
    lea stale(%pc),%a0
90: move.w (%a0)+,%d0
    beq.s 91f
    move.w %d0,(%a4)
    move.w #0x0420,2(%a4)
    bra.s 90b
91: move.b #1,0x{DRAWN:X}
    move.w #{BACKDROP_W - 1},%d1                | the backdrop's tiles (each frame: a save's RAM may say "drawn")
    move.w #0x{BACKDROP * 64:X},%d0
92: move.w %d0,(%a4)
    move.w #{BACKDROP_ROWS - 1},%d2
93: move.w #0x{black:X},2(%a4)
    move.w #0x{black_attr:X},2(%a4)
    dbf %d2,93b
    add.w #64,%d0
    dbf %d1,92b
    move.w #0x{0x8000 + BACKDROP:X},(%a4)       | the backdrop's place (each frame)
    move.w #{BACKDROP_W - 1},%d1
94: move.w #0x0FFF,2(%a4)
    dbf %d1,94b
    move.w #0x{0x8200 + BACKDROP:X},(%a4)
    move.w #0x{((496 - BACKDROP_AT[1]) << 7 | BACKDROP_ROWS) & 0xFFFF:X},2(%a4)
    move.w #{BACKDROP_W - 2},%d1
95: move.w #0x40,2(%a4)
    dbf %d1,95b
    move.w #0,2(%a4)                            | (the sprite after it: its own)
    move.w #0x{0x8400 + BACKDROP:X},(%a4)
    move.w #0x{(BACKDROP_AT[0] << 7) | 1:X},2(%a4)
    cmp.w #0x{colours[0]:X},0x{pal_at:X}            | the boxes' colours
    beq.s 1f
    move.w #0x{colours[0]:X},0x{pal_at:X}
    move.w #0x{colours[1]:X},0x{pal_at + 2:X}
1:  lea art_pals(%pc),%a0                       | the pictures' colours
4:  move.l (%a0)+,%d0
    beq.s 1f
    move.l %d0,%a1
    moveq #14,%d1
5:  move.w (%a0)+,(%a1)+
    dbf %d1,5b
    bra.s 4b
1:  lea cells(%pc),%a0                          | the boxes
2:  move.w (%a0)+,%d0
    beq.s 3f
    move.w %d0,(%a4)
    move.w (%a0)+,2(%a4)
    bra.s 2b
3:  moveq #0,%d0                                | the script
    move.b 0x{P1_MODE:X},%d0
    subq.w #3,%d0
    cmp.w #1,%d0
    bhi.w 70f
    move.w %d0,-(%sp)                           | (0: the boy, 1: the girl)
    lsl.w #2,%d0
    jsr 0x{scripts_sel:X}
    move.l 8(%a0,%d0.w),%a0
    move.w 0x{P1_FRAME:X},%d7
    moveq #-1,%d1                               | d1/d2: the last press (frame, button) up to now
    moveq #0,%d2
    moveq #-1,%d3                               | d3/d4: the next press after now
    moveq #0,%d4
    moveq #-1,%d5                               | d5/d6: the last direction (frame, bits: 1 up 2 down 4 left 8 right)
    moveq #0,%d6
    sub.w #8,%sp                                | each button's last press frame
    move.l #-1,(%sp)
    move.l #-1,4(%sp)
10: move.w (%a0)+,%d0                           | each entry
    beq.w 20f
    moveq #0,%d0
    move.b (%a0)+,%d0                           | directions held
    lsl.w #8,%d0
    move.b (%a0)+,%d0                           | pressed (buttons, directions)
    cmp.w -4(%a0),%d7
    blo.s 15f
    move.w %d0,%a1                              | up to now
    and.w #0x0F0F,%d0
    beq.s 11f
    move.w -4(%a0),%d5
    move.w %d0,%d6
    lsr.w #8,%d6
    or.b %d0,%d6
11: move.w %a1,%d0
    bsr.w which
    bmi.s 10b
    move.w -4(%a0),%d1
    move.w %d0,%d2
    add.w %d0,%d0
    move.w %d1,(%sp,%d0.w)
    bra.s 10b
15: tst.w %d3                                   | after now: the next press
    bpl.s 10b
    bsr.w which
    bmi.s 10b
    move.w -4(%a0),%d3
    move.w %d0,%d4
    bra.s 10b
20: moveq #0,%d4                                | the kids: the boy (A's), then the girl (B's)
    lea kid_boy(%pc),%a0
    cmp.b #{REHEARSING},0x{REHEARSE:X}
    bne.s 21f
    lea kid_still(%pc),%a0                      | (a rehearsal: on their own buttons)
21: bsr.w kid_draw
    moveq #1,%d4
    lea kid_girl(%pc),%a0
    cmp.b #{REHEARSING},0x{REHEARSE:X}
    bne.s 22f
    lea kid_still(%pc),%a0
22: bsr.w kid_draw
""" + put(f"#0x{0x8200 + SPRITE + 11:X}", "#0") + f"""
    moveq #0,%d2                                | the buttons
30: move.w %d2,%d0
    add.w %d0,%d0
    move.w (%sp,%d0.w),%d1                      | its last press
    moveq #0,%d0
    tst.w %d1
    bmi.s 31f
    neg.w %d1
    add.w %d7,%d1
    cmp.w #{PRESS_SHOW},%d1
    bhs.s 31f
    moveq #1,%d0
31: move.w %d0,%d4                              | (pressed: dips)
    lsl.w #2,%d0
    move.w %d2,%d1
    lsl.w #3,%d1
    add.w %d1,%d0
    lea button_f(%pc),%a1
    add.w %d0,%a1
    move.w %d2,%d0
    add.w #0x{SPRITE + 3:X},%d0
    lsl.w #6,%d0
    move.w %d0,(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    lea buttons_at(%pc),%a1
    move.w %d2,%d0
    lsl.w #2,%d0
    move.w (%a1,%d0.w),%d1
    lsl.w #7,%d1
    move.w 2(%a1,%d0.w),%d3
    tst.w %d4
    beq.s 39f
    addq.w #{BUTTON_SINK},%d3
39: neg.w %d3
    add.w #496,%d3
    lsl.w #7,%d3
    or.w #1,%d3
    move.w %d2,%d0
    add.w #0x{0x8000 + SPRITE + 3:X},%d0
    move.w %d0,(%a4)
    move.w #0x0FFF,2(%a4)
    add.w #0x200,%d0
    move.w %d0,(%a4)
    move.w %d3,2(%a4)
    add.w #0x200,%d0
    move.w %d0,(%a4)
    move.w %d1,2(%a4)
    addq.w #1,%d2
    cmp.w #4,%d2
    blo.w 30b
    lea 10(%sp),%sp                             | (the presses, the kid word)
    moveq #0,%d0                                | the stick: leaning for a while after a direction
    moveq #0,%d1                                | (d1: the arrow's frame, 0 none; d2: its offset)
    tst.w %d5
    bmi.s 45f
    move.w %d7,%d2
    sub.w %d5,%d2
    cmp.w #{LEAN_SHOW},%d2
    bhs.s 45f
    move.w %d7,%d1                              | the arrow's colour: 3 in turn, 4 frames each
    lsr.w #2,%d1
    and.l #0xFFFF,%d1
    divu #3,%d1
    swap %d1
    btst #1,%d6
    beq.s 41f
    moveq #1,%d0                                | down
    addq.w #3,%d1
    lea arrow_down(%pc),%a3
    bra.s 45f
41: btst #2,%d6
    beq.s 42f
    moveq #2,%d0                                | left
    addq.w #6,%d1
    lea arrow_left(%pc),%a3
    bra.s 45f
42: btst #3,%d6
    beq.s 43f
    moveq #3,%d0                                | right
    add.w #9,%d1
    lea arrow_right(%pc),%a3
    bra.s 45f
43: btst #0,%d6
    beq.s 44f
    moveq #4,%d0                                | up
    add.w #12,%d1
    lea arrow_up(%pc),%a3
    bra.s 45f
44: moveq #0,%d1
45: mulu #24,%d0                                | the stick's frame
    lea stick_f(%pc),%a1
    add.w %d0,%a1
""" + put(f"#0x{SPRITE * 64:X}", "(%a1)+") + f"""
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
""" + put(f"#0x{(SPRITE + 1) * 64:X}", "(%a1)+") + f"""
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
""" + put(f"#0x{0x8000 + SPRITE:X}", "#0x0FFF") + f"""
    move.w #0x0FFF,2(%a4)
""" + put(f"#0x{0x8200 + SPRITE:X}", f"#0x{st(496 - sy) | 3:X}") + f"""
    move.w #0x40,2(%a4)
""" + put(f"#0x{0x8400 + SPRITE:X}", f"#0x{st(sx):X}") + f"""
    move.w %d1,%d0                              | the arrow
    and.w #0xFF,%d0
    bne.s 46f
""" + put(f"#0x{0x8200 + SPRITE + 2:X}", "#0") + f"""
    bra.s 70f
46: lsl.w #2,%d0
    lea arrow_f(%pc),%a1
    move.w (%a1,%d0.w),%d2
    move.w 2(%a1,%d0.w),%d3
    btst #8,%d1
    beq.s 47f
    eor.w #2,%d3                                | (flipped up and down)
47:""" + put(f"#0x{(SPRITE + 2) * 64:X}", "%d2") + f"""
    move.w %d3,2(%a4)
""" + put(f"#0x{0x8000 + SPRITE + 2:X}", "#0x0FFF") + f"""
    move.w (%a3)+,%d0
    lsl.w #7,%d0
""" + put(f"#0x{0x8400 + SPRITE + 2:X}", "%d0") + f"""
    move.w (%a3)+,%d0
    neg.w %d0
    add.w #496,%d0
    lsl.w #7,%d0
    or.w #1,%d0
""" + put(f"#0x{0x8200 + SPRITE + 2:X}", "%d0") + f"""
70: movem.l (%sp)+,%d0-%d7/%a0-%a3
    rts
80: tst.b 0x{DRAWN:X}                           | after the how-to-play: put away (sprites hidden, boxes cleared)
    beq.s 70b
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 70b
    clr.b 0x{DRAWN:X}
    lea art_pals(%pc),%a0                       | the pictures' colours: empty again
84: move.l (%a0)+,%d0
    beq.s 86f
    move.l %d0,%a1
    moveq #14,%d1
85: clr.w (%a1)+
    addq.l #2,%a0
    dbf %d1,85b
    bra.s 84b
86: moveq #11,%d1
    move.w #0x{0x8200 + SPRITE:X},%d0
81: move.w %d0,(%a4)
    clr.w 2(%a4)
    addq.w #1,%d0
    dbf %d1,81b
    move.w #0x{0x8200 + BACKDROP:X},(%a4)       | (the backdrop too)
    move.w #{BACKDROP_W - 1},%d1
83: clr.w 2(%a4)
    dbf %d1,83b
    move.w #0x{clear_lo:X},%d0
    move.w #{(BOXES[0][2] - BOXES[0][0] + 1) * 32 - 1},%d1
82: move.w %d0,(%a4)
    move.w #0x0420,2(%a4)
    addq.w #1,%d0
    dbf %d1,82b
    bra.s 70b

kid_draw:                                       | a0 = a kid's moves ((frame, button)..., -1), d4 = the kid (0 boy, 1 girl)
    movem.l %d5-%d6/%a0,-(%sp)
    move.w %d4,%d2                              | d2: where (their own button to start)
    moveq #-1,%d1                               | d1: their last press
    moveq #-1,%d3                               | d3 / d5: their next (frame, button)
    moveq #0,%d5
1:  move.w (%a0)+,%d0
    bmi.s 3f
    move.w (%a0)+,%d6
    cmp.w %d0,%d7
    blo.s 2f
    move.w %d0,%d1
    move.w %d6,%d2
    bra.s 1b
2:  move.w %d0,%d3
    move.w %d6,%d5
3:  and.w #3,%d2
    lea spots(%pc),%a1
    move.w %d2,%d0
    lsl.w #2,%d0
    move.w (%a1,%d0.w),%a2                      | x
    move.w 2(%a1,%d0.w),%a3                     | y
    moveq #1,%d0                                | frame: 1 stood
    tst.w %d1
    bmi.s 4f
    move.w %d7,%d6
    sub.w %d1,%d6
    cmp.w #{PRESS_SHOW},%d6
    bhs.s 4f
    moveq #0,%d0                                | 0 pressing (and dipped with the button)
    addq.w #{BUTTON_SINK},%a3
4:  tst.w %d3                                   | hopping (or popping) to the next?
    bmi.w 5f
    move.w %d3,%d1
    sub.w %d7,%d1
    btst #8,%d5
    beq.s 41f
    cmp.w #{POP[0][0]},%d1                      | a pop
    bhi.s 5f
    mulu #6,%d1
    lea pop_tab(%pc),%a0
    add.w %d1,%a0
    tst.w 2(%a0)
    beq.s 42f
    move.w %d5,%d0                              | (at the new button)
    and.w #3,%d0
    lsl.w #2,%d0
    move.w (%a1,%d0.w),%a2
    move.w 2(%a1,%d0.w),%a3
42: add.w 4(%a0),%a3
    move.w (%a0),%d0
    bpl.s 5f
    move.w #240,%a3                             | (hidden: below the picture)
    moveq #2,%d0
    bra.s 5f
41: and.w #3,%d5
    cmp.w #{HOP},%d1
    bhi.s 5f
    neg.w %d1
    add.w #{HOP},%d1                            | t: 0-HOP
    move.w %d5,%d0
    lsl.w #2,%d0
    move.w (%a1,%d0.w),%d0                      | x: from, + (to - from) t / HOP
    sub.w %a2,%d0
    muls %d1,%d0
    divs #{HOP},%d0
    add.w %d0,%a2
    lea arc(%pc),%a0
    add.w %d1,%d1
    sub.w (%a0,%d1.w),%a3
    moveq #2,%d0                                | frame: 2 in the air
5:  move.w %d4,%d1
    mulu #6,%d1
    add.w %d1,%d0
    mulu #16,%d0
    lea kid_f(%pc),%a1
    add.w %d0,%a1
    move.w %d4,%d6                              | the sprite: 0x097 / 0x099
    add.w %d6,%d6
    add.w #{SPRITE + 7},%d6
    move.w %d6,%d0
    lsl.w #6,%d0
    bsr.w two_by_two
    move.w %d6,%d0
    add.w #0x8000,%d0
    move.w %d0,(%a4)
    move.w #0x0FFF,2(%a4)
    move.w #0x0FFF,2(%a4)
    move.w %a3,%d1                              | its place
    neg.w %d1
    add.w #496,%d1
    lsl.w #7,%d1
    or.w #2,%d1
    add.w #0x200,%d0
    move.w %d0,(%a4)
    move.w %d1,2(%a4)
    move.w #0x40,2(%a4)
    move.w %a2,%d1
    lsl.w #7,%d1
    add.w #0x200,%d0
    move.w %d0,(%a4)
    move.w %d1,2(%a4)
    movem.l (%sp)+,%d5-%d6/%a0
    rts

which:                                          | d0 = (held << 8 | pressed) -> d0 = its button 0-3, else -1 (N)
    and.w #0xF0,%d0
    beq.s 9f
    btst #4,%d0
    beq.s 1f
    moveq #0,%d0
    rts
1:  btst #5,%d0
    beq.s 2f
    moveq #1,%d0
    rts
2:  btst #6,%d0
    beq.s 3f
    moveq #2,%d0
    rts
3:  moveq #3,%d0
    rts
9:  moveq #-1,%d0
    rts

two_by_two:                                     | d0 = the first sprite's tiles' address, a1 = 4 (tile, attr)
    move.w %d0,(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    add.w #64,%d0
    move.w %d0,(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    move.w (%a1)+,2(%a4)
    rts

arrow_down: .word {sx + ARROWS_AT["down"][0]}, {sy + ARROWS_AT["down"][1]}
arrow_left: .word {sx + ARROWS_AT["left"][0]}, {sy + ARROWS_AT["left"][1]}
arrow_right: .word {sx + ARROWS_AT["right"][0]}, {sy + ARROWS_AT["right"][1]}
arrow_up: .word {sx + ARROWS_AT["up"][0]}, {sy + ARROWS_AT["up"][1]}
buttons_at: """ + "".join(f"    .word {x}, {y}\n" for x, y in BUTTONS_AT) + data,
        why="1P Plus how-to-play: the right side (boxes, stick, buttons, kid)")
    rom.write(OBJECTS_DONE, jsr(code) , expect=bytes.fromhex("397C00010004"),
              why="vblank, after the objects: the 1P Plus how-to-play's right side")

    # the captions: in the bottom box
    cap = rom.place_code(f"""
    move.w (%a0)+,%d3
    move.w (%a0)+,0x100530
    cmp.w #0x{CAPTION_OLD:X},%d3
    bne.s 9f
    tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    tst.b 0x{PLUS:X}
    beq.s 9f
    cmp.b #1,0x{TOP_MODE:X}
    bne.s 9f
    move.w #0x{0x7000 + 32 * CAPTION_AT[0] + CAPTION_AT[1]:X},%d3
9:  rts
""", why="1P Plus how-to-play: the captions in the bottom box")
    rom.write(CAPTION_READ, jsr(cap) + bytes.fromhex("4E71"), expect=bytes.fromhex("361833D800100530"),
              why="captions: the 1P Plus how-to-play's place")

    # the ship's sound, quieter (SHIP_SOUND_COPY)
    rec = lambda c: ADPCM_A_TABLE + 11 * (c - 0xC0)
    rom.write_sound(rec(SHIP_SOUND_COPY), bytes.fromhex("89029702000000FFFF") + bytes([0xC0 | SHIP_SOUND_LEVEL, 0x0C]),
                    expect=bytes.fromhex("A503A703000000FFFFCF0C"),
                    why="1P Plus how-to-play: the ship's sound, quieter (a copy)")
    assert bytes(rom.sound[rec(SHIP_SOUND):rec(SHIP_SOUND) + 11]) == bytes.fromhex("89029702000000FFFFCC0C")
    snd = rom.place_code(f"""
    move.l %d0,-(%sp)
    cmp.b #0x{SHIP_SOUND:X},0x10054C
    bne.s 9f
    jsr 0x{code_on:X}
    beq.s 9f
    move.b #0x{SHIP_SOUND_COPY:X},0x10054C
9:  move.l (%sp)+,%d0
    moveq #0,%d1
    move.b 0x10054A,%d1
    rts
""", why="1P Plus how-to-play: the ship's sound, the quieter copy")
    rom.write(QUEUE_SOUND, jsr(snd) + bytes.fromhex("4E71"), expect=bytes.fromhex("7200123900100" "54A"),
              why="sound queue: the ship's sound quieter in the 1P Plus how-to-play")

    # patch 100's HOLD label: written again at each hold (in the frame - it showed until our clear in the vblank,
    # above the girl's hop; the user, 2026-11-30): in the 1P Plus how-to-play, written off screen (row 31)
    old = bytes.fromhex("317C00200004" "30BC73A3")         # move.w #32,4(a0) ; move.w #0x73A3,(a0)
    at = rom.data.find(old)
    assert at > 0 and rom.data.find(old, at + 1) < 0
    lab = rom.place_code(f"""
    move.w #32,4(%a0)
    move.w #0x73A3,(%a0)
    jsr 0x{code_on:X}
    beq.s 9f
    move.w #0x{0x7000 + 29 * 32 + 31:X},(%a0)
9:  rts
""", why="1P Plus how-to-play: patch 100's HOLD label off screen")
    rom.write(at, jsr(lab) + bytes.fromhex("4E714E71"), expect=old, why="HOLD label: not in the 1P Plus how-to-play")


def step3(rom, code_on):
    """The lesson level: its well, pieces, script and captions; rehearsals. Returns the scripts' table chooser."""
    import os
    import importlib.util
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    glyph = {" ": 0x420, ",": 0xA90, ".": 0xA91, "?": 0xA92, "!": 0xA93, "'": 0xC0B}
    glyph.update({chr(65 + i): 0xA56 + i for i in range(10)})
    glyph.update({chr(75 + i): 0xA70 + i for i in range(16)})
    glyph.update({str(i): 0xA94 + i for i in range(10)})
    # the buttons' letters in their colours (LETTER_PALETTE's 4-15): copies of the font's (8 x 16: a letter's top tile,
    # its bottom 0x10 after - so each copy needs a free pair of slots 0x10 apart)
    cb = rom.FIX_COLUMN_BYTE
    for i, ch in enumerate("abcd"):
        n = next(n for n in rom.free_fix_tiles if n + 0x10 in rom.free_fix_tiles)
        remap = {0: 0, 4: 4 + 3 * i, 3: 5 + 3 * i, 2: 6 + 3 * i}
        for half in (0, 0x10):
            t = (glyph[ch.upper()] + half) * 32
            px = [[remap.get((rom.fix[t + cb[x] + y] >> (0 if x % 2 == 0 else 4)) & 15, 4 + 3 * i) for x in range(8)]
                  for y in range(8)]
            rom.free_fix_tiles.remove(n + half)
            rom.put_fix_tile(n + half, px, why="1P Plus how-to-play: the button letter " + ch.upper())
        glyph[ch] = LETTER_PALETTE << 12 | n
    at = 0x7000 + 32 * CAPTION_AT[0] + CAPTION_AT[1]

    def caption(text, below=0):
        rows = [r.strip() for r in text.split("/")]
        n = CAPTION_ROWS - below                 # (blank rows after the text: clear whatever was there)
        assert len(rows) <= n, text
        for r in rows:
            assert len(r) <= CAPTION_WIDTH and all(c in glyph for c in r), r
        ws = [at + below, CAPTION_WIDTH - 1, n - 1] + [glyph[c] for r in rows + [""] * (n - len(rows))
                                                     for c in r.ljust(CAPTION_WIDTH)]
        return "    .word " + ", ".join("0x%X" % w for w in ws) + "\n"
    script = lambda es: "    .word " + ", ".join("%d, 0x%02X%02X" % e for e in es) + ", 0, 0\n"

    # the level: the user's well and pieces, the take's presses
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    spec = importlib.util.spec_from_file_location("lesson_level", os.path.join(root, "tools", "lesson_level.py"))
    ll = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ll)
    well_png = os.path.join(root, LESSON_WELL)
    grid = ll.read(well_png if os.path.exists(well_png) else os.path.join(root, LESSON_WELL_FALLBACK))
    names = next(l.split(":", 1)[1].split() for l in open(os.path.join(root, LESSON_TEXT)) if l.startswith("pieces:"))
    pieces = ([("ITLJSZO".index(n)) for n in names] * 256)[:256]
    entries = [tuple(int(v) for v in l.split()) for l in open(os.path.join(root, LESSON_SCRIPT))
               if l.strip() and not l.startswith("#")]
    orig = [rom.u32(SCRIPTS + 4 * i) for i in range(4)]
    porig = [rom.u32(PIECE_LISTS + 4 * i) for i in range(4)]
    data = "    .even\n"
    data += "level_well: .byte " + ", ".join(str(b) for b in grid) + "\n    .even\n"
    data += "level_pieces: .byte " + ", ".join(str(b) for b in pieces) + "\n    .even\n"
    data += "level_script:\n" + script(entries)
    data += f"level_lists: .long 0x{porig[0]:X}, 0x{porig[1]:X}, 0x{porig[2]:X}, level_pieces\n"
    data += f"level_scripts: .long 0x{orig[0]:X}, 0x{orig[1]:X}, 0x{orig[2]:X}, level_script\n"
    for i, (_, text) in enumerate(CUES):
        if text.startswith("+"):                 # under the one before (a blank line between)
            below = len(CUES[i - 1][1].lstrip("+").split("/")) + 1 + (below if CUES[i - 1][1].startswith("+") else 0)
            data += f"cue{i}:\n" + caption(text[1:], below)
        else:
            below = 0
            data += f"cue{i}:\n" + caption(text)
    data += "cues: " + "".join(f"    .word {f}\n    .long cue{i}\n" for i, (f, _) in enumerate(CUES)) + "    .word 0\n"
    data += "rehearse_cap:\n" + caption(REHEARSE_CAPTION)

    code = rom.place_code(f"""
sel:                                    | lea 0x7B3A,a0 - the demo's press scripts (by mode after): the level's
    lea 0x{SCRIPTS:X},%a0
    move.l %d0,-(%sp)
    bsr.s level
    movem.l (%sp)+,%d0
    beq.s 9f
    lea level_scripts(%pc),%a0
9:  rts

level:                                  | Z clear: the lesson level is up (1P Plus how-to-play)
    jsr 0x{code_on:X}
    beq.s 9f
    cmp.b #{STARTED},0x{LEVEL_ON:X}
    seq %d0
    tst.b %d0
9:  rts

draw:                                   | a0 = a caption
    move.l %a1,-(%sp)
    lea 0x3C0000,%a1
    move.w #1,4(%a1)
    jsr 0x{CAPTION_READ:X}
    move.l (%sp)+,%a1
    rts

well_sel:                               | lea 0xB29A,a0 (+ 512 x (mode - 1) after): the level's
    move.l %d0,-(%sp)
    bsr.s level
    movem.l (%sp)+,%d0
    bne.s 1f
    lea 0x{WELLS:X},%a0
    rts
1:  move.l #level_well-{512 * 3},%a0
    rts

pieces_sel:                             | lea 0xB25A,a0 (a pointer by mode after): the level's
    move.l %d0,-(%sp)
    bsr.s level
    movem.l (%sp)+,%d0
    bne.s 1f
    lea 0x{PIECE_LISTS:X},%a0
    rts
1:  lea level_lists(%pc),%a0
    rts

level_tick:                             | the main loop, in the 1P Plus how-to-play: the level started; its captions
    cmp.b #{STARTED},0x{LEVEL_ON:X}
    beq.w 5f
    cmp.b #1,0x{P2_STEP:X}              | (once the how-to-play's own start is done)
    blo.w 9f
    move.b #{STARTED},0x{LEVEL_ON:X}
    move.b #3,0x{P2_STEP:X}             | (P2's caption side: its last step - the timer, then the end)
    move.w #{LEVEL_END},0x{P2_TIMER:X}
    cmp.b #{ASKED},0x{REHEARSE:X}
    bne.w 1f
    move.b #{REHEARSING},0x{REHEARSE:X}  | (a rehearsal: no end)
    move.w #0x7FFF,0x{P2_TIMER:X}
1:  movem.l %d0-%d7/%a0-%a6,-(%sp)
    lea 0x{P1_AREA:X},%a6               | P1 started again, on the level (demo mode 4, as the original second demo)
    jsr 0x{P1_CLEAR:X}
    move.b #4,0x{P1_MODE:X}
    move.w #0x1200,0x{P1_SECOND:X}
    move.w #0x{METER_FULL:X},0x{P1_METER:X}
    lea rehearse_cap(%pc),%a0
    cmp.b #{REHEARSING},0x{REHEARSE:X}
    beq.w 2f
    lea cue0(%pc),%a0
2:  bsr.w draw
    movem.l (%sp)+,%d0-%d7/%a0-%a6
    rts
5:  cmp.b #{ASKED},0x{REHEARSE:X}       | a rehearsal asked for after the level started: again, as one
    bne.w 4f
    clr.b 0x{LEVEL_ON:X}
    rts
4:  cmp.b #{REHEARSING},0x{REHEARSE:X}  | the captions, each at its frame
    beq.w 9f
    movem.l %d0/%a0,-(%sp)
    move.w 0x{P1_FRAME:X},%d0
    lea cues(%pc),%a0
6:  tst.w (%a0)
    beq.w 8f
    cmp.w (%a0)+,%d0
    beq.w 7f
    addq.l #4,%a0
    bra.w 6b
7:  move.l (%a0),%a0
    movem.l %d1-%d7/%a1-%a6,-(%sp)
    bsr.w draw
    movem.l (%sp)+,%d1-%d7/%a1-%a6
8:  movem.l (%sp)+,%d0/%a0
9:  rts

skip_test:                              | A skips the how-to-play - but not while rehearsing
    btst #4,%d0
    beq.s 1f
    cmp.b #{REHEARSING},0x{REHEARSE:X}
    beq.s 1f
    rts                                 | (on to the skip)
1:  addq.l #4,%sp
    jmp 0x{SKIP_NOT:X}

script_run:                             | the demo's script: skipped while rehearsing (the pad's presses stand)
    addq.w #1,234(%a6)
    cmp.b #{REHEARSING},0x{REHEARSE:X}
    beq.s 1f
    moveq #0,%d0
    rts
1:  addq.l #4,%sp
    jmp 0x{SCRIPT_END:X}
""" + data, why="1P Plus how-to-play: the lesson level (well, pieces, script, captions, rehearsals)")
    def find(pattern):
        a = rom.data.find(bytes.fromhex(pattern), code)
        assert 0 <= a - code < 8192, pattern
        return a
    sel = code
    well_sel = find("41F9%08X4E75" % WELLS) - 10      # (move.l d0,-(sp) ; bsr.s ; movem.l ; bne.s before it)
    pieces_sel = find("41F9%08X4E75" % PIECE_LISTS) - 10
    script_run = find("526E00EA")
    skip_test = find("08000004")
    level_tick = find("0C39%04X%08X6700" % (STARTED, LEVEL_ON))
    rom.write(SKIP_TEST, jsr(skip_test) + bytes.fromhex("4E71"), expect=bytes.fromhex("080000046700000C"),
              why="the how-to-play's skip on A: not while rehearsing (1P Plus)")
    rom.write(WELL_LEA, jsr(well_sel), expect=bytes.fromhex("41F9%08X" % WELLS), why="the demo's well: the lesson level's (1P Plus)")
    rom.write(PIECES_LEA, jsr(pieces_sel), expect=bytes.fromhex("41F9%08X" % PIECE_LISTS),
              why="the demo's pieces: the lesson level's (1P Plus)")
    rom.write(SCRIPT_RUN, jsr(script_run), expect=bytes.fromhex("526E00EA7000"),
              why="the demo's script: skipped while rehearsing (1P Plus)")
    rom.write(SCRIPT_LEA, jsr(sel), expect=bytes.fromhex("41F9%08X" % SCRIPTS),
              why="the demo's press scripts: the lesson level's (1P Plus how-to-play)")

    # the level's start and captions each frame in the how-to-play; its flags cleared outside it
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    tick = rom.place_code(f"""
    jsr 0x{prev:X}
    cmp.b #1,0x{TOP_MODE:X}
    beq.s 1f
    clr.b 0x{REHEARSE:X}
    clr.b 0x{LEVEL_ON:X}
    rts
1:  tst.b 0x{SYSTEM_MODE:X}
    bne.s 9f
    tst.b 0x{PLUS:X}
    beq.s 9f
    jsr 0x{level_tick:X}
9:  rts
""", why="1P Plus how-to-play: the lesson level's start and captions; its flags cleared after")
    rom.write(FRAME_WORK, jsr(tick), expect=jsr(prev), why="the frame's game work: the how-to-play's lesson level")
    return sel


def controls_art(rom, made, stick, arrows, buttons, boy, girl):
    """The right side's pictures: from ART_DIR's PNGs if there (else the game's own); CONTROLS_EXPORT=1 writes the
    game's out as those PNGs. Frames are lists of (tile, attr), column by column."""
    import os
    from png_tiles import read_rgba, write_rgba, neo_to_rgb, rgb_to_neo
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    art = os.path.join(root, ART_DIR)
    # name: (frames as (rows of frames), frame width / height in tiles)
    sets = {"stick": ([stick], 2, 3), "arrows": ([arrows[12:15], arrows[3:6], arrows[6:9], arrows[9:12]], 1, 1),
            "buttons": (buttons, 1, 1), "boy": ([[boy[i] for i in (3, 4, 5, 0, 1, 2)]], 2, 2),
            "girl": ([[girl[i] for i in (3, 4, 5, 0, 1, 2)]], 2, 2)}

    if os.environ.get("CONTROLS_EXPORT"):
        pals = {0x30: "0000 1851 1B84 1EB7 6FDA 1083 23B7 26EA 3420 3640 6862 7333 7666 7AAA 0DDD 7FFF",
                0x32: "0000 6741 1B84 6DA7 6FDA 3918 4C5C 0F8F 7B30 2D51 5E94 0800 0444 0999 0DDD 7FFF",
                0x31: "0000 1851 1B84 1EB7 6FDA 1083 23B7 26EA 3420 3640 6862 7BA0 7DC0 7FF5 0DDD 7FFF",
                0x33: "0000 6741 1B84 6DA7 6FDA 3918 4C5C 0F8F 4940 2E80 7FF5 0800 0444 0999 0DDD 7FFF",
                0x44: "0000 7FFF 2CCD 299A 5677 2445 7122 0000 4F85 7F34 6D13 4B00 4900 4700 4500 0300",
                0x45: "0000 51FC 6FE0 7FFF 7FF9 0900 4F00 0800 0A00 6FF0 7F52 0B94 46C5 51FC 7FF9 7FFF",
                0x46: "0000 6934 6B57 2D8A 1FBD 7FDF 7FFF 6028 415B 538D 269F 57CF 7341 0896 7BC9 0000",
                0x47: "0000 6934 6B57 2D8A 1FBD 7FDF 7FFF 0563 0896 7BC9 7EFC 0940 7C71 4EA4 4FD7 0000"}
        pals = {k: [neo_to_rgb(int(w, 16)) for w in v.split()] for k, v in pals.items()}   # (dumped from MAME)
        os.makedirs(art, exist_ok=True)
        for name, (rows, fw, fh) in sets.items():
            if os.path.exists(os.path.join(art, name + ".png")):
                continue                         # (never over the user's)
            img = [[((0, 0, 0), 0)] * (16 * fw * len(rows[0])) for _ in range(16 * fh * len(rows))]
            for ry, row in enumerate(rows):
                for fx, frame in enumerate(row):
                    for i, (t, a) in enumerate(frame):
                        full = t | (a >> 4 & 15) << 16
                        px = made.get(full) or rom.sprite_tile(full)
                        pal = pals[a >> 8]
                        x0, y0 = 16 * (fw * fx + i // fh), 16 * (fh * ry + i % fh)
                        for y in range(16):
                            for x in range(16):
                                v = px[15 - y if a & 2 else y][15 - x if a & 1 else x]
                                if v:
                                    img[y0 + y][x0 + x] = (pal[v], 255)
            write_rgba(os.path.join(art, name + ".png"), img)
        print("  (wrote the right side's pictures to %s)" % ART_DIR)

    # read back: every 16 px square of every picture there, its colours shared out over ART_PALETTES
    pics = {n: read_rgba(os.path.join(art, n + ".png")) for n in sets if os.path.exists(os.path.join(art, n + ".png"))}
    squares = []                                 # (name, x, y, {colour words})
    for name, img in pics.items():
        rows, fw, fh = sets[name]
        want = (16 * fw * len(rows[0]), 16 * fh * len(rows))
        if (len(img[0]), len(img)) != want:
            raise SystemExit("%s/%s.png: should be %d x %d px" % (ART_DIR, name, *want))
        for y0 in range(0, want[1], 16):
            for x0 in range(0, want[0], 16):
                cs = {rgb_to_neo(p[0]) for r in img[y0:y0 + 16] for p in r[x0:x0 + 16] if p[1] >= 128}
                if len(cs) > 15:
                    raise SystemExit("%s/%s.png: the 16 px square at x %d, y %d has %d colours (15 at most)"
                                     % (ART_DIR, name, x0, y0, len(cs)))
                squares.append((name, x0, y0, cs))
    palettes = []                                # lists of colour words
    for sq in sorted(squares, key=lambda q: -len(q[3])):
        fits = [p for p in palettes if len(set(p) | sq[3]) <= 15]
        if fits:
            p = max(fits, key=lambda p: len(set(p) & sq[3]))
            p += sorted(sq[3] - set(p))
        elif len(palettes) < len(ART_PALETTES):
            palettes.append(sorted(sq[3]))
        else:
            raise SystemExit("%s: too many colours (they fit %d palettes of 15)" % (ART_DIR, len(ART_PALETTES)))
    tile_of = {}
    for name, x0, y0, cs in squares:
        n = next(i for i, p in enumerate(palettes) if cs <= set(p))
        pal = palettes[n]
        px = [[0 if p[1] < 128 else 1 + pal.index(rgb_to_neo(p[0])) for p in r[x0:x0 + 16]]
              for r in pics[name][y0:y0 + 16]]
        t = rom.add_sprite_tile(px, why="1P Plus how-to-play: %s.png" % name, share=True)
        tile_of[(name, x0, y0)] = (t & 0xFFFF, ART_PALETTES[n] << 8 | (t >> 16 & 15) << 4)
    print("  (the right side's pictures: %d palettes)" % len(palettes))
    for name in pics:
        rows, fw, fh = sets[name]
        for ry, row in enumerate(rows):
            for fx, frame in enumerate(row):
                frame[:] = [tile_of[(name, 16 * (fw * fx + i // fh), 16 * (fh * ry + i % fh))] for i in range(len(frame))]
    up, down, left, right = sets["arrows"][0]
    arrows = arrows[:3] + down + left + right + up
    return (stick, arrows, buttons, boy, girl,
            [(ART_PALETTES[i], p + [0] * (15 - len(p))) for i, p in enumerate(palettes)])


def root_entries():
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return [tuple(int(v) for v in l.split()) for l in open(os.path.join(root, LESSON_SCRIPT))
            if l.strip() and not l.startswith("#")]


def kid_moves(entries):
    """The kids' moves from the lesson script: A and D the boy's, B and C the girl's (0x100: a pop there)."""
    presses = []
    for f, _, b in entries:
        for bit, n in ((4, 0), (5, 1), (6, 2), (7, 3)):     # (as `which`: the first of A B C D)
            if b >> bit & 1:
                presses.append((f, n))
                break
    moves = [[], []]
    at = [0, 1]
    for f, n in presses:
        kid = {0: 0, 1: 1, 2: 1, 3: 0}[n]                   # A, D the boy; B, C the girl
        moves[kid].append((f, n | (0x100 if abs(n - at[kid]) > 1 else 0)))   # (far: a pop)
        at[kid] = n
    out = ""
    for name, ms in zip(("kid_boy", "kid_girl"), moves):
        out += name + ": .word " + "".join("%d, %d, " % m for m in ms) + "-1\n"
    out += "kid_still: .word -1\n"
    print("  (the kids' presses: boy %s; girl %s)" % (moves[0], moves[1]))
    return out
