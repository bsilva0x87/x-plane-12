--
-- Step-by-step switch commands for the Laminar Beechcraft Baron 58 (two IO-550), for yoke buttons.
-- Order: battery before start and the alternators after it, left one first, and the reverse on shutdown;
-- lights from the beacon before start to the strobes at line-up, and the reverse on shutdown.
-- The model has one battery, so battery 1 is the whole BATTERY switch.
--
--   custom/b58/master_step_on    : BAT -> ALT L -> ALT R (next one that is OFF)
--   custom/b58/master_step_off   : ALT R -> ALT L -> BAT (next one that is ON)
--   custom/b58/avionics_on / _off : AVIONICS MASTER ON / OFF
--   custom/b58/lights_step_on    : next light ON: BEACON -> NAV -> TAXI -> LDG (L+R) -> STROBE
--   custom/b58/lights_step_off   : next light OFF: STROBE -> LDG -> TAXI -> NAV -> BEACON
--   custom/b58/ignition_key_L    : left magneto/start switch, OFF -> R -> L -> BOTH; held in BOTH (half a
--   custom/b58/ignition_key_R      second or more) it turns to START and springs back to BOTH on release
--   custom/b58/aux_pumps_toggle  : both aux fuel pumps HIGH / OFF
--   custom/b58/feather_hold      : both propellers feathered while held, back to normal on release
--   custom/b58/park_brake_toggle : parking brake set (toe brake pressure trapped by the valve) / released
--

