--
-- Diamond DA62 (Aerobask) default view: the eye slightly further back, with the landing gear lever in sight, a slight look
-- down and a wider field of view. Same logic as c172_default_view.lua, with this aircraft's own position.
--
-- Moving back alone is not enough: with a 65 degree field of view the eye reaches the pilot's seat back, which covers
-- the bottom of the screen, before the gear lever shows. With 78 degrees it shows here too, clear of the seat.
--
-- The position is written directly, from the eye point that the default view command has just restored, so the
-- result does not depend on the frame rate and never adds up. It runs once the flight has started and after every
-- default view command (the W key and the centre of the yoke mode dial).
--
-- It also turns on the G-loaded camera, which moves the head with the G-loads.
--
-- X-Plane keeps one field of view and one G-loaded camera setting for every aircraft. This script gives the old values
-- back when the aircraft is unloaded, and before X-Plane quits, because it saves its preferences first.
--

local EYE_RAISE_M = 0.005    -- above the model's eye point
local EYE_BACK_M  = 0.065    -- behind the model's eye point; near 0.30 the seat back starts to show
local EYE_RIGHT_M = 0.115    -- right of the model's eye point, towards the centre of the cockpit
local PITCH_DEG   = -4.5     -- negative looks down
local FOV_DEG       = 78     -- horizontal; the vertical one follows the shape of the screen
local OTHER_FOV_DEG = 65     -- used if X-Plane was closed in a way that saved this one for every aircraft

simDR_head_x   = find_dataref("sim/graphics/view/pilots_head_x")
simDR_head_y   = find_dataref("sim/graphics/view/pilots_head_y")
simDR_head_z   = find_dataref("sim/graphics/view/pilots_head_z")
simDR_head_the = find_dataref("sim/graphics/view/pilots_head_the")
simDR_fov      = find_dataref("sim/graphics/view/field_of_view_deg")
simDR_g_camera = find_dataref("sim/graphics/view/gloaded_internal_cam")

simCMD_default_view = find_command("sim/view/default_view")

local target_x = nil
local target_y = nil
local target_z = nil
local pilot_fov = nil        -- the field of view of the other aircraft
local pilot_g_camera = nil   -- their G-loaded camera setting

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
	if pilot_fov == nil then pilot_fov = math.abs(simDR_fov - FOV_DEG) < 0.1 and OTHER_FOV_DEG or simDR_fov end
	simDR_fov = FOV_DEG
	if pilot_g_camera == nil then
		pilot_g_camera = simDR_g_camera
		simDR_g_camera = 1
	end
	-- Wait for the 3-D cockpit view to settle after loading before moving it.
	run_after_time(reset_view, 1.0)
end

local function restore_settings()
	if pilot_fov ~= nil then simDR_fov = pilot_fov end
	if pilot_g_camera ~= nil then simDR_g_camera = pilot_g_camera end
end

function quit_before_CMDhandler(phase, duration)
	if phase == 0 then restore_settings() end
end

function quit_after_CMDhandler(phase, duration) end

wrap_command("sim/operation/quit", quit_before_CMDhandler, quit_after_CMDhandler)

function aircraft_unload()
	restore_settings()
end
