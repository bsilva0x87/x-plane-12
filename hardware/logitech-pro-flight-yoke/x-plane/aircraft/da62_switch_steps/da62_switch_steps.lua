--
-- Step-by-step switch commands for the Aerobask Diamond DA62 (two AE330 diesels), for yoke buttons.
-- Every sequence follows the order of the aircraft's normal checklist (manuals/ folder), one switch per press.
--
--   custom/da62/master_step_on    : ELECT. MASTER -> ENGINE MASTER L -> ENGINE MASTER R (next one that is OFF)
--   custom/da62/master_step_off   : ENGINE MASTER R -> ENGINE MASTER L -> ELECT. MASTER (on the ground only)
--   custom/da62/avionics_step_on  : AVIONIC MASTER -> both FUEL PUMPS (before take-off)
--   custom/da62/avionics_step_off : both FUEL PUMPS (after take-off) -> AVIONIC MASTER (on the ground only)
--   custom/da62/lights_step_on    : next light ON: STROBE -> NAV -> TAXI -> LANDING
--   custom/da62/lights_step_off   : next light OFF: LANDING -> TAXI -> NAV -> STROBE
--   custom/da62/start_both        : START LEFT and START RIGHT together while held; an engine already running is left alone
--   custom/da62/ap_toggle         : autopilot ON, in flight with the yaw damper; or, when it is ON, AP DISC with the yaw damper off
--   custom/da62/ecu_test_detent   : ECU TEST of both engines while held, only on the ground with the parking brake set
--   custom/da62/hat_trim_up, _down, _left, _right : pitch and rudder trim on the yoke hat, faster than the native ones
--   custom/da62/fuel_left_on      : left FUEL SELECTOR ON with its red lock closed
--   custom/da62/fuel_right_on     : the same for the right engine
--   custom/da62/fuel_left_xfeed   : left FUEL SELECTOR in CROSSFEED
--   custom/da62/fuel_right_xfeed  : the same for the right engine
--
-- No button selects OFF. That takes the mouse: open the red lock, then pull the selector back.
--
-- The red quadrant lever is the landing gear lever: forward of half travel UP, behind it DOWN (see update_gear_lever).
--
-- An ENGINE MASTER stops its engine and feathers the propeller, so the buttons never turn one off in flight, and
-- neither the electric nor the avionic master. For an engine-out exercise use the switch in the cockpit.
-- The alternators stay ON in the checklist; the first press of master_step_on also turns on any that is OFF.
-- The aircraft has no beacon: the strobes are its anti-collision lights.
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on")
simDR_avionics_on  = find_dataref("sim/cockpit2/switches/avionics_power_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_taxi_on      = find_dataref("sim/cockpit2/switches/taxi_light_on")
simDR_landing_on   = find_dataref("sim/cockpit2/switches/landing_lights_on")
simDR_engine_running = find_dataref("sim/flightmodel/engine/ENGN_running")
simDR_park_brake   = find_dataref("sim/flightmodel/controls/parkbrake")
simDR_on_ground    = find_dataref("sim/flightmodel/failures/onground_any")

simCMD_battery_on      = find_command("sim/electrical/battery_1_on")
simCMD_battery_off     = find_command("sim/electrical/battery_1_off")
simCMD_generator_1_on  = find_command("sim/electrical/generator_1_on")
simCMD_generator_2_on  = find_command("sim/electrical/generator_2_on")
simCMD_avionics_on     = find_command("sim/systems/avionics_on")
simCMD_avionics_off    = find_command("sim/systems/avionics_off")
simCMD_strobe_on       = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off      = find_command("sim/lights/strobe_lights_off")
simCMD_nav_on          = find_command("sim/lights/nav_lights_on")
simCMD_nav_off         = find_command("sim/lights/nav_lights_off")
simCMD_taxi_on         = find_command("sim/lights/taxi_lights_on")
simCMD_taxi_off        = find_command("sim/lights/taxi_lights_off")
simCMD_landing_on      = find_command("sim/lights/landing_lights_on")
simCMD_landing_off     = find_command("sim/lights/landing_lights_off")
simCMD_starter_L       = find_command("sim/starters/engage_starter_1")
simCMD_starter_R       = find_command("sim/starters/engage_starter_2")

-- The engine masters and fuel pumps belong to the aircraft's SASL plugin. They are looked up on first use, so the
-- load order of the two plugins does not matter.
da62DR_master_L = nil

local function find_aerobask()
	if da62DR_master_L == nil then
		da62DR_master_L    = find_dataref("aerobask/eng/sw_master1")
		da62DR_master_R    = find_dataref("aerobask/eng/sw_master2")
		da62DR_pump_L      = find_dataref("aerobask/eng/sw_fuel_pump1")
		da62DR_pump_R      = find_dataref("aerobask/eng/sw_fuel_pump2")
		da62CMD_master_L_up = find_command("aerobask/eng/master1_up")
		da62CMD_master_L_dn = find_command("aerobask/eng/master1_dn")
		da62CMD_master_R_up = find_command("aerobask/eng/master2_up")
		da62CMD_master_R_dn = find_command("aerobask/eng/master2_dn")
		da62CMD_pump_L_on  = find_command("aerobask/eng/fuel_pump1_on")
		da62CMD_pump_L_off = find_command("aerobask/eng/fuel_pump1_off")
		da62CMD_pump_R_on  = find_command("aerobask/eng/fuel_pump2_on")
		da62CMD_pump_R_off = find_command("aerobask/eng/fuel_pump2_off")
		da62DR_fuel_L      = find_dataref("aerobask/eng/sw_fuel_lever1")
		da62DR_fuel_R      = find_dataref("aerobask/eng/sw_fuel_lever2")
		da62CMD_fuel_L_up  = find_command("aerobask/eng/fuel_lever1_up")
		da62CMD_fuel_L_dn  = find_command("aerobask/eng/fuel_lever1_dn")
		da62CMD_fuel_R_up  = find_command("aerobask/eng/fuel_lever2_up")
		da62CMD_fuel_R_dn  = find_command("aerobask/eng/fuel_lever2_dn")
		da62CMD_lock_L_on  = find_command("aerobask/eng/xfeed_lock1_on")
		da62CMD_lock_R_on  = find_command("aerobask/eng/xfeed_lock2_on")
		da62CMD_ecu_test   = find_command("aerobask/eng/ecu_test_both")
	end
end

function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		find_aerobask()
		if simDR_battery_on[0] == 0 then
			if simDR_generator_on[0] == 0 then simCMD_generator_1_on:once() end
			if simDR_generator_on[1] == 0 then simCMD_generator_2_on:once() end
			simCMD_battery_on:once()
		elseif da62DR_master_L < 0.5 then
			da62CMD_master_L_up:once()
		elseif da62DR_master_R < 0.5 then
			da62CMD_master_R_up:once()
		end
	end
end

function master_step_off_CMDhandler(phase, duration)
	if phase == 0 and simDR_on_ground == 1 then
		find_aerobask()
		if da62DR_master_R > 0.5 then
			da62CMD_master_R_dn:once()
		elseif da62DR_master_L > 0.5 then
			da62CMD_master_L_dn:once()
		elseif simDR_battery_on[0] == 1 then
			simCMD_battery_off:once()
		end
	end
end

function avionics_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		find_aerobask()
		if simDR_avionics_on == 0 then
			simCMD_avionics_on:once()
		elseif da62DR_pump_L < 0.5 or da62DR_pump_R < 0.5 then
			da62CMD_pump_L_on:once()
			da62CMD_pump_R_on:once()
		end
	end
end

function avionics_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		find_aerobask()
		if da62DR_pump_L > 0.5 or da62DR_pump_R > 0.5 then
			da62CMD_pump_L_off:once()
			da62CMD_pump_R_off:once()
		elseif simDR_avionics_on == 1 and simDR_on_ground == 1 then
			simCMD_avionics_off:once()
		end
	end
end

function lights_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_strobe_on == 0 then
			simCMD_strobe_on:once()
		elseif simDR_nav_on == 0 then
			simCMD_nav_on:once()
		elseif simDR_taxi_on == 0 then
			simCMD_taxi_on:once()
		elseif simDR_landing_on == 0 then
			simCMD_landing_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_landing_on == 1 then
			simCMD_landing_off:once()
		elseif simDR_taxi_on == 1 then
			simCMD_taxi_off:once()
		elseif simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		end
	end
end

-- The checklist starts the engines one at a time, left first; starting both together is the owner's choice. Each
-- starter is released as soon as its own engine runs, or when the button is.
local cranking_L, cranking_R = false, false

function start_both_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_engine_running[0] == 0 then
			simCMD_starter_L:start()
			cranking_L = true
		end
		if simDR_engine_running[1] == 0 then
			simCMD_starter_R:start()
			cranking_R = true
		end
	end
	if cranking_L and (phase == 2 or simDR_engine_running[0] == 1) then
		simCMD_starter_L:stop()
		cranking_L = false
	end
	if cranking_R and (phase == 2 or simDR_engine_running[1] == 1) then
		simCMD_starter_R:stop()
		cranking_R = false
	end
end

local ecu_testing = false

function ecu_test_detent_CMDhandler(phase, duration)
	if phase == 0 and simDR_on_ground == 1 and simDR_park_brake > 0.5 then
		find_aerobask()
		da62CMD_ecu_test:start()
		ecu_testing = true
	elseif phase == 2 and ecu_testing then
		da62CMD_ecu_test:stop()
		ecu_testing = false
	end
end

-- Selector positions in the model: 0 = OFF, 1 = CROSSFEED, 2 = ON.
local FUEL_STEP_S = 0.3		-- time for the model to move a selector by one position

local fuel = { {wait = 0}, {wait = 0} }		-- per engine: target = position to reach

local function fuel_position(n)
	if n == 1 then return da62DR_fuel_L else return da62DR_fuel_R end
end

local function fuel_step(n, up)
	if n == 1 then
		if up then da62CMD_fuel_L_up:once() else da62CMD_fuel_L_dn:once() end
	else
		if up then da62CMD_fuel_R_up:once() else da62CMD_fuel_R_dn:once() end
	end
end

local function fuel_lock(n)
	if n == 1 then da62CMD_lock_L_on:once() else da62CMD_lock_R_on:once() end
end

-- The selectors move only after a button press, so the mouse still works on them.
function update_fuel_selectors()
	find_aerobask()
	for n = 1, 2 do
		local f = fuel[n]
		local position = fuel_position(n)
		f.wait = f.wait - SIM_PERIOD
		if f.target and f.wait <= 0 then
			if math.abs(position - f.target) < 0.5 then
				f.target = nil
				if f.lock and position > 1.5 then fuel_lock(n) end
				f.lock = false
			else
				fuel_step(n, position < f.target)
				f.wait = FUEL_STEP_S
			end
		end
	end
end

-- CROSSFEED feeds an engine from the other wing's tank, for single engine operation. The checklist allows it on both engines
-- only for the taxi test before take-off.
function fuel_left_xfeed_CMDhandler(phase, duration)
	if phase == 0 then
		fuel[1].target = 1
		fuel[1].lock = false
	end
end

function fuel_right_xfeed_CMDhandler(phase, duration)
	if phase == 0 then
		fuel[2].target = 1
		fuel[2].lock = false
	end
end

-- The closed red lock keeps a selector from going back past CROSSFEED to OFF. The model only closes it with the selector
-- out of OFF, so it waits until the selector is ON.
function fuel_left_on_CMDhandler(phase, duration)
	if phase == 0 then
		fuel[1].target = 2
		fuel[1].lock = true
	end
end

function fuel_right_on_CMDhandler(phase, duration)
	if phase == 0 then
		fuel[2].target = 2
		fuel[2].lock = true
	end
end

-- AP DISC, the red button on the stick: X-Plane's command disconnects the autopilot and interrupts the electric trim
-- while held. The yaw damper goes off with it, since the checklist wants both off for take-off and landing.
simCMD_yaw_damper_off    = find_command("sim/systems/yaw_damper_off")
simCMD_electric_trim_on  = find_command("sim/autopilot/electric_trim_servo_on")

function ap_disc_before_CMDhandler(phase, duration)
	if phase == 0 then simCMD_yaw_damper_off:once() end
end

function ap_disc_after_CMDhandler(phase, duration) end

wrap_command("sim/autopilot/ap_disc_trim_interrupt", ap_disc_before_CMDhandler, ap_disc_after_CMDhandler)

-- D button: one press engages the autopilot, the next one is AP DISC. On the ground it engages only with the parking brake
-- set, for the test in the checklist, so an extra press on the landing roll does nothing.
simDR_ap_servos  = find_dataref("sim/cockpit2/autopilot/servos_on")
simCMD_ap_on     = find_command("sim/autopilot/servos_on")
simCMD_yaw_damper_on = find_command("sim/systems/yaw_damper_on")
simCMD_ap_disc   = find_command("sim/autopilot/ap_disc_trim_interrupt")

local ap_disc_held = false

function ap_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_ap_servos > 0 then
			simCMD_ap_disc:start()
			ap_disc_held = true
		elseif simDR_on_ground == 0 or simDR_park_brake > 0.5 then
			simCMD_ap_on:once()
			if simDR_on_ground == 0 then simCMD_yaw_damper_on:once() end
		end
	elseif phase == 2 and ap_disc_held then
		simCMD_ap_disc:stop()
		ap_disc_held = false
	end
end

-- The red quadrant lever has no function in the profile, and its raw value (0 = forward) is read here. Only a move across
-- half travel works the gear, so a lever left in any position does nothing when the flight starts. On the ground UP is
-- ignored: after take-off, a lever that is already forward has to go back and forward again. The lever has no slot of its
-- own to look for, so it is found next to the blue one, the only axis assigned to the second throttle.
simDR_axis_assignment = find_dataref("sim/joystick/joystick_axis_assignments")
simDR_axis_value      = find_dataref("sim/joystick/joystick_axis_values")
simCMD_gear_up        = find_command("sim/flight_controls/landing_gear_up")
simCMD_gear_down      = find_command("sim/flight_controls/landing_gear_down")

local AXIS_THROTTLE_2 = 21
local AXIS_LAST       = 498
local GEAR_UP_BELOW   = 0.47		-- a small gap around half travel, so a lever resting there does not flicker
local GEAR_DOWN_ABOVE = 0.53

local red_axis = nil
local red_axis_wait = 0
local gear_lever = nil

local function find_red_axis()
	red_axis_wait = red_axis_wait - SIM_PERIOD
	if red_axis_wait > 0 then return end
	red_axis_wait = 1
	for i = 0, AXIS_LAST do
		if simDR_axis_assignment[i] == AXIS_THROTTLE_2 then
			red_axis = i + 1
			return
		end
	end
end

function update_gear_lever()
	if red_axis == nil then
		find_red_axis()
		return
	end
	local value = simDR_axis_value[red_axis]
	if value < 0 then return end		-- X-Plane has not read the lever yet
	local position = gear_lever
	if value < GEAR_UP_BELOW then
		position = "up"
	elseif value > GEAR_DOWN_ABOVE then
		position = "down"
	end
	if gear_lever ~= nil and position ~= gear_lever then
		if position == "down" then
			simCMD_gear_down:once()
		elseif simDR_on_ground == 0 then
			simCMD_gear_up:once()
		end
	end
	gear_lever = position
end

-- The pitch trim runs at three times the model's rate, the owner's preference. It also applies to the keyboard.
local ELEV_TRIM_TIME_S = 5
simDR_elev_trim_time = find_dataref("sim/aircraft/controls/acf_elev_trim_time")

-- The yoke hat trims faster than that, and only the hat: the keyboard and the autopilot keep their rate. Each command holds
-- the native one and, every frame, adds to the movement it made since the last frame, which keeps its own rules: no trim
-- without electrical power or while AP DISC is held, and no movement past the stops.
local HAT_TRIM_FACTOR = 1.5

simDR_elevator_trim = find_dataref("sim/cockpit2/controls/elevator_trim")
simDR_rudder_trim   = find_dataref("sim/cockpit2/controls/rudder_trim")
simDR_min_trim_elev = find_dataref("sim/aircraft/controls/acf_min_trim_elev")
simDR_max_trim_elev = find_dataref("sim/aircraft/controls/acf_max_trim_elev")
simDR_min_trim_rudd = find_dataref("sim/aircraft/controls/acf_min_trim_rudd")
simDR_max_trim_rudd = find_dataref("sim/aircraft/controls/acf_max_trim_rudd")

simCMD_pitch_trim_up     = find_command("sim/flight_controls/pitch_trim_up")
simCMD_pitch_trim_down   = find_command("sim/flight_controls/pitch_trim_down")
simCMD_rudder_trim_left  = find_command("sim/flight_controls/rudder_trim_left")
simCMD_rudder_trim_right = find_command("sim/flight_controls/rudder_trim_right")

-- Each hat direction keeps its own last position, since the pitch and rudder trims can run together.
local last_trim = {}

-- The new trim value, or nil when the native command did not move it in this direction (1 or -1)
local function faster(name, trim, direction, lower, upper)
	local moved = trim - last_trim[name]
	if moved * direction > 0 then
		trim = math.max(lower, math.min(upper, trim + moved * (HAT_TRIM_FACTOR - 1)))
		last_trim[name] = trim
		return trim
	end
	last_trim[name] = trim
	return nil
end

local function pitch_hat(name, native_command, direction, phase)
	if phase == 0 then
		last_trim[name] = simDR_elevator_trim
		native_command:start()
	elseif phase == 1 then
		local trim = faster(name, simDR_elevator_trim, direction, -simDR_min_trim_elev, simDR_max_trim_elev)
		if trim then simDR_elevator_trim = trim end
	elseif phase == 2 then
		native_command:stop()
	end
end

local function rudder_hat(name, native_command, direction, phase)
	if phase == 0 then
		last_trim[name] = simDR_rudder_trim
		native_command:start()
	elseif phase == 1 then
		local trim = faster(name, simDR_rudder_trim, direction, -simDR_min_trim_rudd, simDR_max_trim_rudd)
		if trim then simDR_rudder_trim = trim end
	elseif phase == 2 then
		native_command:stop()
	end
end

function hat_trim_up_CMDhandler(phase, duration)    pitch_hat("up", simCMD_pitch_trim_up, 1, phase) end
function hat_trim_down_CMDhandler(phase, duration)  pitch_hat("down", simCMD_pitch_trim_down, -1, phase) end
function hat_trim_left_CMDhandler(phase, duration)  rudder_hat("left", simCMD_rudder_trim_left, -1, phase) end
function hat_trim_right_CMDhandler(phase, duration) rudder_hat("right", simCMD_rudder_trim_right, 1, phase) end

-- The electric trim has no switch in this cockpit. Other commands can leave it off, and the trim buttons then do nothing.
function flight_start()
	simCMD_electric_trim_on:once()
	simDR_elev_trim_time = ELEV_TRIM_TIME_S
end

create_command("custom/da62/ap_toggle",         "DA62 autopilot on / AP DISC with yaw damper off", ap_toggle_CMDhandler)
create_command("custom/da62/ecu_test_detent",   "DA62 ECU TEST both engines while held, parking brake set", ecu_test_detent_CMDhandler)
create_command("custom/da62/fuel_left_on", "DA62 left fuel selector ON, red lock closed", fuel_left_on_CMDhandler)
create_command("custom/da62/fuel_left_xfeed", "DA62 left fuel selector CROSSFEED", fuel_left_xfeed_CMDhandler)
create_command("custom/da62/fuel_right_on", "DA62 right fuel selector ON, red lock closed", fuel_right_on_CMDhandler)
create_command("custom/da62/fuel_right_xfeed", "DA62 right fuel selector CROSSFEED", fuel_right_xfeed_CMDhandler)
create_command("custom/da62/hat_trim_up", "DA62 yoke hat trim: nose up", hat_trim_up_CMDhandler)
create_command("custom/da62/hat_trim_down", "DA62 yoke hat trim: nose down", hat_trim_down_CMDhandler)
create_command("custom/da62/hat_trim_left", "DA62 yoke hat trim: rudder left", hat_trim_left_CMDhandler)
create_command("custom/da62/hat_trim_right", "DA62 yoke hat trim: rudder right", hat_trim_right_CMDhandler)
create_command("custom/da62/master_step_on",    "DA62 master: ELECT, ENGINE L, ENGINE R",            master_step_on_CMDhandler)
create_command("custom/da62/master_step_off",   "DA62 master: ENGINE R, ENGINE L, ELECT (ground)",   master_step_off_CMDhandler)
create_command("custom/da62/avionics_step_on",  "DA62 avionic master on, then fuel pumps on",        avionics_step_on_CMDhandler)
create_command("custom/da62/avionics_step_off", "DA62 fuel pumps off, then avionic master off (ground)", avionics_step_off_CMDhandler)
create_command("custom/da62/start_both",        "DA62 START LEFT and START RIGHT together, hold",  start_both_CMDhandler)
create_command("custom/da62/lights_step_on",    "DA62 lights: next ON (strobe, nav, taxi, landing)",  lights_step_on_CMDhandler)
create_command("custom/da62/lights_step_off",   "DA62 lights: next OFF (landing, taxi, nav, strobe)", lights_step_off_CMDhandler)

-- X-Plane fills the transponder's flight ID before the livery sets its registration, so it keeps the default one. Copy the
-- registration whenever it changes; a flight ID typed by hand stays until then.
simDR_tailnum   = find_dataref("sim/aircraft/view/acf_tailnum")
simDR_flight_id = find_dataref("sim/cockpit2/radios/actuators/flight_id")

local registration = ""

function update_flight_id()
	if simDR_tailnum ~= registration then
		registration = simDR_tailnum
		simDR_flight_id = registration
	end
end

function after_physics()
	update_gear_lever()
	update_fuel_selectors()
	update_flight_id()
end
