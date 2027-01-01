# Logitech (Saitek) Pro Flight Yoke

X-Plane 12 configuration for the Pro Flight Yoke with throttle quadrant, tuned for the Cessna 172SP, the Cessna 152 (Aeroclube), the Robin DR401 (Aerobask), the Cirrus SR22, the Lancair Evolution, the King Air C90B, the Baron 58, the Diamond DA62 (Aerobask) and the Piper Cherokee 140 (vFlyteAir).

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
| `x-plane/control profiles/Cessna 152 - Joysticks.prf` / `- Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Robin DR401 - Joysticks.prf` / `- Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Cirrus SR22 - Joysticks.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Cirrus SR22 - Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Lancair Evolution - Joysticks.prf` / `- Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/King Air C90B - Joysticks.prf` / `- Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Baron 58 - Joysticks.prf` / `- Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Diamond DA62 - Joysticks.prf` / `- Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/control profiles/Piper Cherokee 140 - Joysticks.prf` / `- Keys.prf` | `X-Plane 12/Output/preferences/control profiles/` |
| `x-plane/X-Plane Keys.prf` | `X-Plane 12/Output/preferences/` |
| `x-plane/aircraft/c172_switch_steps/` | `X-Plane 12/Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua/scripts/` (T1–T6 step-by-step switches and lights) |
| `x-plane/aircraft/c172_park_brake/` | `X-Plane 12/Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua/scripts/` (toe brakes no longer release the parking brake) |
| `x-plane/aircraft/ignition_key/` | `X-Plane 12/Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua/scripts/` (Start/Stop as the ignition key; the Cessna 152 build installs its own copy) |
| `x-plane/aircraft/c172_trim_speed/` | `X-Plane 12/Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua/scripts/` (pitch trim on A1/A2 from stop to stop in 5 s) |
| `x-plane/aircraft/c152_switch_steps/`, `c152_trim_speed/` | nothing to copy: `aircraft/cessna-152-aeroclube-pr/install.sh` puts them in the aircraft it builds |
| `x-plane/aircraft/dr401_switch_steps/` and `yoke_view_dial/` | `X-Plane 12/Aircraft/Robin DR401/plugins/xlua/scripts/` (see the Robin DR401 profile below) |
| `x-plane/aircraft/sr22_switch_steps/` | `X-Plane 12/Aircraft/Laminar Research/Cirrus SR22/plugins/xlua/scripts/` (SR22 master, avionics, oxygen, ignition key and fuel selector commands) |
| `x-plane/aircraft/sr22_trim_speed/` | `X-Plane 12/Aircraft/Laminar Research/Cirrus SR22/plugins/xlua/scripts/` (pitch and roll trim on the hat twice as fast) |
| `x-plane/aircraft/sr22_default_view/` | the same SR22 folder (default view further back, PFD and MFD in full; delete `pilot_eye_up/` from it if it is there) |
| `x-plane/aircraft/sr22_arrow_hat/` | `X-Plane 12/Aircraft/Laminar Research/Cirrus SR22/plugins/xlua/scripts/` (arrow keys as the view hat, diagonals included) |
| `x-plane/aircraft/evot_switch_steps/` | `X-Plane 12/Aircraft/Laminar Research/Lancair Evolution/plugins/xlua/scripts/` (Evolution steps and beta) |
| `x-plane/aircraft/be9l_switch_steps/` | `X-Plane 12/Aircraft/Laminar Research/Beechcraft King Air C90B/plugins/xlua/scripts/` (King Air steps, starts, beta, reverse, feather and fuel cutoff) |
| `x-plane/aircraft/be9l_default_view/` | the same King Air folder (default view 6 cm higher; delete `pilot_eye_up/` from it if it is there) |
| `x-plane/aircraft/b58_switch_steps/`, `b58_default_view/` | `X-Plane 12/Aircraft/Laminar Research/Beechcraft Baron 58/plugins/xlua/scripts/` (see the Baron 58 profile below) |
| `x-plane/aircraft/da62_switch_steps/`, `da62_arrow_hat/`, `da62_default_view/`, `yoke_view_dial/` | `X-Plane 12/Aircraft/Aerobask/Diamond DA62/plugins/xlua/scripts/` (see the Diamond DA62 profile below, which adds xlua to the aircraft) |
| `x-plane/aircraft/pa28_*/` (five folders), `yoke_view_dial/` | `X-Plane 12/Aircraft/vFlyteAir_Cherokee140_v12/plugins/xlua/scripts/` (see the Piper Cherokee 140 profile below, which adds xlua to the aircraft) |
| `x-plane/aircraft/pilot_eye_up/` | the `plugins/xlua/scripts/` folder of `Lancair Evolution` (eye raised three steps so the nose shows) |
| `x-plane/aircraft/c172_default_view/` | `X-Plane 12/Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua/scripts/` (172SP and G1000: default view 8 cm higher, 4.5° down, 78° wide; delete `pilot_eye_up/` from this folder if it is there) |
| `x-plane/aircraft/cockpit_defaults/` | `X-Plane 12/Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua/scripts/` (172SP and G1000: local time, °C and a 110 kg pilot at the start of a flight) |
| `x-plane/aircraft/yoke_view_dial/` | the `plugins/xlua/scripts/` folders of the same two aircraft and of `Cessna 172 SP`, `Beechcraft King Air C90B` and `Beechcraft Baron 58` (absolute views for the mode dial) |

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
| 100 | Yoke left/right | Roll | Catmull-Rom, center gain halved (0.5 → 0.33), full deflection at the stops, 2% null zone |
| 101 | Yoke push/pull | Pitch | Catmull-Rom, center gain halved (0.5 → 0.26), full deflection at the stops, 2% null zone |
| 102 | Left lever (black) | Throttle | Linear |
| 103 | Middle lever (blue) | **Flaps**, discretized to the 0/10/20/30° detents | Catmull-Rom, see the flap lever table below |
| 104 | Right lever (red) | Mixture | Linear |

