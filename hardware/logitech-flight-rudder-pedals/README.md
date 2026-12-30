# Logitech Flight Rudder Pedals

Rudder and toe brakes for X-Plane 12 on macOS, used together with the yoke
(`hardware/logitech-pro-flight-yoke`). The pedals have no files of their own: their axes live in the same
joystick profiles as the yoke (Cessna 172SP, Cirrus SR22, Lancair Evolution, King Air C90B, Baron 58, Diamond DA62 and the base
`X-Plane Joystick Settings.prf`), as a second device.

## Device

| Field | Value |
|---|---|
| USB vendor / product | `06a3` / `0763` (`VID:1699PID:1891` in X-Plane) |
| Device slot in the reference files | 5 (axes 125–127) |
| `_joy_location5` | anonymized (`USB_06a3_0763_none_0000000_0001_0004`) |

X-Plane matches devices by USB location, so after copying the profiles the pedals may show up as a new device:
open **Settings → Joystick**, pick the pedals and check the axes below.

## Axes

| Axis | Pedal | X-Plane function | Null zone |
|---|---|---|---|
| 0 (125) | Left toe brake | Left toe brake | 5 % |
| 1 (126) | Right toe brake | Right toe brake | 5 % |
| 2 (127) | Rudder | Yaw | 3 % |

Response curves (input → output) depend on how the aircraft steers on the ground:

| Profile | Toe brakes (125, 126) | Rudder (127) |
|---|---|---|
| Cessna 172SP, King Air C90B, Baron 58, base `X-Plane Joystick Settings.prf` | 0.25 → 0.05, 0.50 → 0.18, 0.75 → 0.45, 1 → 1 | 0.15 → 0.08, 0.50 → 0.35, 0.85 → 0.80, 1 → 1 |
| Cirrus SR22 | 0.10 → 0, 0.30 → 0.04, 0.50 → 0.16, 0.70 → 0.36, 1 → 0.80 | 0.15 → 0.13, 0.50 → 0.55, 0.85 → 0.90, 1 → 1 |
| Lancair Evolution | 0.10 → 0, 0.30 → 0.10, 0.55 → 0.33, 0.80 → 0.65, 1 → 1 | the same as the C172SP |
| Diamond DA62 | the same as the C172SP | 0.15 → 0.06, 0.50 → 0.28, 0.85 → 0.74, 1 → 1 |

Curves are Catmull-Rom (`axis_response_curve*`), no axis is reversed.

- **Rudder (C172SP, King Air, Baron):** softer around the centre than the yoke roll (0.50 → 0.42), so small corrections on the runway and
  in coordinated turns don't overshoot, while the ends still reach full deflection for crosswind and engine-out
  work. The 3 % null zone only hides sensor jitter.
- **Toe brakes (C172SP, King Air, Baron):** a 5 % dead zone at the start of travel so a resting foot does not drag the brakes, and a
  strongly progressive curve: the first quarter of travel gives only 5 % braking and half travel 18 %, so taxi
  corrections and differential braking stay gentle, while the last quarter rises from 45 % to full braking with
  the pedal pressed to the stop.

## Castering nosewheel aircraft (SR22, Lancair Evolution)

The C172SP steers its nosewheel through the rudder pedals: the wheel is linked up to 10° each way and castors up to
45° when differential braking pushes it further. Its rudder curve is soft around the centre because the pedals move
the nosewheel directly, and its brake curve is soft because the brakes are mostly there to stop, not to steer.

The SR22 and the Evolution have a free-castering nosewheel (`_gear_castors 1` in the `.acf`, no linked steering), so
the pedals never move the wheel. Per the Cirrus POH they steer with the rudder, which works through the prop wash and
grows more effective as speed builds, plus light differential braking. Differential braking is for slow taxi and
tight turns only: the takeoff roll and the landing rollout are steered with the rudder alone, feet off the brakes.
Their profiles change only the toe brake curves:

- **Toe brakes, SR22:** the SR22 brake coefficient is 1.0 against 0.8 in the C172SP, so the same pedal travel brakes
  25 % harder and a more linear curve made the nose dip on every taxi turn. The first 10 % of travel stays flat so a
  resting foot never drags a brake on the takeoff roll. Past it the curve rises progressively, close to the square of
  the travel (4 % braking at 30 %, 16 % at 50 %, 36 % at 70 %), so slow taxi turns can be dosed, with no step at the
  end (a curve that stayed soft until 85 % and then jumped to full braking made the foot go deep and lock a wheel). It
  tops out at 80 %, which with the 1.0 coefficient gives the same maximum braking as the C172SP at 0.8.
- **Toe brakes, Evolution:** the first 10 % of travel gives no braking, so a resting foot never drags a brake, and
  past that a more linear curve than the C172SP one (0.55 → 0.33) for taxi steering in the heavier airplane.
- **Rudder:** the Evolution keeps the C172SP curve, soft around the centre. The SR22 rudder moves only ±15° (±20° in
  the C172SP) and its castering nosewheel adds no steering, so with the C172SP curve the rudder had almost no effect
  early in the takeoff roll. Its curve gives more authority at mid travel (0.50 → 0.55), closer to the C172SP feel at speed, and still reaches full
  deflection at the stop.

X-Plane's automatic toe braking for steering (`_brake_to_steer_power` in the `.acf`) is used only when no toe-brake
axes exist, so it is ignored with these pedals and the `.acf` files stay unchanged.

## Tension

The pedals have a tension dial that sets how hard they are to push and how strongly they centre. It changes only
the feel, not the calibration. A medium-to-firm setting is closest to a light single (C172, SR22): the rudder
should need a deliberate push and return to centre on its own. Recalibrate after changing it only if the centre
drifts.

## Calibration

With X-Plane open, in **Settings → Joystick → Calibrate**: move the rudder fully left and right a few times, press
each toe brake to the stop, then release everything so the rudder rests at centre and the brakes at zero.

## Yoke changes

The yoke no longer steers: `yoke_ground_steering.lua` is removed from every aircraft and C1/C2 swap the COM1 and NAV1
frequencies. Ground steering comes from the rudder (nosewheel in the C172, King Air and Baron) and the
toe brakes (castering nosewheel in the SR22 and Evolution).
