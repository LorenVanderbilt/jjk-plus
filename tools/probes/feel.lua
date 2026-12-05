-- Live tuning of 1 PLAYER PLUS's feel (nothing in the ROM changes - just this run). Run with:
--   ./run.sh -- -state plus_early -autoboot_script tools/probes/feel.lua
-- Keys (the values show at the top of the screen):
--   [ ]   SLIDE WAIT: frames a held Left / Right waits before it repeats      (the game: 14)
--   ; '   SLIDE STEP: frames between the repeated steps (1 = every frame)    (the game: 1)
--   , .   NEXT WAIT:  frames after a piece lands before the next one          (the game: 48)
--   \     back to the game's values
-- How: the game's held-buttons-with-repeat byte (P1 +0x6A, written each vblank at 0x1488) gets its Left / Right
-- bits from here instead, and the wait set when a piece locks (P1 +0x72 = 48) is swapped for NEXT WAIT.
local GAME = { wait = 14, step = 1, next = 48 }
local v = { wait = GAME.wait, step = GAME.step, next = GAME.next }
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local input = manager.machine.input
local screen = manager.machine.screens[":screen"]
local held_for = 0
local LR = 0x0C

local function byte_of(offset, data, mask)
  if offset & 1 == 0 and mask & 0xFF00 ~= 0 then return (data >> 8) & 0xFF, 8 end
  return data & 0xFF, 0
end

REPEAT_TAP = mem:install_write_tap(0x10066A, 0x10066B, "feel_repeat", function(offset, data, mask)
  if offset ~= 0x10066A or mask & 0xFF00 == 0 then return end
  local held = mem:read_u8(0x100668) & LR
  local new = mem:read_u8(0x100669) & LR
  if held == 0 then held_for = 0 else held_for = held_for + 1 end
  local bits = new
  if held ~= 0 and held_for > v.wait and (held_for - v.wait - 1) % v.step == 0 then bits = held end
  local b = ((data >> 8) & 0xFF & ~LR) | bits
  return (data & 0x00FF) | (b << 8)
end)

NEXT_TAP = mem:install_write_tap(0x100672, 0x100673, "feel_next", function(offset, data, mask)
  if offset ~= 0x100672 or mask & 0xFF00 == 0 then return end
  if (data >> 8) & 0xFF == GAME.next then return (data & 0x00FF) | (v.next << 8) end
end)

local keys = {}
local function pressed(token)
  local now = input:code_pressed(input:code_from_token(token))
  local was = keys[token]
  keys[token] = now
  return now and not was
end

SUB = emu.register_frame_done(function()
  if pressed("KEYCODE_OPENBRACE") then v.wait = math.max(0, v.wait - 1) end
  if pressed("KEYCODE_CLOSEBRACE") then v.wait = v.wait + 1 end
  if pressed("KEYCODE_COLON") then v.step = math.max(1, v.step - 1) end
  if pressed("KEYCODE_QUOTE") then v.step = v.step + 1 end
  if pressed("KEYCODE_COMMA") then v.next = math.max(1, v.next - 2) end
  if pressed("KEYCODE_STOP") then v.next = math.min(200, v.next + 2) end
  if pressed("KEYCODE_BACKSLASH") then v.wait, v.step, v.next = GAME.wait, GAME.step, GAME.next end
  screen:draw_text(4, 2, string.format("SLIDE WAIT %d [ ]   SLIDE STEP %d ; '   NEXT WAIT %d , .", v.wait, v.step, v.next),
                   0xFFFFFFFF, 0xC0000000)
end)
