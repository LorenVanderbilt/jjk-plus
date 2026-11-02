NAME = "curtain"
DESCRIPTION = "PROTOTYPE (AES 1 PLAYER PLUS): the brick curtain between floors, the 10 px well's width, sliding with its frame"

# Between floors the original slides a brick curtain over the well (CLEAR BONUS shows in its window): it's rows 14-31
# of the stone frame's sprites (0x12D-0x134, 128 px), so frame and curtain slide as one strip - the frame down and
# away with the curtain behind it, then the curtain off and the frame back in from the top. Patch 130's new frame
# (sprites 0x159-0x161, x 92, 136 px) stood still, with the old curtain sliding inside it. Now the new frame carries
# the curtain the same way: art/curtain/curtain.png (136 x 288, tools/export_curtain.py) in its rows 14-31, and it
# follows the stone frame's moves (which the game makes through the set-up list and the well's scroll), the stone
# frame itself kept hidden.
# How: after the set-up list hook (patch 130's), while the new frame is up (FRAME_SHOWN): the stone chain's y as the
# game last set it is noted (STONE_Y) and the chain hidden; the new frame gets that y, 512 lines tall (its rows 0-13
# the frame, 14-31 the curtain, as the stone chain), or its resting place if the game has the stone chain hidden.
# Once off a floor, the stone chain is put back as the game left it.
LIST = 0x136A                   # jsr <patch 130's list hook>
PLUS = 0x10C036
FRAME_SPRITE = 0x159            # patch 130's new frame: 9 sprites, x 92
FRAME_SHOWN = 0x10C03C          # patch 130's: 1 while it's up
FRAME_REST = 0xF80E             # its SCB3 at rest: y 0, 14 rows
STONE = 0x12D                   # the stone frame's chain (8 sprites); its set-up list entry starts 0x12C
STONE_Y = 0x10C040              # spare RAM (word): the stone chain's SCB3 as the game last set it
CURTAIN_ON = 0x10C042           # spare RAM: 1 while the new frame carries the curtain
# The game shuts the curtain's window (fills it with black, tile 0x9FF) while the next floor is put in place behind
# it, and opens it (0x00FF, see-through) for CLEAR BONUS - in the stone chain's copy. The new frame's window follows.
STONE_WINDOW = (STONE + 3) * 64 + 2 * 23   # one of the stone chain's window squares (sprite 0x130, row 23)
WINDOW_OPEN = 0x00FF
WINDOW_SHUT = 0x10C043          # spare RAM: the window as last copied (0: open, 1: shut, 0xFF: not yet)
BLACK_73 = 14                   # palette 0x73's black
CURTAIN_ART = "art/curtain/curtain.png"
CURTAIN_ROW = 14                # the curtain's first row in the frame's sprites
PALETTE_73 = "0000 6322 2433 6544 1765 2976 7A98 6CBA 5EEC 7FFF 1562 5685 77A6 78D7 0000 0000"


