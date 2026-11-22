-- Run by tools/export_ending.py: from a save before the ending, waits for P1's sub-mode 26 (the ending's own part),
-- then at each of the frames after its start given in PAL_AT (e.g. "200 900") writes all 256 palettes to PAL_OUT
-- ("frame <n> <4096 colour words>" a line).
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local want = {}
for v in string.gmatch(os.getenv("PAL_AT"), "%d+") do want[#want + 1] = tonumber(v) end
local out = io.open(os.getenv("PAL_OUT"), "w")
local f, start, n = 0, nil, 1
SUB = emu.add_machine_frame_notifier(function()
  f = f + 1
  if not start and mem:read_u8(0x10066C) == 26 then start = f end
  if start and n <= #want and f == start + want[n] then
    local p = {}
    for i = 0, 4095 do p[#p + 1] = string.format("%04X", mem:read_u16(0x400000 + i * 2)) end
    out:write(string.format("frame %d %s\n", want[n], table.concat(p, " ")))
    n = n + 1
  end
  if n > #want or f > 20000 then out:close(); manager.machine:exit() end
end)
