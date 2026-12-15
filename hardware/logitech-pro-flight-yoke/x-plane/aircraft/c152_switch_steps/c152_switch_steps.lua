--
-- Step-by-step switch commands for the ZL Simulation Cessna 152 (one press per step), for yoke buttons.
--
--   custom/c152/master_step_on   : BAT off -> BAT ON; else ALT off -> ALT ON
--   custom/c152/master_step_off  : ALT on  -> ALT OFF; else BAT on -> BAT OFF
--   custom/c152/lights_step_on   : next light ON, in order BEACON -> NAV
--   custom/c152/lights_step_off  : next light OFF, in order NAV -> BEACON
--   (landing light excluded: it stays on its own buttons)
--
-- The C152 has a split master switch (BAT and ALT), one avionics switch, and only beacon, nav and
-- landing lights (no taxi light, no strobes). The aircraft's own XTLua scripts replace the
-- sim/electrical/generator_1_* and sim/lights/* commands so that they move its cockpit switches,
-- and copy those switches into the sim datarefs every frame (through the circuit breakers).
-- This script therefore uses the same sim commands and reads the sim datarefs back.
-- The C152 model does not link the master halves, so switching off goes ALT first, then BAT,
-- the order the real split switch allows (BAT cannot be off with ALT on).
-- It runs in a Laminar xlua plugin added next to the aircraft's own xtlua plugin.
--

simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on[0]")
simDR_generator_on = find_dataref("sim/cockpit2/electrical/generator_on[0]")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_beacon_on    = find_dataref("sim/cockpit2/switches/beacon_on")

simCMD_battery_on    = find_command("sim/electrical/battery_1_on")
simCMD_battery_off   = find_command("sim/electrical/battery_1_off")
simCMD_generator_on  = find_command("sim/electrical/generator_1_on")
simCMD_generator_off = find_command("sim/electrical/generator_1_off")
simCMD_nav_on        = find_command("sim/lights/nav_lights_on")
simCMD_nav_off       = find_command("sim/lights/nav_lights_off")
simCMD_beacon_on     = find_command("sim/lights/beacon_lights_on")
simCMD_beacon_off    = find_command("sim/lights/beacon_lights_off")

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
		elseif simDR_nav_on == 0 then
			simCMD_nav_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_beacon_on == 1 then
			simCMD_beacon_off:once()
		end
	end
end

create_command("custom/c152/master_step_on",  "C152 master: BAT on, then ALT on",   master_step_on_CMDhandler)
create_command("custom/c152/master_step_off", "C152 master: ALT off, then BAT off", master_step_off_CMDhandler)
create_command("custom/c152/lights_step_on",  "C152 lights: next ON (beacon, nav)", lights_step_on_CMDhandler)
create_command("custom/c152/lights_step_off", "C152 lights: next OFF (nav, beacon)", lights_step_off_CMDhandler)
