NAME = "plus-layout"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS gets its own screen - the well centred, the score panel on the left"

# Step 2 of 1 Player Plus (TODO 5, layout 3 - the user's pick): during a 1 PLAYER PLUS game the screen is
#   | pillar | score panel | P1's well, centred | a second panel (NEXT / HOLD later) | pillar |
# built from the game's own art, moved: P1's well (its frame, wall, blocks, piece, NEXT, balloon, effects and text)
# right, the score panel left, P2's frame split into the two outer pillars, and the panel art drawn a second time.
WELL_SHIFT = 88                 # pixels right for P1's well (11 fix columns): its centre on the screen's centre
PANEL_SHIFT = -96               # pixels for the score panel (12 fix columns left)
LEFT_PILLAR_X, RIGHT_PILLAR_X = 16, 288
RIGHT_PANEL_X = 224

# How it works: every position on the play screen goes through three places in the vblank, and in a 1 PLAYER PLUS
# game (top mode 2-3 - the god scenes too: they're drawn in P1's half) they move things on the way to the screen:
#  * the sprite set-up list (0x100100, run at 0x136A): each entry places a chain of sprites (first - 1, SCB2,
#    count - 1, x, y). P1's chains (well frame 0x12D, wall 0x002, blocks 0x012, curtain 0x141, character select ...
#    - every sprite below 0x135 or from 0x141 to 0x158) move right, the score panel (0x13D) left. P2's frame entry
#    (0x135-0x13C) becomes: 0x135 alone at the left pillar, 0x136-0x139 the second panel (picture 48 - the score
#    panel's - drawn into them), 0x13A-0x13B hidden, 0x13C alone at the right pillar.
#  * the object runner (0x1542): the x of P1's object sprite entries (0x10E000-0x10E47F) moves right.
#  * During the how-to-play (top mode 1, before the game proper) PLUS is set aside, so its demo plays the original
#    way (B = L-BALL, no HOLD label); it comes back when the game starts (top mode 2).
#  * the text queue (0x1432) and the well's fade fill (0x27C4, written straight to the fix layer): P1's columns
#    1-15 move right 11, the panel's 16-23 left 12; P2's (24-38 - PUSH START BUTTON) go to row 31, off screen.
SYSTEM_MODE = 0x10FD82
USER_MODE = 0x10FDAF
TOP_MODE = 0x100546
P1_SUB = 0x10066C
PLUS = 0x10C036                 # patch 100's flag
PLUS_ASIDE = 0x10C03A           # spare RAM: PLUS set aside while the how-to-play runs (top mode 1)
LIST = 0x136A                   # lea 0x100100,a2 (the set-up list's run)
RUNNER_X = 0x1542               # move.w 2(a5),2(a4) (an object's x to SCB4)
QUEUE = 0x1432                  # move.w (a0)+,d0 ; beq.w 0x1448 (the text queue's next entry)
QUEUE_END = 0x1448
FADE = 0x27C4                   # jsr 0x26DE(pc) ; moveq #14,d5 (the fade fill's start address)
POSITIONS = 0x26DE
PICTURE = 0x8EBA                # d0 = picture, d1 = VRAM address of its first sprite's tiles
PANEL_PICTURE = 48
P2_FRAME = 0x135                # P2's frame chain, 8 sprites
PANEL = 0x13D                   # the score panel chain, 4 sprites


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    well, panel = (WELL_SHIFT << 7) & 0xFFFF, (PANEL_SHIFT << 7) & 0xFFFF
    assert WELL_SHIFT % 8 == 0 and PANEL_SHIFT % 8 == 0
    wcols, pcols = WELL_SHIFT // 8 * 32, -PANEL_SHIFT // 8 * 32

    # active: Z clear in a 1 PLAYER PLUS game's play screens (no registers changed)
    active = rom.place_code(
        "    move.l %%d0,-(%%sp)\n"
        "    moveq #0,%%d0\n"
        "    tst.b 0x%X\n"
        "    beq.s 9f\n"
        "    cmp.b #2,0x%X\n"
        "    bne.s 9f\n"
        "    cmp.b #2,0x%X\n"
        "    blo.s 9f\n"
        "    cmp.b #3,0x%X\n"
        "    bhi.s 9f\n"
        "    moveq #1,%%d0\n"
        "9:  tst.b %%d0\n"
        "    movem.l (%%sp)+,%%d0\n"          # (movem: the flags stay)
        "    rts\n" % (PLUS, USER_MODE, TOP_MODE, TOP_MODE),
        why="1P Plus layout: is the screen moved now?")

    # fixmap: d0 = a fix-layer address -> where it goes on the 1 PLAYER PLUS screen
    fixmap = rom.place_code(
        "    cmp.w #0x7000,%%d0\n"
        "    blo.s 9f\n"
        "    cmp.w #0x7500,%%d0\n"
        "    bhs.s 9f\n"
        "    move.w %%d1,-(%%sp)\n"
        "    move.w %%d0,%%d1\n"
        "    sub.w #0x7000,%%d1\n"
        "    lsr.w #5,%%d1\n"                  # the column
        "    beq.s 8f\n"
        "    cmp.w #15,%%d1\n"
        "    bhi.s 1f\n"
        "    add.w #0x%X,%%d0\n"               # P1's well: right
        "    bra.s 8f\n"
        "1:  cmp.w #23,%%d1\n"
        "    bhi.s 2f\n"
        "    sub.w #0x%X,%%d0\n"               # the score panel: left
        "    bra.s 8f\n"
        "2:  cmp.w #38,%%d1\n"
        "    bhi.s 8f\n"
        "    or.w #31,%%d0\n"                  # P2's side: row 31, off screen
        "8:  move.w (%%sp)+,%%d1\n"
        "9:  rts\n" % (wcols, pcols),
        why="1P Plus layout: fix-layer address remap")

    # the text queue
    queue = rom.place_code(
        "    move.w (%%a0)+,%%d0\n"
        "    bne.s 1f\n"
        "    addq.l #4,%%sp\n"                 # the end: as the original's beq
        "    jmp 0x%X\n"
        "1:  jsr 0x%X\n"
        "    beq.s 2f\n"
        "    jsr 0x%X\n"
        "2:  rts\n" % (QUEUE_END, active, fixmap),
        why="1P Plus layout: text queue")
    rom.write(QUEUE, jsr(queue), expect=bytes.fromhex("301867000012"), why="text queue (1P Plus layout)")

    # the fade fill
    fade = rom.place_code(
        "    jsr 0x%X\n"
        "    jsr 0x%X\n"
        "    beq.s 1f\n"
        "    jsr 0x%X\n"
        "1:  moveq #14,%%d5\n"
        "    rts\n" % (POSITIONS, active, fixmap),
        why="1P Plus layout: the well's fade fill")
    rom.write(FADE, jsr(fade), expect=bytes.fromhex("4EBAFF187A0E"), why="fade fill (1P Plus layout)")

    # the object runner
    runner = rom.place_code(
        "    move.w 2(%%a5),-(%%sp)\n"
        "    jsr 0x%X\n"
        "    beq.s 1f\n"
        "    cmpa.l #0x10E480,%%a5\n"          # P1's object sprite entries
        "    bhs.s 1f\n"
        "    add.w #0x%X,(%%sp)\n"
        "1:  move.w (%%sp)+,2(%%a4)\n"
        "    rts\n" % (active, well),
        why="1P Plus layout: P1's objects moved")
    rom.write(RUNNER_X, jsr(runner), expect=bytes.fromhex("396D00020002"), why="object x (1P Plus layout)")

    # the set-up list (and, first, PLUS set aside during the how-to-play)
    list_ = rom.place_code(
        "    move.b 0x%(TOP_MODE)X,%%d0\n"
        "    bne.s 1f\n"
        "    clr.b 0x%(PLUS_ASIDE)X\n"         # attract: nothing set aside
        "1:  cmp.b #1,%%d0\n"
        "    bne.s 2f\n"
        "    tst.b 0x%(PLUS)X\n"              # the how-to-play: PLUS aside
        "    beq.s 3f\n"
        "    clr.b 0x%(PLUS)X\n"
        "    move.b #1,0x%(PLUS_ASIDE)X\n"
        "    bra.s 3f\n"
        "2:  tst.b 0x%(PLUS_ASIDE)X\n"        # the game proper: PLUS back
        "    beq.s 3f\n"
        "    clr.b 0x%(PLUS_ASIDE)X\n"
        "    move.b #1,0x%(PLUS)X\n"
        "3:  jsr 0x%(active)X\n"
        "    beq.w 9f\n"
        "    movem.l %%d0-%%d7/%%a0-%%a6,-(%%sp)\n"
        "    lea 0x100100,%%a2\n"
        "    move.w (%%a2)+,%%d6\n"            # bytes of entries
        "    beq.w 8f\n"
        "    move.w %%d6,%%d5\n"
        "1:  move.w (%%a2),%%d0\n"             # the chain's first sprite - 1
        "    addq.w #1,%%d0\n"
        "    cmp.w #0x%(P2_FRAME)X,%%d0\n"
        "    beq.w p2frame\n"
        "    cmp.w #0x%(PANEL)X,%%d0\n"
        "    beq.s 3f\n"
        "    cmp.w #0x135,%%d0\n"              # P1's chains: below P2's frame, or 0x141-0x158
        "    blo.s 2f\n"
        "    cmp.w #0x141,%%d0\n"
        "    blo.s 4f\n"
        "    cmp.w #0x158,%%d0\n"
        "    bhi.s 4f\n"
        "2:  add.w #0x%(well)X,6(%%a2)\n"
        "    bra.s 4f\n"
        "3:  add.w #0x%(panel)X,6(%%a2)\n"
        "4:  lea 10(%%a2),%%a2\n"
        "    sub.w #10,%%d6\n"
        "    bhi.s 1b\n"
        "8:  movem.l (%%sp)+,%%d0-%%d7/%%a0-%%a6\n"
        "9:  lea 0x100100,%%a2\n"
        "    rts\n"
        "p2frame:\n"                           # P2's frame: two pillars and the second panel
        "    move.w 8(%%a2),%%d1\n"            # its y
        "    clr.w 4(%%a2)\n"                  # 0x135 alone...
        "    move.w #0x%(lpx)X,6(%%a2)\n"      # ...at the left
        "    move.w %%d5,%%d2\n"               # the list's end
        "    lea 0x100102,%%a3\n"
        "    add.w %%d2,%%a3\n"
        "    move.w #0x%(P2_FRAME)X,(%%a3)+\n" # 0x136-0x139: the panel
        "    move.w #0x0FFF,(%%a3)+\n"
        "    move.w #3,(%%a3)+\n"
        "    move.w #0x%(rpx)X,(%%a3)+\n"
        "    move.w #0xF814,(%%a3)+\n"
        "    move.w #0x%(P2_FRAME)X+4,(%%a3)+\n"   # 0x13A-0x13B: hidden
        "    move.w #0x0FFF,(%%a3)+\n"
        "    move.w #1,(%%a3)+\n"
        "    clr.w (%%a3)+\n"
        "    clr.w (%%a3)+\n"
        "    move.w #0x%(P2_FRAME)X+6,(%%a3)+\n"   # 0x13C alone at the right
        "    move.w #0x0FFF,(%%a3)+\n"
        "    clr.w (%%a3)+\n"
        "    move.w #0x%(rpillar)X,(%%a3)+\n"
        "    move.w %%d1,(%%a3)+\n"
        "    add.w #30,%%d5\n"
        "    move.w %%d5,0x100100\n"
        "    add.w #30,%%d6\n"
        "    movem.l %%d5-%%d6/%%a2,-(%%sp)\n"
        "    moveq #%(PANEL_PICTURE)d,%%d0\n"  # the panel's art into 0x136-0x139
        "    move.w #0x%(panelvram)X,%%d1\n"
        "    jsr 0x%(PICTURE)X\n"
        "    movem.l (%%sp)+,%%d5-%%d6/%%a2\n"
        "    lea 0x3C0000,%%a4\n"
        "    move.w #1,4(%%a4)\n"
        "    bra.w 4b\n" % dict(active=active, P2_FRAME=P2_FRAME, TOP_MODE=TOP_MODE, PLUS=PLUS, PLUS_ASIDE=PLUS_ASIDE, PANEL=PANEL, well=well, panel=panel,
                               lpx=LEFT_PILLAR_X << 7, rpx=RIGHT_PANEL_X << 7, rpillar=RIGHT_PILLAR_X << 7,
                               PANEL_PICTURE=PANEL_PICTURE, panelvram=(P2_FRAME + 1) * 64, PICTURE=PICTURE),
        why="1P Plus layout: the sprite set-up list (P1's well right, the panel left, P2's frame -> pillars)")
    rom.write(LIST, jsr(list_), expect=bytes.fromhex("45F900100100"), why="sprite set-up list (1P Plus layout)")
