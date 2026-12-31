--
-- Piper Cherokee 140 (vFlyteAir) default view: the eye slightly higher, further back, towards the center and looking
-- slightly down, so the instruments, the radios and the top of the yoke show. Same logic as sr22_default_view.lua.
--
-- The position is written directly, from the eye point that the default view command has just restored, so the
-- result does not depend on the frame rate and never adds up. It runs once the flight has started and after every
-- default view command (the W key and the centre of the yoke mode dial). It changes no setting shared with other aircraft.
--

local EYE_RAISE_M = 0.05    -- above the model's eye point: two taps of the up arrow
local EYE_BACK_M  = 0.30    -- behind the model's eye point: twelve taps of the comma key
local EYE_RIGHT_M = 0.125   -- right of the model's eye point: five taps of the right arrow
local PITCH_DEG   = -6      -- negative looks down

simDR_head_x   = find_dataref("sim/graphics/view/pilots_head_x")
simDR_head_y   = find_dataref("sim/graphics/view/pilots_head_y")
simDR_head_z   = find_dataref("sim/graphics/view/pilots_head_z")
simDR_head_the = find_dataref("sim/graphics/view/pilots_head_the")

simCMD_default_view = find_command("sim/view/default_view")

local target_x = nil
local target_y = nil
local target_z = nil

local function reset_view()
	simCMD_default_view:once()   -- the after-handler below moves it
end

function default_view_before_CMDhandler(phase, duration) end

function default_view_after_CMDhandler(phase, duration)
	if phase == 0 then
		target_x = simDR_head_x + EYE_RIGHT_M
		target_y = simDR_head_y + EYE_RAISE_M
		target_z = simDR_head_z + EYE_BACK_M
	end
	if target_y ~= nil then
		simDR_head_x = target_x
		simDR_head_y = target_y
		simDR_head_z = target_z
		simDR_head_the = PITCH_DEG
	end
	if phase == 2 then target_y = nil end
end

wrap_command("sim/view/default_view", default_view_before_CMDhandler, default_view_after_CMDhandler)

function flight_start()
	-- Wait for the 3-D cockpit view to settle after loading before moving it.
	run_after_time(reset_view, 1.0)
end
