#!/usr/bin/env python3
"""Make the release files: the web patcher, xdelta patches, and ready-to-copy packages.

    python3 tools/release.py [--name jjkplus-beta1] [--version "Beta 1"] [--publish]

It makes the release build first (tools/hackbuild.py --release: the debugging tools left out), then puts everything
in dist/<name>/ (git-ignored):

    patcher/              the web patcher for this game alone (../neogeo-patcher's page with this release's data): a
                          player drops in their own joyjoy.zip (or Darksoft-style folder), picks a system and
                          downloads a ready package with its README. Patching happens in their browser.
    <name>_patch_kit.zip  the download for players (ngpatcher.kit): the patcher as one offline HTML file, a README,
                          and "patch by hand/": xdelta patches for the MAME set's files and a Darksoft-style folder's,
                          with how to apply them. No game data: shareable.
    private/<system>/     each package the patcher makes, ready-patched, for testing on your own devices only -
                          they hold game data. The same layout and README the patcher's download has.

The packages are defined once, in packages(): release.py builds private/ from that list and writes the same list
into patchdata.js for the patcher, so the two can't drift apart. Ported from Andro Dunos Dev Menu's release tool
(../ad-devmenu); the differences: the AES set's grown C ROMs (1 MB each) for every system, as Blue's Journey Plus,
and two V ROMs (021-v21 is ADPCM-B: at 2 MB in the Darksoft-style vroma0, MiSTer's vromb_offset for joyjoy).
"""
import argparse
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "neogeo-patcher", "tools"))
import ngpatcher    # the shared web patcher's repo, next to this one: its page, and where its data goes

GAME_ID = "jjkplus"                  # the shared patcher's id for this game (games.js, ?game=)
NAME = "Joy Joy Kid Plus"
ORIGINAL = os.path.join(ROOT, "roms", "joyjoy.zip")
BUILT = os.path.join(ROOT, "build", "aes", "joyjoy.zip")       # the AES set: its grown C ROMs work on the MVS too
BUILT_LIST = os.path.join(ROOT, "build", "aes", "neogeo.xml")   # MAME's software list entry for the built files
GAME_FILES = ["021-p1.p1", "021-s1.s1", "021-m1.m1", "021-v11.v11", "021-v21.v21", "021-c1.c1", "021-c2.c2"]
ORIGINAL_FILES = {  # the files the patches apply to (size, CRC32, SHA-1): MAME 0.289's joyjoy
    "021-p1.p1": (524288, "39c3478f", "06ebe54c9c4e14c5c31e770013d58b7162359ecc"),
    "021-s1.s1": (131072, "6956d778", "e3757776d60dc07d8e07c9ca61b223b14732f860"),
    "021-m1.m1": (262144, "5a4be5e8", "552f025ce0d51c25f42e1a81cf0d08376ca5475d"),
    "021-v11.v11": (524288, "66c1e5c4", "7e85420021d4c39c36ed75a1cec567c5610ffce0"),
    "021-v21.v21": (524288, "8ed20a86", "d15cba5eac19ea56fdd4877541f1bb3eb755ebba"),
    "021-c1.c1": (524288, "509250ec", "d6ddb16d8222088f153a85a905bcb99541a5f2cf"),
    "021-c2.c2": (524288, "09ed5258", "6bf50cd10236e29146b49e714a0e0ebcfe30a682"),
}
VROMB_OFFSET = 0x200000             # MiSTer's romsets.xml for joyjoy: vromb_offset="0x200000" (the Pocket core's
                                    # Puzzled.json: V2OFFSET 0x00200000 too)
DARK = {            # the Darksoft-style folder's files from the MAME set's (the patcher reads this too)
    "prom": {"files": ["021-p1.p1"], "swap": False},
    "srom": "021-s1.s1",
    "m1rom": "021-m1.m1",
    "crom": [["021-c1.c1", "021-c2.c2"]],                       # the pair interleaved a word at a time
    "vrom": [["021-v11.v11", 0], ["021-v21.v21", VROMB_OFFSET]],  # v21 (ADPCM-B) at MiSTer's vromb_offset
    "vromSize": VROMB_OFFSET + 0x80000,
    "fpga": "13",   # as Blue's Journey's; the value's meaning isn't documented - unverified for this game
}
BACKBIT_FOLDER = NAME               # the cart's menu shows the folder's name. MAME's sound ROM names are right for
                                    # this game (021-v11 + 021-v21: the cart's ordinary pre-PCM case, unlike Blue's
                                    # Journey's v11 + v22 - ../neogeo-notes/findings.md, "Sound ROM names matter")
