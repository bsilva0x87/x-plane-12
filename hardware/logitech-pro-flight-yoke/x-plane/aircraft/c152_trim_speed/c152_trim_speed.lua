--
-- Faster pitch trim for the ZL Simulation Cessna 152 yoke buttons, without touching the aircraft trim rate.
--
--   custom/c152/pitch_trim_up_fast   : pitch trim up (nose up), FACTOR times the native rate
--   custom/c152/pitch_trim_down_fast : pitch trim down (nose down), FACTOR times the native rate
--
-- The C152 .acf moves the elevator trim from stop to stop in 20 s (acf/_elev_trim_time 20), the same
-- as the Laminar C172SP, so FACTOR matches the C172SP script and A1/A2 feel the same in both.
-- Each command holds the native sim/flight_controls/pitch_trim_up / pitch_trim_down while the button
-- is down and, every frame, adds (FACTOR - 1) times the movement the native command made since the
-- last frame, so the stops and the sim speed still apply. The C152 trim is a mechanical wheel, so
-- unlike the C172SP it moves without electrical power. The keyboard trim keeps the native rate.
--

local FACTOR = 1.5

simDR_elevator_trim = find_dataref("sim/cockpit2/controls/elevator_trim")
simDR_min_trim_elev = find_dataref("sim/aircraft/controls/acf_min_trim_elev")
simDR_max_trim_elev = find_dataref("sim/aircraft/controls/acf_max_trim_elev")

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

-- direction: 1 for nose up, -1 for nose down
local function fast_trim(native_command, direction, phase)
	if phase == 0 then
		last_trim = simDR_elevator_trim
		native_command:start()
	elseif phase == 1 then
		local trim = simDR_elevator_trim
		local moved = trim - last_trim
		if moved * direction > 0 then
			trim = clamp_trim(trim + moved * (FACTOR - 1))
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

create_command("custom/c152/pitch_trim_up_fast",   "C152 pitch trim up, faster than native",   pitch_trim_up_fast_CMDhandler)
create_command("custom/c152/pitch_trim_down_fast", "C152 pitch trim down, faster than native", pitch_trim_down_fast_CMDhandler)
