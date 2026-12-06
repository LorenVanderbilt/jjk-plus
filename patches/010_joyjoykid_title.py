NAME = "joyjoykid-title"
DESCRIPTION = "the Japanese Joy Joy Kid title logo instead of Puzzled (the rest stays English)"

# The attract loop's title step (step 3, 0x723E) asks the console's region:
#     0x723E  tst.b 0x10FD83        ; BIOS country code, 0 = Japan
#     0x7244  beq.w 0x7252          ; Japan: build the "Joy... Joy Joy Kid" logo (steps 4-8)
#     0x7248  move.b #17,240(a6)    ; elsewhere: the Puzzled logo (steps 18-19)
#     0x724E  jmp 0x78FA
# Only this one check is changed: on the AES it answers "Japan", so the story, dialogue, voices and everything else
# stay in English. The arcade (MVS) asked the real region, until patch 590 gave it the home console's game.
TITLE_REGION_CHECK = 0x723E
SYSTEM_MODE = 0x10FD82     # BIOS: 0 on the AES, non-zero on the MVS (the patches' checks: 0 on both since patch 590)
COUNTRY = 0x10FD83         # BIOS: 0 Japan, 1 USA, 2 Europe / Asia


def apply(rom):
    check = rom.place_code(
        "    tst.b 0x%X\n"
        "    beq.s 1f\n"                   # AES: Z is set - "Japan"
        "    tst.b 0x%X\n"                 # MVS: the real region
        "1:  rts\n" % (SYSTEM_MODE, COUNTRY),
        why="title logo region check: AES answers Japan (Joy Joy Kid logo), MVS asks the real region")
    rom.write(TITLE_REGION_CHECK, bytes.fromhex("4EB9") + check.to_bytes(4, "big"),
              expect=bytes.fromhex("4A390010FD83"), why="title step: region check now goes through the AES check")
