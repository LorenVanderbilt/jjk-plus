NAME = "black-side-bars"
DESCRIPTION = "black instead of gray bars at the screen's left and right edges"

# The gray bars are the fix layer's outermost columns (0 and 39, 8 px each). The BIOS's FIX_CLEAR (0xC004C2) puts
# the blank tile 0xFF in columns 1-38 and tile 0x20 in columns 0 and 39 - in this game's S ROM tile 0x20 is solid
# colour 2, gray (palette 0 colour 2 = 0x0888). Those columns are a mask, not just a border: sprites reach the
# screen edges (the scenery, the logo letters flying in), and a see-through tile there showed them flickering.
# On the AES every one of the game's FIX_CLEAR calls now does the same clear itself, with fix tile 0x000 in the edge
# columns instead: solid colour 1, and palette 0's colour 1 is black (0x0000 - polled through the attract loop and
# 24 floors of play; only the BIOS boot logo changes it). Doing the whole clear (rather than fixing the edges after
# the BIOS's) means the gray is never on screen, not even for the frame a clear happens in.
# No graphics or palettes are changed. (The MVS called the BIOS and kept its gray bars, until patch 590.)
FIX_CLEAR = 0xC004C2
FIX_CLEAR_CALLS = [0x1186, 0x6F8A, 0x6FDC, 0x7204, 0x75CA]   # jsr 0xC004C2
SYSTEM_MODE = 0x10FD82     # BIOS: 0 on the AES (the patches' checks: 0 on both since patch 590)
BLACK = 0x0000             # fix tile 0x000, palette 0: solid colour 1 = black
BLANK = 0x00FF             # fix tile 0xFF: transparent (what FIX_CLEAR puts everywhere else)


def apply(rom):
    clear = rom.place_code(
        "    tst.b 0x%X\n"
        "    beq.s 1f\n"
        "    jmp 0x%X\n"                   # MVS: the BIOS's clear, as before
        "1:  movem.l %%d0-%%d1/%%a0,-(%%sp)\n"
        "    lea 0x3C0000,%%a0\n"
        "    move.w #1,4(%%a0)\n"          # VRAM step 1: column by column, 32 rows each
        "    move.w #0x7000,(%%a0)\n"
        "    moveq #31,%%d0\n"
        "2:  move.w #0x%X,2(%%a0)\n"       # column 0: black
        "    dbf %%d0,2b\n"
        "    move.w #38*32-1,%%d0\n"
        "3:  move.w #0x%X,2(%%a0)\n"       # columns 1-38: blank
        "    dbf %%d0,3b\n"
        "    moveq #31,%%d0\n"
        "4:  move.w #0x%X,2(%%a0)\n"       # column 39: black
        "    dbf %%d0,4b\n"
        "    movem.l (%%sp)+,%%d0-%%d1/%%a0\n"
        "    rts\n" % (SYSTEM_MODE, FIX_CLEAR, BLACK, BLANK, BLACK),
        why="FIX_CLEAR on the AES: the same clear, with black (tile 0x000) instead of gray in columns 0 and 39")
    for site in FIX_CLEAR_CALLS:
        rom.write(site, bytes.fromhex("4EB9") + clear.to_bytes(4, "big"),
                  expect=bytes.fromhex("4EB900C004C2"), why="FIX_CLEAR call: black edge columns on the AES")
