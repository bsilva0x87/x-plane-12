--
-- Step-by-step switch commands for the Laminar Beechcraft King Air C90B (two PT6A-21), for yoke buttons.
-- Order follows the King Air flow: battery before start, the right engine started first (battery in the
-- right wing root) with its generator on before the left start, left generator last; lights from the
-- beacon before start to the strobes at line-up, and the reverse on shutdown. The model's own switch
-- commands are used where it has them, so the cockpit switches move with the buttons.
--
--   custom/be9l/master_step_on       : BAT -> GEN R -> GEN L (next one that is OFF)
--   custom/be9l/master_step_off      : GEN L -> GEN R -> BAT (next one that is ON)
--   custom/be9l/avionics_on / _off   : AVIONICS MASTER ON / OFF
--   custom/be9l/lights_step_on       : next light ON: BEACON -> NAV -> TAXI -> LDG (L+R) -> RECOG -> STROBE
--   custom/be9l/lights_step_off      : next light OFF: STROBE -> RECOG -> LDG -> TAXI -> NAV -> BEACON
--   custom/be9l/ign_start_R_toggle   : right IGNITION & ENGINE START switch ON (latched) / OFF
--   custom/be9l/ign_start_L_toggle   : left IGNITION & ENGINE START switch ON (latched) / OFF
--   custom/be9l/boost_pumps_toggle   : both standby boost pumps ON / OFF
--   custom/be9l/beta_hold            : both power levers in BETA (ground fine) while held (ground only)
--   custom/be9l/ga_or_reverse        : GO-AROUND; with beta_hold on the ground, REVERSE while held
--   custom/be9l/feather_hold         : both propellers FEATHERED while held
--   custom/be9l/fuel_cutoff_hold     : condition levers in FUEL CUTOFF while held, LOW IDLE on release (only the
--                                      engine being started while its start switch is ON)
--   custom/be9l/park_brake_toggle    : parking brake set (toe brake pressure trapped by the valve) / released
--
-- The yoke quadrant levers hold a button while they sit in the detent past their aft stop: power levers
-- beta_hold, propeller levers feather_hold, condition levers fuel_cutoff_hold. The held positions are
-- written every frame because the quadrant axes drive the same levers.
--

simDR_park_valve   = find_dataref("sim/cockpit2/controls/park_brake_valve")
simDR_park_brake   = find_dataref("sim/cockpit2/controls/parking_brake_ratio")
simDR_battery_on   = find_dataref("sim/cockpit2/electrical/battery_on")
simDR_fuel_pump_on = find_dataref("sim/cockpit2/engine/actuators/fuel_pump_on")
simDR_prop_lever   = find_dataref("sim/cockpit2/engine/actuators/prop_rotation_speed_rad_sec")
simDR_prop_mode    = find_dataref("sim/cockpit2/engine/actuators/prop_mode")
simDR_on_ground    = find_dataref("sim/flightmodel/failures/onground_any")
simDR_thro_rev     = find_dataref("sim/cockpit2/engine/actuators/throttle_beta_rev_ratio")
simDR_mixture      = find_dataref("sim/cockpit2/engine/actuators/mixture_ratio")
simDR_frame_time   = find_dataref("sim/operation/misc/frame_rate_period")
simDR_beacon_on    = find_dataref("sim/cockpit2/switches/beacon_on")
simDR_nav_on       = find_dataref("sim/cockpit2/switches/navigation_lights_on")
simDR_taxi_on      = find_dataref("sim/cockpit2/switches/taxi_light_on")
simDR_strobe_on    = find_dataref("sim/cockpit2/switches/strobe_lights_on")
simDR_landing_sw   = find_dataref("sim/cockpit2/switches/landing_lights_switch")
simDR_generic_sw   = find_dataref("sim/cockpit2/switches/generic_lights_switch")

