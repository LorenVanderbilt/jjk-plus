-- Run by tools/export_god_floors.py: from a save, waits for P1's sub-mode 16 (a god's scene / test), then at each of
-- the frames after its start given in GOD_AT (e.g. "120 1000") - or the first one after it where both pictures sit on
-- a 16 px row - writes both picture chains (0x002 back, 0x012 front: 8 columns x 32 rows of tile / attributes), their
-- SCB3, all palettes and the god (the stage + 6 for Am) to GOD_OUT, and saves a snapshot.
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local function rd(a) mem:write_u16(0x3C0000, a); return mem:read_u16(0x3C0002) end
local want = {}
for v in string.gmatch(os.getenv("GOD_AT"), "%d+") do want[#want + 1] = tonumber(v) end
local out = io.open(os.getenv("GOD_OUT"), "w")
local f, start, n = 0, nil, 1

local function aligned()
  for _, head in ipairs({0x002, 0x012}) do
    local y = (496 - (rd(0x8200 + head) >> 7)) & 511
    if y % 16 ~= 0 then return false end
  end
  return true
end

SUB = emu.add_machine_frame_notifier(function()
  f = f + 1
  if not start and mem:read_u8(0x10066C) == 16 then start = f end
  if start and n <= #want and f >= start + want[n] then
    mem:write_u16(0x3C0004, 1)
    if aligned() or f > start + want[n] + 120 then
      local god = mem:read_u8(0x100907) + (mem:read_u8(0x100909) ~= 0 and 6 or 0)
      out:write(string.format("frame %d at %d god %d\n", f, want[n], god))
      for _, head in ipairs({0x002, 0x012}) do
        out:write(string.format("chain %03X scb3 %04X scb4 %04X\n", head, rd(0x8200 + head), rd(0x8400 + head)))
        for c = 0, 7 do
          local o = {}
          for r = 0, 31 do o[#o + 1] = string.format("%04X:%04X", rd((head + c) * 64 + r * 2), rd((head + c) * 64 + r * 2 + 1)) end
          out:write(string.format("col %d %s\n", c, table.concat(o, " ")))
        end
      end
      local p = {}
      for i = 0, 4095 do p[#p + 1] = string.format("%04X", mem:read_u16(0x400000 + i * 2)) end
      out:write("pal " .. table.concat(p, " ") .. "\n")
      manager.machine.video:snapshot()
      n = n + 1
    end
  end
  if n > #want or f > 6000 then out:close(); manager.machine:exit() end
end)
