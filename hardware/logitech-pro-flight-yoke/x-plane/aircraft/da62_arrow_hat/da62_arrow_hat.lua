--
-- Arrow keys as the view hat for the Aerobask Diamond DA62.
--
-- In the DA62 profile the yoke hat is the trim hat (up/down pitch trim, left/right rudder trim), as in the
-- SR22 profile, so looking around moves to the keyboard arrows. Each arrow holds the X-Plane view hat
-- while pressed, and two arrows held together give the diagonal (up + left = hat up-left, and so on),
-- as the yoke hat did.
--
--   custom/da62/view_hat_up, _down, _left, _right : bound to the Up, Down, Left, Right keys
--

local hat = {
	up         = find_command("sim/general/hat_switch_up"),
	down       = find_command("sim/general/hat_switch_down"),
	left       = find_command("sim/general/hat_switch_left"),
	right      = find_command("sim/general/hat_switch_right"),
	up_left    = find_command("sim/general/hat_switch_up_left"),
	up_right   = find_command("sim/general/hat_switch_up_right"),
	down_left  = find_command("sim/general/hat_switch_down_left"),
	down_right = find_command("sim/general/hat_switch_down_right"),
}

local held = { up = false, down = false, left = false, right = false }
local active = nil

local function hat_direction()
	local v = nil
	if held.up and not held.down then v = "up" elseif held.down and not held.up then v = "down" end
	local h = nil
	if held.left and not held.right then h = "left" elseif held.right and not held.left then h = "right" end
	if v and h then return v .. "_" .. h end
	return v or h
end

local function update_hat()
	local want = hat_direction()
	if want == active then return end
	if active then hat[active]:stop() end
	if want then hat[want]:start() end
	active = want
end

local function arrow_handler(key)
	return function(phase, duration)
		if phase == 0 then
			held[key] = true
			update_hat()
		elseif phase == 2 then
			held[key] = false
			update_hat()
		end
	end
end

create_command("custom/da62/view_hat_up",    "DA62 view hat up (arrow key)",    arrow_handler("up"))
create_command("custom/da62/view_hat_down",  "DA62 view hat down (arrow key)",  arrow_handler("down"))
create_command("custom/da62/view_hat_left",  "DA62 view hat left (arrow key)",  arrow_handler("left"))
create_command("custom/da62/view_hat_right", "DA62 view hat right (arrow key)", arrow_handler("right"))
