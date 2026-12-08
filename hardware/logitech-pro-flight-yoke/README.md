# Logitech (Saitek) Pro Flight Yoke

X-Plane 12 configuration for the Pro Flight Yoke with throttle quadrant, tuned for the Cessna 172SP.

## Hardware

| Item | Value |
|---|---|
| Device | Saitek Pro Flight Yoke (sold today as Logitech G Pro Flight Yoke System) |
| USB vendor / product | `0x06a3` / `0x0bac` |
| Firmware (bcdDevice) | `0x0304` |
| Built-in USB hub | `0x06a3` / `0x712c`, 480 Mb/s |
| Link speed / power | 12 Mb/s (full speed) / 500 mA |
| Controls | Yoke (roll, pitch), 3-lever quadrant, 8-way hat, yoke buttons, 3 rocker switches (T1–T6), lever detent buttons |
| X-Plane device slot | 4 in the reference setup (`_joy_location4 USB_06a3_0bac_...`) |
| Tested with | Apple Silicon Mac, macOS, X-Plane 12.4 |

Slots 0–3 hold other controllers from the reference setup; their identifiers are anonymized here.

## Files

| File | Install to |
|---|---|
| `x-plane/X-Plane Joystick Settings.prf` | `X-Plane 12/Output/preferences/` |
| `x-plane/control profiles/Cessna 172SP - Joysticks.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Cessna 172SP - Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/X-Plane Keys.prf` | `X-Plane 12/Output/preferences/` |
| `x-plane/aircraft/c172_switch_steps/` | `X-Plane 12/Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua/scripts/` (T1–T6 step-by-step switches and lights) |
| `x-plane/aircraft/yoke_ground_steering/` | the same `plugins/xlua/scripts/` folder of **both** `Cessna 172 SP` (172SP and G1000) and `Cirrus SR22` (yoke steers on the ground; C1/C2 rudder everywhere) |

## Install

1. **Quit X-Plane** (it overwrites preferences on exit).
2. Copy the files above to their destinations.
3. Plug in the yoke. X-Plane matches devices by USB location (`_joy_location*`), which is anonymized in these files,
   so the yoke shows up as a new device: open **Settings → Joystick**, pick the yoke and load the profile
   **Cessna 172SP**, or remap using the tables below.
5. Link the profile to the C172 variants in **Settings → Joystick → profile** (the reference setup links
   *Cessna Skyhawk*, *Skyhawk (G1000)* and *Skyhawk (Floats)* to `Cessna 172SP`).
6. Start X-Plane and **calibrate** (Settings → Joystick → Calibrate): full travel on yoke and levers.

## Mapping (Cessna 172SP profile)

### Axes

| X-Plane axis | Physical | Function | Response curve |
|---|---|---|---|
| 100 | Yoke left/right | Roll | Catmull-Rom, gentle center softening (0.5 → 0.42), 2% null zone |
| 101 | Yoke push/pull | Pitch | Catmull-Rom, gentle center softening (0.5 → 0.40), 2% null zone |
| 102 | Left lever (black) | Throttle | Linear |
| 103 | Middle lever (blue) | **Flaps**, discretized to the 0/10/20/30° detents | Linear |
| 104 | Right lever (red) | Mixture | Linear |

Pitch and roll get a 2% null zone to stop center jitter; the levers stay linear with no null zone. Values are for the Cessna 172SP profile. Flap discretization is `_discretize_flap_axis 1`.

### Buttons

X-Plane button index = 648 + physical button number. The hat uses 640–647.

