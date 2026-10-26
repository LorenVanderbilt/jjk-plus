-- Preview: the Japanese "Joy Joy Kid" title logo on a non-Japanese console, nothing else changed.
-- The title code checks the console's region at 0x723E (tst.b 0x10FD83 / beq 0x7252): Japan draws the Joy Joy Kid
-- logo, everyone else jumps to the Puzzled one. This flips that one branch (beq -> bne) in the running game.
--   ./run.sh -- -autoboot_script tools/probes/jjk_title_preview.lua
local space = manager.machine.devices[":maincpu"].spaces["program"]
local done = false
SUB = emu.add_machine_frame_notifier(function()
  if done then return end
  if space:read_u16(0x7244) == 0x6700 then space:write_direct_u16(0x7244, 0x6600) end
  done = true
end)
