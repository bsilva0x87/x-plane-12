--
-- Cockpit view for the yoke setup: 80 degree horizontal field of view and the default view (W) raised by
-- two "move view up" steps, the same as pressing the up arrow twice, so the nose shows over the panel.
--
-- The field of view is set while this aircraft is loaded and restored when it is unloaded. The raised view is
-- applied once the flight has started and again every time the default view command runs.
--

local FOV_DEG  = 80.0
local UP_STEPS = 2

simDR_fov_deg       = find_dataref("sim/graphics/view/field_of_view_deg")
simCMD_view_up      = find_command("sim/general/up")
simCMD_default_view = find_command("sim/view/default_view")

local saved_fov = nil

local function raise_view()
	for i = 1, UP_STEPS do
		simCMD_view_up:once()
	end
end

local function apply_view()
	simDR_fov_deg = FOV_DEG
	simCMD_default_view:once()   -- the wrapper below raises it
end

function default_view_before_CMDhandler(phase, duration) end

function default_view_after_CMDhandler(phase, duration)
	if phase == 0 then raise_view() end
end

wrap_command("sim/view/default_view", default_view_before_CMDhandler, default_view_after_CMDhandler)

function aircraft_load()
	if saved_fov == nil then saved_fov = simDR_fov_deg end
	simDR_fov_deg = FOV_DEG
end

function flight_start()
	-- Wait for the cockpit view to settle after loading before raising it.
	run_after_time(apply_view, 1.0)
end

function aircraft_unload()
	if saved_fov ~= nil then simDR_fov_deg = saved_fov end
end
