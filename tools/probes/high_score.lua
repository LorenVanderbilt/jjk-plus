-- Gives P1 a high score (50,000) a moment after a save loads, so losing leads to the NAME ENTRY.
-- ./run.sh -- -state plus_lose -autoboot_script tools/probes/high_score.lua   (then just wait: the floor is lost)
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local f = 0
HIGH_SCORE = emu.add_machine_frame_notifier(function()
  f = f + 1
  if f == 3 then
    mem:write_u32(0x100900, 5000)   -- the score is kept in tens: 5000 = 50,000
  end
end)
