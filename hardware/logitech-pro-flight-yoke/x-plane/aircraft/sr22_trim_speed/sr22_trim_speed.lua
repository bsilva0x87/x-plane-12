--
-- Faster trim hat for the Laminar Cirrus SR22: pitch trim from stop to stop in 5 s instead of 10 s, and roll trim twice
-- as fast as the aircraft trim rate.
--
--   custom/sr22/aileron_trim_left_fast  : roll trim left, FACTOR times the native rate
--   custom/sr22/aileron_trim_right_fast : roll trim right, FACTOR times the native rate
--
-- The SR22 .acf moves the roll trim from stop to stop in 10 s (acf/_ailn_trim_time 10, about 30 % of
-- aileron travel each way), which feels slow on the hat. Each command holds the native
-- sim/flight_controls/aileron_trim_left / aileron_trim_right while the hat is held and, every frame,
-- adds (FACTOR - 1) times the movement the native command made since the last frame. Scaling the
-- native movement keeps its own rules: no trim without electrical power, no movement once the native
-- trim has reached its stop, and the sim speed. The keyboard trim and the autopilot keep the native rate.
--

local FACTOR = 2.0

-- The pitch trim rate is an aircraft setting, so it also applies to the keyboard and to the trim wheel commands.
local ELEV_TRIM_TIME_S = 5
simDR_elev_trim_time = find_dataref("sim/aircraft/controls/acf_elev_trim_time")

function flight_start()
	simDR_elev_trim_time = ELEV_TRIM_TIME_S
end

simDR_aileron_trim  = find_dataref("sim/cockpit2/controls/aileron_trim")
simDR_min_trim_ailn = find_dataref("sim/aircraft/controls/acf_min_trim_ailn")
simDR_max_trim_ailn = find_dataref("sim/aircraft/controls/acf_max_trim_ailn")

simCMD_aileron_trim_left  = find_command("sim/flight_controls/aileron_trim_left")
simCMD_aileron_trim_right = find_command("sim/flight_controls/aileron_trim_right")

local last_trim = 0

-- The roll trim never goes past the larger of the two aileron trim limits, nor past full travel.
local function clamp_trim(value)
	local limit = math.max(simDR_min_trim_ailn, simDR_max_trim_ailn)
	if limit <= 0 or limit > 1 then limit = 1 end
	if value < -limit then return -limit end
	if value > limit then return limit end
	return value
end

-- direction: -1 for left, 1 for right
local function fast_trim(native_command, direction, phase)
	if phase == 0 then
		last_trim = simDR_aileron_trim
		native_command:start()
	elseif phase == 1 then
		local trim = simDR_aileron_trim
		local moved = trim - last_trim
		if moved * direction > 0 then
			trim = clamp_trim(trim + moved * (FACTOR - 1))
			simDR_aileron_trim = trim
		end
		last_trim = trim
	elseif phase == 2 then
		native_command:stop()
	end
end

function aileron_trim_left_fast_CMDhandler(phase, duration)
	fast_trim(simCMD_aileron_trim_left, -1, phase)
end

function aileron_trim_right_fast_CMDhandler(phase, duration)
	fast_trim(simCMD_aileron_trim_right, 1, phase)
end

create_command("custom/sr22/aileron_trim_left_fast",  "SR22 roll trim left, faster than native",  aileron_trim_left_fast_CMDhandler)
create_command("custom/sr22/aileron_trim_right_fast", "SR22 roll trim right, faster than native", aileron_trim_right_fast_CMDhandler)