simDR_park_valve   = find_dataref("sim/cockpit2/controls/park_brake_valve")
simDR_park_brake   = find_dataref("sim/cockpit2/controls/parking_brake_ratio")
simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on")
simDR_fuel_pump_on = find_dataref("sim/cockpit2/engine/actuators/fuel_pump_on")
simDR_prop_lever   = find_dataref("sim/cockpit2/engine/actuators/prop_rotation_speed_rad_sec")
simDR_prop_min     = find_dataref("sim/aircraft/controls/acf_RSC_mingov_prp")
simDR_prop_max     = find_dataref("sim/aircraft/controls/acf_RSC_redline_prp")
simDR_ignition_key = find_dataref("sim/cockpit2/engine/actuators/ignition_key")
simDR_beacon_on    = find_dataref("sim/cockpit2/switches/beacon_on")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_taxi_on      = find_dataref("sim/cockpit2/switches/taxi_light_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_landing_sw   = find_dataref("sim/cockpit2/switches/landing_lights_switch")

simCMD_battery_on      = find_command("sim/electrical/battery_1_on")
simCMD_battery_off     = find_command("sim/electrical/battery_1_off")
simCMD_generator_1_on  = find_command("sim/electrical/generator_1_on")
simCMD_generator_1_off = find_command("sim/electrical/generator_1_off")
simCMD_generator_2_on  = find_command("sim/electrical/generator_2_on")
simCMD_generator_2_off = find_command("sim/electrical/generator_2_off")
simCMD_avionics_on     = find_command("sim/systems/avionics_on")
simCMD_avionics_off    = find_command("sim/systems/avionics_off")
simCMD_beacon_on       = find_command("sim/lights/beacon_lights_on")
simCMD_beacon_off      = find_command("sim/lights/beacon_lights_off")
simCMD_nav_on          = find_command("sim/lights/nav_lights_on")
simCMD_nav_off         = find_command("sim/lights/nav_lights_off")
simCMD_taxi_on         = find_command("sim/lights/taxi_lights_on")
simCMD_taxi_off        = find_command("sim/lights/taxi_lights_off")
simCMD_landing_1_on    = find_command("sim/lights/landing_01_light_on")
simCMD_landing_1_off   = find_command("sim/lights/landing_01_light_off")
simCMD_landing_2_on    = find_command("sim/lights/landing_02_light_on")
simCMD_landing_2_off   = find_command("sim/lights/landing_02_light_off")
simCMD_strobe_on       = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off      = find_command("sim/lights/strobe_lights_off")
simCMD_fuel_pump_1_on  = find_command("sim/fuel/fuel_pump_1_on")
simCMD_fuel_pump_1_off = find_command("sim/fuel/fuel_pump_1_off")
simCMD_fuel_pump_2_on  = find_command("sim/fuel/fuel_pump_2_on")
simCMD_fuel_pump_2_off = find_command("sim/fuel/fuel_pump_2_off")

-- Propeller lever positions, in rad/s. X-Plane feathers this model when the lever goes below the governing
-- range (acf/_feather_on_prop_pull_EQ 1). The low RPM stop is where the profile's propeller curve ends.
local PROP_LEVER_FEATHER  = 0
local PROP_LOW_STOP_RATIO = 0.1

local function landing_on()
	return simDR_landing_sw[0] >= 0.5 or simDR_landing_sw[1] >= 0.5
end

function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_battery_on[0] == 0 then
			simCMD_battery_on:once()
		elseif simDR_generator_on[0] == 0 then
			simCMD_generator_1_on:once()
		elseif simDR_generator_on[1] == 0 then
			simCMD_generator_2_on:once()
		end
	end
end

function master_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_generator_on[1] == 1 then
			simCMD_generator_2_off:once()
		elseif simDR_generator_on[0] == 1 then
			simCMD_generator_1_off:once()
		elseif simDR_battery_on[0] == 1 then
			simCMD_battery_off:once()
		end
	end
end

function avionics_on_CMDhandler(phase, duration)
	if phase == 0 then simCMD_avionics_on:once() end
end

function avionics_off_CMDhandler(phase, duration)
	if phase == 0 then simCMD_avionics_off:once() end
end

function lights_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_beacon_on == 0 then
			simCMD_beacon_on:once()
		elseif simDR_nav_on == 0 then
			simCMD_nav_on:once()
		elseif simDR_taxi_on == 0 then
			simCMD_taxi_on:once()
		elseif not landing_on() then
			simCMD_landing_1_on:once()
			simCMD_landing_2_on:once()
		elseif simDR_strobe_on == 0 then
			simCMD_strobe_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		elseif landing_on() then
			simCMD_landing_1_off:once()
			simCMD_landing_2_off:once()
		elseif simDR_taxi_on == 1 then
			simCMD_taxi_off:once()
		elseif simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_beacon_on == 1 then
			simCMD_beacon_off:once()
		end
	end
end

-- X-Plane key values, in the notch order of the real switch: 0 = OFF, 1 = R, 2 = L, 3 = BOTH, 4 = START
-- (measured in the simulator; DataRefs.txt names 1 and 2 the other way round). One press is one notch.
local KEY_HOLD_TO_START = 0.5

local function ignition_key(engine)
	local index = engine - 1
	local key_up  = find_command("sim/ignition/ignition_up_" .. engine)
	local starter = find_command("sim/starters/engage_starter_" .. engine)
	local starter_engaged = false

	return function(phase, duration)
		if phase == 0 then
			if simDR_ignition_key[index] < 3 then key_up:once() end
		elseif phase == 1 then
			if not starter_engaged and duration >= KEY_HOLD_TO_START and simDR_ignition_key[index] >= 3 then
				starter:start()
				starter_engaged = true
			end
		elseif phase == 2 then
			if starter_engaged then
				starter:stop()
				starter_engaged = false
			end
		end
	end
end

ignition_key_L_CMDhandler = ignition_key(1)
ignition_key_R_CMDhandler = ignition_key(2)

-- fuel_pump_on: 0 = off, 1 = high, 2 = auto (low). Either pump on in any position counts as on.
function aux_pumps_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_fuel_pump_on[0] ~= 0 or simDR_fuel_pump_on[1] ~= 0 then
			simCMD_fuel_pump_1_off:once()
			simCMD_fuel_pump_2_off:once()
		else
			simCMD_fuel_pump_1_on:once()
			simCMD_fuel_pump_2_on:once()
		end
	end
end

-- Pulling the propeller levers through the low RPM detent feathers both propellers, on the ground or in flight.
-- The levers are written every frame while the button is held, and go back to the low RPM stop on release.
local function set_prop_levers(rad_sec)
	for i = 0, 1 do
		simDR_prop_lever[i] = rad_sec
	end
end

function feather_hold_CMDhandler(phase, duration)
	if phase == 2 then
		set_prop_levers(simDR_prop_min + PROP_LOW_STOP_RATIO * (simDR_prop_max - simDR_prop_min))
	else
		set_prop_levers(PROP_LEVER_FEATHER)
	end
end

-- The parking brake is a valve that traps the pressure of the toe brakes, so closing it with the feet off the
-- pedals holds nothing. One press does the whole procedure: pedals pressed and valve closed. The next opens it.
function park_brake_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_park_valve == 1 and simDR_park_brake > 0 then
			simDR_park_valve = 0
			simDR_park_brake = 0
		else
			simDR_park_brake = 1
			simDR_park_valve = 1
		end
	end
end

create_command("custom/b58/master_step_on",   "Baron master: BAT, ALT L, ALT R",                        master_step_on_CMDhandler)
create_command("custom/b58/master_step_off",  "Baron master: ALT R, ALT L, BAT",                        master_step_off_CMDhandler)
create_command("custom/b58/avionics_on",      "Baron avionics master on",                               avionics_on_CMDhandler)
create_command("custom/b58/avionics_off",     "Baron avionics master off",                              avionics_off_CMDhandler)
create_command("custom/b58/lights_step_on",   "Baron lights: next ON (beacon to strobe)",               lights_step_on_CMDhandler)
create_command("custom/b58/lights_step_off",  "Baron lights: next OFF (strobe to beacon)",              lights_step_off_CMDhandler)
create_command("custom/b58/ignition_key_L",   "Baron left magneto switch: towards BOTH, hold for START",  ignition_key_L_CMDhandler)
create_command("custom/b58/ignition_key_R",   "Baron right magneto switch: towards BOTH, hold for START", ignition_key_R_CMDhandler)
create_command("custom/b58/aux_pumps_toggle", "Baron aux fuel pumps HIGH / off",                        aux_pumps_toggle_CMDhandler)
create_command("custom/b58/feather_hold",     "Baron propellers feathered while held",                  feather_hold_CMDhandler)
create_command("custom/b58/park_brake_toggle", "Baron parking brake set / release", park_brake_toggle_CMDhandler)