simCMD_battery_on      = find_command("sim/electrical/battery_1_on")
simCMD_battery_off     = find_command("sim/electrical/battery_1_off")
simCMD_avionics_on     = find_command("sim/systems/avionics_on")
simCMD_avionics_off    = find_command("sim/systems/avionics_off")
simCMD_beacon_on       = find_command("sim/lights/beacon_lights_on")
simCMD_beacon_off      = find_command("sim/lights/beacon_lights_off")
simCMD_nav_on          = find_command("sim/lights/nav_lights_on")
simCMD_nav_off         = find_command("sim/lights/nav_lights_off")
simCMD_taxi_on         = find_command("sim/lights/taxi_lights_on")
simCMD_taxi_off        = find_command("sim/lights/taxi_lights_off")
simCMD_landing_1_on    = find_command("sim/lights/landing_01_light_on")
simCMD_landing_1_off   = find_command("sim/lights/landing_01_light_off")
simCMD_landing_2_on    = find_command("sim/lights/landing_02_light_on")
simCMD_landing_2_off   = find_command("sim/lights/landing_02_light_off")
simCMD_recog_toggle    = find_command("sim/lights/generic_03_light_tog")
simCMD_strobe_on       = find_command("sim/lights/strobe_lights_on")
simCMD_strobe_off      = find_command("sim/lights/strobe_lights_off")
simCMD_fuel_pump_1_on  = find_command("sim/fuel/fuel_pump_1_on")
simCMD_fuel_pump_1_off = find_command("sim/fuel/fuel_pump_1_off")
simCMD_fuel_pump_2_on  = find_command("sim/fuel/fuel_pump_2_on")
simCMD_fuel_pump_2_off = find_command("sim/fuel/fuel_pump_2_off")
simCMD_go_around       = find_command("sim/autopilot/take_off_go_around")

-- Recognition lights are generic light 03 (generic_lights_switch index 2) in this model.
local RECOG = 2
local PROP_MODE_FEATHER = 0
local PROP_MODE_NORMAL  = 1
local PROP_MODE_BETA    = 2
local PROP_MODE_REVERSE = 3

-- throttle_beta_rev_ratio: 0..1 forward, -1..0 beta, -2..-1 reverse.
local FORWARD_IDLE   = 0
local GROUND_FINE    = -1.0
local REVERSE_MAX    = -2.0
local REVERSE_RAMP_S = 1.5    -- ground fine to REVERSE_MAX and back

-- Lever lift over the quadrant gates, as the cockpit manipulator's detent ranges require it.
local GATE_DOWN    = 0
local GATE_BETA    = 0.013
local GATE_REVERSE = 0.025

local MIXTURE_CUTOFF   = 0
local MIXTURE_LOW_IDLE = 0.5

-- Switches that belong to the C90 systems script are looked up on first use, so the load order of
-- the scripts does not matter.
local c90 = nil
c90DR_ign_pos_L = nil
c90DR_ign_pos_R = nil
c90DR_gen1_pos = nil
c90DR_gen2_pos = nil
c90DR_throttle_gate = nil

local function find_c90()
	if c90 == nil then
		c90 = {
			gen1_up   = find_command("laminar/c90/electrical/switch/generator1_up"),
			gen1_dn   = find_command("laminar/c90/electrical/switch/generator1_dn"),
			gen2_up   = find_command("laminar/c90/electrical/switch/generator2_up"),
			gen2_dn   = find_command("laminar/c90/electrical/switch/generator2_dn"),
			ign_up_L  = find_command("laminar/c90/powerplant/switch/ign_start_up_L"),
			ign_dn_L  = find_command("laminar/c90/powerplant/switch/ign_start_dn_L"),
			ign_up_R  = find_command("laminar/c90/powerplant/switch/ign_start_up_R"),
			ign_dn_R  = find_command("laminar/c90/powerplant/switch/ign_start_dn_R"),
		}
		-- xlua binds datarefs to globals only, so the switch positions are globals.
		c90DR_ign_pos_L = find_dataref("laminar/c90/powerplant/switch/ign_start_pos_L")
		c90DR_ign_pos_R = find_dataref("laminar/c90/powerplant/switch/ign_start_pos_R")
		c90DR_gen1_pos = find_dataref("laminar/c90/electrical/switch/gen1_switch_pos")
		c90DR_gen2_pos = find_dataref("laminar/c90/electrical/switch/gen2_switch_pos")
		c90DR_throttle_gate = find_dataref("laminar/c90/engine/throttle_detent")
	end
end

local function landing_on()
	return simDR_landing_sw[0] >= 0.5 or simDR_landing_sw[1] >= 0.5
end

-- The generator steps follow the cockpit switch (-1 OFF, 0 ON), not the sim's generator state: with the
-- switch already ON, "up" is the RESET position, and the model's GEN R reset turns on GEN L instead, so a
-- step that waited for the generator itself could stay on GEN R for good.
function master_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if simDR_battery_on[0] == 0 then
			simCMD_battery_on:once()
		elseif c90DR_gen2_pos < 0 then
			c90.gen2_up:once()
		elseif c90DR_gen1_pos < 0 then
			c90.gen1_up:once()
		end
	end
end

function master_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if c90DR_gen1_pos >= 0 then
			c90.gen1_dn:once()
		elseif c90DR_gen2_pos >= 0 then
			c90.gen2_dn:once()
		elseif simDR_battery_on[0] == 1 then
			simCMD_battery_off:once()
		end
	end