MAME_SET = "jjkplus"                # the MAME package's set: its own name in its own list, so a player's original
                                    # joyjoy.zip can sit in the same roms folder without either being mistaken
FBNEO_NAME = "jjkplus"              # the RomData set's zip and .dat
FBNEO_DRIVER = "joyjoy"             # the game's own FBNeo driver: a plain cartridge, the usual BIOS list
FBNEO_TYPES = {"021-p1.p1": "1, BRF_ESS, BRF_PRG", "021-s1.s1": "2, BRF_GRA", "021-c1.c1": "3, BRF_GRA",
               "021-c2.c2": "3, BRF_GRA", "021-m1.m1": "4, BRF_ESS, BRF_PRG", "021-v11.v11": "5, BRF_SND",
               "021-v21.v21": "5, BRF_SND"}
                                    # each file's ROM type, in the driver's order (the RetroArch core's RomData
                                    # parser drops a line without one). As Blue's Journey's: both V ROMs type 5
POCKET_FOLDER = "jjkplus"           # in Assets/ng/common/: its own name, so an original joyjoy folder stays
POCKET_JSON = {                     # Mazamars312's Neo Geo core: a copy of its Puzzled instance file (the core's
    "instance": {                   # dist/Assets/ng/Mazamars312.NeoGeo/Puzzled.json) pointed at POCKET_FOLDER. The
        "magic": "APF_VER_1",       # memory writes set up the sound ROMs (PCM, V2OFFSET, V2MASK).
        "variant_select": {"id": 777, "select": False},
        "data_path": POCKET_FOLDER,
        "data_slots": [{"id": 3, "filename": "srom"}, {"id": 4, "filename": "prom"}, {"id": 5, "filename": "crom0"},
                       {"id": 6, "filename": "m1rom"}, {"id": 7, "filename": "vroma0"}],
        "memory_writes": [{"address": "0xF000030c", "data": "0xFFFFFFFF"},
                          {"address": "0xF0000310", "data": "0x00200000"},
                          {"address": "0xF0000314", "data": "0x0007FFFF"}],
    }
}
MERGE_GAP = 32                      # patch runs closer than this are stored as one


ABOUT = [   # what's new: the players' READMEs and the patch kit's. (the itch page's wording)
    "  It keeps the untouched original and adds 1 PLAYER PLUS. It plays on the home console",
    "  (AES) and on an arcade MVS. AES: press Start to jump in! MVS: insert a coin (or set free",
    "  play) and press Start for the title menu; each game, continue or second player joining in",
    "  uses a credit, as in the original.",
    "",
    "  1 PLAYER PLUS:",
    "    - The full game that ditches the original's split screen in favor of a redesigned,",
    "      larger, better 1 player experience.",
    "    - A bigger well with redrawn blocks, centred on the screen, with an updated HUD.",
    "    - Rotate both ways (A / B), hold a piece (C), hard drop (Up), and the LIGHTNING BALL on D.",
    "    - A ghost piece shows where the falling piece will land (switch it off in the pause menu).",
    "    - The next three pieces shown, a lock delay that gives you more time to move the fallen",
    "      piece, and smoother animations.",
    "    - An in-game pause menu that includes RESUME, GHOST ON / OFF, RESTART, QUIT.",
    "    - Its own redesigned character select set in the story's world, its own how-to-play, and",
    "      the gods' scenes and the ending redrawn for the new layout, with the gods' dialogue",
    "      retranslated.",
    "",
    "  In every mode:",
    "    - The Japanese Joy Joy Kid title + logo for every region, shaded, with \"Plus\" floating up",
    "      under it.",
    "    - Boots straight to the title (the story plays if you wait); a button skips the logo's",
    "      build-up.",
    "    - A title menu: ORIGINAL GAME, 1 PLAYER PLUS and OPTIONS (difficulty, and a sound test",
    "      with the music, voices and sound effects).",
    "    - The opening story retranslated. The original game keeps SNK's English everywhere else.",
    "    - High-score names with 4 letters; the name entry has more time, digits, and B to go back",
    "      a letter.",
    "",
    "  This is a beta: please report anything that looks or plays wrong.",
]