def apply(rom):
    import importlib.util
    import os
    from png_tiles import read_indices
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("big_blocks", os.path.join(here, "130_big_blocks_prototype.py"))
    bb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bb)
    if not bb.ENABLED:
        return
    jsr = lambda a: bytes.fromhex("4EB9") + a.to_bytes(4, "big")

    # the curtain's tiles: 9 sprites x 18 rows of (tile, attr); each 16 x 16 square in palette 0x60 or 0x73
    pal60 = bb.wall_palette(0)
    pal73 = [bb.neo_rgb(int(w, 16)) for w in PALETTE_73.split()]
    colours = [(0, 0, 0)] + pal60[1:] + pal73[1:]
    art = read_indices(os.path.join(os.path.dirname(here), CURTAIN_ART), colours)
    if (len(art), len(art[0])) != (288, 136):
        raise SystemExit("%s: should be 136 x 288 pixels" % CURTAIN_ART)
    words, window = [], []
    for k in range(9):
        for r in range(18):
            sq = [[(art[16 * r + y][16 * k + x] if 16 * k + x < 136 else 0) for x in range(16)] for y in range(16)]
            used = set(v for row in sq for v in row) - {0}
            own60 = [c for c in used if c < 16 and pal60[c] not in pal73]
            own73 = [c for c in used if c >= 16 and pal73[c - 15] not in pal60]
            if own60 and own73:
                raise SystemExit("%s: the 16 x 16 square at x %d, y %d mixes the two palettes' own colours"
                                 % (CURTAIN_ART, 16 * k, 16 * r))
            if own73:                           # palette 0x73: its own colours, and the beiges it shares with 0x60
                px = [[0 if v == 0 else v - 15 if v >= 16 else pal73.index(pal60[v]) for v in row] for row in sq]
                pal = 0x73
            else:
                px = [[0 if v == 0 else v if v < 16 else pal60.index(pal73[v - 15]) for v in row] for row in sq]
                pal = 0x60
            tile = rom.add_sprite_tile(px, why="brick curtain", share=True) if used else 0x80
            words += [tile, pal << 8 if used else 0]
            # its see-through part (the window) shut: black (palette 0x73's colour 14)
            if any(sq[y][x] == 0 for y in range(16) for x in range(16) if 16 * k + x < 136):
                if own60:
                    raise SystemExit("%s: the 16 x 16 square at x %d, y %d has see-through pixels next to palette "
                                     "0x60's own colours (the window can only be shut in black from 0x73)"
                                     % (CURTAIN_ART, 16 * k, 16 * r))
                shut = [[(BLACK_73 if v == 0 and 16 * k + x < 136 else
                          0 if v == 0 else v - 15 if v >= 16 else pal73.index(pal60[v])) for x, v in enumerate(row)]
                        for row in sq]
                window += [FRAME_SPRITE * 64 + 64 * k + 2 * (CURTAIN_ROW + r), tile, pal << 8 if used else 0,
                           rom.add_sprite_tile(shut, why="brick curtain, its window shut", share=True), 0x73 << 8]
    table = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in words) + "\n", why="brick curtain: its tiles")
    window_table = rom.place_code("    dc.w " + ",".join("0x%X" % w for w in window) + "\n",
                                  why="brick curtain: its window's squares (VRAM, open, shut)")
    # a tile that shows it's in place: the last one added (its number changes whenever the art does)
    check = max((i for i in range(0, len(words), 2) if words[i] != 0x80), key=lambda i: words[i])
    check_at = FRAME_SPRITE * 64 + 2 * CURTAIN_ROW + (check // 36) * 64 + (check % 36)
    assert words[check] != 0x80

    assert rom.u16(LIST) == 0x4EB9
    list130 = rom.u32(LIST + 2)
    lst = rom.place_code(
        f"    jsr 0x{list130:X}\n"
        f"    tst.b 0x{PLUS:X}\n"
        "    beq.w 99f\n"
        "    movem.l %d0-%d3/%a0/%a2/%a4,-(%sp)\n"
        "    lea 0x3C0000,%a4\n"
        "    move.w #1,4(%a4)\n"
        f"    tst.b 0x{FRAME_SHOWN:X}\n"
        "    bne.w 1f\n"
        f"    tst.b 0x{CURTAIN_ON:X}\n"          # off a floor: the stone chain back as the game left it
        "    beq.w 9f\n"
        f"    clr.b 0x{CURTAIN_ON:X}\n"
        f"    move.w #0x{0x8200 + STONE:X},(%a4)\n"
        f"    move.w 0x{STONE_Y:X},2(%a4)\n"
        "    bra.w 9f\n"
        f"1:  tst.b 0x{CURTAIN_ON:X}\n"
        "    bne.w 2f\n"
        f"    move.b #1,0x{CURTAIN_ON:X}\n"
        f"    move.b #0xFF,0x{WINDOW_SHUT:X}\n"      # on a floor: the stone chain's place as it is now...
        f"    move.w #0x{0x8200 + STONE:X},(%a4)\n"
        f"    move.w 2(%a4),0x{STONE_Y:X}\n"
        f"2:  move.w #0x{0x8200 + STONE:X},(%a4)\n"  # ...or as the well's scroll has just set it (shown)...
        "    move.w 2(%a4),%d0\n"
        "    move.w %d0,%d1\n"
        "    andi.w #0x3F,%d1\n"
        "    beq.w 3f\n"
        f"    move.w %d0,0x{STONE_Y:X}\n"
        "3:  lea 0x100100,%a2\n"               # ...or as the set-up list sets it now (its entry hidden instead)
        "    move.w (%a2)+,%d2\n"
        "    beq.w 6f\n"
        f"4:  cmp.w #0x{STONE - 1:X},(%a2)\n"
        "    bne.w 5f\n"
        f"    move.w 8(%a2),0x{STONE_Y:X}\n"
        "    andi.w #0xFF80,8(%a2)\n"
        "5:  lea 10(%a2),%a2\n"
        "    sub.w #10,%d2\n"
        "    bhi.w 4b\n"
        f"6:  move.w 0x{STONE_Y:X},%d0\n"
        "    move.w %d0,%d1\n"
        "    andi.w #0xFF80,%d0\n"
        f"    move.w #0x{0x8200 + STONE:X},(%a4)\n"  # the stone chain hidden (its y kept)
        "    move.w %d0,2(%a4)\n"
        "    andi.w #0x3F,%d1\n"
        "    beq.w 7f\n"
        "    ori.w #33,%d0\n"                  # the new frame: there, 512 lines (frame, then curtain)...
        "    bra.w 8f\n"
        f"7:  move.w #0x{FRAME_REST:X},%d0\n"   # ...or at rest, if the game has the stone chain hidden
        "8:  lea 0x100100,%a2\n"
        "    move.w (%a2)+,%d2\n"
        "    beq.w 12f\n"
        f"10: cmp.w #0x{FRAME_SPRITE - 1:X},(%a2)\n"  # (patch 130's entry for it, if any this frame)
        "    bne.w 11f\n"
        "    move.w %d0,8(%a2)\n"
        "11: lea 10(%a2),%a2\n"
        "    sub.w #10,%d2\n"
        "    bhi.w 10b\n"
        f"12: move.w #0x{0x8200 + FRAME_SPRITE:X},(%a4)\n"
        "    move.w %d0,2(%a4)\n"
        f"    move.w #0x{check_at:X},(%a4)\n"    # the curtain's tiles, if they're not there
        f"    cmp.w #0x{words[check]:X},2(%a4)\n"
        "    beq.w 15f\n"
        f"    lea 0x{table:X},%a0\n"
        f"    move.w #0x{FRAME_SPRITE * 64 + 2 * CURTAIN_ROW:X},%d1\n"
        "    moveq #8,%d3\n"
        "13: move.w %d1,(%a4)\n"
        "    moveq #17,%d2\n"
        "14: move.w (%a0)+,2(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        "    dbra %d2,14b\n"
        "    add.w #64,%d1\n"
        "    dbra %d3,13b\n"
        f"    move.b #0xFF,0x{WINDOW_SHUT:X}\n"  # (its window as drawn: open)
        f"15: move.w #0x{STONE_WINDOW:X},(%a4)\n"  # the window: shut or open, as the stone chain's
        "    moveq #0,%d0\n"
        f"    cmp.w #0x{WINDOW_OPEN:X},2(%a4)\n"
        "    beq.w 16f\n"
        "    moveq #1,%d0\n"
        f"16: cmp.b 0x{WINDOW_SHUT:X},%d0\n"
        "    beq.w 9f\n"
        f"    move.b %d0,0x{WINDOW_SHUT:X}\n"
        f"    lea 0x{window_table:X},%a0\n"
        f"    move.w #{len(window) // 5 - 1},%d3\n"
        "17: move.w (%a0)+,(%a4)\n"
        "    tst.b %d0\n"
        "    beq.w 18f\n"
        "    addq.l #4,%a0\n"
        "    move.w (%a0)+,2(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        "    bra.w 19f\n"
        "18: move.w (%a0)+,2(%a4)\n"
        "    move.w (%a0)+,2(%a4)\n"
        "    addq.l #4,%a0\n"
        "19: dbra %d3,17b\n"
        "9:  movem.l (%sp)+,%d0-%d3/%a0/%a2/%a4\n"
        "99: rts\n",
        why="1P Plus curtain: the new frame carries it, sliding as the stone frame would")
    rom.write(LIST, jsr(lst), expect=jsr(list130), why="set-up list: the curtain")