| Index | Control | Command |
|---|---|---|
| 640–647 | Hat (8-way) | View: hat switch (look around) |
| 648 | E (yoke, left red button, back) | Default view (same as the `W` key, resets the cockpit view) |
| 649 | D (yoke, right red button) | Brakes, hold |
| 650 / 651 | Yoke buttons 2 / 3 | Pitch trim down / up |
| 652 / 653 | B1 / B2 | Landing lights on / off |
| 654 / 655 | C1 / C2 | Rudder left / right (manual, springs back to centre on release) |
| 656 / 658 | Mode dial left / right | Glance left / right |
| 657 | Mode dial center | Forward view, no panel |
| 659 | Function | Pause toggle |
| 660 | Start/Stop | Engage starter (hold) |
| 661 | Reset | Magnetos BOTH |
| 662 | T1 (rocker 1 up) | Master ON in two steps: 1st press BAT ON, 2nd press ALT ON |
| 663 | T2 (rocker 1 down) | Master OFF in two steps: 1st press ALT OFF, 2nd press BAT OFF |
| 664 | T3 (rocker 2 up) | Avionics ON in two steps: 1st press BUS 1 ON, 2nd press BUS 2 ON |
| 665 | T4 (rocker 2 down) | Avionics OFF in two steps: 1st press BUS 1 OFF, 2nd press BUS 2 OFF |
| 666 | T5 (rocker 3 up) | Lights ON one per press: beacon → nav → taxi → strobe |
| 667 | T6 (rocker 3 down) | Lights OFF one per press: strobe → taxi → nav → beacon |
| 668 | Throttle lever detent (pulled past idle) | Parking brake toggle |
| 669 | Middle lever detent (pulled past its stop) | Carb heat toggle (for carbureted aircraft such as the C152; no effect on the fuel-injected 172SP) |
| 670 | Mixture lever detent (pulled past its stop) | Fuel pump toggle |

Each rocker is **one button per direction**, not an up/down switch pair. Guides that treat T1–T6 as six
independent switches do not match this device.

T1–T4 work in two steps, one switch half per press. X-Plane binds one fixed command per button, so the step
logic lives in a small xlua script (`c172_switch_steps.lua`) that adds six commands to the Laminar C172:

| Command | Button | 1st press | 2nd press |
|---|---|---|---|
| `custom/c172/master_step_on` | T1 | BAT ON | ALT ON |
| `custom/c172/master_step_off` | T2 | ALT OFF | BAT OFF |
| `custom/c172/avionics_step_on` | T3 | Avionics BUS 1 ON | Avionics BUS 2 ON |
| `custom/c172/avionics_step_off` | T4 | Avionics BUS 1 OFF | Avionics BUS 2 OFF |
| `custom/c172/lights_step_on` | T5 | Next light ON: beacon → nav → taxi → strobe (one per press) | |
| `custom/c172/lights_step_off` | T6 | Next light OFF: strobe → taxi → nav → beacon (one per press) | |

The C172's own electrical script links the master halves like the real switch (ALT ON pulls BAT on, BAT OFF pulls
ALT off), so switching on always goes BAT first, then ALT. In the steam C172, avionics BUS 2 is modelled with the
cross-tie; the G1000 uses one avionics command for both switches, so its first press powers all avionics. The
script covers the 172SP, G1000 and seaplane variants, which share one xlua plugin. An X-Plane update can remove it;
copy it back if T1–T6 stop responding. The landing light is not in the T5/T6 sequence; it stays on B1/B2.
Exterior lights are on T5/T6 (beacon, nav, taxi, strobe) plus B1/B2 (landing light). These toggles live only in the
**Cessna 172SP** profile; the base `X-Plane Joystick Settings.prf` (other aircraft) keeps explicit on/off commands.

### Related settings

- Field of view: 80° (`monitor/0/proj/FOVx_renopt` in `X-Plane Window Positions.prf`, not included).
- The rudder has no axis (no pedals). `yoke_ground_steering.lua`, installed in the C172SP (steam and G1000) and the
  SR22, lets the yoke steer on the ground: there the rudder follows the yoke roll input, full yoke giving full rudder
  up to 20 KIAS and easing to 35 % by 50 KIAS on the takeoff roll. The C172 turns that into nosewheel steering; the
  SR22 has a castering nosewheel, so X-Plane turns it into differential braking (`brake_to_steer_power`). In the air
  the yoke does not move the rudder; C1/C2 do. C1/C2 work on the ground too, adding to the yoke, building up while
  held and springing back to centre when released. The script takes over yaw (`override_joystick_heading`), which
  also replaces X-Plane's own auto-coordination. `custom/yoke/ground_steering_toggle` turns the ground coupling off
  (not bound by default). Add pedals as another device and remove the script if you get them.
- The C172 checklist flow uses these controls: master on (T1), master off (T2), avionics on (T3), avionics off (T4), flaps lever.
