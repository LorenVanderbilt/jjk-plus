NAME = "sound-test"
DESCRIPTION = "Home console (AES): OPTIONS' SOUND line opens a SOUND TEST screen - MUSIC, VOICE and SOUND FX lists"

# The user (2026-11-21): the sound test as a screen of its own, from OPTIONS, with music, voices and sound effects
# listed apart (as in the user's other games), and no silent entries. OPTIONS' line 3 (patch 080's "SOUND xx") now
# reads SOUND TEST; A (or Start) there opens:
#                            SOUND TEST
#                           MUSIC    01/41 02     Left / Right: through that list (held: repeats); A plays it,
#                           VOICE    01/04 EE     B or C stops all sound. Shown: which / how many, then the
#                           SOUND FX 01/31 60     sound's number (hex - docs/sound_list.csv's)
#                           BACK                  A: back to OPTIONS
#                           A PLAYS   B STOPS
# The lists come from measuring every command alone from silence (2026-11-21: a Lua tap on the sound CPU's writes to
# the YM2610 - which channels key on, and which ADPCM samples, by address). The rest are left out:
#  * 106 commands make no sound at all (0x8D-0xB7 among them: patch 080's list still had 30 of those).
#  * 0x8B-0xBF run past the end of the driver's table of long samples: junk addresses, clicks at most.
#  * 0x80-0x8A each play one of the songs' long instrument samples (a held piano / string / pad note), and
#    0xC0-0xD6, 0xF2, 0xF7-0xFA one of their short ones (drums, bass notes, orchestra hits): the songs' building
#    blocks, not sounds of their own. (The short samples are stored in that order: instruments first, then from
#    0xD7 the effects and voices.)
#  * Copies: 0xE9 0xEA 0xEC 0xED 0xEF 0xF0 play 0xE4's sample (the dialogue's typing), 0xFF plays 0xFE's, and 0xFB /
#    0xFC are the two halves of 0x47 (the title logo's flash). 0x5F is the Neo Geo start-up tune again (0x02's, four
#    of ~5000 sound chip writes differ).
# Voices: the four speech samples (seen in their spectrograms - the rest are drums, tones and sweeps): the kid's
# voice, chosen by kid and the console's region (table 0x8BAA) - English Rad, Am, then Japanese Rad, Am.
MUSIC = [0x02, 0x23, 0x25, 0x26, 0x27, 0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30, 0x32, 0x33, 0x34,
         0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x40, 0x41, 0x42, 0x43, 0x44, 0x45,
         0x46, 0x48, 0x49, 0x4A, 0x4C, 0x4D, 0x4F]
VOICE = [0xEE, 0xF1, 0xE8, 0xEB]
SOUND_FX = [0x60, 0x61, 0x62, 0x63, 0x64, 0x65, 0x7F, 0x47, 0xD7, 0xD8, 0xD9, 0xDA, 0xDB, 0xDC, 0xDD, 0xDE, 0xDF,
            0xE0, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xF3, 0xF4, 0xF5, 0xF6, 0xFD, 0xFE]
STOP = 0x20                     # stops the music (patch 080's C)
LABELS = ["MUSIC", "VOICE", "SOUND FX", "BACK"]
ROWS = [12, 14, 16, 20]         # the lines' rows (OPTIONS' first is 12, the heading 4 above)
HINT, HINT_ROW = "A PLAYS   B STOPS", 24
SOUND_LINE = 3                  # OPTIONS' line that opens it
WIDTH = 17                      # letters a line holds (after the arrow)
SOUND_MENU = 3                  # patch 040's MENU: 3 = the sound test (1 the main menu, 2 OPTIONS)
SCURSOR = 0x10C090              # spare RAM: the sound test's line
SINDEX = 0x10C091               # spare RAM (3 bytes): where each list is
SREPEAT = 0x10C094              # spare RAM: frames Left / Right has been held
LINEBUF = 0x10C0A0              # spare RAM (WIDTH words): the line being built

import importlib.util, os


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(__file__), file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


p040 = _load("p040", "040_title_menu.py")
p080 = _load("p080", "080_options_difficulty_sound.py")


