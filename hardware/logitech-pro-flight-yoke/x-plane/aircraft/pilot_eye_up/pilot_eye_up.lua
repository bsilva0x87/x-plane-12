--
-- Raises the pilot's eye by three "move view up" steps, the same as pressing the up arrow three times, so the
-- nose shows over the panel. It runs once the flight has started and again after every default view command
-- (the W key and the centre of the yoke mode dial). The field of view is left to the global Monitor settings.
--

local UP_STEPS = 3

simCMD_view_up      = find_command("sim/general/up")
simCMD_default_view = find_command("sim/view/default_view")

local function raise_eye()
	for i = 1, UP_STEPS do
		simCMD_view_up:once()
	end
end

local function reset_view()
	simCMD_default_view:once()   -- the after-handler below raises it
end

function default_view_before_CMDhandler(phase, duration) end

function default_view_after_CMDhandler(phase, duration)
	if phase == 0 then raise_eye() end
end

wrap_command("sim/view/default_view", default_view_before_CMDhandler, default_view_after_CMDhandler)

function flight_start()
	-- Wait for the 3-D cockpit view to settle after loading before raising it.
	run_after_time(reset_view, 1.0)
end
