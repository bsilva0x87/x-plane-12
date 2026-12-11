--
-- Step-by-step switch commands for the Laminar C172SP (one press per step), for yoke buttons.
--
--   custom/c172/master_step_on    : BAT off -> BAT ON; else ALT off -> ALT ON
--   custom/c172/master_step_off   : BAT on  -> BAT OFF; else ALT on -> ALT OFF
--   custom/c172/avionics_step_on  : BUS 1 off -> BUS 1 ON; else BUS 2 off -> BUS 2 ON
--   custom/c172/avionics_step_off : BUS 1 on  -> BUS 1 OFF; else BUS 2 on -> BUS 2 OFF
--   custom/c172/lights_step_on    : next light ON, in order BEACON -> TAXI -> NAV -> STROBE
--   custom/c172/lights_step_off   : next light OFF, in order STROBE -> NAV -> TAXI -> BEACON
--   (landing light excluded: it stays on its own buttons)
--
-- The aircraft's c172_electrical script links the master halves (ALT ON pulls BAT on,
-- BAT OFF pulls ALT off), so switching on always goes BAT first, then ALT, and the first
-- master_step_off press (BAT OFF) also drops ALT, like the real split switch.
-- In the steam C172, avionics BUS 1 is the avionics switch and BUS 2 is the cross-tie
-- (see c172_electrical.lua). The G1000 has one avionics command for both switches, so
-- there the first step powers all avionics.
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on[0]")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on[0]")
simDR_avionics_on  = find_dataref("sim/cockpit2/switches/avionics_power_on")
simDR_cross_tie    = find_dataref("sim/cockpit2/electrical/cross_tie")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_beacon_on    = find_dataref("sim/cockpit2/switches/beacon_on")
simDR_taxi_on      = find_dataref("sim/cockpit2/switches/taxi_light_on")

simCMD_battery_on    = find_command("sim/electrical/battery_1_on")
simCMD_battery_off   = find_command("sim/electrical/battery_1_off")
simCMD_generator_on  = find_command("sim/electrical/generator_1_on")
simCMD_generator_off = find_command("sim/electrical/generator_1_off")
simCMD_avionics_on   = find_command("sim/systems/avionics_on")
simCMD_avionics_off  = find_command("sim/systems/avionics_off")
simCMD_cross_tie_on  = find_command("sim/electrical/cross_tie_on")
simCMD_cross_tie_off = find_command("sim/electrical/cross_tie_off")
simCMD_nav_on        = find_command("sim/lights/nav_lights_on")
simCMD_nav_off       = find_command("sim/lights/nav_lights_off")
simCMD_strobe_on     = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off    = find_command("sim/lights/strobe_lights_off")
simCMD_beacon_on     = find_command("sim/lights/beacon_lights_on")
simCMD_beacon_off    = find_command("sim/lights/beacon_lights_off")
simCMD_taxi_on       = find_command("sim/lights/taxi_lights_on")
simCMD_taxi_off      = find_command("sim/lights/taxi_lights_off")

function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_battery_on == 0 then
			simCMD_battery_on:once()
		elseif simDR_generator_on == 0 then
			simCMD_generator_on:once()
		end
	end
end

function master_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_battery_on == 1 then
			simCMD_battery_off:once()
		elseif simDR_generator_on == 1 then
			simCMD_generator_off:once()
		end
	end
end

function avionics_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_avionics_on == 0 then
			simCMD_avionics_on:once()
		elseif simDR_cross_tie == 0 then
			simCMD_cross_tie_on:once()
		end
	end
end

function avionics_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_avionics_on == 1 then
			simCMD_avionics_off:once()
		elseif simDR_cross_tie == 1 then
			simCMD_cross_tie_off:once()
		end
	end
end

function lights_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_beacon_on == 0 then
			simCMD_beacon_on:once()
		elseif simDR_taxi_on == 0 then
			simCMD_taxi_on:once()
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
		elseif simDR_taxi_on == 1 then
			simCMD_taxi_off:once()
		elseif simDR_beacon_on == 1 then
			simCMD_beacon_off:once()
		end
	end
end

create_command("custom/c172/master_step_on",    "C172 master: BAT on, then ALT on",          master_step_on_CMDhandler)
create_command("custom/c172/master_step_off",   "C172 master: BAT off, then ALT off",        master_step_off_CMDhandler)
create_command("custom/c172/avionics_step_on",  "C172 avionics: BUS 1 on, then BUS 2 on",    avionics_step_on_CMDhandler)
create_command("custom/c172/avionics_step_off", "C172 avionics: BUS 1 off, then BUS 2 off",  avionics_step_off_CMDhandler)
create_command("custom/c172/lights_step_on",    "C172 lights: next ON (beacon, taxi, nav, strobe)",  lights_step_on_CMDhandler)
create_command("custom/c172/lights_step_off",   "C172 lights: next OFF (strobe, nav, taxi, beacon)", lights_step_off_CMDhandler)
