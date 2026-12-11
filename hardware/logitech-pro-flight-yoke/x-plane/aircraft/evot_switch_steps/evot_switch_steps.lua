--
-- Step-by-step switch commands for the Laminar Lancair Evolution N844X (PT6A-42), for yoke buttons.
-- Order follows the N844X POH flow: batteries before start, generator and DC power after start,
-- ignition before fuel for the start, ignition off once the start is complete. The alternator is a
-- backup only (never on together with the generator), so no step turns it on. The Evolution has no
-- beacon or taxi light: the strobes announce the start and the landing light is used for taxi.
-- Avionics have no switch in this model (always powered with the bus).
--
--   custom/evot/master_step_on    : BAT 1 -> BAT 2 -> GEN -> DC PWR (next one that is OFF)
--   custom/evot/master_step_off   : DC PWR -> GEN -> BAT 2 -> BAT 1 (next one that is ON)
--   custom/evot/start_step_on     : IGNITION ON -> FUEL PUMP ON
--   custom/evot/start_step_off    : IGNITION OFF -> FUEL PUMP OFF
--   custom/evot/lights_step_on    : next light ON: STROBE -> NAV -> LAND
--   custom/evot/lights_step_off   : next light OFF: LAND -> NAV -> STROBE
--   custom/evot/beta_hold         : power lever in BETA while held (ground only), back to normal on release
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on")
simDR_dc_power     = find_dataref("sim/cockpit2/electrical/cross_tie")
simDR_igniter_on   = find_dataref("sim/cockpit2/engine/actuators/igniter_on")
simDR_fuel_pump_on = find_dataref("sim/cockpit2/engine/actuators/fuel_pump_on")
simDR_prop_mode    = find_dataref("sim/cockpit2/engine/actuators/prop_mode")
simDR_on_ground    = find_dataref("sim/flightmodel/failures/onground_any")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_landing_sw   = find_dataref("sim/cockpit2/switches/landing_lights_switch")

simCMD_battery_1_on    = find_command("sim/electrical/battery_1_on")
simCMD_battery_1_off   = find_command("sim/electrical/battery_1_off")
simCMD_battery_2_on    = find_command("sim/electrical/battery_2_on")
simCMD_battery_2_off   = find_command("sim/electrical/battery_2_off")
simCMD_generator_on    = find_command("sim/electrical/generator_1_on")
simCMD_generator_off   = find_command("sim/electrical/generator_1_off")
simCMD_dc_power_on     = find_command("sim/electrical/cross_tie_on")
simCMD_dc_power_off    = find_command("sim/electrical/cross_tie_off")
simCMD_igniter_on      = find_command("sim/igniters/igniter_contin_on_1")
simCMD_igniter_off     = find_command("sim/igniters/igniter_contin_off_1")
simCMD_fuel_pump_on    = find_command("sim/fuel/fuel_pump_1_on")
simCMD_fuel_pump_off   = find_command("sim/fuel/fuel_pump_1_off")
simCMD_nav_on          = find_command("sim/lights/nav_lights_on")
simCMD_nav_off         = find_command("sim/lights/nav_lights_off")
simCMD_strobe_on       = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off      = find_command("sim/lights/strobe_lights_off")
simCMD_landing_on      = find_command("sim/lights/landing_01_light_on")
simCMD_landing_off     = find_command("sim/lights/landing_01_light_off")

local PROP_MODE_NORMAL = 1
local PROP_MODE_BETA   = 2

function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_battery_on[0] == 0 then
			simCMD_battery_1_on:once()
		elseif simDR_battery_on[1] == 0 then
			simCMD_battery_2_on:once()
		elseif simDR_generator_on[0] == 0 then
			simCMD_generator_on:once()
		elseif simDR_dc_power == 0 then
			simCMD_dc_power_on:once()
		end
	end
end

function master_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_dc_power == 1 then
			simCMD_dc_power_off:once()
		elseif simDR_generator_on[0] == 1 then
			simCMD_generator_off:once()
		elseif simDR_battery_on[1] == 1 then
			simCMD_battery_2_off:once()
		elseif simDR_battery_on[0] == 1 then
			simCMD_battery_1_off:once()
		end
	end
end

function start_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_igniter_on[0] == 0 then
			simCMD_igniter_on:once()
		elseif simDR_fuel_pump_on[0] == 0 then
			simCMD_fuel_pump_on:once()
		end
	end
end

function start_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_igniter_on[0] == 1 then
			simCMD_igniter_off:once()
		elseif simDR_fuel_pump_on[0] ~= 0 then
			simCMD_fuel_pump_off:once()
		end
	end
end

function lights_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_strobe_on == 0 then
			simCMD_strobe_on:once()
		elseif simDR_nav_on == 0 then
			simCMD_nav_on:once()
		elseif simDR_landing_sw[0] < 0.5 then
			simCMD_landing_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_landing_sw[0] >= 0.5 then
			simCMD_landing_off:once()
		elseif simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		end
	end
end

-- Pulling the power lever into the quadrant detent works like the PT6 beta trigger: the propeller
-- goes to beta (ground fine pitch) for taxi and stays there while the detent is held. Beta is
-- locked out in flight, as the lift gate does on the real lever. Feather is never touched.
local beta_by_button = false

function beta_hold_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_on_ground == 1 and simDR_prop_mode[0] == PROP_MODE_NORMAL then
			simDR_prop_mode[0] = PROP_MODE_BETA
			beta_by_button = true
		end
	elseif phase == 2 then
		if beta_by_button and simDR_prop_mode[0] == PROP_MODE_BETA then
			simDR_prop_mode[0] = PROP_MODE_NORMAL
		end
		beta_by_button = false
	end
end

create_command("custom/evot/master_step_on",  "Evolution master: BAT 1, BAT 2, GEN, DC PWR",      master_step_on_CMDhandler)
create_command("custom/evot/master_step_off", "Evolution master: DC PWR, GEN, BAT 2, BAT 1",      master_step_off_CMDhandler)
create_command("custom/evot/start_step_on",   "Evolution start: ignition on, then fuel pump on",  start_step_on_CMDhandler)
create_command("custom/evot/start_step_off",  "Evolution start: ignition off, then fuel pump off", start_step_off_CMDhandler)
create_command("custom/evot/lights_step_on",  "Evolution lights: next ON (strobe, nav, landing)", lights_step_on_CMDhandler)
create_command("custom/evot/lights_step_off", "Evolution lights: next OFF (landing, nav, strobe)", lights_step_off_CMDhandler)
create_command("custom/evot/beta_hold",       "Evolution power lever in beta while held (ground)", beta_hold_CMDhandler)
