--
-- Step-by-step switch commands for the vFlyteAir Piper Cherokee 140 (one press per step), for yoke buttons.
--
--   custom/pa28/master_step_on     : MASTER ON -> FUEL PUMP ON
--   custom/pa28/master_step_off    : FUEL PUMP OFF -> MASTER OFF
--   custom/pa28/avionics_step_on   : AVIONICS MASTER ON -> Aspen E5 ON
--   custom/pa28/avionics_step_off  : Aspen E5 OFF -> AVIONICS MASTER OFF
--   custom/pa28/lights_step_on     : next light ON, in order BEACON -> NAV -> STROBE
--   custom/pa28/lights_step_off    : next light OFF, in order STROBE -> NAV -> BEACON
--   custom/pa28/fuel_select        : fuel tank selector OFF -> LEFT, then LEFT <-> RIGHT; it never goes to OFF
--   (landing light excluded: it stays on its own buttons; the aircraft has no taxi light)
--
-- The electric fuel pump also goes off by itself once per engine start on the ground, PUMP_OFF_DELAY_S after the engine
-- runs on its own. It never goes off by itself in the air. For takeoff and landing, master_step_on turns it on again.
--

local PUMP_OFF_DELAY_S = 5
local RUNNING_RPM = 500          -- above what the starter alone reaches (about 290 RPM)

simDR_battery_on     = find_dataref("sim/cockpit2/electrical/battery_on[0]")
simDR_pump_on        = find_dataref("sim/cockpit2/engine/actuators/fuel_pump_on[0]")
simDR_avionics_on    = find_dataref("sim/cockpit2/switches/avionics_power_on")
simDR_nav_on         = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_beacon_on      = find_dataref("sim/cockpit2/switches/beacon_on")
simDR_strobe_on      = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_engine_running = find_dataref("sim/flightmodel/engine/ENGN_running[0]")
simDR_rpm            = find_dataref("sim/cockpit2/engine/indicators/engine_speed_rpm[0]")
simDR_on_ground      = find_dataref("sim/flightmodel/failures/onground_any")
simDR_fuel_selector  = find_dataref("sim/cockpit2/fuel/fuel_tank_selector")   -- 0 off, 1 left, 3 right
e5DR_power           = find_dataref("VFLYTEAIR/E5/E5_Power")

simCMD_battery_on   = find_command("sim/electrical/battery_1_on")
simCMD_battery_off  = find_command("sim/electrical/battery_1_off")
simCMD_pump_on      = find_command("sim/fuel/fuel_pump_1_on")
simCMD_pump_off     = find_command("sim/fuel/fuel_pump_1_off")
simCMD_avionics_on  = find_command("sim/systems/avionics_on")
simCMD_avionics_off = find_command("sim/systems/avionics_off")
simCMD_nav_on       = find_command("sim/lights/nav_lights_on")
simCMD_nav_off      = find_command("sim/lights/nav_lights_off")
simCMD_beacon_on    = find_command("sim/lights/beacon_lights_on")
simCMD_beacon_off   = find_command("sim/lights/beacon_lights_off")
simCMD_strobe_on    = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off   = find_command("sim/lights/strobe_lights_off")
simCMD_fuel_left    = find_command("sim/fuel/fuel_selector_lft")
simCMD_fuel_right   = find_command("sim/fuel/fuel_selector_rgt")
e5CMD_power         = find_command("VFLYTEAIR/E5/cmd_REVButton")   -- on / off toggle

function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_battery_on == 0 then
			simCMD_battery_on:once()
		elseif simDR_pump_on == 0 then
			simCMD_pump_on:once()
		end
	end
end

function master_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_pump_on == 1 then
			simCMD_pump_off:once()
		elseif simDR_battery_on == 1 then
			simCMD_battery_off:once()
		end
	end
end

function avionics_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_avionics_on == 0 then
			simCMD_avionics_on:once()
		elseif e5DR_power == 0 then
			e5CMD_power:once()
		end
	end
end

function avionics_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if e5DR_power ~= 0 then
			e5CMD_power:once()
		elseif simDR_avionics_on == 1 then
			simCMD_avionics_off:once()
		end
	end
end

function lights_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_beacon_on == 0 then
			simCMD_beacon_on:once()
		elseif simDR_nav_on == 0 then
			simCMD_nav_on:once()
		elseif simDR_strobe_on == 0 then
			simCMD_strobe_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		elseif simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_beacon_on == 1 then
			simCMD_beacon_off:once()
		end
	end
end

function fuel_select_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_fuel_selector == 1 then
			simCMD_fuel_right:once()
		else
			simCMD_fuel_left:once()
		end
	end
end

create_command("custom/pa28/fuel_select",       "PA28 fuel tank selector: OFF to LEFT, then LEFT / RIGHT", fuel_select_CMDhandler)
create_command("custom/pa28/master_step_on",    "PA28 master ON, then fuel pump ON",   master_step_on_CMDhandler)
create_command("custom/pa28/master_step_off",   "PA28 fuel pump OFF, then master OFF", master_step_off_CMDhandler)
create_command("custom/pa28/avionics_step_on",  "PA28 avionics master ON, then Aspen E5 ON",   avionics_step_on_CMDhandler)
create_command("custom/pa28/avionics_step_off", "PA28 Aspen E5 OFF, then avionics master OFF", avionics_step_off_CMDhandler)
create_command("custom/pa28/lights_step_on",    "PA28 lights: next ON (beacon, nav, strobe)",  lights_step_on_CMDhandler)
create_command("custom/pa28/lights_step_off",   "PA28 lights: next OFF (strobe, nav, beacon)", lights_step_off_CMDhandler)

-- ENGN_running is already 1 while the starter turns an engine that is only firing
local function engine_started()
	return simDR_engine_running == 1 and simDR_rpm > RUNNING_RPM
end

local was_running = nil   -- nil until the first frame, so a flight that begins with the engine running is no start

local function pump_off_after_start()
	if engine_started() and simDR_on_ground == 1 and simDR_pump_on == 1 then simCMD_pump_off:once() end
end

function flight_start()
	was_running = nil
	stop_timer(pump_off_after_start)
end

function after_physics()
	local running = engine_started()
	if was_running == false and running and simDR_on_ground == 1 then
		run_after_time(pump_off_after_start, PUMP_OFF_DELAY_S)
	elseif not running and was_running then
		stop_timer(pump_off_after_start)
	end
	was_running = running
end
