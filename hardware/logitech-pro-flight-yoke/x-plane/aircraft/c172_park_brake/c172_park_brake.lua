--
-- Keeps the Laminar C172SP parking brake set when the toe brakes are pressed.
--
-- The 172SP .acf ships with "parking brake can be released by pushing the toe brakes" on
-- (acf/_hyd_park_brake_toe 1), so any press on the rudder pedal toe brakes drops the parking
-- brake. With pedals that rest a foot on the brakes this releases it by accident. This script
-- turns that option off when the aircraft loads and at every flight start, so the parking brake
-- only changes with its own toggle (the throttle lever detent, button 668, and the space bar).
-- It covers the 172SP, G1000 and seaplane variants, which share one xlua plugin.
--

simDR_park_brake_toe = find_dataref("sim/aircraft/gear/acf_park_brake_toe")

local function keep_park_brake_on_toe_brakes()
	simDR_park_brake_toe = 0
end

function aircraft_load()
	keep_park_brake_on_toe_brakes()
end

function flight_start()
	keep_park_brake_on_toe_brakes()
end