Pitch and roll get a 2% null zone to stop center jitter; the levers have no null zone, and the throttle and mixture stay linear. Values are for the Cessna 172SP profile. Flap discretization is `_discretize_flap_axis 1`.

The flap curve puts each C172SP detent at a fixed lever position (100% = fully forward). The change happens about
halfway between two positions, so the lever does not jitter at 75% or 50%:

| Lever position | Flaps |
|---|---|
| Above about 87% | 0° |
| 75% | 10° (first notch) |
| 50% | 20° (second notch) |
| Below about 37% | 30° (full) |

The real C172SP controls are cable-driven and linear: the elevator moves 28° up / 23° down and the ailerons 20° up /
15° down (TCDS 3A12), over about 6.5 in of fore/aft yoke travel and about 90° of rotation each way. This yoke has
about half that pitch travel and a weak spring whose force does not grow with airspeed, so a linear axis feels twitchy
around center. The C172SP curves halve the gain around center and still reach full deflection at the stops. The King Air C90B and
Baron 58 profiles use the same curves, since they compensate this yoke and not the airplane. The SR22 and Lancair
Evolution profiles keep the previous, gentler curves (roll 0.5 → 0.42, pitch 0.5 → 0.40).

### Buttons

X-Plane button index = 648 + physical button number. The hat uses 640–647.

| Index | Control | Command |
|---|---|---|
| 640–647 | Hat (8-way) | View: hat switch (look around) |
| 648 | E (yoke, left red button, back) | ATC push-to-talk, hold (`sim/operation/contact_atc_ptt`), on the left like the microphone switch of the real yoke |
| 649 | D (yoke, right red button) | Autopilot disconnect (`sim/autopilot/servos_off_any`; the brakes are on the pedals) |
| 650 / 651 | A1 / A2 (yoke buttons 2 / 3) | Pitch trim down / up. C172SP: `custom/c172/pitch_trim_down_fast` / `pitch_trim_up_fast`, 5 s stop to stop. Other profiles: `sim/flight_controls/pitch_trim_down` / `pitch_trim_up` |
| 652 / 653 | B1 / B2 | Landing light on / off (the flaps are on the middle lever) |
| 654 / 655 | C1 / C2 | C172SP: control wheel steering (`sim/autopilot/control_wheel_steer`) / go-around (`sim/autopilot/take_off_go_around`). Other profiles: COM1 / NAV1 active-standby swap (`sim/radios/com1_standy_flip` / `nav1_standy_flip`) |
| 656 / 658 | Mode dial left / right | Left / right side window, wing in view (`custom/view/dial_left` / `dial_right`, fixed head angle) |
| 657 | Mode dial center | Default view, same as the `W` key (`custom/view/dial_center`) |
| 659 | Function | Pause toggle |
| 660 | Start/Stop | `custom/yoke/ignition_key`: each press turns the key one notch, three from OFF to BOTH; held in BOTH it turns to START until released |
| 661 | Reset | Magnetos BOTH |
| 662 | T1 (rocker 1 up) | Master ON in two steps: 1st press BAT ON, 2nd press ALT ON |
| 663 | T2 (rocker 1 down) | Master OFF in two steps: 1st press BAT OFF (the interlock also drops ALT), 2nd press ALT OFF |
| 664 | T3 (rocker 2 up) | Avionics ON in two steps: 1st press BUS 1 ON, 2nd press BUS 2 ON |
| 665 | T4 (rocker 2 down) | Avionics OFF in two steps: 1st press BUS 1 OFF, 2nd press BUS 2 OFF |
| 666 | T5 (rocker 3 up) | Lights ON one per press: beacon → taxi → nav → strobe |
| 667 | T6 (rocker 3 down) | Lights OFF one per press: strobe → nav → taxi → beacon |
| 668 | Throttle lever detent (pulled past idle) | Parking brake toggle (`sim/flight_controls/brakes_toggle_max`), the only control that sets or releases it |
| 669 | Middle lever detent (pulled past its stop) | None (the 172SP is fuel-injected and has no carb heat) |
| 670 | Mixture lever detent (pulled past its stop) | Fuel pump toggle |

Each rocker is **one button per direction**, not an up/down switch pair. Guides that treat T1–T6 as six
independent switches do not match this device.

T1–T4 work in two steps, one switch half per press. X-Plane binds one fixed command per button, so the step
logic lives in a small xlua script (`c172_switch_steps.lua`) that adds six commands to the Laminar C172:

| Command | Button | 1st press | 2nd press |
|---|---|---|---|
| `custom/c172/master_step_on` | T1 | BAT ON | ALT ON |
| `custom/c172/master_step_off` | T2 | BAT OFF (the interlock also drops ALT) | ALT OFF |
| `custom/c172/avionics_step_on` | T3 | Avionics BUS 1 ON | Avionics BUS 2 ON |
| `custom/c172/avionics_step_off` | T4 | Avionics BUS 1 OFF | Avionics BUS 2 OFF |
| `custom/c172/lights_step_on` | T5 | Next light ON: beacon → taxi → nav → strobe (one per press) | |
| `custom/c172/lights_step_off` | T6 | Next light OFF: strobe → nav → taxi → beacon (one per press) | |

The C172's own electrical script links the master halves like the real switch (ALT ON pulls BAT on, BAT OFF pulls
ALT off), so switching on always goes BAT first, then ALT. In the steam C172, avionics BUS 2 is modelled with the
cross-tie; the G1000 uses one avionics command for both switches, so its first press powers all avionics. The
script covers the 172SP, G1000 and seaplane variants, which share one xlua plugin. An X-Plane update can remove it;
copy it back if T1–T6 stop responding. The landing light is not in the T5/T6 sequence; it has its own on/off on
B1/B2. The space bar toggles the parking brake in the **Cessna 172SP** keys profile (the throttle
detent does the same).