def readme(system, version, contents, steps, trouble, private=False):
    """A package's README.txt: what it is, what's in it, where it goes, what to do if it doesn't work."""
    rule = "=" * 70
    lines = ["%s - %s - %s" % (NAME, version, system), rule, "",
             "Joy Joy Kid Plus is a fan update of Puzzled / Joy Joy Kid (SNK, 1990), the falling-block puzzler,",
             "for the Neo Geo (AES and MVS): a new 1 PLAYER PLUS mode with modern controls on a bigger,",
             "redrawn screen, a title menu, a retranslated story and many fixes.",
             "",
             ("These files were patched for testing on your own devices. They contain the game's data: don't share"
              " them." if private else
              "This package was made from your own copy of the game, in your browser. It contains the game's data:"
              " please don't share it - point people to the patcher instead."), "",
             "WHAT'S IN IT", ""]
    lines += ["  %s" % c for c in contents]
    lines += ["", "HOW TO PLAY IT", ""]
    for i, step in enumerate(steps):                    # (a step's later lines: a command, a note, under it)
        first, *more = step.split("\n")
        lines += ["  %d. %s" % (i + 1, first)] + ["     " + m for m in more]
    lines += ["", "WHAT'S NEW", ""] + ABOUT
    lines += ["", "IF SOMETHING'S WRONG", ""]
    lines += ["  - %s" % t for t in trouble]
    lines += ["", "Found a problem? Please report it on the %s page, with a screenshot if you can." % NAME, "",
              "Puzzled / Joy Joy Kid (c) 1990 SNK. %s is an unofficial fan project by Loren Vanderbilt III, not"
              " affiliated with or endorsed by SNK." % NAME, ""]
    return "\n".join(_wrap(l) for l in lines)


def _wrap(line, width=100):
    """Hard-wrap one README line, keeping its indent on the continuation lines."""
    if len(line) <= width:
        return line
    body = line.lstrip()
    indent = " " * (len(line) - len(body))
    lead = indent + ("   " if body[:2] in ("- ",) or body[:1].isdigit() else "")
    out, cur = [], indent
    for word in body.split(" "):
        if len(cur) + len(word) + 1 > width and cur.strip():
            out.append(cur.rstrip())
            cur = lead
        cur += word + " "
    out.append(cur.rstrip())
    return "\n".join(out)


