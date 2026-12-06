NAME = "text"
DESCRIPTION = "the English story, how-to-play and gods' dialogue rewritten (the original game keeps SNK's: patch 590)"
from patchlib import jsr

# From the text review (text/*.csv, the DECISION column): the English story captions, the
# how-to-play pages and the stage-end dialogue, rewritten. On the AES (the MVS too since patch 590, which also keeps it
# to 1P Plus and the story): the game's English tables (story 0x2DBE4, dialogue 0x2C86A, scene scripts 0x2C73A) are
# copied with the new lines, and the three places that pick them (each a "lea table" for the English text) point the AES
# at the copies; the arcade keeps the original. The Japanese text is never touched. The open points, as decided: Moon's
# line shortened to fit ("1a"); the Sun God's halfway speech gets a third box ("2b") and says "how SHE fares" when the
# boy got there first, "how HE fares" for the girl; a hyphen drawn for the font ("TUT-TUT"); the ending's seventh box
# one line shorter (THE TWO starts the next); full stops added; the kids renamed ROD and AMY (their names are only in
# the story). A "/" is a new line. Lines: dialogue 12 letters, 5 a box; story 36, 3; how-to 12, 6. Letters, digits,
# space and . , ! ? ' - only.
STORY = {
    0: "A LONG, LONG TIME AGO...",
    1: "THERE WAS A VILLAGE OF MEN AND A / VILLAGE OF WOMEN. THE TWO VILLAGES / HAD BEEN AT WAR FOR A LONG TIME.",
    2: "THE WAR LEFT ONLY THE ELDERS AND / CHILDREN IN THE VILLAGES.",
    3: "TO END THE FIGHTING, THE SUN GOD / WALLED THE VILLAGES IN AND BUILT A / GIANT TOWER IN THE MIDDLE.",
    4: "INSIDE THE WALLS, SUNLIGHT COULD NO / LONGER REACH THE VILLAGES.",
    5: "SO EACH VILLAGE CHOSE ONE CHILD AND / SENT THEM TO THE TOWER TO PLEAD / WITH THE SUN GOD.",
    6: "THE VILLAGE OF MEN CHOSE ROD, AND / THE VILLAGE OF WOMEN CHOSE AMY.",
    # the how-to-play pages
    7: "CONTROL THE / FALLING / BLOCKS TO / CLEAR AWAY / ROWS.",
    8: "ONCE THE / PATH IS / CLEAR, THE / BALLOON / FLOATS UP.",
    9: "WHEN THE / BALLOON / REACHES THE / TOP, YOU / CLEAR THE / STAGE.",
    10: "IN A PINCH, / USE THE / LIGHTNING / BALL! WATCH / ITS METER.",
}
# By the game's English line number (the review's numbers; after 49 the English has two extra lines, so its 50-53
# are the game's 51, 52, 53, 55). Lines not here are kept.
DIALOGUE = {
    0: "I WANT TO GO / TO THE SUN / GOD.",                                  # the boy, to each god
    1: "PLEASE LET / ME PASS.",
    4: "HEY, YOU! / WHERE DO YOU / THINK YOU / ARE?!",                       # Mercury
    5: "UGH, FINE. / HERE'S THE / KEY TO / UPSTAIRS.",
    6: "WATCH / YOURSELF UP / THERE, KID!",
    8: "I'VE HEARD / STORIES OF A / BRAVE CHILD. / TAKE THIS / KEY.",       # Moon
    9: "I AM THE GOD / OF MARS. NO / AUTOGRAPHS, / PLEASE.",                  # Mars
    10: "PROVE YOUR / WORTH TO / PASS ME!",
    11: "HMPH. YOU / DID OK, HERE / IS YOUR / PRIZE.",
    12: "AND TAKE / THIS TOO.",
    13: "YEESH, WAS / THAT YOUR / BEST?",
    14: "HERE'S THE / KEY TO THE / NEXT FLOOR.",
    15: "GO ON BEFORE / I CHANGE MY / MIND.",
    16: "I AM THE / YOUNGER / SISTER OF / THE GODDESS / VENUS.",              # Venus's sister
    17: "YOU'RE DOING / GREAT! TAKE / THIS, AND / HURRY!",
    18: "I AM THE GOD / OF JUPITER.",                                          # Jupiter
    19: "BEYOND HERE / LIES THE / GODS' REALM.",
    21: "WELL DONE! / TAKE THIS / KEY TO / CONTINUE / UPSTAIRS!",
    22: "NOT MUCH / FURTHER NOW. / GIVE IT YOUR / ALL!",
    23: "HOW / PATHETIC... / OH, WELL.",
    24: "IT GETS / MUCH HARDER / FROM HERE.",
    25: "STILL, I'LL / GIVE YOU THE / KEY ANYWAY. / TRY YOUR / BEST.",
    26: "AH, WELCOME! / YOU MADE IT.",                                        # the Sun God, halfway
    27: "BEFORE I / HEAR YOUR / STORY, WE / MUST WAIT.",
    28: "LET US WATCH / HOW SHE / FARES.",                                    # (the boy got there first)
    29: "HI. I'M / LOOKING FOR / THE SUN GOD.",                               # the girl, to each god
    33: "HEY, SHORTY! / YOU CAN'T GO / ANY FURTHER!",                         # Saturn
    34: "HMM, HMM. / VERY WELL, / TAKE THIS / KEY.",
    35: "I AM THE / GODDESS OF / VENUS.",                                     # Venus
    38: "YOU WANT THE / KEY? FACE MY / TRIAL!",                               # Uranus
    39: "WELL, WELL! / NOT BAD AT / ALL!",
    40: "AS I / PROMISED, / HERE'S THE / KEY TO GO / UP.",
    41: "AND TAKE / THIS WITH / YOU TOO.",
    42: "TUT-TUT! / BETTER LUCK / NEXT TIME.",
    43: "STILL, YOU / SHOULD BE / FINE FROM / HERE ON.",
    44: "TAKE THIS / KEY TO GO / UP.",
    46: "TAKE THIS / KEY AND / HURRY!",                                       # Neptune
    48: "BEYOND HERE / LIES THE / GODS' REALM.",                              # Pluto
    49: "YOU MUST / PASS MY / TEST TO GO / ANY FURTHER.",
    51: "NOT BAD! AS / PROMISED, / HERE'S THE / KEY TO GO / UP.",
    52: "HOW / PATHETIC... / OH, WELL.",
    53: "IT WILL / BECOME MORE / DIFFICULT / FROM HERE.",
    55: "STILL, I'LL / GIVE YOU THE / KEY ANYWAY. / GOOD LUCK!",
    56: "GOOD JOB / MAKING IT / ALL THE WAY / UP HERE. / I'VE WATCHED",      # the Sun God, the ending
    57: "YOUR ENTIRE / JOURNEY FROM / THE VERY / BEGINNING.",
    58: "I KNOW YOU / WANTED TO / SAVE YOUR / VILLAGES AND / THAT YOU",
    59: "MADE EVERY / EFFORT TO / GET HERE.",
    62: "IF YOU HAVE / KINDNESS IN / YOUR HEART, / THE DAY WILL / COME WHEN",
    63: "THE TWO / VILLAGES / WILL BECOME / ONE.",
    64: "ONLY THIS / ONCE, WILL I / SAVE YOUR / VILLAGES OUT / OF RESPECT",
    65: "FOR YOUR / COURAGE AND / TENACITY.",
    66: "STAY OUT OF / TROUBLE AND / BE GOOD TO / EACH OTHER / DOWN THERE.",
    67: "TAKE CARE / AND GOOD / DAY.",
    # new lines
    68: "ANOTHER / CHILD IS ON / THE WAY...",                                 # the Sun God, halfway: a third box
    69: "LET US WATCH / HOW HE / FARES.",                                     # (the girl got there first)
}
# The scene scripts changed (by script: the stage, + 6 for the girl): 0x01nn = the god says line nn, 0x00nn = the
# kid; 0x8000 the test (lost: 8 words on), 0x4000 the key, 0xC000 the end.
SCRIPTS = {
    5: [0x011A, 0x011B, 0x0144, 0x011C, 0xC000],                  # the boy's halfway: + the third box
    11: [0x011A, 0x011B, 0x0144, 0x0145, 0xC000],                 # the girl's: "how he fares" (was shared with 5)
    10: [0x012F, 0x0130, 0x0131, 0x8000,                          # Pluto: "THERE YOU ARE!" (50) dropped...
         0x0133, 0x4000, 0x001F, 0xC000, 0, 0, 0, 0,
         0x0134, 0x0135, 0x0137, 0x4000, 0x001F, 0xC000],         # ...and "GOOD LUCK!" (54)
}
HYPHEN = ["........", "........", "........", "........", "........", "........", "........", "..4444..",
          "..4444..", "........", "........", "........", "........", "........", "........", "........"]

