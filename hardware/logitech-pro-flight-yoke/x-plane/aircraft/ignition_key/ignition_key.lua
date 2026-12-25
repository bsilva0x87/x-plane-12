--
-- Ignition key on one yoke button, for the Laminar Cessna 172 SP (172SP and G1000, which share one xlua plugin) and any
-- single-engine aircraft built from it.
--
--   custom/yoke/ignition_key : each press turns the key one notch, three presses from OFF to BOTH. Holding the button
--                              with the key in BOTH turns it to START until the button is released.
--
-- The third press can go straight on to START: keep holding it. The key springs back to BOTH on release. It works like
-- custom/sr22/ignition_key, so the same button starts both aircraft the same way.
--

local HOLD_TO_START_S = 0.5
local KEY_BOTH = 3               -- ignition_key: 0 off, 1 left, 2 right, 3 both, 4 start

simDR_key = find_dataref("sim/cockpit2/engine/actuators/ignition_key[0]")

simCMD_key_up = find_command("sim/magnetos/magnetos_up_1")
simCMD_starter = find_command("sim/starters/engage_starter_1")

local cranking = false

function ignition_key_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_key < KEY_BOTH then simCMD_key_up:once() end
	elseif phase == 1 then
		if not cranking and duration >= HOLD_TO_START_S and simDR_key >= KEY_BOTH then
			simCMD_starter:start()
			cranking = true
		end
	elseif phase == 2 and cranking then
		simCMD_starter:stop()
		cranking = false
	end
end

create_command("custom/yoke/ignition_key", "Ignition key: one notch per press, hold in BOTH for START", ignition_key_CMDhandler)