The Laminar 172SP ships with "parking brake can be released by pushing the toe brakes" on
(`acf/_hyd_park_brake_toe 1`), so any press on the pedal toe brakes drops the parking brake. `c172_park_brake.lua`
sets `sim/aircraft/gear/acf_park_brake_toe` to 0 when the aircraft loads and at every flight start, so the toe brakes
only brake and the parking brake changes only with the throttle detent (or the space bar). It covers the 172SP, G1000
and seaplane variants; copy it back if an X-Plane update removes it and the toe brakes release the parking brake again. These toggles live only in the **Cessna 172SP** profile; the base `X-Plane Joystick Settings.prf` (other aircraft) keeps explicit on/off commands.

Start/Stop is the ignition key, from `ignition_key.lua`. Keep holding the third press, or any later one with the key in
BOTH, for half a second and the starter cranks until the button is released. Reset still sets the magnetos to BOTH. If
the script is missing, Start/Stop does nothing.

The Laminar 172SP runs the elevator trim from stop to stop in 20 s (`acf/_elev_trim_time 20`, about 0.05 of trim per
second). `c172_trim_speed.lua` adds `custom/c172/pitch_trim_up_fast` and `custom/c172/pitch_trim_down_fast` for
A1/A2: each holds the native `sim/flight_controls/pitch_trim_up` / `pitch_trim_down` and scales the movement it
makes every frame, so the trim runs from stop to stop in 5 s both ways, like the SR22 and DA62, at any flap setting.
Because it scales the native movement, the trim keeps the native power and failure rules and stops at its limits. The
keyboard trim and the autopilot keep the native rate. `TRAVEL_TIME_S` at the top of the script sets the time. It covers
the 172SP, G1000 and seaplane variants; copy it back if an X-Plane update removes it and A1/A2 stop trimming.
`c152_trim_speed.lua` does the same for the Cessna 152, whose trim range is shorter (-0.23 to 0.53).

## Cessna 152 profile

For the club's Cessna 152 built by [`aircraft/cessna-152-aeroclube-pr`](../../aircraft/cessna-152-aeroclube-pr/README.md),
listed as **Cessna (C152)**. `Cessna 152 - Joysticks.prf` starts from the Cessna 172SP profile and keeps its yoke curves,
levers, pedals (calibration, null zones and toe-brake curves untouched), hat, view dial, push-to-talk (E), landing light
(B1/B2) and parking brake. The keys profile is the C172SP one.

The yoke curves stay the C172SP ones on purpose: they compensate this yoke (about half the real pitch travel and a weak
spring), not the airplane, whose response is in its `.acf`.

| Index | Control | Command |
|---|---|---|
| 649 | D | None: the C152 has no autopilot |
| 650 / 651 | A1 / A2 | `custom/c152/pitch_trim_down_fast` / `pitch_trim_up_fast`, 5 s stop to stop, as in the C172SP |
| 654 / 655 | C1 / C2 | COM1 / NAV1 active-standby swap (`sim/radios/com1_standy_flip` / `nav1_standy_flip`), no G1000 or autopilot |
| 660 | Start/Stop | `custom/yoke/ignition_key`: each press turns the key one position (first magneto, second magneto, BOTH); keep the third press held and after half a second it turns to START, springing back to BOTH on release |
| 661 | Reset | Magnetos BOTH (`sim/magnetos/magnetos_both_1`) |
| 662 | T1 | `custom/c152/master_step_on`: BAT ON, then ALT ON |
| 663 | T2 | `custom/c152/master_step_off`: ALT OFF, then BAT OFF |
| 664 / 665 | T3 / T4 | Avionics ON / OFF (`sim/systems/avionics_on` / `avionics_off`), one switch |
| 666 | T5 | `custom/c152/lights_step_on`: beacon → taxi → nav → strobe, one per press |
| 667 | T6 | `custom/c152/lights_step_off`: strobe → nav → taxi → beacon, one per press |
| 669 | Middle lever detent | Carb heat toggle (`sim/engines/carb_heat_toggle`) |
| 670 | Mixture lever detent | None |

The middle lever is the flap axis, with the 0/10/20/30° detents of the aircraft. The build installs the scripts of the
profile (`c152_switch_steps.lua`, `c152_trim_speed.lua`, `ignition_key.lua`, `yoke_view_dial.lua`, `c172_park_brake.lua` and
`c172_default_view.lua`). T3/T4 work only the BUS 1 avionics switch: COM 2/NAV 2 is on bus 2, powered by the BUS 2
switch in the cockpit.

Link the profile once in **Settings → Joystick → profile** with the Cessna (C152) loaded.

## Piper Cherokee 140 profile (vFlyteAir)

For the paid vFlyteAir Cherokee 140 v12, listed as **vFlyteAir Cherokee 140**. It adjusts as little as possible: the
flight model is untouched and every button works a control that exists in its cockpit. The scripts add the views, step
through the switches as in the Cessna profiles, speed up the pitch trim on the yoke and set the clock and the
temperature units. `Piper Cherokee 140 - Joysticks.prf` starts from the Cessna 152 profile and keeps the pedals
(calibration, null zones and curves), the levers, the hat and push-to-talk (E). The keys profile is the C172SP one.

Roll and pitch use the **Cessna curves** (0.5 → 0.33 and 0.5 → 0.26), with full deflection at the stops. The control
surfaces of the model already match the type certificate (TCDS 2A13: ailerons 30° up / 15° down, stabilator 18° up / 2° ± 1°
down, 3° in the model), so the curves compensate the short travel of this yoke, not the airplane.

