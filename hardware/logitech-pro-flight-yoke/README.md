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

## Install

1. **Quit X-Plane** (it overwrites preferences on exit).
2. Back up `Output/preferences/` (keep backups outside `control profiles/`, or they show up as profiles).
3. Copy the files above to their destinations.
4. Plug in the yoke. X-Plane matches devices by USB location (`_joy_location*`), which is anonymized in these files,
   so the yoke shows up as a new device: open **Settings → Joystick**, pick the yoke and load the profile
   **Cessna 172SP**, or remap using the tables below.
5. Link the profile to the C172 variants in **Settings → Joystick → profile** (the reference setup links
   *Cessna Skyhawk*, *Skyhawk (G1000)* and *Skyhawk (Floats)* to `Cessna 172SP`).
6. Start X-Plane and **calibrate** (Settings → Joystick → Calibrate): full travel on yoke and levers.

## Mapping (Cessna 172SP profile)

### Axes

| X-Plane axis | Physical | Function | Response curve |
|---|---|---|---|
| 100 | Yoke left/right | Roll | Catmull-Rom, softened center (0.5 → 0.32) |
| 101 | Yoke push/pull | Pitch | Catmull-Rom, softened center (0.5 → 0.28) |
| 102 | Left lever (black) | Throttle | Linear |
| 103 | Middle lever (blue) | **Flaps**, discretized to the 0/10/20/30° detents | Linear |
| 104 | Right lever (red) | Mixture | Linear |

Null zones are 0 (the yoke has no center slack); flap discretization is `_discretize_flap_axis 1`.

### Buttons

X-Plane button index = 648 + physical button number. The hat uses 640–647.

| Index | Control | Command |
|---|---|---|
| 640–647 | Hat (8-way) | View: hat switch (look around) |
| 648 | E (yoke) | Contact ATC |
| 649 | D (yoke, trigger) | Brakes, hold |
| 650 / 651 | Yoke buttons 2 / 3 | Pitch trim down / up |
| 652 / 653 | B1 / B2 | Landing lights on / off |
| 654 / 655 | C1 / C2 | Rudder left / right |
| 656 / 658 | Yoke buttons 8 / 10 | Glance left / right |
| 662 | T1 (rocker 1 up) | Battery toggle |
| 663 | T2 (rocker 1 down) | Alternator (generator 1) toggle |
| 664 | T3 (rocker 2 up) | Avionics toggle |
| 665 | T4 (rocker 2 down) | Beacon toggle |
| 666 | T5 (rocker 3 up) | Taxi light toggle |
| 667 | T6 (rocker 3 down) | Nav lights toggle |
| 668 | Throttle lever detent (pulled past idle) | Parking brake toggle |

Each rocker is **one button per direction**, not an up/down switch pair. Guides that treat T1–T6 as six
independent switches do not match this device.

Each direction toggles one function, so a single press switches it on or off. X-Plane binds one command per
button and has no native command that switches battery and alternator together, so they stay on T1 and T2.
Ground lights are split across T4–T6 plus B1/B2 (landing lights). These toggles live only in the
**Cessna 172SP** profile; the base `X-Plane Joystick Settings.prf` (other aircraft) keeps explicit on/off commands.

### Related settings

- Field of view: 80° (`monitor/0/proj/FOVx_renopt` in `X-Plane Window Positions.prf`, not included).
- The rudder has no axis (no pedals): C1/C2 drive it as buttons. Add pedals as another device if available.
- The C172 checklist flow uses these controls: battery (T1), alternator (T2), avionics (T3), flaps lever.
