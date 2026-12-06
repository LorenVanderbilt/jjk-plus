#!/bin/sh
# Build the patched Puzzled / Joy Joy Kid ROM set and play it in MAME - as the AES home console by default.
#   ./run.sh                          AES (home console) mode, all patches
#   ./run.sh --mvs                    arcade (MVS) mode instead (coin = 5, start = 1; free play: Tab > DIP Switches)
#   ./run.sh --bios unibios40         use a different BIOS: AES machine: asia (default), japan, devel, unibios40, unibios33 ...
#                                     arcade machine (--mvs): euro (default), us, japan, unibios40 ...
#   ./run.sh --only some-patch        just that patch
#   ./run.sh --skip some-patch        everything except that patch (--skip every patch = the original game)
#   ./run.sh [options] -- [MAME options]     anything after -- goes to MAME
# Personal defaults go in local.cfg (not committed), a shell file.
# To record a play session so it can be replayed exactly later (saved to recordings/NAME.inp):
#   ./run.sh -- -record NAME.inp     (recordings are mode-specific)
# Controls: 1 = Start, 5 = Select (AES) / insert coin (MVS), arrows = move, Z X C V = A B C D
# (../neogeo-notes/tools/mame/neogeo-keys.cfg), M = save (sta/aes/new_NN.sta - savekey.lua beside it),
# Tab = MAME menu, Esc = quit. (A probe's own -autoboot_script after -- replaces the M key.)
cd "$(dirname "$0")" || exit 1
mode=aes
bios=""
build_args=""
[ -f local.cfg ] && . ./local.cfg
while [ $# -gt 0 ] && [ "$1" != "--" ]; do
    case "$1" in
        --mvs) mode=mvs ;;
        --aes) mode=aes ;;
        --bios) shift; bios="-bios $1" ;;
        *) build_args="$build_args $1" ;;
    esac
    shift
done
[ "$1" = "--" ] && shift
python3 tools/hackbuild.py $build_args || exit 1
mkdir -p recordings
if [ "$mode" = aes ]; then
    [ -f build/aes/neogeo.xml ] || { echo "No AES build (need roms/aes.zip) - use --mvs, or see tools/hackbuild.py"; exit 1; }
    exec mame aes -hash build/aes -rompath build/aes -cart joyjoy $bios -input_directory recordings -window -skip_gameinfo -nowaitvsync -ctrlrpath ../neogeo-notes/tools/mame -ctrlr neogeo-keys -autoboot_script ../neogeo-notes/tools/mame/savekey.lua "$@"
fi
# MVS: a standard arcade board (ng_mv4f) running the AES set from its software list - the grown sprite ROMs with
# the new art (MAME's own joyjoy driver would cut them back: build/roms is only the original-size set).
[ -n "$bios" ] || bios="-bios euro"
exec mame ng_mv4f -hash build/aes -rompath "build/aes;roms" -cart1 joyjoy $bios -input_directory recordings -window -skip_gameinfo -nowaitvsync -ctrlrpath ../neogeo-notes/tools/mame -ctrlr neogeo-keys -autoboot_script ../neogeo-notes/tools/mame/savekey.lua "$@"
