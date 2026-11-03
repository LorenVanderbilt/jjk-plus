-- 1 PLAYER PLUS's LIGHTNING meter (patch 260): it fills a step every half second from empty, then stays full -
-- to see the beads come in, then the bolt and the flash. Run with:
--   ./run.sh -- -state plus_early -autoboot_script tools/probes/meter_full.lua
local n = 0
local mem = manager.machine.devices[":maincpu"].spaces["program"]
SUB = emu.register_frame_done(function()
  n = n + 1
  if n <= 12 * 30 and n % 30 == 0 then mem:write_u8(0x100904, n // 30) end
end)