| Index | Control | Command |
|---|---|---|
| Axis 103 | Middle lever (blue) | Flap lever, 0/10/25/40° |
| 649 | D | Primer, one stroke per press (`VFLYTEAIR/PA28-140/CMD_EnginePrimer`) |
| 650 / 651 | A1 / A2 | `custom/pa28/pitch_trim_down_fast` / `pitch_trim_up_fast`: 6 s from neutral, the takeoff setting, to either stop (20 s native). Like the native commands, they need the master ON |
| 652 / 653 | B1 / B2 | Landing light on / off |
| 654 / 655 | C1 / C2 | COM1 / NAV1 active-standby swap |
| 656 / 657 / 658 | Mode dial | Left wing / default view (W) / right wing (`yoke_view_dial.lua`) |
| 659 | Function | Fuel tank selector LEFT (`sim/fuel/fuel_selector_lft`). Pause stays on the P key |
| 660 | Start/Stop | `custom/pa28/ignition_key`: short presses turn the key to R, L and BOTH; held for half a second it pushes STARTER until released, with the key in any of the three |
| 661 | Reset | Fuel tank selector RIGHT (`sim/fuel/fuel_selector_rgt`) |
| 662 | T1 | `custom/pa28/master_step_on`: master ON, then electric fuel pump ON |
| 663 | T2 | `custom/pa28/master_step_off`: fuel pump OFF, then master OFF |
| 664 | T3 | `custom/pa28/avionics_step_on`: avionics master ON, then Aspen E5 ON |
| 665 | T4 | `custom/pa28/avionics_step_off`: Aspen E5 OFF, then avionics master OFF |
| 666 | T5 | `custom/pa28/lights_step_on`: beacon → nav → strobe, one per press |
| 667 | T6 | `custom/pa28/lights_step_off`: strobe → nav → beacon, one per press |
| 668 | Throttle lever detent | Parking brake toggle (hand lever) |
| 669 | Middle lever detent | Carb heat toggle |
| 670 | Mixture lever detent | None |

**Start:** turn off **Realistic Engine Start** in the options menu of the aircraft; it keeps the choice. With it on, the
aircraft checks the start and cuts the fuel, with no message, when the throttle is open less than about 15 % or the
primer strokes do not match its temperature table. Too many strokes cannot be undone without reloading the flight. With
it off, T1 twice, mixture rich, three presses of Start/Stop to BOTH, and hold it until the engine
fires. The primer on D still works, but the engine starts without it. The electric fuel pump goes off by itself 5 s
after the engine runs, only on the ground and once per start; T1 turns it on again for takeoff and landing.

**Key:** a flight that begins with the engine off begins with the key in the switch, in OFF.

**Clock and temperature:** `pa28_cockpit_defaults.lua` starts the M800 clock on local time (BRT, UTC-3, around SBBI) and
the Aspen E5 in °C. Their own buttons still change them.

**View:** `pa28_default_view.lua` puts the eye 7.5 cm above, 13.75 cm behind and 12.5 cm to the right of the model's eye
point, 10° down. The field of view stays as set in X-Plane. The aircraft ships only a SASL plugin, so copy `init.lua` and `mac_x64/` from
`Aircraft/Laminar Research/Beechcraft Baron 58/plugins/xlua/` to its `plugins/xlua/`, then the script folders to
`plugins/xlua/scripts/`. No file of the aircraft changes.

The magneto check, turning the key back to OFF and shutting the fuel selector OFF stay on the mouse.

## Robin DR401 profile (Aerobask)

For the free [Aerobask Robin DR401 CDI 155](https://www.aerobask.com/dr401.php) (CC BY-NC-ND 3.0), installed as
`X-Plane 12/Aircraft/Robin DR401`. It ships its own universal xlua plugin, so the scripts go straight into its
`plugins/xlua/scripts/`. `Robin DR401 - Joysticks.prf` starts from the Cessna 172SP profile and keeps its yoke curves,
pedals (calibration, null zones and toe-brake curves untouched), hat, view dial, push-to-talk (E), A/P disconnect (D),
CWS and GA (C1/C2: the DR401 has a G1000 with the GFC 700 autopilot), landing light (B1/B2), parking brake and the
flap lever. The keys profile is the C172SP one. The changes follow the aircraft's normal checklist (in its
`manuals/` folder):

| Index | Control | Command |
|---|---|---|
| Axis 104 | Right lever (red) | None: the Centurion diesel is a single-lever FADEC engine, its script sets the mixture and links the propeller to the thrust lever |
| 650 / 651 | A1 / A2 | Native pitch trim (`sim/flight_controls/pitch_trim_down` / `pitch_trim_up`): the trim is electric and already runs stop to stop in 12 s (`acf/_elev_trim_time 12`) |
| 660 | Start/Stop | `aerobask/dr401/starter_key_right`: first press turns the key OFF → ON, then hold to crank, release when the engine starts |
| 661 | Reset | `aerobask/dr401/engine_master_to`: engine master (FADEC) ON / OFF; wait for the preheat light to go out before cranking |
| 662 / 663 | T1 / T2 | `custom/dr401/master_step_on`: BAT → ALT / `master_step_off`: ALT → BAT |
| 664 / 665 | T3 / T4 | Avionics ON / OFF (`sim/systems/avionics_on` / `avionics_off`) |
| 666 / 667 | T5 / T6 | `custom/dr401/lights_step_on`: strobe → nav → taxi / `lights_step_off`: taxi → nav → strobe |
| 669 | Middle lever detent | `aerobask/dr401/fadec_test`: hold for the FADEC self-check before take-off (thrust lever at idle) |
| 670 | Mixture lever detent | Electric fuel pump toggle (on for start, take-off and approach) |

The middle lever keeps the flap axis: X-Plane discretizes it to the two DR401 notches (take-off and landing). The DR401
has no beacon switch; its `general.lua` lights the beacon with the strobes. `pilot_eye_up.lua` is left out: the DR401
eye point differs. The yoke curves stay the C172SP ones for the same reason as in the C152: they compensate the yoke,
and the airplane's own response is in its `.acf`.

## Cirrus SR22 profile

`Cirrus SR22 - Joysticks.prf` keeps the same axes and yoke buttons as the C172 profile, with the previous yoke curves and no function on
the middle lever (the flaps are on B1/B2), and changes
what follows to match the SR22 POH and the Laminar model (two batteries, two alternators, one avionics switch, no
beacon or taxi light, a parking brake valve and a fuel-injected engine with a boost pump).

