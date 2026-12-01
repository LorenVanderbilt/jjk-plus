-- Rehearse the 1 PLAYER PLUS how-to-play's lesson level (patches/580_plus_how_to_play.py): play it with the pad.
--   ./run.sh -- -state plus_how_to_play -autoboot_script tools/probes/rehearse.lua -record lesson_take1.inp
-- The how-to-play restarts on the lesson level (art/how_to_play/lesson_well.png, lesson.txt's pieces) and the pad
-- plays it, for as long as you like (Esc to quit; the recording is in recordings/).
-- Played back with LESSON_LOG=file set, the presses are written out as the demo's script:
--   LESSON_LOG=out.txt mame ... -playback lesson_take1.inp -autoboot_script tools/probes/rehearse.lua
local REHEARSE = 0x10CFFE
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local log = os.getenv("LESSON_LOG")
local out = log and io.open(log, "w")
local f = 0
SUB = emu.add_machine_frame_notifier(function()
  f = f + 1
  if f == 1 then mem:write_u8(REHEARSE, 0x5A) end
  if out and mem:read_u8(REHEARSE) == 0xA5 then
    local held, new, rep = mem:read_u8(0x100668), mem:read_u8(0x100669), mem:read_u8(0x10066A)
    local dirs = (held & 2) | (rep & 12)
    if dirs ~= 0 or new ~= 0 then
      out:write(string.format("%d %d %d\n", mem:read_u16(0x1006EA), dirs, new))
      out:flush()
    end
  end
end)
