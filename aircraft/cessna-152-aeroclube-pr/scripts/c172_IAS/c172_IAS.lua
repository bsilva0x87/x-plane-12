--
-- Cessna 152 airspeed position error: what the indicator reads (KIAS) for the calibrated airspeed of the flight model
-- (KCAS), from the airspeed calibration table of the Cessna 1980 Model 152 Information Manual (D1170-13), normal
-- static source. flight_model.py installs this in place of the 172 SP airspeed script.
--

-- {KCAS, KIAS} pairs by flap setting, KCAS increasing.
local TABLES = {
	{ ratio = 0,     points = { {46, 40}, {53, 50}, {60, 60}, {69, 70}, {78, 80}, {88, 90}, {97, 100}, {107, 110},
	                            {117, 120}, {127, 130}, {136, 140} } },
	{ ratio = 1 / 3, points = { {44, 40}, {52, 50}, {61, 60}, {70, 70}, {80, 80}, {84, 85} } },        -- flaps 10
	{ ratio = 1,     points = { {43, 40}, {51, 50}, {61, 60}, {71, 70}, {82, 80}, {87, 85} } },        -- flaps 30
}
local DEAD_KCAS = 15        -- below this the needle rests at zero

override_ias = find_dataref("sim/operation/override/override_ias")
cas_kts_pilot = find_dataref("sim/cockpit2/gauges/indicators/calibrated_airspeed_kts_pilot")
ias_kts_pilot = find_dataref("sim/cockpit2/gauges/indicators/airspeed_kts_pilot")
flap_deploy = find_dataref("sim/flightmodel2/controls/flap1_deploy_ratio")

local function indicated(points, cas)
	local first, second, last = points[1], points[2], points[#points]
	if cas < first[1] then          -- below the table: slope of its first segment
		return math.max(0, first[2] + (cas - first[1]) * (second[2] - first[2]) / (second[1] - first[1]))
	end
	for i = 2, #points do
		local a, b = points[i - 1], points[i]
		if cas <= b[1] then
			return a[2] + (cas - a[1]) * (b[2] - a[2]) / (b[1] - a[1])
		end
	end
	return cas + (last[2] - last[1])    -- above the table: the error of its last point
end

local function indicated_with_flaps(cas, ratio)
	for i = 2, #TABLES do
		local a, b = TABLES[i - 1], TABLES[i]
		if ratio <= b.ratio or i == #TABLES then
			local share = math.min(1, math.max(0, (ratio - a.ratio) / (b.ratio - a.ratio)))
			return (1 - share) * indicated(a.points, cas) + share * indicated(b.points, cas)
		end
	end
end

function aircraft_load()
	override_ias = 1
end

function after_physics()
	if cas_kts_pilot < DEAD_KCAS then
		ias_kts_pilot = 0
	else
		ias_kts_pilot = indicated_with_flaps(cas_kts_pilot, flap_deploy)
	end
end

function aircraft_unload()
	override_ias = 0
end