end

function avionics_on_CMDhandler(phase, duration)
	if phase == 0 then simCMD_avionics_on:once() end
end

function avionics_off_CMDhandler(phase, duration)
	if phase == 0 then simCMD_avionics_off:once() end
end

function lights_step_on_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_beacon_on == 0 then
			simCMD_beacon_on:once()
		elseif simDR_nav_on == 0 then
			simCMD_nav_on:once()
		elseif simDR_taxi_on == 0 then
			simCMD_taxi_on:once()
		elseif not landing_on() then
			simCMD_landing_1_on:once()
			simCMD_landing_2_on:once()
		elseif simDR_generic_sw[RECOG] < 0.5 then
			simCMD_recog_toggle:once()
		elseif simDR_strobe_on == 0 then
			simCMD_strobe_on:once()
		end
	end
end

function lights_step_off_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_strobe_on == 1 then
			simCMD_strobe_off:once()
		elseif simDR_generic_sw[RECOG] >= 0.5 then
			simCMD_recog_toggle:once()
		elseif landing_on() then
			simCMD_landing_1_off:once()
			simCMD_landing_2_off:once()
		elseif simDR_taxi_on == 1 then
			simCMD_taxi_off:once()
		elseif simDR_nav_on == 1 then
			simCMD_nav_off:once()
		elseif simDR_beacon_on == 1 then
			simCMD_beacon_off:once()
		end
	end
end

-- IGNITION & ENGINE START: ON (latched) motors the engine with ignition; the pilot moves the condition
-- lever to LOW IDLE at 12 % N1 minimum and turns the switch OFF once the start is complete (~50 % N1).
function ign_start_R_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if c90DR_ign_pos_R == 1 then c90.ign_dn_R:once() else c90.ign_up_R:once() end
	end
end

function ign_start_L_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		if c90DR_ign_pos_L == 1 then c90.ign_dn_L:once() else c90.ign_up_L:once() end
	end
end

function boost_pumps_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_fuel_pump_on[0] ~= 0 or simDR_fuel_pump_on[1] ~= 0 then
			simCMD_fuel_pump_1_off:once()
			simCMD_fuel_pump_2_off:once()
		else
			simCMD_fuel_pump_1_on:once()
			simCMD_fuel_pump_2_on:once()
		end
	end
end

-- Pulling the power levers into the quadrant detent works like lifting them over the idle gate: the cockpit
-- levers go to ground fine and both propellers to beta while held. Beta is locked out in flight. A feathered
-- propeller (mode 0) is never overwritten.
local beta_active   = false
-- Propeller lever positions, in rad/s. X-Plane feathers this model when the lever goes below the governing
-- range (acf/_feather_on_prop_pull_EQ 1); 1800 RPM is the low RPM stop, where the profile's curve ends.
local PROP_LEVER_FEATHER  = 0
local PROP_LEVER_LOW_STOP = 1800 * math.pi / 30

local reverse_held  = false
local reverse_ratio = 0       -- 0 = ground fine, 1 = REVERSE_MAX
local feather_held  = false
local cutoff        = { [0] = false, [1] = false }   -- condition levers kept in FUEL CUTOFF

local function write_beta()
	local mode = PROP_MODE_BETA
	if reverse_ratio > 0 then mode = PROP_MODE_REVERSE end
	local lever = GROUND_FINE + reverse_ratio * (REVERSE_MAX - GROUND_FINE)
	for i = 0, 1 do
		if simDR_prop_mode[i] ~= PROP_MODE_FEATHER then simDR_prop_mode[i] = mode end
		simDR_thro_rev[i] = lever
		c90DR_throttle_gate[i] = reverse_ratio > 0 and GATE_REVERSE or GATE_BETA
	end
end

local function end_beta()
	beta_active   = false
	reverse_held  = false
	reverse_ratio = 0
	for i = 0, 1 do
		if simDR_prop_mode[i] == PROP_MODE_BETA or simDR_prop_mode[i] == PROP_MODE_REVERSE then
			simDR_prop_mode[i] = PROP_MODE_NORMAL
		end
		if simDR_thro_rev[i] < 0 then simDR_thro_rev[i] = FORWARD_IDLE end
		c90DR_throttle_gate[i] = GATE_DOWN
	end
end

local function hold_levers()
	if feather_held then
		for i = 0, 1 do simDR_prop_lever[i] = PROP_LEVER_FEATHER end
	end
	for i = 0, 1 do
		if cutoff[i] then simDR_mixture[i] = MIXTURE_CUTOFF end
	end
	if beta_active then
		if simDR_on_ground == 1 then write_beta() else end_beta() end
	end
