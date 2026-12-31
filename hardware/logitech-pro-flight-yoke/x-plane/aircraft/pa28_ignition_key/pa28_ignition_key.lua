--
-- Ignition key and starter on one yoke button, for the vFlyteAir Piper Cherokee 140.
--
--   custom/pa28/ignition_key : short presses turn the key one notch each: R, L, BOTH.
--                              Holding the button pushes STARTER until it is released, without turning the key.
--
-- The aircraft has a separate STARTER push button, so the key can stay on L for the start, as in its checklist, and go
-- to BOTH with one more press when the engine runs. A press only counts as short on release, so a hold never turns the
-- key. Holding does nothing while the key is OFF.
--
-- Every flight that begins with the engine off begins with the key in the switch, in OFF, instead of hanging from the
-- panel. If it is taken out with the mouse, the first press puts it back.
--

local HOLD_TO_START_S = 0.5
local KEY_BOTH = 3               -- ignition_key: 0 off, 1 first notch, 2 second notch, 3 both

simDR_key          = find_dataref("sim/cockpit2/engine/actuators/ignition_key[0]")
simDR_engine_running = find_dataref("sim/flightmodel/engine/ENGN_running[0]")
simDR_key_inserted = find_dataref("sim/cockpit2/switches/custom_slider_on[8]")

simCMD_key_insert = find_command("sim/operation/slider_09")   -- insert / remove toggle
simCMD_key_off    = find_command("sim/magnetos/magnetos_off_1")
simCMD_key_up     = find_command("sim/magnetos/magnetos_up_1")
simCMD_starter    = find_command("sim/starters/engage_starter_1")

local cranking = false

function ignition_key_CMDhandler(phase, duration)
	if phase == 1 then
		if not cranking and duration >= HOLD_TO_START_S and simDR_key_inserted == 1 and simDR_key > 0 then
			simCMD_starter:start()
			cranking = true
		end
	elseif phase == 2 then
		if cranking then
			simCMD_starter:stop()
			cranking = false
		elseif duration < HOLD_TO_START_S then
			if simDR_key_inserted == 0 then
				simCMD_key_insert:once()
			elseif simDR_key < KEY_BOTH then
				simCMD_key_up:once()
			end
		end
	end
end

create_command("custom/pa28/ignition_key", "PA28 key: R, L, BOTH, one per press; hold for STARTER", ignition_key_CMDhandler)

local function key_in_and_off()
	if simDR_engine_running == 1 then return end
	if simDR_key_inserted == 0 then simCMD_key_insert:once() end
	if simDR_key > 0 then simCMD_key_off:once() end
end

function flight_start()
	-- After the plugin of the aircraft, which loads its own saved states.
	run_after_time(key_in_and_off, 3.0)
end
