--
-- Cessna 152 and 172 SP default view: a higher eye, a slight look down and a wider field of view, so the nose shows
-- over the panel. It replaces pilot_eye_up.lua in this aircraft, which called sim/general/up:once()
-- three times. That command moves the head for as long as it is held, and once() releases it at once: each call
-- gave about 7 mm, against about 22 mm for a tap on the key.
--
-- The height is written directly instead, from the eye point that the default view command has just restored, so
-- the result does not depend on the frame rate and never adds up. It runs once the flight has started and after
-- every default view command (the W key and the centre of the yoke mode dial).
--
-- X-Plane keeps one field of view for every aircraft. This script widens it for this one and gives the old value back
-- when the aircraft is unloaded, and before X-Plane quits, because it saves its preferences first.
--

local EYE_RAISE_M = 0.080    -- above the model's eye point; X-Plane stops the head at about 0.092
local PITCH_DEG = -4.5        -- negative looks down
local OTHER_FOV_DEG = 65     -- used if X-Plane was closed in a way that saved this one for every aircraft
local FOV_DEG = 78           -- horizontal; the vertical one follows the shape of the screen

simDR_head_y = find_dataref("sim/graphics/view/pilots_head_y")
simDR_head_the = find_dataref("sim/graphics/view/pilots_head_the")
simDR_fov = find_dataref("sim/graphics/view/field_of_view_deg")

simCMD_default_view = find_command("sim/view/default_view")

local target_y = nil
local pilot_fov = nil   -- the field of view of the other aircraft

local function reset_view()
	simCMD_default_view:once()   -- the after-handler below raises it
end

function default_view_before_CMDhandler(phase, duration) end

function default_view_after_CMDhandler(phase, duration)
	if phase == 0 then target_y = simDR_head_y + EYE_RAISE_M end
	if target_y ~= nil then
		simDR_head_y = target_y
		simDR_head_the = PITCH_DEG
	end
	if phase == 2 then target_y = nil end
end

wrap_command("sim/view/default_view", default_view_before_CMDhandler, default_view_after_CMDhandler)

function flight_start()
	if pilot_fov == nil then pilot_fov = math.abs(simDR_fov - FOV_DEG) < 0.1 and OTHER_FOV_DEG or simDR_fov end
	simDR_fov = FOV_DEG
	-- Wait for the 3-D cockpit view to settle after loading before raising it.
	run_after_time(reset_view, 1.0)
end

local function restore_fov()
	if pilot_fov ~= nil then simDR_fov = pilot_fov end
end

function quit_before_CMDhandler(phase, duration)
	if phase == 0 then restore_fov() end
end

function quit_after_CMDhandler(phase, duration) end

wrap_command("sim/operation/quit", quit_before_CMDhandler, quit_after_CMDhandler)

function aircraft_unload()
	restore_fov()
end
