--
-- Lets the quadrant flap lever drive the ZL Simulation Cessna 152 flaps.
--
-- The C152 flap switch is a custom dataref (ZLSimulation/C152/electrical/flap_lever, 0..1 in
-- 10° steps up to 30°). The aircraft's XTLua electrical script copies it into the sim flap handle
-- every frame, so a joystick flap axis is overwritten and does nothing. This script reads the
-- processed flap axis (sim/joystick/joy_mapped_axis_value, index FLAP_AXIS), rounds it to the
-- 0/10/20/30° detents and moves the C152 flap switch only when the lever reaches a new detent,
-- so the cockpit flap switch can still be used with the mouse in between.
-- At every flight start the switch is matched to the lever once.
--

local FLAP_AXIS = 11          -- X-Plane axis assignment "flaps" (_joy_AXIS_use value of the lever)
local DETENTS   = 3           -- 10°, 20°, 30°

simDR_axis_avail = find_dataref("sim/joystick/joy_mapped_axis_avail")
simDR_axis_value = find_dataref("sim/joystick/joy_mapped_axis_value")

-- The flap switch dataref is created by the aircraft's xtlua plugin, which may load after this
-- one, so it is looked up on first use (a global, so that assigning to it writes the dataref).
c152DR_flap_lever = nil
local last_detent = -1

local function find_flap_switch()
	if c152DR_flap_lever == nil then
		c152DR_flap_lever = find_dataref("ZLSimulation/C152/electrical/flap_lever")
	end
end

local function sync_next_frame()
	last_detent = -1
end

function after_physics()
	if simDR_axis_avail[FLAP_AXIS] == 0 then return end
	local ratio = simDR_axis_value[FLAP_AXIS]
	if ratio < 0 then ratio = 0 elseif ratio > 1 then ratio = 1 end
	local detent = math.floor(ratio * DETENTS + 0.5)
	if detent ~= last_detent then
		find_flap_switch()
		c152DR_flap_lever = detent / DETENTS
		last_detent = detent
	end
end

function flight_start()
	-- The aircraft resets its flap switch at flight start; match it to the lever after that.
	run_after_time(sync_next_frame, 1.0)
end
