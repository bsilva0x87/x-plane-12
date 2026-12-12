--
-- Absolute views for the yoke mode dial. The dial latches in each position and X-Plane keeps the button held,
-- so a held glance can pile up with the next one instead of returning to the centre. These commands act once,
-- when the dial reaches a position, and set the head to a fixed angle instead of turning it further:
--
--   custom/view/dial_left    look out the left side window, wing in view
--   custom/view/dial_center  default view (W); pilot_eye_up.lua raises the eye after it
--   custom/view/dial_right   look out the right side window, wing in view
--

local SIDE_HEADING_DEG = 80.0    -- head turn from straight ahead
local SIDE_PITCH_DEG   = -10.0   -- slightly down, toward the wing

simDR_head_psi = find_dataref("sim/graphics/view/pilots_head_psi")
simDR_head_the = find_dataref("sim/graphics/view/pilots_head_the")

simCMD_default_view = find_command("sim/view/default_view")

local function look(heading)
	simDR_head_psi = heading
	simDR_head_the = SIDE_PITCH_DEG
end

function dial_left_CMDhandler(phase, duration)
	if phase == 0 then look(360.0 - SIDE_HEADING_DEG) end
end

function dial_center_CMDhandler(phase, duration)
	if phase == 0 then simCMD_default_view:once() end
end

function dial_right_CMDhandler(phase, duration)
	if phase == 0 then look(SIDE_HEADING_DEG) end
end

custom_view_dial_left   = create_command("custom/view/dial_left", "Yoke dial: left side window", dial_left_CMDhandler)
custom_view_dial_center = create_command("custom/view/dial_center", "Yoke dial: default view", dial_center_CMDhandler)
custom_view_dial_right  = create_command("custom/view/dial_right", "Yoke dial: right side window", dial_right_CMDhandler)
