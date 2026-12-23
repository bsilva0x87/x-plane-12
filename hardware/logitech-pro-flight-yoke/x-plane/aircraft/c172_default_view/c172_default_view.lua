--
-- Cessna 172 SP default view: raises the pilot's eye to where three real presses of the up arrow leave it, so the
-- nose shows over the panel. It replaces pilot_eye_up.lua in this aircraft, which called sim/general/up:once()
-- three times. That command moves the head for as long as it is held, and once() releases it at once: each call
-- gave about 7 mm, against about 22 mm for a tap on the key.
--
-- The height is written directly instead, from the eye point that the default view command has just restored, so
-- the result does not depend on the frame rate and never adds up. It runs once the flight has started and after
-- every default view command (the W key and the centre of the yoke mode dial).
--

local EYE_RAISE_M = 0.088    -- above the model's eye point; X-Plane stops the head at about 0.092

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
