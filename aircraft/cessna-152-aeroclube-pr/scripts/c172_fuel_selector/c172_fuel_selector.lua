--
-- Cessna 152 fuel system: two wing tanks feed by gravity through a single ON/OFF shutoff valve, with no selector and
-- no electric pump. flight_model.py installs this in place of the 172 SP fuel selector script.
--
-- The cockpit is that of the 172, so the dataref and command names stay the same:
--   laminar/c172/fuel_selector_up    valve ON   (knob to its middle position, BOTH)
--   laminar/c172/fuel_selector_dwn   valve OFF  (knob to the left)
--   sim/starters/shut_down           red FUEL SHUTOFF knob: toggles the same valve
--

local ALL_TANKS, NO_TANK = 4, 0            -- sim/cockpit2/fuel/fuel_tank_selector
local HANDLE_ON, HANDLE_OFF = 2, 1         -- animation of the 172 knob: 1 left, 2 both, 3 right
local HANDLE_SPEED = 15                    -- 1/s

fuel_tank_selector = find_dataref("sim/cockpit2/fuel/fuel_tank_selector")
fuel_pump_on = find_dataref("sim/cockpit2/engine/actuators/fuel_pump_on[0]")
fuel_quantity_L = find_dataref("sim/cockpit2/fuel/fuel_level_indicated_left")
fuel_quantity_R = find_dataref("sim/cockpit2/fuel/fuel_level_indicated_right")

valve_handle = create_dataref("laminar/c172/fuel/fuel_tank_selector", "number")
fuel_cutoff = create_dataref("laminar/c172/fuel/fuel_cutoff_selector", "number")    -- 1 = red knob pulled
fuel_quantity_c172_L = create_dataref("laminar/c172/fuel/fuel_quantity_L", "number")
fuel_quantity_c172_R = create_dataref("laminar/c172/fuel/fuel_quantity_R", "number")

local function set_valve(open)
	if open then fuel_tank_selector = ALL_TANKS else fuel_tank_selector = NO_TANK end
end

function cmd_valve_on(phase, duration)
	if phase == 0 then set_valve(true) end
end

function cmd_valve_off(phase, duration)
	if phase == 0 then set_valve(false) end
end

function cmd_valve_toggle(phase, duration)
	if phase == 0 then set_valve(fuel_tank_selector == NO_TANK) end
end

-- The 152 has no electric fuel pump: the switch left in the 172 cockpit does nothing.
function cmd_no_pump(phase, duration)
end

create_command("laminar/c172/fuel_selector_up", "Fuel shutoff valve ON", cmd_valve_on)
create_command("laminar/c172/fuel_selector_dwn", "Fuel shutoff valve OFF", cmd_valve_off)
replace_command("sim/starters/shut_down", cmd_valve_toggle)
for _, name in ipairs({"fuel_pumps_on", "fuel_pumps_tog", "fuel_pump_1_on", "fuel_pump_1_tog", "fuel_pump_1_prime"}) do
	replace_command("sim/fuel/" .. name, cmd_no_pump)
end

function flight_start()
	-- LEFT or RIGHT do not exist in a 152: any open position is ON.
	set_valve(fuel_tank_selector ~= NO_TANK)
	if fuel_tank_selector == NO_TANK then valve_handle = HANDLE_OFF else valve_handle = HANDLE_ON end
end

function after_physics()
	if fuel_tank_selector ~= NO_TANK and fuel_tank_selector ~= ALL_TANKS then set_valve(true) end
	fuel_pump_on = 0

	local target = HANDLE_ON
	if fuel_tank_selector == NO_TANK then
		target = HANDLE_OFF
		fuel_cutoff = 1
	else
		fuel_cutoff = 0
	end
	valve_handle = valve_handle + (target - valve_handle) * math.min(1, HANDLE_SPEED * SIM_PERIOD)

	fuel_quantity_c172_L = fuel_quantity_L
	fuel_quantity_c172_R = fuel_quantity_R
end