def packages(version, private=False):
    """Every system's package: {id, label, note, download, entries: [[path, kind, arg]], next: [steps]}.
    kind "file": a MAME file (by its name); "darksoft": a Darksoft-style file (prom, crom0 ...); "zip": a zip of
    the MAME files named in arg; "text": arg itself; "list": MAME's software list entry; "dat": the FBNeo RomData file."""
    def pkg(id_, label, note, download, entries, system, contents, steps, trouble):
        entries = entries + [["README.txt", "text", readme(system, version, contents, steps, trouble, private)]]
        return {"id": id_, "label": label, "note": note, "download": download, "entries": entries, "next": steps}

    dark = ["prom", "srom", "m1rom", "crom0", "vroma0", "fpga"]
    fb = FBNEO_NAME
    return [
        pkg("retroarch", "RetroArch", "FinalBurn Neo core: Android, PC, Mac, handhelds",
            "JoyJoyKidPlus-RetroArch.zip",
            [["%s.zip" % fb, "zip", GAME_FILES], ["%s.dat" % fb, "dat", None]],
            "RetroArch (FinalBurn Neo)",
            ["%s.zip  the patched game" % fb,
             "%s.dat  tells FinalBurn Neo how to run it - keep it next to %s.zip" % (fb, fb),
             "README.txt   this file"],
            ["Copy %s.zip and %s.dat into the folder with your other Neo Geo games, side by side. The Neo Geo"
             " BIOS, neogeo.zip, needs to be in that folder or in RetroArch's system folder." % (fb, fb),
             "In RetroArch, choose Load Content, pick %s.zip and the core \"Arcade (FinalBurn Neo)\". It starts as"
             " an arcade MVS: insert a coin, then Start." % fb,
             "For the home console: Quick Menu > Core Options, set the BIOS to an AES BIOS, or a Universe BIOS with"
             " its mode on AES. Then Quick Menu > Restart."],
            ["\"Error loading bios!\" / \"Failed initializing driver\": the BIOS chosen in the core options isn't in"
             " your neogeo.zip. Choose another (RetroArch's log lists the ones it found).",
             "\"Romset is unknown\": %s.dat isn't in the same folder as %s.zip, or the FinalBurn Neo core is older"
             " than mid-2024. Update it with Online Updater > Update Installed Cores." % (fb, fb),
             "Tested in RetroArch (FinalBurn Neo) on Android handhelds."]),
        pkg("mame", "MAME", "On a computer: Windows, Mac, Linux",
            "JoyJoyKidPlus-MAME.zip",
            [["%s/%s.zip" % (MAME_SET, MAME_SET), "zip", GAME_FILES], ["%s/neogeo.xml" % MAME_SET, "list", None]]
            + launchers(),
            "MAME",
            ["%s/%s.zip                     the patched game" % (MAME_SET, MAME_SET),
             "%s/neogeo.xml                  MAME's list entry for it, so MAME accepts the patched files" % MAME_SET,
             "%s/Play home console AES.bat   double-click to play (Windows), and the same for the arcade MVS"
             % MAME_SET,
             "%s/Play home console AES.command   the same on a Mac" % MAME_SET,
             "README.txt                         this file"],
            ["Put the %s folder inside your MAME folder (the one with mame.exe, or mame on a Mac, and the roms"
             " folder). Your Neo Geo BIOS files go in roms as usual: neogeo.zip, and aes.zip for the home console."
             % MAME_SET,
             "Double-click \"Play home console AES\" (.bat on Windows, .command on a Mac) in the %s folder. Or"
             " \"Play arcade MVS\" for the arcade machine: coin with 5, start with 1." % MAME_SET,
             "Mac: the first time, macOS may refuse to open the .command file because it was downloaded. Open"
             " System Settings > Privacy & Security, scroll down and click Open Anyway, then double-click it again.",
             "Or type it yourself, in a terminal in your MAME folder:\n"
             "  mame aes -hash %s -rompath \"%s;roms\" -cart %s\n"
             "  mame ng_mv4f -hash %s -rompath \"%s;roms\" -cart1 %s\n"
             "(roms being the folder with your BIOS files; give its full path if it's somewhere else)."
             % ((MAME_SET,) * 6)],
            ["\"mame joyjoy\" plays your original game, not this one: use a launcher or the commands above.",
             "\"not found\" or wrong checksums: MAME isn't reading %s/neogeo.xml. Check the %s folder is inside"
             " your MAME folder, or that -hash points at it." % (MAME_SET, MAME_SET),
             "\"Required files are missing\" for aes or ng_mv4f: the BIOS (aes.zip or neogeo.zip) isn't in roms.",
             "Tested with MAME 0.289."]),
        pkg("backbit", "BackBit Platinum", "A real Neo Geo, with the BackBit flash cart",
            "JoyJoyKidPlus-BackBit.zip",
            [["%s/%s" % (BACKBIT_FOLDER, n), "file", n] for n in GAME_FILES],
            "BackBit Platinum cart",
            ["%s/  the game's files, ready for the cart" % BACKBIT_FOLDER,
             "README.txt  this file"],
            ["Copy the \"%s\" folder into the NeoGeo folder on the cart's SD card. Putting it inside a genre"
             " folder is fine." % BACKBIT_FOLDER,
             "In the cart's menu, set Arcade Mode to AES for the home console, or leave it on MVS for the arcade.",
             "Choose %s from the cart's menu." % BACKBIT_FOLDER],
            ["Copying from a Mac adds hidden \"._\" files the cart can pick up by mistake. Eject the card properly,"
             " or run dot_clean on the folder first.",
             "Tested on a BackBit Platinum cart on a CMVS, in both AES and MVS mode."]),
        pkg("mister", "MiSTer", "The NeoGeo core, Darksoft-style folder",
            "JoyJoyKidPlus-MiSTer.zip",
            [["joyjoy/%s" % n, "darksoft", n] for n in dark],
            "MiSTer (NeoGeo core)",
            ["joyjoy/      the patched game in the Darksoft-style layout the NeoGeo core reads",
             "README.txt   this file"],
            ["If you already have Puzzled in games/NeoGeo/joyjoy, move it somewhere else first: this folder"
             " takes its place.",
             "Copy the joyjoy folder into games/NeoGeo/ on the MiSTer's SD card.",
             "Load it in the NeoGeo core and set the system type to AES in the core's menu (MVS works too)."],
            ["Not tested on a MiSTer yet: it should work, but please report how it goes."]),
        pkg("pocket", "Analogue Pocket", "Mazamars312's Neo Geo core",
            "JoyJoyKidPlus-AnaloguePocket.zip",
            [["Assets/ng/common/%s/%s" % (POCKET_FOLDER, n), "darksoft", n] for n in dark if n != "fpga"]
            + [["Assets/ng/Mazamars312.NeoGeo/%s.json" % NAME, "text", json.dumps(POCKET_JSON, indent=4) + "\n"]],
            "Analogue Pocket (Mazamars312's Neo Geo core)",
            ["Assets/ng/common/%s/  the patched game (Darksoft-style files)" % POCKET_FOLDER,
             "Assets/ng/Mazamars312.NeoGeo/%s.json  tells the core where the game is" % NAME,
             "README.txt  this file",
             "Your original Puzzled (Assets/ng/common/joyjoy) is left as it is."],
            ["Set up Mazamars312's Neo Geo core first if you haven't: its BIOS files go in Assets/ng/common/.",
             "Copy the Assets folder onto the root of the Pocket's SD card. It merges with the Assets folder"
             " already there.",
             "On the Pocket, open the Neo Geo core and choose %s." % NAME,
             "For the home console: press the Home button, then Core Settings > MVS/AES, and choose AES. The core"
             " restarts."],
            ["The game doesn't appear: check the .json file is in Assets/ng/Mazamars312.NeoGeo/ and the game's"
             " files in Assets/ng/common/%s/." % POCKET_FOLDER,
             "Tested on an Analogue Pocket (Mazamars312's Neo Geo core)."]),
    ]


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def crc(data):
    return "%08x" % (zlib.crc32(data) & 0xFFFFFFFF)


