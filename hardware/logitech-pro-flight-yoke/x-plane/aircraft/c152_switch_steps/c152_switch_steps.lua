--
-- Step-by-step switch commands for the Cessna 152 built by aircraft/cessna-152-aeroclube-pr (one press per step), for
-- yoke buttons.
--
--   custom/c152/master_step_on   : BAT off -> BAT ON; else ALT off -> ALT ON
--   custom/c152/master_step_off  : ALT on  -> ALT OFF; else BAT on -> BAT OFF
--   custom/c152/lights_step_on   : next light ON, in order BEACON -> TAXI -> NAV -> STROBE
--   custom/c152/lights_step_off  : next light OFF, in order STROBE -> NAV -> TAXI -> BEACON
--   (landing light excluded: it stays on its own buttons)
--
-- The aircraft keeps the cockpit and the c172_electrical script of the Cessna 172, which links the master halves (ALT ON
-- pulls BAT on, BAT OFF pulls ALT off). Switching off goes ALT first, then BAT, one half per press.
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on[0]")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on[0]")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_beacon_on    = find_dataref("sim/cockpit2/switches/beacon_on")
simDR_taxi_on      = find_dataref("sim/cockpit2/switches/taxi_light_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")

simCMD_battery_on    = find_command("sim/electrical/battery_1_on")
simCMD_battery_off   = find_command("sim/electrical/battery_1_off")
simCMD_generator_on  = find_command("sim/electrical/generator_1_on")
simCMD_generator_off = find_command("sim/electrical/generator_1_off")
simCMD_nav_on        = find_command("sim/lights/nav_lights_on")
simCMD_nav_off       = find_command("sim/lights/nav_lights_off")
simCMD_beacon_on     = find_command("sim/lights/beacon_lights_on")
simCMD_beacon_off    = find_command("sim/lights/beacon_lights_off")
simCMD_taxi_on       = find_command("sim/lights/taxi_lights_on")
simCMD_taxi_off      = find_command("sim/lights/taxi_lights_off")
simCMD_strobe_on     = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off    = find_command("sim/lights/strobe_lights_off")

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
		if simDR_generator_on == 1 then
			simCMD_generator_off:once()
		elseif simDR_battery_on == 1 then
			simCMD_battery_off:once()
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

create_command("custom/c152/master_step_on",  "C152 master: BAT on, then ALT on",   master_step_on_CMDhandler)
create_command("custom/c152/master_step_off", "C152 master: ALT off, then BAT off", master_step_off_CMDhandler)
create_command("custom/c152/lights_step_on",  "C152 lights: next ON (beacon, taxi, nav, strobe)", lights_step_on_CMDhandler)
create_command("custom/c152/lights_step_off", "C152 lights: next OFF (strobe, nav, taxi, beacon)", lights_step_off_CMDhandler)
