--
-- Auto-rudder for the Laminar C172SP when there are no rudder pedals.
--
-- In flight the rudder follows the yoke roll input (coordinated turns); on the ground
-- the coupling is off so the yoke does not steer the nosewheel. The rudder buttons
-- (sim/flight_controls/rudder_lft / rudder_rgt) add manual rudder on top: it builds up
-- while a button is held and springs back to centre when it is released.
--
--   custom/c172/auto_rudder_toggle : turn the roll coupling on/off (manual rudder keeps working)
--

GAIN          = 0.35   -- rudder per unit of roll input at full blend
BLEND_LOW_KT  = 35     -- coupling starts above this indicated airspeed
BLEND_HIGH_KT = 60     -- full coupling from this speed up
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
create_command("custom/c172/auto_rudder_toggle", "C172: rudder follows yoke roll on/off", auto_rudder_toggle_CMDhandler)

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
	if auto_rudder_on == 1 and simDR_on_ground == 0 then
		local blend = clamp((simDR_ias - BLEND_LOW_KT) / (BLEND_HIGH_KT - BLEND_LOW_KT), 0, 1)
		coupled = GAIN * blend * simDR_roll_ratio
	end

	local target = clamp(coupled + manual, -1, 1)
	rudder = rudder + (target - rudder) * clamp(SMOOTH_RATE * dt, 0, 1)
	simDR_heading_ratio = rudder
end
