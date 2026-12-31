--
-- Automatic engine primer for the vFlyteAir Piper Cherokee 140, on one yoke button.
--
--   custom/pa28/primer_auto : gives the strokes the engine needs, one every STROKE_INTERVAL_S, and stops by itself.
--                             Pressing it again while it runs cancels the rest.
--
-- The strokes follow the priming table of the aircraft checklist, by outside air temperature. A warm engine gets none,
-- as in its "Starting Engines Hot" list, and so does a running one, so pulling the mixture to stop the engine does not
-- prime it. After a series it does not prime again until the engine has run, because more strokes would flood it.
-- Warm is read from the cylinder heads, because X-Plane begins every flight with the oil already near 60 °C.
-- The primer knob and VFLYTEAIR/PA28-140/CMD_EnginePrimer still give single strokes.
--

local STROKE_INTERVAL_S = 1.5
local WARM_CHT_ABOVE_OAT_C = 20

simDR_oat_c          = find_dataref("sim/cockpit2/temperature/outside_air_temp_degc")
simDR_cht_c          = find_dataref("sim/cockpit2/engine/indicators/CHT_deg_C[0]")
simDR_engine_running = find_dataref("sim/flightmodel/engine/ENGN_running[0]")

aircraftCMD_primer = find_command("VFLYTEAIR/PA28-140/CMD_EnginePrimer")

local strokes_left = 0
local primed = false

local function strokes_needed()
	if simDR_cht_c - simDR_oat_c > WARM_CHT_ABOVE_OAT_C then return 0 end
	if simDR_oat_c >= 24 then return 1 end
	if simDR_oat_c >= 10 then return 2 end
	if simDR_oat_c >= 0 then return 3 end
	if simDR_oat_c >= -10 then return 4 end
	return 5
end

local function stop_priming()
	strokes_left = 0
end

function primer_stroke()
	if strokes_left <= 0 or simDR_engine_running == 1 then
		stop_priming()
		stop_timer(primer_stroke)
		return
	end
	aircraftCMD_primer:once()
	primed = true
	strokes_left = strokes_left - 1
end

function primer_auto_CMDhandler(phase, duration)
	if phase ~= 0 then return end
	if strokes_left > 0 then
		stop_priming()
	elseif simDR_engine_running == 0 and not primed then
		strokes_left = strokes_needed()
		if strokes_left > 0 then run_at_interval(primer_stroke, STROKE_INTERVAL_S) end
	end
end

create_command("custom/pa28/primer_auto", "PA28 primer: the strokes the temperature needs, press again to cancel", primer_auto_CMDhandler)

function flight_start()
	stop_priming()
	primed = false
end

function after_physics()
	if simDR_engine_running == 1 then primed = false end
end