def apply(rom):
    m = p040
    assert len(set(MUSIC + VOICE + SOUND_FX)) == len(MUSIC + VOICE + SOUND_FX)
    assert all(len(l) < 100 for l in (MUSIC, VOICE, SOUND_FX))
    font = dict(m.SMALL, **{"/": 0x0A28})
    words = lambda text: ", ".join("0x%04X" % font[c] for c in text.ljust(WIDTH))
    at = lambda row, col: 0x7000 + col * 32 + row
    col = m.OPTIONS_COLUMN
    fix_clear = rom.u32(m.FIX_CLEAR_CALL + 2)

    # patch 100's main menu hands everything else on with its first jmp (420's OPTIONS wrapper now)
    assert rom.u16(m.TITLE_WAIT) == 0x4EF9
    menu100 = rom.u32(m.TITLE_WAIT + 2)
    old = next(a for a in range(menu100, menu100 + 128, 2) if rom.u16(a) == 0x4EF9)
    nxt = rom.u32(old + 2)

    queue = lambda what: (f"    movem.l %d0-%d1/%a0,-(%sp)\n    move.b {what},0x{m.SOUND_COMMAND:X}\n"
                          f"    jsr 0x{m.QUEUE_SOUND:X}\n    movem.l (%sp)+,%d0-%d1/%a0\n")
    clear = f"""
    movem.l %d0-%d7/%a0-%a5,-(%sp)     | (as OPTIONS does: objects, sprites, fix layer)
    lea 0x10E000,%a0
    moveq #17,%d0
98: clr.w (%a0)
    lea 128(%a0),%a0
    dbf %d0,98b
    jsr 0x12A4
    jsr 0x{fix_clear:X}
    jsr 0x1278
    movem.l (%sp)+,%d0-%d7/%a0-%a5
"""
    hexdigits = ", ".join("0x%04X" % font[c] for c in "0123456789ABCDEF")
    code = rom.place_code(f"""
    tst.b 0x{m.SYSTEM_MODE:X}
    bne.w 9f
    cmp.b #{SOUND_MENU},0x{m.MENU:X}
    beq.w soundtest
    cmp.b #2,0x{m.MENU:X}
    bne.w 9f
    movem.l %d0-%d3/%a0-%a1,-(%sp)     | OPTIONS
    move.w 0x{m.P1_HELD:X},%d2         | (P1's held and new presses, P2's: put back after)
    move.w 0x{m.P2_HELD:X},%d3
    cmp.b #{SOUND_LINE},0x{m.CURSOR:X}
    bne.w 2f
    move.b 0x{m.P1_NEW:X},%d1          | on SOUND TEST: A or Start opens it...
    or.b 0x{m.P2_NEW:X},%d1
    tst.b 0x{m.SELECT:X}
    beq.w 1f
    clr.b 0x{m.SELECT:X}
    bset #4,%d1
1:  btst #4,%d1
    beq.w 1f
    move.b #{SOUND_MENU},0x{m.MENU:X}
    clr.b 0x{SCURSOR:X}
    clr.w 0x{m.IDLE:X}
{clear}
    move.w #60,232(%a6)
    bra.w draw                         | (this A press only opens it)
1:  and.b #0x23,0x{m.P1_NEW:X}         | ...and 080 doesn't see Left / Right / A / C / D there (Up, Down, B: as before)
    and.b #0x23,0x{m.P2_NEW:X}
    and.b #0xF3,0x{m.P1_HELD:X}
    and.b #0xF3,0x{m.P2_HELD:X}
2:  jsr 0x{nxt:X}
    move.w %d2,0x{m.P1_HELD:X}
    move.w %d3,0x{m.P2_HELD:X}
    cmp.b #2,0x{m.MENU:X}
    bne.w 3f
    lea optline,%a1                    | still in OPTIONS: its line 3 reads SOUND TEST
    move.w #0x{at(p080.OPTIONS_ROW + SOUND_LINE * p080.OPTIONS_GAP, col):X},%d0
    moveq #{SOUND_LINE},%d1
    move.b 0x{m.CURSOR:X},%d2
    bsr.w line
3:  movem.l (%sp)+,%d0-%d3/%a0-%a1
    rts
9:  jmp 0x{nxt:X}

soundtest:
    move.w #60,232(%a6)                | keep the title step going
    movem.l %d0-%d3/%a0-%a1,-(%sp)
    move.b 0x{m.P1_NEW:X},%d1          | new presses, either player
    or.b 0x{m.P2_NEW:X},%d1
    move.b 0x{m.P1_HELD:X},%d2         | held
    or.b 0x{m.P2_HELD:X},%d2
    tst.b 0x{m.SELECT:X}
    beq.w 1f
    clr.b 0x{m.SELECT:X}
    bset #4,%d1                        | Start = A
1:  btst #0,%d1                        | Up / Down: the line (round)
    beq.w 2f
    subq.b #1,0x{SCURSOR:X}
    bpl.w 3f
    move.b #{len(LABELS) - 1},0x{SCURSOR:X}
    bra.w 3f
2:  btst #1,%d1
    beq.w 4f
    addq.b #1,0x{SCURSOR:X}
    cmp.b #{len(LABELS) - 1},0x{SCURSOR:X}
    bls.w 3f
    clr.b 0x{SCURSOR:X}
3:
{queue("#0x%X" % m.SOUND_MOVE)}
4:  move.b %d1,%d0                     | B or C: stop
    and.b #0x60,%d0
    beq.w 5f
{queue("#0x%X" % STOP)}
5:  moveq #0,%d0
    move.b 0x{SCURSOR:X},%d0
    cmp.b #{len(LABELS) - 1},%d0
    bne.w 6f
    btst #4,%d1                        | BACK: A goes back to OPTIONS (on SOUND TEST)
    beq.w draw
{queue("#0x%X" % STOP)}
    move.b #2,0x{m.MENU:X}
    move.b #{SOUND_LINE},0x{m.CURSOR:X}
    clr.w 0x{m.IDLE:X}
{clear}
    bra.w done
6:  lea 0x{SINDEX:X},%a1               | a list's line: d0 = which list, (a1) its place
    add.w %d0,%a1
    lea counts,%a0
    moveq #0,%d3
    move.b (%a0,%d0.w),%d3             | d3 = how many
    btst #4,%d1                        | A plays it (a song: the music stopped first)
    beq.w 7f
    move.w %d2,-(%sp)
    bsr.w command
    tst.w %d0
    bne.w 1f
{queue("#0x%X" % STOP)}
1:
{queue("%d2")}
    move.w (%sp)+,%d2
7:  bsr.w leftright                    | Left / Right: the next / previous (round)
    tst.w %d0
    beq.w draw
    moveq #0,%d1
    move.b (%a1),%d1
    add.w %d0,%d1
    bpl.w 1f
    add.w %d3,%d1
1:  cmp.w %d3,%d1
    blo.w 2f
    sub.w %d3,%d1
2:  move.b %d1,(%a1)
draw:
    lea heading,%a1
    move.w #0x{at(ROWS[0] - 4, col):X},%d0
    moveq #-1,%d1
    move.b 0x{SCURSOR:X},%d2
    bsr.w line
    lea hint,%a1
    move.w #0x{at(HINT_ROW, col):X},%d0
    bsr.w line
    moveq #0,%d3                       | the lists' lines
1:  move.w %d3,%d0
    lea 0x{LINEBUF:X},%a0
    lea labels,%a1
    mulu #{2 * WIDTH},%d0
    add.w %d0,%a1
    moveq #{WIDTH - 1},%d0
2:  move.w (%a1)+,(%a0)+
    dbf %d0,2b
    cmp.w #{len(LABELS) - 1},%d3
    beq.w 4f
    lea 0x{LINEBUF + 2 * 9:X},%a0      | after the label: which / how many, then the number
    lea 0x{SINDEX:X},%a1
    moveq #0,%d1
    move.b (%a1,%d3.w),%d1
    addq.w #1,%d1
    bsr.w decimal
    move.w #0x{font["/"]:X},(%a0)+
    lea counts,%a1
    moveq #0,%d1
    move.b (%a1,%d3.w),%d1
    bsr.w decimal
    move.w #0x{font[" "]:X},(%a0)+
    move.l %a0,-(%sp)
    move.w %d3,%d0
    bsr.w command
    move.l (%sp)+,%a0
    lea hexdigits,%a1
    moveq #0,%d1
    move.b %d2,%d1
    lsr.w #4,%d1
    add.w %d1,%d1
    move.w (%a1,%d1.w),(%a0)+
    and.w #15,%d2
    add.w %d2,%d2
    move.w (%a1,%d2.w),(%a0)+
4:  lea rows,%a1
    move.w %d3,%d0
    add.w %d0,%d0
    move.w (%a1,%d0.w),%d0
    lea 0x{LINEBUF:X},%a1
    move.w %d3,%d1
    move.b 0x{SCURSOR:X},%d2
    bsr.w line
    addq.w #1,%d3
    cmp.w #{len(LABELS)},%d3
    blo.w 1b
done:
    movem.l (%sp)+,%d0-%d3/%a0-%a1
    rts

| command: d0 = a list (0-2) -> d2 = its sound's number; d0 = 0 for MUSIC (else not)
command:
    movem.l %d1/%a0-%a1,-(%sp)
    lea 0x{SINDEX:X},%a1
    moveq #0,%d1
    move.b (%a1,%d0.w),%d1
    lea lists,%a0
    move.w %d0,%d2
    add.w %d2,%d2
    add.w %d2,%d2
    move.l (%a0,%d2.w),%a0
    moveq #0,%d2
    move.b (%a0,%d1.w),%d2
    movem.l (%sp)+,%d1/%a0-%a1
    rts
| decimal: d1 = 0-99 -> two digit tiles at (a0)+
decimal:
    ext.l %d1
    divu #10,%d1
    add.w #0x{font["0"]:X},%d1
    move.w %d1,(%a0)+
    swap %d1
    add.w #0x{font["0"]:X},%d1
    move.w %d1,(%a0)+
    rts
| leftright: d1 = new presses, d2 = held -> d0 = -1 / 0 / +1 (a press, or held: repeating)
leftright:
    moveq #0,%d0
    btst #2,%d1
    beq.w 1f
    moveq #-1,%d0
1:  btst #3,%d1
    beq.w 2f
    moveq #1,%d0
2:  move.b %d2,%d1
    and.b #0x0C,%d1
    bne.w 3f
    clr.b 0x{SREPEAT:X}
    rts
3:  addq.b #1,0x{SREPEAT:X}
    cmp.b #{m.REPEAT_AFTER},0x{SREPEAT:X}
    blo.w 4f
    subq.b #{m.REPEAT_EVERY},0x{SREPEAT:X}
    moveq #1,%d0
    btst #2,%d2
    beq.w 4f
    moveq #-1,%d0
4:  rts
| line: d0 = VRAM address of the arrow column, a1 = the line's tile words, d1 = this line's number, d2 = the cursor
line:
    lea 0x3C0000,%a0
    move.w #32,4(%a0)
    move.w %d0,(%a0)
    move.w #0x{m.ARROW:X},%d0
    cmp.b %d2,%d1
    beq.w 1f
    move.w #0x{m.BLANK:X},%d0
1:  move.w %d0,2(%a0)
    moveq #{WIDTH - 1},%d0
2:  move.w (%a1)+,2(%a0)
    dbf %d0,2b
    rts
    .even
lists:   .long music, voice, soundfx
rows:    .word {", ".join("0x%04X" % at(r, col) for r in ROWS)}
labels:  .word {", ".join(words(l) for l in LABELS)}
heading: .word {words(" SOUND TEST")}
hint:    .word {words(HINT)}
optline: .word {words("SOUND TEST")}
hexdigits: .word {hexdigits}
counts:  .byte {len(MUSIC)}, {len(VOICE)}, {len(SOUND_FX)}
music:   .byte {", ".join("0x%02X" % n for n in MUSIC)}
voice:   .byte {", ".join("0x%02X" % n for n in VOICE)}
soundfx: .byte {", ".join("0x%02X" % n for n in SOUND_FX)}
    .even
""", why="the SOUND TEST screen (AES title menu): music, voices and sound effects")
    rom.write(old, bytes.fromhex("4EF9") + code.to_bytes(4, "big"), expect=bytes.fromhex("4EF9") + nxt.to_bytes(4, "big"),
              why="title menu: OPTIONS' SOUND line opens the SOUND TEST (AES)")

    # patch 340's Plus logo stays off OPTIONS (cmp.b #2,MENU ; beq.w <out> ; movem.l ...): off the SOUND TEST too
    # (beq -> bhs: MENU 2 or more)
    logo = bytes.fromhex("0C3900020010C0026700")
    hits, a = [], rom.data.find(logo, 0x30600)
    while a >= 0:
        if rom.u16(a + 12) == 0x48E7:
            hits.append(a)
        a = rom.data.find(logo, a + 2)
    assert len(hits) == 1, "patch 340's check"
    at_logo = hits[0]
    rom.write(at_logo + 8, bytes.fromhex("6400"), expect=bytes.fromhex("6700"),
              why="the title's Plus logo: off the SOUND TEST as off OPTIONS (AES)")