end

function before_physics()
	hold_levers()
end

function after_physics()
	if beta_active then
		local step = simDR_frame_time / REVERSE_RAMP_S
		if reverse_held then
			reverse_ratio = math.min(1, reverse_ratio + step)
		else
			reverse_ratio = math.max(0, reverse_ratio - step)
		end
	end
	hold_levers()
end

function beta_hold_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_on_ground == 1 then
			find_c90()
			beta_active = true
			write_beta()
		end
	elseif phase == 2 then
		if beta_active then end_beta() end
	end
end

-- Go-around button on the left power lever. With the levers in beta on the ground it pulls them on into
-- reverse for as long as it is held.
function ga_or_reverse_CMDhandler(phase, duration)
	if phase == 0 then
		if beta_active and simDR_on_ground == 1 then
			reverse_held = true
		else
			simCMD_go_around:once()
		end
	elseif phase == 2 then
		reverse_held = false
	end
end

function feather_hold_CMDhandler(phase, duration)
	if phase == 0 then
		feather_held = true
		hold_levers()
	elseif phase == 2 then
		feather_held = false
		for i = 0, 1 do simDR_prop_lever[i] = PROP_LEVER_LOW_STOP end
	end
end

-- One red lever stands for two condition levers. While an engine is being started (its IGNITION & ENGINE START
-- switch is ON) the lever moves only that engine, so the first start leaves the other engine in cutoff and the
-- second one does not shut the running engine down. With both switches OFF it moves both.
local function moves_condition_lever(engine)
	local left_on  = c90DR_ign_pos_L == 1
	local right_on = c90DR_ign_pos_R == 1
	if not left_on and not right_on then return true end
	if engine == 0 then return left_on end
	return right_on
end

function fuel_cutoff_hold_CMDhandler(phase, duration)
	if phase == 0 then
		find_c90()
		for i = 0, 1 do
			if moves_condition_lever(i) then cutoff[i] = true end
		end
		hold_levers()
	elseif phase == 2 then
		find_c90()
		for i = 0, 1 do
			if cutoff[i] and moves_condition_lever(i) then
				cutoff[i] = false
				simDR_mixture[i] = MIXTURE_LOW_IDLE
			end
		end
	end
end

-- The parking brake is a valve that traps the pressure of the toe brakes, so closing it with the feet off the
-- pedals holds nothing. One press does the whole procedure: pedals pressed and valve closed. The next opens it.
function park_brake_toggle_CMDhandler(phase, duration)
	if phase == 0 then
		if simDR_park_valve == 1 and simDR_park_brake > 0 then
			simDR_park_valve = 0
			simDR_park_brake = 0
		else
			simDR_park_brake = 1
			simDR_park_valve = 1
		end
	end
end

create_command("custom/be9l/master_step_on",     "King Air master: BAT, GEN R, GEN L",                    master_step_on_CMDhandler)
create_command("custom/be9l/master_step_off",    "King Air master: GEN L, GEN R, BAT",                    master_step_off_CMDhandler)
create_command("custom/be9l/avionics_on",        "King Air avionics master on",                           avionics_on_CMDhandler)
create_command("custom/be9l/avionics_off",       "King Air avionics master off",                          avionics_off_CMDhandler)
create_command("custom/be9l/lights_step_on",     "King Air lights: next ON (beacon to strobe)",           lights_step_on_CMDhandler)
create_command("custom/be9l/lights_step_off",    "King Air lights: next OFF (strobe to beacon)",          lights_step_off_CMDhandler)
create_command("custom/be9l/ign_start_R_toggle", "King Air right ignition & engine start on / off",       ign_start_R_toggle_CMDhandler)
create_command("custom/be9l/ign_start_L_toggle", "King Air left ignition & engine start on / off",        ign_start_L_toggle_CMDhandler)
create_command("custom/be9l/boost_pumps_toggle", "King Air standby boost pumps on / off",                 boost_pumps_toggle_CMDhandler)
create_command("custom/be9l/beta_hold",          "King Air power levers in beta while held (ground)",     beta_hold_CMDhandler)
create_command("custom/be9l/ga_or_reverse",      "King Air go-around; reverse while held in beta",        ga_or_reverse_CMDhandler)
create_command("custom/be9l/feather_hold",       "King Air propellers feathered while held",              feather_hold_CMDhandler)
create_command("custom/be9l/fuel_cutoff_hold",   "King Air fuel cutoff while held, low idle on release",  fuel_cutoff_hold_CMDhandler)
create_command("custom/be9l/park_brake_toggle", "King Air parking brake set / release", park_brake_toggle_CMDhandler)
