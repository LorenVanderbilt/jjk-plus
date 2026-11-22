NAME = "plus-ending"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the ending keeps the new layout (as the gods' scenes do)"

# The user (2026-11-22, saves plus_ending / plus_ending_tower): in 1 PLAYER PLUS the ending's own part (P1 sub-mode 26:
# the tower, the credits, the sky, the desert, THE END) went back to the original's layout - the old score panel,
# the old stone frame round the 96 px pictures. The user: the side panels as in the gods' scenes. So in sub-mode 26:
#  * patch 290's copy of the sub-mode for patch 130's frame says 12 (a floor): the frame and patch 170's HUD stay up;
#    the small next pieces are put away; the score panel's chain shown, the new frame's stone columns hidden (0 tall)
#    - all as patch 430 does through a god's scene (sub-mode 16);
#  * the game's own stone frame, drawn by the ending as a picture on sprites 0x12D-0x134 - round the scenes (picture
#    88), or black with the frame's pillars behind the credits (91): with the HUD up, patches 130 / 140 blank and hide
#    that chain (as in a floor), so both are drawn see-through here, and while 91 would be up a chain of its own
#    (BLACK_SPRITE, 9 sprites at x 92) is all black instead - the 136 px between the panels. Its chain (P2's blocks')
#    is cut after those 9 meanwhile (its other sprites would follow, with old blocks), and the scene's sprites that
#    come after it in drawing order (HIDDEN - the old frame's chain came after them) are put away under it.
ENDING = 26                     # P1's sub-mode
FLOOR = 12                      # what patch 130 / 170's frame check is told
STONE = 0x12D                   # the game's stone frame chain (8 sprites); its set-up list entry starts 0x12C
AROUND, BEHIND = 88, 91         # its pictures in the ending: round the scenes, behind the credits
BLANK = (0x0080, 0x0000)        # a see-through tile
BLACK = (0x09FF, 0x7200)        # picture 91's black
WELL_X = 92                     # the well's left edge (1 PLAYER PLUS: x 92-227)
BLACK_SPRITE, BLACK_WIDTH = 0x022, 9   # (P2's blocks' chain - unused in the ending; 430's margins in a god's scene)
ROWS = 14
SYSTEM_MODE = 0x10FD82
PLUS = 0x10C036
P1_SUB = 0x10066C
SUB_FRAME = 0x10C05F            # patch 290's copy of the sub-mode, for patch 130's frame
READY = 0x10C051                # patch 250's: the small next pieces shown (0: put away)
FRAME_SPRITE = 0x159            # patch 130's frame (9 sprites)
SCORE_PANEL = 0x13D
SCORE_PANEL_Y = 0x10C048        # patch 170's: its SCB3 as the game last set it
HIDDEN = (0x032,)               # the scene's chains drawn after the black's that showed through it (the dust cloud)
SAVED = 0x10C09A                # spare RAM (a word each): their SCB3 while hidden
SHOWN = 0x10C097                # spare RAM: 1 while the credits' black is up (picture 91 drawn as black)
COLUMN = 0x10C098               # spare RAM: 1 while the black chain is shown
FRAME_WORK = 0x126A             # jsr <an earlier patch's> (the main loop: the frame's game work)
LIST = 0x136A                   # jsr <an earlier patch's> (the vblank: the sprite set-up list)
SETUP_LIST = 0x100100           # (count in bytes, then 10-byte entries: first - 1, SCB2, count - 1, SCB4, SCB3)
PICTURE = 0x8EBA                # jmp <an earlier patch's> (d0 = the picture, d1 = its first sprite's tiles in VRAM)
DRAW = 0x8EC0                   # (a0 = a table: d0 the picture in it)


def apply(rom):
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")
    jmp = lambda a: bytes.fromhex("4EF9") + a.to_bytes(4, "big")
    gate = f"""
    tst.b 0x{SYSTEM_MODE:X}
    bne.w 9f
    tst.b 0x{PLUS:X}
    beq.w 9f
    cmp.b #{ENDING},0x{P1_SUB:X}
"""
    # 1. the main loop: the HUD stays up, the small next pieces put away
    assert rom.u16(FRAME_WORK) == 0x4EB9
    prev = rom.u32(FRAME_WORK + 2)
    work = rom.place_code(f"""
    jsr 0x{prev:X}
""" + gate + f"""
    bne.w 9f
    move.b #{FLOOR},0x{SUB_FRAME:X}
    clr.b 0x{READY:X}
9:  rts
""", why="1P Plus ending: the HUD stays up (as in a god's scene)")
    rom.write(FRAME_WORK, jsr(work), expect=jsr(prev), why="the frame's game work: the ending's layout (1P Plus)")

    # 2. patch 140's direct write of the frame's height (patch 430's check in front of it): 0 in the ending
    # (430's routine: move.w #<the frame's SCB3>,(a4), then its sub-mode check - patch 435's jsr since)
    prefix = bytes.fromhex("38BC") + (0x8200 + FRAME_SPRITE).to_bytes(2, "big") + bytes.fromhex("4EB9")
    hits = [a for a in range(0x30600, len(rom.data) - 12, 2) if rom.data[a:a + len(prefix)] == prefix]
    assert len(hits) == 1, "patch 430's frame height check: %d found" % len(hits)
    check430 = hits[0]
    calls = [a for a in range(0x30600, len(rom.data) - 6, 2) if rom.data[a:a + 6] == jsr(check430)]
    assert len(calls) == 1, "the call of patch 430's frame height check: %d found" % len(calls)
    height = rom.place_code(f"""
    cmp.b #{ENDING},0x{P1_SUB:X}
    bne.s 1f
    move.w #0x{0x8200 + FRAME_SPRITE:X},(%a4)
    move.w #0,2(%a4)                   | the ending: the frame 0 tall
    rts
1:  jmp 0x{check430:X}
""", why="1P Plus ending: patch 140's write of the frame's height - 0")
    rom.write(calls[0], jsr(height), expect=jsr(check430), why="patch 140's frame height: the ending too (1P Plus)")

    # 3. the set-up list, after the others: the score panel shown, the frame hidden, the credits' black placed
    assert rom.u16(LIST) == 0x4EB9
    prev_list = rom.u32(LIST + 2)
    held = lambda body: "    move.w %sr,-(%sp)\n    ori.w #0x0700,%sr\n" + body + "    move.w (%sp)+,%sr\n"
    put = lambda a, v: held(f"    move.w #0x{a:X},(%a1)\n    move.w {v},2(%a1)\n")
    column_tiles = "".join(held(f"    move.w #0x{(BLACK_SPRITE + k) * 64:X},(%a1)\n    move.w #1,4(%a1)\n"
                                f"    moveq #{ROWS - 1},%d0\n"
                                f"7{k}: move.w #0x{BLACK[0]:X},2(%a1)\n    move.w #0x{BLACK[1]:X},2(%a1)\n"
                                f"    dbra %d0,7{k}b\n") for k in range(BLACK_WIDTH))
    column_place = ("".join(put(0x8000 + BLACK_SPRITE + k, "#0x0FFF") for k in range(BLACK_WIDTH))
                    + "".join(put(0x8200 + BLACK_SPRITE + k, "#0x40") for k in range(1, BLACK_WIDTH))
                    + put(0x8400 + BLACK_SPRITE, f"#0x{(WELL_X & 511) << 7:X}")
                    + put(0x8200 + BLACK_SPRITE + BLACK_WIDTH, "#0")
                    + put(0x8200 + BLACK_SPRITE, f"#0x{(496 & 511) << 7 | ROWS:X}"))
    get = lambda a: held(f"    move.w #0x{a:X},(%a1)\n    nop\n    nop\n    move.w 2(%a1),%d1\n")
    save = "".join(get(0x8200 + n) + f"    move.w %d1,0x{SAVED + 2 * i:X}\n" for i, n in enumerate(HIDDEN))
    hide = "".join(put(0x8200 + n, "#0") for n in HIDDEN)
    restore = ("".join(f"    move.w 0x{SAVED + 2 * i:X},%d1\n" + put(0x8200 + n, "%d1") for i, n in enumerate(HIDDEN))
               + put(0x8200 + BLACK_SPRITE, "#0") + put(0x8200 + BLACK_SPRITE + BLACK_WIDTH, "#0x40"))
    in_list = "".join(f"""
    cmp.w #0x{n - 1:X},(%a0)
    bne.s 3{i}f
    move.w 8(%a0),0x{SAVED + 2 * i:X}
    clr.w 8(%a0)
3{i}:""" for i, n in enumerate(HIDDEN))
    lst = rom.place_code(f"""
    jsr 0x{prev_list:X}
""" + gate.replace("9f", "99f") + f"""
    bne.w 50f
    movem.l %d0-%d1/%a0-%a1,-(%sp)
    lea 0x3C0000,%a1
    move.w 0x{SCORE_PANEL_Y:X},%d1     | the score panel's frames shown, the new frame 0 tall (direct...)
""" + put(0x8200 + SCORE_PANEL, "%d1") + put(0x8200 + FRAME_SPRITE, "#0") + f"""
    lea 0x{SETUP_LIST:X},%a0           | (...and in the list, written out after this)
    move.w (%a0)+,%d0
    beq.w 13f
11: cmp.w #0x{SCORE_PANEL - 1:X},(%a0)
    bne.s 12f
    move.w %d1,8(%a0)
12: cmp.w #0x{FRAME_SPRITE - 1:X},(%a0)
    bne.s 14f
    clr.w 8(%a0)
14: tst.b 0x{COLUMN:X}
    beq.s 15f""" + in_list + f"""
15: lea 10(%a0),%a0
    sub.w #10,%d0
    bhi.w 11b
13: tst.b 0x{SHOWN:X}                  | the credits' black: its chain up
    beq.w 20f
    tst.b 0x{COLUMN:X}
    bne.w 21f
    move.b #1,0x{COLUMN:X}
""" + save + column_tiles + column_place + f"""
21:""" + hide + f"""
    bra.w 40f
20: tst.b 0x{COLUMN:X}
    beq.w 40f
    clr.b 0x{COLUMN:X}
""" + restore + f"""
40: movem.l (%sp)+,%d0-%d1/%a0-%a1
    rts
50: clr.b 0x{SHOWN:X}                  | (not the ending: the black put away, if it was up)
    tst.b 0x{COLUMN:X}
    beq.s 99f
    clr.b 0x{COLUMN:X}
    movem.l %d1/%a1,-(%sp)
    lea 0x3C0000,%a1
""" + restore + f"""
    movem.l (%sp)+,%d1/%a1
99: rts
""", why="1P Plus ending: the score panel, the frame hidden, the credits' black (the set-up list)")
    rom.write(LIST, jsr(lst), expect=jsr(prev_list), why="sprite set-up list: the ending's layout (1P Plus)")

    # 4. the pictures: the stone frame see-through (its chain is hidden anyway); which one says if the black's up
    pic = lambda w: ", ".join("0x%04X" % v for v in [7, ROWS - 1] + list(w) * (8 * ROWS))
    assert rom.u16(PICTURE) == 0x4EF9
    old = rom.u32(PICTURE + 2)
    hook = rom.place_code(gate + f"""
    bne.w 9f
    cmp.w #0x{STONE * 64:X},%d1
    bne.w 9f
    cmp.w #{AROUND},%d0
    bne.s 1f
    clr.b 0x{SHOWN:X}
    moveq #0,%d0
    bra.s 3f
1:  cmp.w #{BEHIND},%d0
    bne.w 9f
    move.b #1,0x{SHOWN:X}
    moveq #1,%d0
3:  lea pictures,%a0
    jmp 0x{DRAW:X}
9:  jmp 0x{old:X}
    .even
pictures: .long around, behind
around: .word {pic(BLANK)}
behind: .word {pic(BLANK)}
""", why="1P Plus ending: the stone frame's pictures - see-through round the scenes, black behind the credits")
    rom.write(PICTURE, jmp(hook), expect=jmp(old), why="pictures: the ending's stone frame (1P Plus)")
