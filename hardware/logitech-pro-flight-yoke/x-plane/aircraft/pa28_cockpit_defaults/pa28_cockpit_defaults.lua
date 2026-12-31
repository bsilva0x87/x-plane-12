--
-- Start-up defaults for the vFlyteAir Piper Cherokee 140, as cockpit_defaults.lua does for the Cessna:
--
--   * the M800 clock shows local time (LT), which is Brasilia time (BRT, UTC-3) when flying around SBBI;
--   * the outside air temperature of the Aspen E5 in degrees Celsius.
--
-- They are defaults, not locks: the SELECT button of the clock and the menu of the E5 still change them in flight.
--

local CLOCK_LOCAL_TIME = 1   -- M800Mode: 0 universal time, 1 local time, 2 elapsed time
local E5_CELSIUS = 1

m800DR_mode = find_dataref("VFLYTEAIR/M800/M800Mode")
e5DR_temp_units = find_dataref("VFLYTEAIR/E5/E5_TempUnits")
simDR_oat_is_metric = find_dataref("sim/cockpit2/temperature/outside_air_temp_is_metric")

local function set_defaults()
	m800DR_mode = CLOCK_LOCAL_TIME
	e5DR_temp_units = E5_CELSIUS
	simDR_oat_is_metric = 1
end

function flight_start()
	-- After the plugin of the aircraft, which loads its own saved states.
	run_after_time(set_defaults, 3.0)
end
