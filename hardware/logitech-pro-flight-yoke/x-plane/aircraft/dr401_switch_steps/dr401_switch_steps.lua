--
-- Step-by-step switch commands for the Aerobask Robin DR401 CDI 155 (one press per step), for yoke buttons.
--
--   custom/dr401/master_step_on   : BAT off -> BAT ON; else ALT off -> ALT ON
--   custom/dr401/master_step_off  : ALT on  -> ALT OFF; else BAT on -> BAT OFF
--   custom/dr401/lights_step_on   : next light ON, in order STROBE -> NAV -> TAXI
--   custom/dr401/lights_step_off  : next light OFF, in order TAXI -> NAV -> STROBE
--   (landing light excluded: it stays on its own buttons)
--
-- The checklist turns BAT on before ALT, and the FADEC backup battery test turns ALT off before BAT,
-- so both orders follow it. The DR401 has strobe, nav, taxi and landing lights; its general.lua
-- drives the beacon from the strobe switch, so there is no separate beacon step.
-- The engine master, starter key and FADEC test use the aircraft's own aerobask/dr401 commands
-- directly from the joystick profile.
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on[0]")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on[0]")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_taxi_on      = find_dataref("sim/cockpit2/switches/taxi_light_on")

simCMD_battery_on    = find_command("sim/electrical/battery_1_on")
simCMD_battery_off   = find_command("sim/electrical/battery_1_off")
simCMD_generator_on  = find_command("sim/electrical/generator_1_on")
simCMD_generator_off = find_command("sim/electrical/generator_1_off")
simCMD_strobe_on     = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off    = find_command("sim/lights/strobe_lights_off")
simCMD_nav_on        = find_command("sim/lights/nav_lights_on")
simCMD_nav_off       = find_command("sim/lights/nav_lights_off")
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
		if simDR_generator_on == 1 then
			simCMD_generator_off:once()
		elseif simDR_battery_on == 1 then
			simCMD_battery_off:once()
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
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_taxi_on == 1 then
			simCMD_taxi_off:once()
		elseif simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		end
	end
end

create_command("custom/dr401/master_step_on",  "DR401 master: BAT on, then ALT on",        master_step_on_CMDhandler)
create_command("custom/dr401/master_step_off", "DR401 master: ALT off, then BAT off",      master_step_off_CMDhandler)
create_command("custom/dr401/lights_step_on",  "DR401 lights: next ON (strobe, nav, taxi)",  lights_step_on_CMDhandler)
create_command("custom/dr401/lights_step_off", "DR401 lights: next OFF (taxi, nav, strobe)", lights_step_off_CMDhandler)