| Index | Control | Command |
|---|---|---|
| 649 | D | `custom/sr22/ap_toggle`: autopilot on, in flight with the yaw damper; when it is on, both off. On the ground it engages only with the airplane stopped |
| 650 / 651 | A1 / A2 | Control wheel steering / go-around, as in the DA62 profile |
| 652 / 653 | B1 / B2 | Flaps up / down one notch (`sim/flight_controls/flaps_up` / `flaps_down`): 0, 50 and 100 %, stopping at each end |
| 654 / 655 | C1 / C2 | Fuel selector LEFT / RIGHT (`custom/sr22/fuel_left` / `fuel_right`), turning the cockpit selector |
| 660 | Start/Stop | `custom/sr22/ignition_key`: 1st press LEFT, 2nd RIGHT, 3rd BOTH; held in BOTH it turns to START and springs back to BOTH on release |
| 661 | Reset | Magnetos BOTH (`sim/magnetos/magnetos_both_1`) |
| 640 / 644 | Hat up / down | Pitch trim nose down / nose up (`sim/flight_controls/pitch_trim_down` / `pitch_trim_up`) |
| 646 / 642 | Hat left / right | Roll trim left / right at twice the native rate (`custom/sr22/aileron_trim_left_fast` / `aileron_trim_right_fast`) |
| 641, 643, 645, 647 | Hat diagonals | None |
| 662 | T1 | `custom/sr22/master_on`: BAT 1, BAT 2, ALT 1 and ALT 2 on in one press |
| 663 | T2 | `custom/sr22/master_off`: ALT 2, ALT 1, BAT 2 and BAT 1 off in one press |
| 664 / 665 | T3 / T4 | `custom/sr22/avionics_on` / `custom/sr22/avionics_off`: AVIONICS switch, which powers the MFD and the radios |
| Axis 103 | Middle lever (blue) | None |
| 666 / 667 | T5 / T6 | `custom/sr22/lights_step_on`: strobe → nav → landing / `lights_step_off`: the reverse |
| 668 | Throttle lever detent | Parking brake valve toggle (`sim/flight_controls/park_brake_valve_toggle`) |
| 669 | Middle lever detent | None (no carb heat on the fuel-injected engine) |
| 670 | Mixture lever detent | None: the boost pump is switched with the mouse in the cockpit |

T1 and T2 switch the whole master (both batteries and both alternators) in one press. The POH leaves the
alternators off during engine start; the step commands `custom/sr22/master_step_on` / `master_step_off` (one switch
per press) are still in the script for anyone who wants that flow on a button. The real SR22 has no PFD or
MFD switch: the PFD comes on with the battery (essential bus) and the MFD with the AVIONICS switch on T3/T4. The
built-in oxygen is switched with the mouse on the cockpit OXYGEN switch. The strobes are the SR22's anti-collision lights and the landing light is used for taxi. The
space bar toggles the parking brake valve in the **Cirrus SR22** keys profile. `sr22_switch_steps.lua` looks up the
boost pump switch of the Laminar `SR22.systems.lua` on first use, so script load order does not matter.

In the real SR22 the hat on the yoke is the 4-way trim switch: forward is nose-down pitch trim, aft nose-up, and left
and right move the roll trim. The SR22 profile copies that, and the diagonals do nothing since the real switch has four
positions. The native roll trim runs from stop to stop in 10 s (`acf/_ailn_trim_time 10`), which felt slow on the hat, so
`sr22_trim_speed.lua` holds the native command and adds as much again every frame: about 5 s from stop to stop, still
electric and still limited by the native stops (`FACTOR` at the top of the script sets the speed). The same script sets the
pitch trim to 5 s from stop to stop instead of 10 s. A1, A2, B1, B2, C1, C2, D and T5/T6 follow the DA62 profile, so both airplanes
share the same buttons. Go-around disconnects the autopilot here and leaves the flight director on. C1/C2 turn
the fuel selector to LEFT / RIGHT one notch at a time through the Laminar `laminar/sr22/fuel_sel_left` /
`fuel_sel_right` commands, so the cockpit selector moves (positions OFF, LEFT, RIGHT, OFF).

Start/Stop is the ignition key. The real key turns OFF → R → L → BOTH → START; on this yoke the first press selects
LEFT, the second RIGHT and the third BOTH, and holding the button in BOTH for half a second turns the key to START
until it is released, when it springs back to BOTH. Reset still sets the magnetos to BOTH. The boost pump is no longer
on the mixture lever detent: the POH uses BOOST for engine start, takeoff, landing and tank switching, so it is a
deliberate switch on the panel, operated with the mouse like the fuel selector.
Looking around moves to the keyboard: in the **Cirrus SR22** keys profile
the Up, Down, Left and Right arrows run `custom/sr22/view_hat_up` / `_down` / `_left` / `_right` from
`sr22_arrow_hat.lua`, which hold the X-Plane view hat while pressed and give the diagonal when two arrows are held
together (Up + Left = hat up-left). The arrows used to move the head (`sim/general/up`, `down`, `left`, `right`); with
Shift or Ctrl they still do, fast or slow.

**View:** `sr22_default_view.lua` puts the eye 1.6 cm above and 12.5 cm behind the model's eye point, so the PFD and the MFD
show down to their bottom edge. The field of view stays at the global 65°. The script also turns on the G-loaded camera
(`Shift+C` turns it off), and gives the old setting back to the other aircraft.

## Lancair Evolution profile

The Evolution profile has the C172SP yoke buttons and the SR22 yoke curves, but B1/B2 step the flaps (down / up), since
it has no flap lever. The three quadrant levers become **power** (black), **propeller** (blue, pulled fully back =
feather) and **condition** (red, fully back = cutoff), in the lever directions of the reference setup. The throttle
detent works as the beta gate: with the power lever pulled into the detent on the ground the propeller goes to beta
(ground fine pitch) for taxi and returns to normal when the lever comes out. Beta is locked out in flight. Function
(659) is the landing gear handle (toggle), the space bar toggles the parking brake valve, and pause moves to the `P`
key or to Reset.

