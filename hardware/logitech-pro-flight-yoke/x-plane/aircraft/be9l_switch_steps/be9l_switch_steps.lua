--
-- Step-by-step switch commands for the Laminar Beechcraft King Air C90B (two PT6A-21), for yoke buttons.
-- Order follows the King Air flow: battery before start, the right engine started first (battery in the
-- right wing root) with its generator on before the left start, left generator last; lights from the
-- beacon before start to the strobes at line-up, and the reverse on shutdown. The model's own switch
-- commands are used where it has them, so the cockpit switches move with the buttons.
--
--   custom/be9l/master_step_on       : BAT -> GEN R -> GEN L (next one that is OFF)
--   custom/be9l/master_step_off      : GEN L -> GEN R -> BAT (next one that is ON)
--   custom/be9l/avionics_on / _off   : AVIONICS MASTER ON / OFF
--   custom/be9l/lights_step_on       : next light ON: BEACON -> NAV -> TAXI -> LDG (L+R) -> RECOG -> STROBE
--   custom/be9l/lights_step_off      : next light OFF: STROBE -> RECOG -> LDG -> TAXI -> NAV -> BEACON
--   custom/be9l/ign_start_R_toggle   : right IGNITION & ENGINE START switch ON (latched) / OFF
--   custom/be9l/ign_start_L_toggle   : left IGNITION & ENGINE START switch ON (latched) / OFF
--   custom/be9l/boost_pumps_toggle   : both standby boost pumps ON / OFF
--   custom/be9l/beta_hold            : both power levers in BETA while held (ground only)
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on")
simDR_fuel_pump_on = find_dataref("sim/cockpit2/engine/actuators/fuel_pump_on")
simDR_prop_mode    = find_dataref("sim/cockpit2/engine/actuators/prop_mode")
simDR_on_ground    = find_dataref("sim/flightmodel/failures/onground_any")
simDR_beacon_on    = find_dataref("sim/cockpit2/switches/beacon_on")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_taxi_on      = find_dataref("sim/cockpit2/switches/taxi_light_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_landing_sw   = find_dataref("sim/cockpit2/switches/landing_lights_switch")
simDR_generic_sw   = find_dataref("sim/cockpit2/switches/generic_lights_switch")

simCMD_battery_on      = find_command("sim/electrical/battery_1_on")
simCMD_battery_off     = find_command("sim/electrical/battery_1_off")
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
simCMD_recog_toggle    = find_command("sim/lights/generic_03_light_tog")
simCMD_strobe_on       = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off      = find_command("sim/lights/strobe_lights_off")
simCMD_fuel_pump_1_on  = find_command("sim/fuel/fuel_pump_1_on")
simCMD_fuel_pump_1_off = find_command("sim/fuel/fuel_pump_1_off")
simCMD_fuel_pump_2_on  = find_command("sim/fuel/fuel_pump_2_on")
simCMD_fuel_pump_2_off = find_command("sim/fuel/fuel_pump_2_off")

-- Recognition lights are generic light 03 (generic_lights_switch index 2) in this model.
local RECOG = 2
local PROP_MODE_NORMAL = 1
local PROP_MODE_BETA   = 2

-- Switches that belong to the C90 systems script are looked up on first use, so the load order of
-- the scripts does not matter.
local c90 = nil
c90DR_ign_pos_L = nil
c90DR_ign_pos_R = nil

local function find_c90()
	if c90 == nil then
		c90 = {
			gen1_up   = find_command("laminar/c90/electrical/switch/generator1_up"),
			gen1_dn   = find_command("laminar/c90/electrical/switch/generator1_dn"),
			gen2_up   = find_command("laminar/c90/electrical/switch/generator2_up"),
			gen2_dn   = find_command("laminar/c90/electrical/switch/generator2_dn"),
			ign_up_L  = find_command("laminar/c90/powerplant/switch/ign_start_up_L"),
			ign_dn_L  = find_command("laminar/c90/powerplant/switch/ign_start_dn_L"),
			ign_up_R  = find_command("laminar/c90/powerplant/switch/ign_start_up_R"),
			ign_dn_R  = find_command("laminar/c90/powerplant/switch/ign_start_dn_R"),
		}
		-- xlua binds datarefs to globals only, so the switch positions are globals.
		c90DR_ign_pos_L = find_dataref("laminar/c90/powerplant/switch/ign_start_pos_L")
		c90DR_ign_pos_R = find_dataref("laminar/c90/powerplant/switch/ign_start_pos_R")
	end
end

local function landing_on()
	return simDR_landing_sw[0] >= 0.5 or simDR_landing_sw[1] >= 0.5
end

function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if simDR_battery_on[0] == 0 then
			simCMD_battery_on:once()
		elseif simDR_generator_on[1] == 0 then
			c90.gen2_up:once()
		elseif simDR_generator_on[0] == 0 then
			c90.gen1_up:once()
		end
	end
end

function master_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if simDR_generator_on[0] == 1 then
			c90.gen1_dn:once()
		elseif simDR_generator_on[1] == 1 then
			c90.gen2_dn:once()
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
		elseif simDR_generic_sw[RECOG] < 0.5 then
			simCMD_recog_toggle:once()
		elseif simDR_strobe_on == 0 then
			simCMD_strobe_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		elseif simDR_generic_sw[RECOG] >= 0.5 then
			simCMD_recog_toggle:once()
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

-- IGNITION & ENGINE START: ON (latched) motors the engine with ignition; the pilot moves the condition
-- lever to LOW IDLE at 12 % N1 minimum and turns the switch OFF once the start is complete (~50 % N1).
function ign_start_R_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if c90DR_ign_pos_R == 1 then c90.ign_dn_R:once() else c90.ign_up_R:once() end
	end
end

function ign_start_L_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if c90DR_ign_pos_L == 1 then c90.ign_dn_L:once() else c90.ign_up_L:once() end
	end
end

function boost_pumps_toggle_CMDhandler(phase, duration)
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

-- Pulling the power levers into the quadrant detent works like lifting them over the idle gate: both
-- propellers go to beta (ground fine pitch) while held. Beta is locked out in flight. Feather is never touched.
local beta_by_button = false

function beta_hold_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_on_ground == 1 then
			for i = 0, 1 do
				if simDR_prop_mode[i] == PROP_MODE_NORMAL then simDR_prop_mode[i] = PROP_MODE_BETA end
			end
			beta_by_button = true
		end
	elseif phase == 2 then
		if beta_by_button then
			for i = 0, 1 do
				if simDR_prop_mode[i] == PROP_MODE_BETA then simDR_prop_mode[i] = PROP_MODE_NORMAL end
			end
		end
		beta_by_button = false
	end
end

create_command("custom/be9l/master_step_on",     "King Air master: BAT, GEN R, GEN L",                    master_step_on_CMDhandler)
create_command("custom/be9l/master_step_off",    "King Air master: GEN L, GEN R, BAT",                    master_step_off_CMDhandler)
create_command("custom/be9l/avionics_on",        "King Air avionics master on",                           avionics_on_CMDhandler)
create_command("custom/be9l/avionics_off",       "King Air avionics master off",                          avionics_off_CMDhandler)
create_command("custom/be9l/lights_step_on",     "King Air lights: next ON (beacon to strobe)",           lights_step_on_CMDhandler)
create_command("custom/be9l/lights_step_off",    "King Air lights: next OFF (strobe to beacon)",          lights_step_off_CMDhandler)
create_command("custom/be9l/ign_start_R_toggle", "King Air right ignition & engine start on / off",       ign_start_R_toggle_CMDhandler)
create_command("custom/be9l/ign_start_L_toggle", "King Air left ignition & engine start on / off",        ign_start_L_toggle_CMDhandler)
create_command("custom/be9l/boost_pumps_toggle", "King Air standby boost pumps on / off",                 boost_pumps_toggle_CMDhandler)
create_command("custom/be9l/beta_hold",          "King Air power levers in beta while held (ground)",     beta_hold_CMDhandler)
