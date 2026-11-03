-- Patch 310 (the falling piece drawn at its exact height) switched on and off live, to compare. Run with:
--   ./run.sh -- -state plus_early -autoboot_script tools/probes/smooth_fall.lua
-- M switches it (the state shows at the top of the screen). Nothing in the ROM changes.
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local input = manager.machine.input
local screen = manager.machine.screens[":screen"]
local was = false
SUB = emu.register_frame_done(function()
  local now = input:code_pressed(input:code_from_token("KEYCODE_M"))
  if now and not was then mem:write_u8(0x10C062, mem:read_u8(0x10C062) == 0 and 1 or 0) end
  was = now
  screen:draw_text(4, 2, mem:read_u8(0x10C062) == 0 and "SMOOTH FALL: ON  (M)" or "SMOOTH FALL: OFF (M)",
                   0xFFFFFFFF, 0xC0000000)
end)