Commands (`custom/evot/...`):

| Index | Control | Command |
|---|---|---|
| 660 | Start/Stop | Engine start, hold until ITT has peaked |
| 661 | Reset | Pause toggle |
| 662 / 663 | T1 / T2 | `master_step_on`: BAT 1 → BAT 2 → GEN → DC PWR / `master_step_off`: DC PWR → GEN → BAT 2 → BAT 1 |
| 664 / 665 | T3 / T4 | `start_step_on`: IGNITION → FUEL PUMP / `start_step_off`: IGNITION → FUEL PUMP |
| 666 / 667 | T5 / T6 | `lights_step_on`: strobe → nav → landing / `lights_step_off`: landing → nav → strobe |
| 668 | Throttle lever detent | `beta_hold` |
| 669 / 670 | Prop / condition detents | None (feather and cutoff are on the levers) |

From the N844X POH: batteries before start, ignition before fuel, fuel (condition to LOW IDLE) only at 13 % Ng, starter
released once ITT peaks, ignition off after the start (T4 once), then GEN and DC PWR (T1 twice). The alternator is a
backup that must never run with the generator, so no button turns it on. The model has no avionics switch (avionics
follow the bus), no beacon and no taxi light: the strobes announce the start and the landing light is used for taxi.
The nosewheel casters, so it steers with the toe brakes, as in the SR22.

## Beechcraft twins (King Air C90B, Baron 58)

Both profiles start from the Cessna 172SP one and keep its yoke curves, pedals (calibration, null zones and curves
untouched), hat, view dial and push-to-talk (E). The quadrant is in the order of the real one: black = power or
throttles, blue = propellers, red = condition or mixtures. Three levers stand for six, so each one moves both engines;
split a pair with the mouse for engine-out work.

| Index | Control | King Air C90B | Baron 58 |
|---|---|---|---|
| 649 | D | A/P, yaw damper and trim disconnect (`sim/autopilot/servos_yawd_trim_off_any`), the button on the modelled yoke | A/P disconnect (`sim/autopilot/servos_off_any`), as on the modelled yoke |
| 650 / 651 | A1 / A2 | Electric pitch trim, nose down / up, native rate (7 s stop to stop) | The same, 10 s stop to stop |
| 652 / 653 | B1 / B2 | Flaps down / up one notch: UP, APPROACH 15°, DOWN 43° | Flaps down / up one notch: UP, APPROACH, DOWN 30° |
| 654 | C1 | Control wheel steering (`sim/autopilot/control_wheel_steer`) | The same |
| 655 | C2 | `custom/be9l/ga_or_reverse`: go-around; in the beta gate on the ground, reverse while held | Go-around (`sim/autopilot/take_off_go_around`) |
| 659 | Function | Landing gear handle | Landing gear handle |
| 660 | Start/Stop | `ign_start_R_toggle`: right IGNITION & ENGINE START switch ON (latched) / OFF | `ignition_key_L`: left magneto/start switch |
| 661 | Reset | `ign_start_L_toggle`: the left one | `ignition_key_R`: right magneto/start switch |
| 662 / 663 | T1 / T2 | `master_step_on`: BAT → GEN R → GEN L / `master_step_off`: the reverse | `master_step_on`: BAT → ALT L → ALT R / `master_step_off`: the reverse |
| 664 / 665 | T3 / T4 | Avionics master on / off | Avionics master on / off |
| 666 / 667 | T5 / T6 | `lights_step_on`: beacon → nav → taxi → landing (L+R) → recognition → strobe / `lights_step_off`: the reverse | `lights_step_on`: beacon → nav → taxi → landing (L+R) → strobe / `lights_step_off`: the reverse |
| 668 | Black lever detent | `beta_hold`: both power levers over the idle gate into ground fine | None |
| 669 | Blue lever detent | `feather_hold`: both propellers feathered | `feather_hold`: both propellers feathered |
| 670 | Red lever detent | `fuel_cutoff_hold`: both condition levers in FUEL CUTOFF | `aux_pumps_toggle`: both aux fuel pumps on / off |

Pause is on the `P` key. The profiles are linked in **Settings → Joystick → profile** with each aircraft loaded.

The gates of the real quadrants are on the lever detents, so no lever feathers a propeller or cuts the fuel by just
reaching its stop:

