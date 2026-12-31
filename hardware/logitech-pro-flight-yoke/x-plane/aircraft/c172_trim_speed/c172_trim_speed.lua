--
-- Faster pitch trim for the Laminar C172SP yoke buttons, without touching the aircraft trim rate.
--
--   custom/c172/pitch_trim_up_fast   : pitch trim up (nose up), stop to stop in TRAVEL_TIME_S
--   custom/c172/pitch_trim_down_fast : pitch trim down (nose down), stop to stop in TRAVEL_TIME_S
--
-- The native trim moves 1 / acf_elev_trim_time of elevator travel per second (0.05 with the 20 s of the .acf), whatever
-- the trim range is and at any flap setting. Each command holds the native sim/flight_controls/pitch_trim_up /
-- pitch_trim_down while the button is down and, every frame, scales the movement it made since the last frame so the
-- whole range takes TRAVEL_TIME_S. Scaling the native movement keeps its own rules: no trim when the native trim has
-- no power or has failed, no movement past the stops, and the sim speed. The keyboard trim and the autopilot keep the
-- native rate.
-- It covers the 172SP, G1000 and seaplane variants, which share one xlua plugin.
--

-- The same as the SR22 and DA62 profiles.
local TRAVEL_TIME_S = 5

simDR_elevator_trim = find_dataref("sim/cockpit2/controls/elevator_trim")
simDR_min_trim_elev = find_dataref("sim/aircraft/controls/acf_min_trim_elev")
simDR_max_trim_elev = find_dataref("sim/aircraft/controls/acf_max_trim_elev")
simDR_elev_trim_time = find_dataref("sim/aircraft/controls/acf_elev_trim_time")

simCMD_pitch_trim_up   = find_command("sim/flight_controls/pitch_trim_up")
simCMD_pitch_trim_down = find_command("sim/flight_controls/pitch_trim_down")

local last_trim = 0

local function clamp_trim(value)
	local lower = -simDR_min_trim_elev
	local upper = simDR_max_trim_elev
	if value < lower then return lower end
	if value > upper then return upper end
	return value
end

-- How many times faster than the native trim the range has to run, never slower than native
local function factor()
	local range = simDR_min_trim_elev + simDR_max_trim_elev
	return math.max(1, range * simDR_elev_trim_time / TRAVEL_TIME_S)
end

-- direction: 1 for nose up, -1 for nose down
local function fast_trim(native_command, direction, phase)
	if phase == 0 then
		last_trim = simDR_elevator_trim
		native_command:start()
	elseif phase == 1 then
		local trim = simDR_elevator_trim
		local moved = trim - last_trim
		if moved * direction > 0 then
			trim = clamp_trim(trim + moved * (factor() - 1))
			simDR_elevator_trim = trim
		end
		last_trim = trim
	elseif phase == 2 then
		native_command:stop()
	end
end

function pitch_trim_up_fast_CMDhandler(phase, duration)
	fast_trim(simCMD_pitch_trim_up, 1, phase)
end

function pitch_trim_down_fast_CMDhandler(phase, duration)
	fast_trim(simCMD_pitch_trim_down, -1, phase)
end

create_command("custom/c172/pitch_trim_up_fast",   "C172 pitch trim up, faster than native",   pitch_trim_up_fast_CMDhandler)
create_command("custom/c172/pitch_trim_down_fast", "C172 pitch trim down, faster than native", pitch_trim_down_fast_CMDhandler)
