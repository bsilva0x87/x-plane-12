--
-- Cirrus SR22 default view: the eye slightly higher and further back, so the PFD and the MFD show down to their bottom
-- edge. Same logic as da62_default_view.lua; the look direction and the field of view stay as set in X-Plane.
--
-- The position is written directly, from the eye point that the default view command has just restored, so the
-- result does not depend on the frame rate and never adds up. It runs once the flight has started and after every
-- default view command (the W key and the centre of the yoke mode dial).
--
-- It also turns on the G-loaded camera, which moves the head with the G-loads. X-Plane keeps one setting for every aircraft,
-- so the script gives the old value back when the aircraft is unloaded, and before X-Plane quits and saves its preferences.
--

local EYE_RAISE_M = 0.016    -- above the model's eye point: three short up steps, as pilot_eye_up.lua did
local EYE_BACK_M  = 0.125    -- behind the model's eye point: six taps of the comma key

simDR_head_y = find_dataref("sim/graphics/view/pilots_head_y")
simDR_head_z = find_dataref("sim/graphics/view/pilots_head_z")
simDR_g_camera = find_dataref("sim/graphics/view/gloaded_internal_cam")

simCMD_default_view = find_command("sim/view/default_view")

local target_y = nil
local target_z = nil
local pilot_g_camera = nil   -- the setting of the other aircraft

local function reset_view()
	simCMD_default_view:once()   -- the after-handler below moves it
end

function default_view_before_CMDhandler(phase, duration) end

function default_view_after_CMDhandler(phase, duration)
	if phase == 0 then
		target_y = simDR_head_y + EYE_RAISE_M
		target_z = simDR_head_z + EYE_BACK_M
	end
	if target_y ~= nil then
		simDR_head_y = target_y
		simDR_head_z = target_z
	end
	if phase == 2 then target_y = nil end
end

wrap_command("sim/view/default_view", default_view_before_CMDhandler, default_view_after_CMDhandler)

function flight_start()
	if pilot_g_camera == nil then
		pilot_g_camera = simDR_g_camera
		simDR_g_camera = 1
	end
	-- Wait for the 3-D cockpit view to settle after loading before moving it.
	run_after_time(reset_view, 1.0)
end

local function restore_g_camera()
	if pilot_g_camera ~= nil then simDR_g_camera = pilot_g_camera end
end

function quit_before_CMDhandler(phase, duration)
	if phase == 0 then restore_g_camera() end
end

function quit_after_CMDhandler(phase, duration) end

wrap_command("sim/operation/quit", quit_before_CMDhandler, quit_after_CMDhandler)

function aircraft_unload()
	restore_g_camera()
end