- **Propellers:** the axis response curve ends at the low RPM stop and only the detent feathers. In the King Air the
  stop is 1800 RPM (curve floor 0.636; governing range 1800 to 2200 RPM). In the Baron it is 2000 RPM (floor 0.5625
  of the model's 1100 to 2700 RPM range): the Baron 55/58 maintenance manual (61-20-00) sets the quadrant detent there
  and the start of feathering at 1850 RPM. X-Plane feathers both models when the propeller lever goes below the
  governing range, and ignores writes to `prop_mode`, so the scripts move the lever.
- **Condition levers (King Air):** the curve runs from LOW IDLE at the stop (0.5) to HIGH IDLE fully forward (1.0).
  FUEL CUTOFF is the detent. Coming out of it goes to LOW IDLE, the move made at 12 % N1 minimum during the start.
- **Power levers (King Air):** the detent is ground fine for taxi. Holding C2 there pulls the levers on into reverse
  over 1.5 s, and releasing it goes back to ground fine. The quadrant has no travel left past the detent, hence the
  button. Both are locked out in flight.
- **Mixtures (Baron):** plain axis, idle cutoff fully back, as in the real airplane.

**King Air start:** right engine first. T1 (battery), red lever in the detent, Start/Stop ON, at 12 % N1 minimum
bring the red lever out of the detent, watch ITT, Start/Stop OFF at about 51 % N1, T1 for GEN R. For the left engine,
Reset ON, red lever into the detent and out again at 12 % N1 minimum, Reset OFF, T1 for GEN L. While a start switch is ON
the detent moves only that engine's condition lever, so the running engine keeps its fuel; with both switches OFF it
moves both, for the shutdown. The boost pumps are switched with the mouse in the cockpit
(`custom/be9l/boost_pumps_toggle` stays in the script). The yoke trim needs the ELEV TRIM switch on the pedestal ON,
which is OFF from cold and dark.

**Baron start:** the magneto/start switches turn OFF → R → L → BOTH, one notch per press; held in BOTH for half a second
the switch goes to START and springs back to BOTH on release. The POH primes with the aux pump on HIGH until the
pressure settles, then turns it off before cranking (red detent). The modelled quadrant is the 1984-and-later one (throttles, propellers, mixtures; gear handle left,
flaps right). Fuel selectors, cowl flaps, yaw damper and prop sync are switched with the mouse.

**Parking brake (both):** the space bar sets and releases it (`custom/be9l/park_brake_toggle` / `custom/b58/park_brake_toggle`).
The brake is a valve that traps the pressure of the toe brakes, and X-Plane models it: closing the valve alone, with
the feet off the pedals, holds nothing. One press therefore does the whole procedure (pedals pressed, valve closed)
and the next one opens the valve.

**Steering:** the nosewheel is linked to the pedals in both (`_gear_castors` off), so the pedal curves are the C172SP
ones.

**View:** `be9l_default_view.lua` and `b58_default_view.lua` are the C172SP default view script with their own
`EYE_RAISE_M`, 6 cm in the King Air (runway over the
panel, flight instruments still in view) and 8 cm in the Baron (the nose shows, as in the C172SP).

## Diamond DA62 profile (Aerobask)

For the payware [Aerobask DA62](https://www.aerobask.com) 12.2r1, installed as `X-Plane 12/Aircraft/Aerobask/Diamond DA62`.
It ships only a SASL plugin, so the scripts need xlua next to it: copy `init.lua` and `mac_x64/` from
`Aircraft/Laminar Research/Beechcraft Baron 58/plugins/xlua/` to `Diamond DA62/plugins/xlua/`, then the four script
folders to `plugins/xlua/scripts/`. No file of the aircraft changes. Link the profile in **Settings → Joystick →
profile** with the DA62 loaded.

The real airplane has one power lever per engine (FADEC, no propeller or mixture lever), so the quadrant has too:

| Index | Control | Command |
|---|---|---|
| Axis 102 | Left lever (black) | Left POWER lever (throttle 1) |
| Axis 103 | Middle lever (blue) | Right POWER lever (throttle 2) |
| Axis 104 | Right lever (red) | Landing gear lever: UP forward of half travel, DOWN behind it. No axis function: `da62_switch_steps.lua` reads the lever |
| 640 / 644 | Hat up / down | `custom/da62/hat_trim_down` / `hat_trim_up`: electric pitch trim, nose down / up, about 4 s stop to stop |
| 646 / 642 | Hat left / right | `custom/da62/hat_trim_left` / `hat_trim_right`: rudder trim (the trim on the centre console), about 7 s stop to stop |
| 648 | E | ATC push-to-talk |
| 649 | D | `custom/da62/ap_toggle`: autopilot on, in flight with the yaw damper; when it is on, AP DISC (autopilot and yaw damper off, electric trim interrupted while held). On the ground it engages only with the parking brake set |
| 650 / 651 | A1 / A2 | Control wheel steering / go-around (on the left power lever in the real airplane) |
| 652 / 653 | B1 / B2 | Flaps one position up / down: UP, T/O, LDG |
| 654 / 655 | C1 / C2 | `custom/da62/fuel_left_on` / `fuel_right_on`: left / right FUEL SELECTOR ON with its red lock closed |
| 659 | Function | `custom/da62/fuel_left_xfeed`: left FUEL SELECTOR CROSSFEED |
| 660 | Start/Stop | `custom/da62/start_both`: START LEFT and START RIGHT together, hold until both engines run (the checklist starts them one at a time) |
| 661 | Reset | `custom/da62/fuel_right_xfeed`: right FUEL SELECTOR CROSSFEED |
| 662 | T1 | `custom/da62/master_step_on`: ELECT. MASTER → ENGINE MASTER L → ENGINE MASTER R |
| 663 | T2 | `custom/da62/master_step_off`: ENGINE MASTER R → L → ELECT. MASTER, on the ground only |
| 664 | T3 | `custom/da62/avionics_step_on`: AVIONIC MASTER → both FUEL PUMPS (before take-off) |
| 665 | T4 | `custom/da62/avionics_step_off`: both FUEL PUMPS → AVIONIC MASTER (the master on the ground only) |
| 666 / 667 | T5 / T6 | `lights_step_on`: strobe → nav → taxi → landing / `lights_step_off`: the reverse |
| 656 / 657 / 658 | Mode dial | Left window / default view / right window |
| 668 / 669 | Black / blue lever detent | None |
| 670 | Red lever detent | `custom/da62/ecu_test_detent`: ECU TEST while held, only on the ground with the parking brake set |

Do not use `sim/autopilot/servos_yawd_trim_off_any` for AP DISC here: it leaves the electric trim switch off, and the DA62
cockpit has no switch to turn it back on, so the hat stops trimming. The script also turns that switch on at every flight start.

An ENGINE MASTER stops its engine and feathers the propeller, so T2 does nothing in flight; use the cockpit switch for an
engine-out exercise. The space bar toggles the parking brake (`aerobask/parkbrake_tog`). From cold and dark the FUEL
SELECTORS are OFF: press C1 and C2 to set each one to ON, or the engines only crank. The closed red lock then keeps a
selector from going back past CROSSFEED. OFF takes the mouse: open the lock, then pull the selector back. CROSSFEED is
for single engine operation; the checklist allows it on both engines only for the taxi test before take-off and asks for ON on
landing. PITOT HEAT takes the mouse.

The gear moves only when the red lever crosses half travel, so a lever left in any position does nothing when the flight
starts. On the ground UP is ignored: if the lever is already forward at take-off, pull it back and push it forward again.
X-Plane reads a lever only after its first movement. The `G` key still works the gear.

Only the hat trims at 1.5 times the normal rate (`HAT_TRIM_FACTOR`). The keyboard keeps the previous one, about 6 s from stop to
stop in pitch and 10 s in yaw.

As in the SR22 profile, looking around moves to the arrow keys (`da62_arrow_hat.lua`), and the hat diagonals do nothing. With
Shift or Ctrl the arrows still move the head.

The script also copies the registration of the livery to the flight ID of the transponder, which X-Plane leaves at the
default one.

| Axis | Null zone | Response curve |
|---|---|---|
| Roll (100) | 2 % | 0.15 → 0.06, 0.50 → 0.30, 0.85 → 0.72, 1 → 1 |
| Pitch (101) | 2 % | 0.15 → 0.04, 0.30 → 0.10, 0.50 → 0.22, 0.75 → 0.50, 1 → 1 |
| Power levers (102, 103) | none | Linear, flat over the first and last 3 % |
| Toe brakes (125, 126) | 5 % | The C172SP curve |
| Rudder (127) | 3 % | 0.15 → 0.06, 0.50 → 0.28, 0.85 → 0.74, 1 → 1 |

- **Yoke:** the C172SP curves, slightly softer around the centre. The control travel is close to the C172SP one (elevator
  27° up / 22° down, ailerons 25° / 15°), but the DA62 cruises much faster, and this yoke's spring does not get heavier with
  speed as the real stick does. The real airplane has the same aileron and rudder travel but less elevator, 18° up / 15° down
  ([EASA TCDS IM.A.629](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA_IM.A.629_DA62-issue-5.pdf)), so the pitch
  centre is the softest one.
- **Power levers:** the flat ends make idle and MAX exact and equal on both levers, whatever the potentiometers read.
- **Rudder:** softer around the centre, because the model steers the nosewheel up to 30° at low speed (10° in the C172SP).
  The stops still give the full 30° of rudder for an engine failure.

These values are a starting point chosen from the model's data, not yet tuned in flight.

**View:** `da62_default_view.lua` puts the eye 0.5 cm above, 6.5 cm behind and 11.5 cm to the right of the model's eye point, 4.5° down, with the 78°
field of view of the C172SP, so the landing gear lever shows. With 65° the seat back covers the bottom of the screen
before the lever appears. The script also turns on the G-loaded camera (`Shift+C` turns it off), and gives the old setting back
to the other aircraft.

### Related settings

- Cockpit view: one global setting for every aircraft in **Settings → Graphics → Monitor** (saved in
  `X-Plane Window Positions.prf`): default view (`W`) forward with the 3-D cockpit, lateral FOV 65°
  (`monitor/0/proj/FOVx_renopt`; vertical 39.43° derived), vertical rotation offset −4.5°
  (`monitor/0/proj/off_vrt_deg`) so the nose shows over the panel, lateral and roll offsets 0°. No aircraft
  script overrides the FOV. In the Evolution, `pilot_eye_up.lua` raises the
  eye by three `sim/general/up` steps (about 2 cm in all) once the flight starts and after every
  default view command (`W` and the centre of the mode dial), so the nose shows over the panel. Default view
  resets the head first, so the raise never adds up.
- C172SP and G1000 default view: `c172_default_view.lua` sets the eye 8 cm above the model's eye point, 4.5° down,
  at the same moments, close to the default view plus three real taps of the up arrow. `sim/general/up` moves the head for
  as long as it is held, so a command sent and released at once gives about 7 mm, against about 22 mm for a tap on
  the key. The script writes `sim/graphics/view/pilots_head_y` instead, so the height does not depend on the frame
  rate and never adds up. Change `EYE_RAISE_M` to tune it; X-Plane stops the head at about 9.2 cm. The
  script also widens the field of view to 78° (about 49° vertical at 16:9). X-Plane keeps one value for every aircraft,
  so the script gives the old one back when the aircraft is unloaded and when X-Plane quits by its own command. Quitting
  from outside, such as from the Dock, can leave 78° saved for the other aircraft.
- C172SP and G1000 start-up defaults: `cockpit_defaults.lua` puts the clock on local time and the outside air temperature
  in °C, and sets a 110 kg pilot, one second after the flight starts. The clock buttons and the weight and balance screen
  still change them in flight. The pilot is only replaced while the seat is empty or holds X-Plane's own 41.79 kg,
  so a weight you chose is kept. Change `PILOT_KG` to tune it. Local time is the time zone X-Plane uses where the aircraft is.
- The mode dial latches, so X-Plane holds its button down. With `sim/view/glance_left` / `glance_right` a held
  glance could pile up with the next one and swing the view to the back seat. `yoke_view_dial.lua` replaces them
  with three commands that act once per position and set the head to a fixed angle (80° left or right, 10° down
  toward the wing); the centre runs the default view. The base `X-Plane Joystick Settings.prf` keeps the glances
  for aircraft without the script.
- The rudder and the toe brakes are on the rudder pedals (`hardware/logitech-flight-rudder-pedals`), which these
  profiles include as a second device. The yoke no longer moves the rudder.
- The C172 checklist flow uses these controls: master on (T1), master off (T2), avionics on (T3), avionics off (T4), flaps lever.
- The C172SP profile follows the yoke of the G1000 airplane: push-to-talk on the left (E), A/P TRIM DISC on the
  right (D) and CWS on C1. The real airplane has GA on the panel, not the yoke; it sits on C2 here for convenience.
- Button E is the ATC push-to-talk: hold it to talk to X-Plane's ATC. For VATSIM, xPilot exposes its own
  push-to-talk command once installed; bind E to it instead.
