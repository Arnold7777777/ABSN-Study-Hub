-- Study Hub per-recording rate correction. VLC's time stretch retains pitch.
local function path_key(uri)
    if not uri or not uri:match("^file://") then return nil end
    return uri:gsub("^file:///*", ""):gsub("%%(%x%x)", function(hex)
        return string.char(tonumber(hex, 16))
    end):gsub("\\", "/"):lower()
end

local filename = os.getenv("STUDY_HUB_VLC_RATES")
local file = filename and io.open(filename, "r")
if not file then
    vlc.msg.warn("Study Hub pace table is unavailable")
    return
end

local rates = {}
for line in file:lines() do
    local value, uri = line:match("^([%d.]+)\t(.+)$")
    local rate = tonumber(value)
    local key = path_key(uri)
    if rate and rate >= 0.40 and rate <= 1 and key then rates[key] = rate end
end
file:close()

local last_uri, last_item
local silence = {}
local silence_filename = os.getenv("STUDY_HUB_VLC_SILENCE")
local quiet_file = silence_filename and io.open(silence_filename, "r")
if quiet_file then
    for line in quiet_file:lines() do
        local first, last, uri = line:match("^([%d.]+)\t([%d.]+)\t(.+)$")
        local key = path_key(uri)
        first, last = tonumber(first), tonumber(last)
        if key and first and last and last - first >= 3 then
            local intervals = silence[key] or {}
            intervals[#intervals + 1] = {first * 1000000, last * 1000000}
            silence[key] = intervals
        end
    end
    quiet_file:close()
end

while true do
    local item = vlc.input.item()
    local input = vlc.object.input()
    local current = vlc.playlist.current()
    if item and input then
        local uri = item:uri()
        local key = path_key(uri) or ""
        if uri ~= last_uri or current ~= last_item then
            local rate = rates[key] or 1.0
            local ok = pcall(vlc.var.set, input, "rate", rate)
            if ok then
                last_uri, last_item = uri, current
                vlc.msg.info(string.format("Study Hub playback rate %.2fx", rate))
            end
        end
        local intervals = silence[key]
        if intervals and vlc.playlist.status() == "playing" then
            local time = vlc.var.get(input, "time")
            for _, interval in ipairs(intervals) do
                if time and time >= interval[1] and time < interval[2] - 500000 then
                    pcall(vlc.var.set, input, "time", interval[2])
                    break
                end
            end
        end
    else
        last_uri, last_item = nil, nil
    end
    if not pcall(vlc.misc.mwait, vlc.misc.mdate() + 200000) then break end
end
