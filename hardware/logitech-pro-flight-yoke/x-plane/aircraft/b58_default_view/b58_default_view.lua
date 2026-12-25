--
-- Beechcraft Baron 58 default view: raises the pilot's eye above the model's eye point, so the nose shows over
-- the panel. Same logic as c172_default_view.lua, with this aircraft's own height.
--
-- The height is written directly, from the eye point that the default view command has just restored, so
-- the result does not depend on the frame rate and never adds up. It runs once the flight has started and after
-- every default view command (the W key and the centre of the yoke mode dial).
--

local EYE_RAISE_M = 0.08    -- above the model's eye point, measured in the simulator

simDR_head_y = find_dataref("sim/graphics/view/pilots_head_y")

simCMD_default_view = find_command("sim/view/default_view")

local target_y = nil

local function reset_view()
	simCMD_default_view:once()   -- the after-handler below raises it
end

function default_view_before_CMDhandler(phase, duration) end

function default_view_after_CMDhandler(phase, duration)
	if phase == 0 then target_y = simDR_head_y + EYE_RAISE_M end
	if target_y ~= nil then simDR_head_y = target_y end
	if phase == 2 then target_y = nil end
end

wrap_command("sim/view/default_view", default_view_before_CMDhandler, default_view_after_CMDhandler)

function flight_start()
	-- Wait for the 3-D cockpit view to settle after loading before raising it.
	run_after_time(reset_view, 1.0)
end
