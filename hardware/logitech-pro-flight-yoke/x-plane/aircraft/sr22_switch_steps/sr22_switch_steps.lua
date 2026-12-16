--
-- Step-by-step switch commands for the Laminar Cirrus SR22 (one press per step), for yoke buttons.
-- Order follows the SR22 POH flow: batteries before start, alternators after start,
-- and the reverse on shutdown. The SR22 has no beacon or taxi light: the strobes are the
-- anti-collision lights and the landing light is used for taxi.
--
--   custom/sr22/master_on         : BAT 1, BAT 2, ALT 1, ALT 2 all ON in one press
--   custom/sr22/master_off        : ALT 2, ALT 1, BAT 2, BAT 1 all OFF in one press
--   custom/sr22/master_step_on    : BAT 1 -> BAT 2 -> ALT 1 -> ALT 2 (next one that is OFF)
--   custom/sr22/master_step_off   : ALT 2 -> ALT 1 -> BAT 2 -> BAT 1 (next one that is ON)
--   custom/sr22/avionics_on       : AVIONICS ON (single switch)
--   custom/sr22/avionics_off      : AVIONICS OFF
--   custom/sr22/lights_step_on    : next light ON: STROBE -> NAV -> LAND
--   custom/sr22/lights_step_off   : next light OFF: LAND -> NAV -> STROBE
--   custom/sr22/boost_pump_toggle : BOOST PUMP: OFF/PRIME -> BOOST, BOOST -> OFF
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on")
simDR_avionics_on  = find_dataref("sim/cockpit2/switches/avionics_power_on")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_landing_on   = find_dataref("sim/cockpit2/switches/landing_lights_on")

simCMD_battery_1_on    = find_command("sim/electrical/battery_1_on")
simCMD_battery_1_off   = find_command("sim/electrical/battery_1_off")
simCMD_battery_2_on    = find_command("sim/electrical/battery_2_on")
simCMD_battery_2_off   = find_command("sim/electrical/battery_2_off")
simCMD_generator_1_on  = find_command("sim/electrical/generator_1_on")
simCMD_generator_1_off = find_command("sim/electrical/generator_1_off")
simCMD_generator_2_on  = find_command("sim/electrical/generator_2_on")
simCMD_generator_2_off = find_command("sim/electrical/generator_2_off")
simCMD_avionics_on     = find_command("sim/systems/avionics_on")
simCMD_avionics_off    = find_command("sim/systems/avionics_off")
simCMD_nav_on          = find_command("sim/lights/nav_lights_on")
simCMD_nav_off         = find_command("sim/lights/nav_lights_off")
simCMD_strobe_on       = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off      = find_command("sim/lights/strobe_lights_off")
simCMD_landing_on      = find_command("sim/lights/landing_01_light_on")
simCMD_landing_off     = find_command("sim/lights/landing_01_light_off")

-- The boost pump switch belongs to SR22.systems.lua (1 = BOOST, 0 = OFF, -1 = PRIME).
-- It is looked up on first use, so the load order of the two scripts does not matter.
sr22DR_boost_pump      = nil
sr22CMD_boost_on       = nil
sr22CMD_boost_off      = nil

local function find_boost_pump()
	if sr22DR_boost_pump == nil then
		sr22DR_boost_pump = find_dataref("laminar/sr22/switch/boost_pump")
		sr22CMD_boost_on  = find_command("laminar/sr22/switch/boost_pump_boost")
		sr22CMD_boost_off = find_command("laminar/sr22/switch/boost_pump_off")
	end
end

function master_on_CMDhandler(phase, duration)
	if phase == 0 then
		simCMD_battery_1_on:once()
		simCMD_battery_2_on:once()
		simCMD_generator_1_on:once()
		simCMD_generator_2_on:once()
	end
end

function master_off_CMDhandler(phase, duration)
	if phase == 0 then
		simCMD_generator_2_off:once()
		simCMD_generator_1_off:once()
		simCMD_battery_2_off:once()
		simCMD_battery_1_off:once()
	end
end

function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_battery_on[0] == 0 then
			simCMD_battery_1_on:once()
		elseif simDR_battery_on[1] == 0 then
			simCMD_battery_2_on:once()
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
		elseif simDR_battery_on[1] == 1 then
			simCMD_battery_2_off:once()
		elseif simDR_battery_on[0] == 1 then
			simCMD_battery_1_off:once()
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
		if simDR_strobe_on == 0 then
			simCMD_strobe_on:once()
		elseif simDR_nav_on == 0 then
			simCMD_nav_on:once()
		elseif simDR_landing_on == 0 then
			simCMD_landing_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_landing_on == 1 then
			simCMD_landing_off:once()
		elseif simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		end
	end
end

function boost_pump_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		find_boost_pump()
		if sr22DR_boost_pump == 1 then
			sr22CMD_boost_off:once()
		else
			sr22CMD_boost_on:once()
		end
	end
end

create_command("custom/sr22/master_on",         "SR22 master ON: BAT 1, BAT 2, ALT 1, ALT 2", master_on_CMDhandler)
create_command("custom/sr22/master_off",        "SR22 master OFF: ALT 2, ALT 1, BAT 2, BAT 1", master_off_CMDhandler)
create_command("custom/sr22/master_step_on",    "SR22 master: BAT 1, BAT 2, ALT 1, ALT 2",   master_step_on_CMDhandler)
create_command("custom/sr22/master_step_off",   "SR22 master: ALT 2, ALT 1, BAT 2, BAT 1",   master_step_off_CMDhandler)
create_command("custom/sr22/avionics_on",       "SR22 avionics on",                          avionics_on_CMDhandler)
create_command("custom/sr22/avionics_off",      "SR22 avionics off",                         avionics_off_CMDhandler)
create_command("custom/sr22/lights_step_on",    "SR22 lights: next ON (strobe, nav, landing)",  lights_step_on_CMDhandler)
create_command("custom/sr22/lights_step_off",   "SR22 lights: next OFF (landing, nav, strobe)", lights_step_off_CMDhandler)
create_command("custom/sr22/boost_pump_toggle", "SR22 boost pump: boost / off",              boost_pump_toggle_CMDhandler)