def darksoft(files):
    """The Darksoft-style folder's files from a MAME set's (DARK): {name: bytes}."""
    def interleave(a, b):
        return b"".join(a[i:i + 2] + b[i:i + 2] for i in range(0, len(a), 2))
    p = b"".join(files[n] for n in DARK["prom"]["files"])
    if DARK["prom"]["swap"]:
        p = p[len(p) // 2:] + p[:len(p) // 2]
    vrom = bytearray(DARK["vromSize"])
    for name, at in DARK["vrom"]:
        vrom[at:at + len(files[name])] = files[name]
    return {
        "prom": p,
        "srom": files[DARK["srom"]],
        "m1rom": files[DARK["m1rom"]],
        "crom0": b"".join(interleave(files[a], files[b]) for a, b in DARK["crom"]),
        "vroma0": bytes(vrom),
        "fpga": DARK["fpga"].encode(),
    }


def xdelta(old, new, out, work):
    """Write an xdelta patch from old to new (bytes) at out, and check it applies."""
    a, b, back = (os.path.join(work, n) for n in ("old", "new", "back"))
    open(a, "wb").write(old)
    open(b, "wb").write(new)
    subprocess.run(["xdelta3", "-e", "-9", "-f", "-s", a, b, out], check=True)
    subprocess.run(["xdelta3", "-d", "-f", "-s", a, out, back], check=True)
    assert open(back, "rb").read() == new, "%s doesn't apply" % out


def write_zip(path, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3                              # unix permissions: a Mac launcher stays runnable
            info.external_attr = (0o100755 if executable(name) else 0o100644) << 16
            z.writestr(info, data)


def executable(name):
    """A file that's run by double-clicking (the Mac MAME launchers): it needs its "can run" permission."""
    return name.endswith(".command")


def mame_list():
    """MAME's software list entry for the built files, under MAME_SET's name (the build's own says joyjoy)."""
    text = open(BUILT_LIST).read()
    old = '<software name="joyjoy">\n\t\t<description>Puzzled / Joy Joy Kid (hack)</description>'
    assert old in text, "build/aes/neogeo.xml's entry isn't the expected one"
    return text.replace(old, '<software name="%s">\n\t\t<description>%s</description>' % (MAME_SET, NAME))


def launchers():
    """The MAME package's double-click launchers: [[path, kind, text]]. Each goes up from the jjkplus folder to
    the one holding it (MAME's own folder, with mame / mame.exe and roms/ in it) and runs MAME from there."""
    out = []
    for label, system, slot in (("home console AES", "aes", "-cart"), ("arcade MVS", "ng_mv4f", "-cart1")):
        args = '%s -hash %s -rompath "%s;roms" %s %s' % (system, MAME_SET, MAME_SET, slot, MAME_SET)
        bat = ["@echo off",
               "rem %s, %s: double-click to play. Keep this file in the %s folder, inside your MAME folder."
               % (NAME, label, MAME_SET),
               'cd /d "%~dp0.."',
               "if not exist mame.exe (",
               "  echo mame.exe isn't in the folder that holds %s. Put the %s folder inside your MAME folder."
               % (MAME_SET, MAME_SET),
               "  pause",
               "  exit /b",
               ")",
               "mame.exe " + args,
               "if errorlevel 1 pause"]
        sh = ["#!/bin/sh",
              "# %s, %s: double-click to play. Keep this file in the %s folder, inside your MAME folder."
              % (NAME, label, MAME_SET),
              'cd "$(dirname "$0")/.." || exit 1',
              "if [ -x ./mame ]; then MAME=./mame",
              "elif command -v mame >/dev/null 2>&1; then MAME=mame",
              "elif [ -x /opt/homebrew/bin/mame ]; then MAME=/opt/homebrew/bin/mame",
              "elif [ -x /usr/local/bin/mame ]; then MAME=/usr/local/bin/mame",
              "else",
              "  echo \"MAME isn't in the folder that holds %s. Put the %s folder inside your MAME folder.\""
              % (MAME_SET, MAME_SET),
              "  exit 1",
              "fi",
              'exec "$MAME" ' + args]
        name = "Play %s" % label
        out += [["%s/%s.bat" % (MAME_SET, name), "text", "\r\n".join(bat) + "\r\n"],
                ["%s/%s.command" % (MAME_SET, name), "text", "\n".join(sh) + "\n"]]
    return out


def zip_bytes(files):
    path = os.path.join(ROOT, "dist", ".zip_tmp")
    write_zip(path, files)
    data = open(path, "rb").read()
    os.remove(path)
    return data


def fbneo_dat(files):
    """FBNeo's RomData file for the built files: run under FBNEO_DRIVER, from FBNEO_NAME.zip."""
    lines = ["// %s: Final Burn Neo RomData (load %s.zip, this file next to it)" % (NAME, FBNEO_NAME),
             "ZipName:  " + FBNEO_NAME, "DrvName:  " + FBNEO_DRIVER, "FullName: \"%s\"" % NAME]
    lines.append("")
    lines += ["%-12s 0x%06x, 0x%08x, %s" % (n + ",", len(files[n]), zlib.crc32(files[n]), FBNEO_TYPES[n])
              for n in FBNEO_TYPES]           # (in the driver's order)
    return "\n".join(lines) + "\n"


def runs(old, new):
    """Where new differs from old (or runs past its end), as [offset, length] runs merged across small gaps."""
    def same(a, b):
        return b <= len(old) and old[a:b] == new[a:b]
    out, i, n, step = [], 0, len(new), 64
    while i < n:
        j = min(i + step, n)
        if same(i, j):
            i = j
            continue
        s = i
        while s < len(old) and old[s] == new[s]:
            s += 1
        e = j
        while e < n and not same(e, min(e + step, n)):
            e = min(e + step, n)
        while e > s and e <= len(old) and old[e - 1] == new[e - 1]:
            e -= 1
        if out and s - (out[-1][0] + out[-1][1]) < MERGE_GAP:
            out[-1][1] = e - out[-1][0]
        else:
            out.append([s, e - s])
        i = max(e, j)
    return out


def patch_data(original, built, version, packages_list):
    """patchdata.js for the web patcher: the original files' checksums (MAME and Darksoft names), each patched
    file's runs (their bytes deflated together, from the file's "at" in that blob), the Darksoft layout, the texts
    the packages need, and the packages."""
    blob, files = bytearray(), {}
    for name in GAME_FILES:
        new, rs = built[name], runs(original[name], built[name])
        files[name] = {"size": len(new), "crc32": crc(new), "runs": rs, "at": len(blob)}
        for off, length in rs:
            blob += new[off:off + length]
        back = bytearray(original[name][:len(new)].ljust(len(new), b"\0"))     # (rebuilt the patcher's way)
        at = files[name]["at"]
        for off, length in rs:
            back[off:off + length] = blob[at:at + length]
            at += length
        assert bytes(back) == new, "runs of %s don't rebuild it" % name
    comp = zlib.compressobj(9, zlib.DEFLATED, -15)
    packed = comp.compress(bytes(blob)) + comp.flush()
    data = {
        "version": version,
        "order": GAME_FILES,
        "source": {n: {"size": len(original[n]), "crc32": crc(original[n])} for n in GAME_FILES},
        "darksource": {n: {"size": len(d), "crc32": crc(d)} for n, d in darksoft(original).items()},
        "dark": DARK,
        "target": files,
        "blobSize": len(blob),
        "texts": {"dat": fbneo_dat(built), "list": mame_list()},
        "packages": packages_list,
        "blob": base64.b64encode(packed).decode(),
    }
    return ngpatcher.patchdata_js(GAME_ID, data)


def build_package(pkg, built, dark_built, texts):
    """The files a package holds: {path: bytes} (the same thing the web patcher builds)."""
    out = {}
    for path, kind, arg in pkg["entries"]:
        if kind == "file":
            out[path] = built[arg]
        elif kind == "darksoft":
            out[path] = dark_built[arg]
        elif kind == "zip":
            out[path] = zip_bytes({n: built[n] for n in arg})
        elif kind in ("dat", "list"):
            out[path] = texts[kind].encode()
        else:
            out[path] = arg.encode()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--name", default="jjkplus-beta1")
    ap.add_argument("--version", default="Beta 1")
    ap.add_argument("--no-build", action="store_true", help="use the last build as it is (it must be a release one)")
    ap.add_argument("--publish", action="store_true", help="also write this release's data into ../neogeo-patcher "
                    "(games/%s/patchdata.js), the live page's - only for a release going out" % GAME_ID)
    args = ap.parse_args()
    if not shutil.which("xdelta3"):
        sys.exit("xdelta3 not found (brew install xdelta)")
    if not args.no_build:           # the release build: a development one has the level select and debug pause
        out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "hackbuild.py"), "--release"],
                             cwd=ROOT, capture_output=True, text=True)
        print(out.stdout, end="")
        if out.returncode or "RELEASE build" not in out.stdout or "Built build/aes" not in out.stdout:
            sys.exit(out.stderr or "the release build failed")
    original = {n: zipfile.ZipFile(ORIGINAL).read(n) for n in GAME_FILES}
    built = {n: zipfile.ZipFile(BUILT).read(n) for n in GAME_FILES}
    for name, (size, crc32, want) in ORIGINAL_FILES.items():
        if sha1(original[name]) != want or len(original[name]) != size or crc(original[name]) != crc32:
            sys.exit("roms/joyjoy.zip: %s isn't the expected file" % name)
    dark_original, dark_built = darksoft(original), darksoft(built)
    texts = {"dat": fbneo_dat(built), "list": mame_list()}

    out = os.path.join(ROOT, "dist", args.name)
    shutil.rmtree(out, ignore_errors=True)
    work = os.path.join(out, "_work")
    os.makedirs(work)

    patches, checksums = {}, ["MAME set (joyjoy.zip):"]
    for sets, folder in ((zip(GAME_FILES, (original[n] for n in GAME_FILES), (built[n] for n in GAME_FILES)), "mame"),
                         (((n, dark_original[n], dark_built[n]) for n in dark_original), "darksoft")):
        if folder == "darksoft":
            checksums.append("\nDarksoft-style folder:")
        for name, old, new in sets:
            checksums.append("  %-12s %8d bytes  crc32 %s  sha1 %s" % (name, len(old), crc(old), sha1(old)))
            if old != new:
                path = os.path.join(work, "patch")
                xdelta(old, new, path, work)
                patches["%s/%s.xdelta" % (folder, name)] = open(path, "rb").read()
    patches["fbneo/%s.dat" % FBNEO_NAME] = texts["dat"]
    patches["mame/neogeo.xml"] = texts["list"]
    patches["README.txt"] = XDELTA_README % {"version": args.version, "name": NAME, "fb": FBNEO_NAME}
    patches["CHECKSUMS.txt"] = "\n".join(checksums) + "\n"

    for pkg in packages(args.version, private=True):       # private/<system>/: unpacked, ready to copy
        for path, data in build_package(pkg, built, dark_built, texts).items():
            dest = os.path.join(out, "private", pkg["id"], path)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, "wb").write(data)
            os.chmod(dest, 0o755 if executable(path) else 0o644)

    web = os.path.join(out, "patcher")
    js = patch_data(original, built, args.version, packages(args.version))
    ngpatcher.page_copy(GAME_ID, js, web)
    write_zip(os.path.join(out, "%s_patch_kit.zip" % args.name),
              ngpatcher.kit(GAME_ID, js, args.version, packages(args.version), patches,
                            ["WHAT'S NEW", ""] + ABOUT + [""]))
    if args.publish:
        print("published: %s" % ngpatcher.publish(GAME_ID, js))
    shutil.rmtree(work)

    for path, _, names in sorted(os.walk(out)):
        for n in sorted(names):
            p = os.path.join(path, n)
            print("%9d  %s" % (os.path.getsize(p), os.path.relpath(p, ROOT)))