DIALOGUE_TABLE, DIALOGUE_LEA = 0x2C86A, 0x8E06   # lea 0x2C86A,%a1 (English)
SCRIPT_TABLE, SCRIPT_LEA = 0x2C73A, 0x5E36       # lea 0x2C73A,%a0 (English)
STORY_TABLE, STORY_LEA = 0x2DBE4, 0x8FA2         # lea 0x2DBE4,%a0 (English)
LINES = 68                                       # the English dialogue's
SCRIPT_COUNT, STORY_COUNT = 13, 13
SPACE = 0x420
SYSTEM_MODE = 0x10FD82                           # BIOS: 0 on the AES (the patches' checks: 0 on both since patch 590)


def apply(rom):
    lea = lambda table, reg: bytes.fromhex("41F9" if reg == "a0" else "43F9") + table.to_bytes(4, "big")

    free = rom.free_fix_tiles                    # the hyphen: a top and bottom fix tile (the font's: n, n + 0x10)
    top = next(n for n in free if n + 0x10 in free)
    free.remove(top)
    free.remove(top + 0x10)
    for k, n in enumerate((top, top + 0x10)):
        rom.put_fix_tile(n, [[int(c, 16) if c != "." else 0 for c in row] for row in HYPHEN[8 * k:8 * k + 8]],
                         why="the big font: a hyphen")
    glyph = {" ": SPACE, ",": 0xA90, ".": 0xA91, "?": 0xA92, "!": 0xA93, "'": 0xC0B, "-": top}
    glyph.update({chr(65 + i): 0xA56 + i for i in range(10)})
    glyph.update({chr(75 + i): 0xA70 + i for i in range(16)})
    glyph.update({str(i): 0xA94 + i for i in range(10)})

    def lines(text, width, most):
        out = [s.strip() for s in text.split("/")]
        for s in out:
            assert len(s) <= width, "too long (%d letters, %d at most): %s" % (len(s), width, s)
            assert all(c in glyph for c in s), "a letter the font hasn't got: %s" % s
        assert len(out) <= most, "%d lines (%d at most): %s" % (len(out), most, text)
        return out

    words = lambda ws: "    dc.w " + ",".join("0x%X" % w for w in ws) + "\n"
    table = lambda ptrs: "    dc.l " + ",".join("0x%X" % p for p in ptrs) + "\n"

    # the dialogue: each line (VRAM address, attribute, then letters; 1 = a new line, 0 = the end)
    old = [rom.u32(DIALOGUE_TABLE + 4 * i) for i in range(LINES)]
    head = rom.data[old[26]:old[26] + 4]          # (the Sun God's - every line's is the same)
    assert all(rom.data[p:p + 4] == head for p in old)
    ptrs = old + [0] * (max(DIALOGUE) + 1 - LINES)
    for n, text in DIALOGUE.items():
        ws = []
        for k, s in enumerate(lines(text, 12, 5)):
            ws += ([1] if k else []) + [glyph[c] for c in s]
        ptrs[n] = rom.place_code(words([int.from_bytes(head[:2], "big"), int.from_bytes(head[2:], "big")] + ws + [0]),
                                 why="text: dialogue line %d" % n)
    dialogue = rom.place_code(table(ptrs), why="text: the dialogue's table")

    # the scripts
    sptrs = [rom.u32(SCRIPT_TABLE + 4 * i) for i in range(SCRIPT_COUNT)]
    for n, ws in SCRIPTS.items():
        sptrs[n] = rom.place_code(words(ws), why="text: scene script %d" % n)
    scripts = rom.place_code(table(sptrs), why="text: the scripts' table")

    # the story and how-to-play (VRAM address, letters a line - 1, lines - 1, then every letter, spaces filled)
    tptrs = [rom.u32(STORY_TABLE + 4 * i) for i in range(STORY_COUNT)]
    for n, text in STORY.items():
        p = tptrs[n]
        w, h = rom.u16(p + 2) + 1, rom.u16(p + 4) + 1
        rows = lines(text, w, h)
        ws = [rom.u16(p), w - 1, h - 1]
        for r in range(h):
            s = rows[r] if r < len(rows) else ""
            ws += [glyph[c] for c in s.ljust(w)]
        tptrs[n] = rom.place_code(words(ws), why="text: story / how-to %d" % n)
    story = rom.place_code(table(tptrs), why="text: the story's table")

    for at, reg, orig, new in ((DIALOGUE_LEA, "a1", DIALOGUE_TABLE, dialogue), (SCRIPT_LEA, "a0", SCRIPT_TABLE, scripts),
                               (STORY_LEA, "a0", STORY_TABLE, story)):
        code = rom.place_code(
            f"    lea 0x{orig:X},%{reg}\n"
            f"    tst.b 0x{SYSTEM_MODE:X}\n"
            "    bne.s 9f\n"
            f"    lea 0x{new:X},%{reg}\n"
            "9:  rts\n",
            why="text: the AES's English table")
        rom.write(at, jsr(code), expect=lea(orig, reg), why="text: the AES's English table (0x%X)" % orig)
