--
-- Yoke ground steering for Laminar aircraft flown without rudder pedals
-- (installed in the C172SP / C172SP G1000 and the Cirrus SR22).
--
-- On the ground the rudder follows the yoke roll input, so the yoke steers the nosewheel
-- (full yoke = full rudder at taxi speed, easing off on the takeoff roll). On aircraft with a
-- castering nosewheel, like the SR22, X-Plane turns that rudder into differential braking. In the air the
-- yoke does not move the rudder; use the rudder buttons. The rudder buttons
-- (sim/flight_controls/rudder_lft / rudder_rgt) add manual rudder on top: it builds up
-- while a button is held and springs back to centre when it is released.
--
--   custom/yoke/ground_steering_toggle : turn the ground coupling on/off (manual rudder keeps working)
--

GROUND_GAIN   = 1.0    -- rudder per unit of roll input when taxiing
ROLL_GAIN     = 0.35   -- rudder per unit of roll input late in the takeoff roll
TAXI_KT       = 20     -- full ground gain up to this indicated airspeed
ROLL_KT       = 50     -- ground gain eases down to ROLL_GAIN by this speed
MANUAL_RATE   = 2.0    -- manual rudder build-up, full travel per 0.5 s
RETURN_RATE   = 3.0    -- spring back to centre when the button is released
SMOOTH_RATE   = 8.0    -- low-pass on the final rudder (1/s)

simDR_override_heading = find_dataref("sim/operation/override/override_joystick_heading")
simDR_heading_ratio    = find_dataref("sim/joystick/yoke_heading_ratio")
simDR_roll_ratio       = find_dataref("sim/joystick/yoke_roll_ratio")
simDR_on_ground        = find_dataref("sim/flightmodel/failures/onground_any")
simDR_ias              = find_dataref("sim/flightmodel/position/indicated_airspeed")

auto_rudder_on = 1
manual_dir     = 0     -- -1 left button held, +1 right, 0 none
manual         = 0
rudder         = 0

local function clamp(x, lo, hi)
	if x < lo then return lo elseif x > hi then return hi else return x end
end

function rudder_lft_CMDhandler(phase, duration)
	if phase == 0 or phase == 1 then manual_dir = -1 else manual_dir = 0 end
end

function rudder_rgt_CMDhandler(phase, duration)
	if phase == 0 or phase == 1 then manual_dir = 1 else manual_dir = 0 end
end

function auto_rudder_toggle_CMDhandler(phase, duration)
	if phase == 0 then auto_rudder_on = 1 - auto_rudder_on end
end

replace_command("sim/flight_controls/rudder_lft", rudder_lft_CMDhandler)
replace_command("sim/flight_controls/rudder_rgt", rudder_rgt_CMDhandler)
create_command("custom/yoke/ground_steering_toggle", "Yoke steers on the ground on/off", auto_rudder_toggle_CMDhandler)

function aircraft_load()
	simDR_override_heading = 1
end

function flight_start()
	simDR_override_heading = 1
end

function aircraft_unload()
	simDR_override_heading = 0
end

function before_physics()
	local dt = SIM_PERIOD

	if manual_dir ~= 0 then
		manual = clamp(manual + manual_dir * MANUAL_RATE * dt, -1, 1)
	elseif manual > 0 then
		manual = math.max(0, manual - RETURN_RATE * dt)
	elseif manual < 0 then
		manual = math.min(0, manual + RETURN_RATE * dt)
	end

	local coupled = 0
	if auto_rudder_on == 1 and simDR_on_ground == 1 then
		local t = clamp((simDR_ias - TAXI_KT) / (ROLL_KT - TAXI_KT), 0, 1)
		coupled = (GROUND_GAIN + (ROLL_GAIN - GROUND_GAIN) * t) * simDR_roll_ratio
	end

	local target = clamp(coupled + manual, -1, 1)
	rudder = rudder + (target - rudder) * clamp(SMOOTH_RATE * dt, 0, 1)
	simDR_heading_ratio = rudder
end
