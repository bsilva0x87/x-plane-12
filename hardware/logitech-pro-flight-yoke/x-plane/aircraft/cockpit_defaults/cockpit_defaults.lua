--
-- Start-up defaults for the Laminar Cessna 172 SP (172SP and G1000, which share one xlua plugin) and any aircraft
-- built from it:
--
--   * the clock shows local time, which is Brasilia time (BRT, UTC-3) when flying around SBBI;
--   * outside air temperature in degrees Celsius, on the clock display instead of the battery voltage;
--   * a 110 kg pilot.
--
-- They are defaults, not locks: the buttons of the clock and the weight and balance screen still change them in flight.
-- The pilot is only replaced while the seat is empty, as in a flight started without weights, or holds the weight
-- X-Plane gives a pilot nobody has set. A weight chosen in the weight and balance screen is kept.
--

local PILOT_KG = 110
local STOCK_PILOT_KG = 41.79   -- X-Plane's own share of the default payload in the pilot seat
local TOLERANCE_KG = 0.1

local CLOCK_LOCAL_TIME = 1     -- timer_mode: 0 GMT, 1 local, 2 date, 3 timer
local OAT_KNOB_CELSIUS = 1     -- knob_OAT: 0 Fahrenheit, 1 Celsius, 2 volts

simDR_timer_mode = find_dataref("sim/cockpit2/clock_timer/timer_mode")
simDR_oat_is_metric = find_dataref("sim/cockpit2/temperature/outside_air_temp_is_metric")
simDR_pilot_kg = find_dataref("sim/flightmodel/weight/m_stations[0]")
c172DR_knob_oat = find_dataref("laminar/c172/knob_OAT")

-- Writing the knob makes c172_custom_datarefs toggle the units, so the units are set a moment later.
local function set_celsius()
	simDR_oat_is_metric = 1
end

local function set_defaults()
	simDR_timer_mode = CLOCK_LOCAL_TIME
	c172DR_knob_oat = OAT_KNOB_CELSIUS
	local pilot_kg = simDR_pilot_kg
	if pilot_kg < TOLERANCE_KG or math.abs(pilot_kg - STOCK_PILOT_KG) < TOLERANCE_KG then simDR_pilot_kg = PILOT_KG end
	run_after_time(set_celsius, 0.5)
end

function flight_start()
	-- After c172_custom_datarefs, which puts the clock on volts in its own flight_start.
	run_after_time(set_defaults, 1.0)
end