XDELTA_README = """%(name)s - %(version)s - patches
======================================================================

The easy way: the patcher, the .html file one folder up (or online, linked in that folder's README). Drop in
your joyjoy.zip, pick your system and download a ready package. These patches are for doing it by hand.

You need the MAME ROM set joyjoy (Puzzled / Joy Joy Kid, NGM-021 ~ NGH-021). Check your files match the checksums
in CHECKSUMS.txt before patching. The program, text, sound driver and sprite ROMs change (021-p1, 021-s1, 021-m1,
021-c1, 021-c2); the two sound sample ROMs (021-v11, 021-v21) don't. The sprite ROMs grow to 1 MB each.

MAME set (MAME, RetroArch, most emulators)
  1. Unzip joyjoy.zip into a folder.
  2. Apply each file's patch from mame/ to it with an xdelta patcher (Delta Patcher, or for example
     xdelta3 -d -s 021-p1.p1 021-p1.p1.xdelta 021-p1.p1.new and then replace the original with the .new file).
  3. Zip the files back up as joyjoy.zip (for MAME: as jjkplus.zip, see below).
  MAME: put the patched jjkplus.zip in a folder of its own (jjkplus) with mame/neogeo.xml from this zip, put
  that folder inside your MAME folder, and run there the home console or the arcade MVS:
      mame aes -hash jjkplus -rompath "jjkplus;roms" -cart jjkplus
      mame ng_mv4f -hash jjkplus -rompath "jjkplus;roms" -cart1 jjkplus
  (roms being where your neogeo.zip / aes.zip BIOS files are).

RetroArch, Final Burn Neo core
  Patch the MAME set's files as above, but zip them as %(fb)s.zip instead, and put it in your ROMs folder with
  fbneo/%(fb)s.dat from this zip next to it (and neogeo.zip). Load %(fb)s.zip: it starts as an arcade MVS. For
  the home console, set the core options' BIOS to an AES BIOS (or a Universe BIOS, its mode AES) and restart.

Darksoft-style set (MiSTer, Analogue Pocket)
  If you have the game as a Darksoft-style folder (prom, srom, m1rom, crom0, vroma0, fpga), apply each patch from
  darksoft/ to its file the same way. The other files don't change.

BackBit Platinum cart
  Patch the MAME set's files as above and put them (no zip, no BIOS files) in a folder of their own inside
  NeoGeo/ on the card. Arcade Mode AES for the home console, MVS for the arcade.
"""


if __name__ == "__main__":
    main()
