# Logitech Flight Rudder Pedals

Rudder and toe brakes for X-Plane 12 on macOS, used together with the yoke
(`hardware/logitech-pro-flight-yoke`). The pedals have no files of their own: their axes live in the same
joystick profiles as the yoke (Cessna 172SP, Cirrus SR22, Lancair Evolution, King Air C90B and the base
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

| Axis | Pedal | X-Plane function | Null zone | Response curve (input → output) |
|---|---|---|---|---|
| 0 (125) | Left toe brake | Left toe brake | 5 % | 0.25 → 0.05, 0.50 → 0.18, 0.75 → 0.45, 1 → 1 |
| 1 (126) | Right toe brake | Right toe brake | 5 % | the same |
| 2 (127) | Rudder | Yaw | 3 % | 0.15 → 0.08, 0.50 → 0.35, 0.85 → 0.80, 1 → 1 |

Curves are Catmull-Rom (`axis_response_curve*`), no axis is reversed.

- **Rudder:** softer around the centre than the yoke roll (0.50 → 0.42), so small corrections on the runway and
  in coordinated turns don't overshoot, while the ends still reach full deflection for crosswind and engine-out
  work. The 3 % null zone only hides sensor jitter.
- **Toe brakes:** a 5 % dead zone at the start of travel so a resting foot does not drag the brakes, and a
  strongly progressive curve: the first quarter of travel gives only 5 % braking and half travel 18 %, so taxi
  corrections and differential braking stay gentle, while the last quarter rises from 45 % to full braking with
  the pedal pressed to the stop.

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
frequencies. Ground steering comes from the rudder (nosewheel in the C172 and King Air) and the
toe brakes (castering nosewheel in the SR22 and Evolution).
