--
-- Faster pitch trim for the vFlyteAir Piper Cherokee 140, without touching the aircraft trim rate.
--
--   custom/pa28/pitch_trim_up_fast   : pitch trim up (nose up), neutral to stop in HALF_TRAVEL_TIME_S
--   custom/pa28/pitch_trim_down_fast : pitch trim down (nose down), neutral to stop in HALF_TRAVEL_TIME_S
--
-- The native trim takes acf_elev_trim_time (20 s) from neutral, the takeoff setting, to either stop. Same logic as
-- c152_trim_speed.lua: each command holds the native one and, every frame, scales the movement it made since the last
-- frame, so the native rules stay (failures, stops, sim speed). The keyboard trim and the autopilot keep the native rate.
--

local HALF_TRAVEL_TIME_S = 6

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

-- How many times faster than the native trim this half of the range has to run, never slower than native
local function factor(trim)
	local half = simDR_max_trim_elev
	if trim < 0 then half = simDR_min_trim_elev end
	return math.max(1, half * simDR_elev_trim_time / HALF_TRAVEL_TIME_S)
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
			trim = clamp_trim(trim + moved * (factor(trim) - 1))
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

create_command("custom/pa28/pitch_trim_up_fast",   "PA28 pitch trim up, faster than native",   pitch_trim_up_fast_CMDhandler)
create_command("custom/pa28/pitch_trim_down_fast", "PA28 pitch trim down, faster than native", pitch_trim_down_fast_CMDhandler)
