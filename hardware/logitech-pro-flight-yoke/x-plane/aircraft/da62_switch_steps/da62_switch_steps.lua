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
--   custom/da62/fuel_left_on      : left FUEL SELECTOR ON with its red lock closed
--   custom/da62/fuel_right_on     : the same for the right engine
--   custom/da62/fuel_left_detent  : left FUEL SELECTOR in CROSSFEED while its power lever is in the detent, taxiing out only; ON out of it
--   custom/da62/fuel_right_detent : the same for the right engine
--
-- The last two are on the lever detents, which can be reached by accident on landing, so they never select OFF. That takes
-- the mouse: open the red lock, then pull the selector back.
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
simDR_groundspeed  = find_dataref("sim/flightmodel/position/groundspeed")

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

-- The selectors move only when a lever enters or leaves its detent, so CROSSFEED stays available with the mouse.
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

-- The checklist allows CROSSFEED on both engines only for the taxi test before take-off, and asks for ON on landing, so the
-- detents select it only on the ground, at taxi speed, and not after a flight until the airplane is parked, engines stopped.
local TAXI_MAX_MS = 15		-- about 30 kt
local AIRBORNE_S  = 3		-- longer than the airplane takes to settle on its wheels after loading
local airborne_time = 0
local flown = false

local function watch_flight()
	if simDR_on_ground == 0 then
		airborne_time = airborne_time + SIM_PERIOD
		if airborne_time > AIRBORNE_S then flown = true end
	else
		airborne_time = 0
		if flown and simDR_groundspeed < 1 and simDR_engine_running[0] == 0 and simDR_engine_running[1] == 0 then
			flown = false
		end
	end
end

local function taxiing_out()
	return simDR_on_ground == 1 and simDR_groundspeed < TAXI_MAX_MS and not flown
end

local function fuel_detent(n, phase)
	if phase == 0 then
		if taxiing_out() then fuel[n].target = 1 end
	elseif phase == 2 then
		fuel[n].target = 2
	end
end

function fuel_left_detent_CMDhandler(phase, duration)
	fuel_detent(1, phase)
end

function fuel_right_detent_CMDhandler(phase, duration)
	fuel_detent(2, phase)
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

-- The pitch trim runs at three times the model's rate: 5 s from stop to stop instead of 15 s, the owner's preference.
local ELEV_TRIM_TIME_S = 5
simDR_elev_trim_time = find_dataref("sim/aircraft/controls/acf_elev_trim_time")

-- The electric trim has no switch in this cockpit. Other commands can leave it off, and the trim buttons then do nothing.
function flight_start()
	airborne_time = 0
	flown = false
	simCMD_electric_trim_on:once()
	simDR_elev_trim_time = ELEV_TRIM_TIME_S
end

create_command("custom/da62/ap_toggle",         "DA62 autopilot on / AP DISC with yaw damper off", ap_toggle_CMDhandler)
create_command("custom/da62/ecu_test_detent",   "DA62 ECU TEST both engines while held, parking brake set", ecu_test_detent_CMDhandler)
create_command("custom/da62/fuel_left_on", "DA62 left fuel selector ON, red lock closed", fuel_left_on_CMDhandler)
create_command("custom/da62/fuel_left_detent", "DA62 left fuel selector: CROSSFEED in the detent", fuel_left_detent_CMDhandler)
create_command("custom/da62/fuel_right_on", "DA62 right fuel selector ON, red lock closed", fuel_right_on_CMDhandler)
create_command("custom/da62/fuel_right_detent", "DA62 right fuel selector: CROSSFEED in the detent", fuel_right_detent_CMDhandler)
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
	watch_flight()
	update_fuel_selectors()
	update_flight_id()
end
