# Cessna 152 of the Aeroclube do Paraná (PP-PHM and PR-ACP)

A Cessna 152 for X-Plane 12, built by script on your machine from the Cessna 172 SP and the Piper PA-18 that ship with
the simulator. It is an aircraft of its own, listed as **Cessna (C152)**, ICAO `C152`, with an analog panel without GPS
or autopilot and the liveries of the club's training aircraft. The model in 3D is still the 172's.

| Livery | Tail | Scheme |
| --- | --- | --- |
| **Aeroclube PP-PHM** | PP-PHM | white, green and orange, club eagle across a green fin |
| **Aeroclube PR-ACP** | PR-ACP | white, dark green and olive |

This folder holds **no aircraft files and no textures**: only scripts and documentation. See
[Copyright and license](#copyright-and-license).

## Build

Requirements: X-Plane 12 with the Laminar Cessna 172 SP and Piper PA-18, Python 3 with Pillow, numpy and scipy, and
Blender for the picker icons of the liveries.

```bash
python3 -m pip install pillow numpy scipy
XPLANE_ROOT="$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12" ./install.sh
```

The aircraft goes to `$XPLANE_ROOT/Aircraft/Cessna 152 Aeroclube` (`C152_DIR` overrides the folder, `BLENDER` the path
of Blender). `install.sh`:

1. copies the stock 172 folder (on APFS the files are clones that take no extra space) and drops the G1000 and seaplane
   variants, the manuals and the stock liveries;
2. paints the liveries with `paint_livery.py` of [`../cessna-172-aeroclube-pr`](../cessna-172-aeroclube-pr/README.md),
   with `CESSNA 152` on the doors;
3. copies the yoke scripts from [`hardware/logitech-pro-flight-yoke`](../../hardware/logitech-pro-flight-yoke/README.md);
4. builds the panel with `analog_panel.py`, names the files `Cessna_152*` and adapts the cockpit with `cockpit.py`
   (carburetor heat knob, no fuel pump, fuel valve placard, gauge markings);
5. renders the livery icons with `blender_render.py`;
6. applies the flight model with `flight_model.py`.

Every run starts again from the stock files and replaces the previous build, which it recognizes by the marker file
`.cessna-152-aeroclube-pr`; it never replaces a folder without it. Liveries or files added to the built folder by hand
are lost. The settings X-Plane saved for the aircraft (`Cessna_152_prefs.txt`) are kept. The stock aircraft are only read.
Run it again after an X-Plane update.

The list of liveries is the `LIVERIES` line of `install.sh` (or `C152_LIVERIES`): keys of `schemes.py` in this folder,
or `pr-jss` and `pr-bbe` of the 172 folder. The first one gives the default tail number. ATC uses the call sign set for
the aircraft in X-Plane (**Customize** in the aircraft picker).

The liveries are the only paint meant for use: without one selected, X-Plane shows the stock Skyhawk paint.

## Analog panel

`analog_panel.py` derives the panel from the steam-gauge 172: the Garmin 530 and 430 and the S-TEC autopilot are gone,
screens and click areas included.

- **COM and NAV radios:** two radios of the stock Piper PA-18 take the slot of the 530, COM 1/NAV 1 above COM 2/NAV 2,
  each with active and standby frequencies, flip-flop buttons, tuning knobs and on/off switches. They are copied from
  the PA-18 on your disk, so that aircraft must be installed.
- **Transponder:** the older unit of the PA-18, with a knob for each digit of the code, replaces the digital one. Its
  mode knob goes through off, standby, on, altitude and test.
- **Layout:** the instruments follow a Cessna 152. The tachometer and the ADF indicator sit at the top of the right side,
  with the hour meter below them. The ADF receiver is in the radio stack, below the two radios, and the transponder is
  at the bottom of it. Knobs and buttons moved along. The six flight instruments and the two VOR indicators already
  matched and stay in place, and so do the digital clock and the engine and fuel gauges at the left.
- **Breakers:** the avionics breaker panel of the lower left is repeated at the lower right. Like the stock one, it is
  only decoration. The seat lock warning is repeated above it, for the right seat.
- **Panel sheet:** `panel_sheet.py` moves the piece of the sheet that holds the two gauges, copies the breaker panel and
  the warning, and covers the places left behind. The pieces are flush with the sheet, and copies of the three panel
  textures, made on your disk, blend their paint with the shade around them. The results are
  `objects/cockpit_panel_analog*`.
- **Paint:** `panel_paint.py` turns the gray sheet cream, with a fine grain, and the lettering on it dark. The shading of
  the stock texture stays. `CREAM`, `GRAIN` and `BUMP` set the color and the texture.
- **Raised center:** `glareshield.py` models the bulge of the Cessna 152 on top of the glareshield, with a CESSNA plate.
  Each livery shows its registration there and on the small plate above the airspeed indicator (`cockpit.py`).
  It is only decoration. The compass goes up with it, and the bobblehead, when shown, stands to the right of it.
- **Glass:** the panes of the moved instruments follow them, and those of the removed units are gone.
- **Horizon:** the stock one shows Santa's sleigh on December 24 and 25; this panel leaves it out.
- **Blanking plates:** two black plates with screws close the free space between the ADF receiver and the transponder.
- **Autopilot:** the aircraft is set up as an aircraft without one, so joystick buttons should not engage it either. The
  heading bug stays, as a reminder on the directional gyro. The disconnect button on the yoke is still there but does
  nothing.
- **Moving things:** `RADIOS`, `TRANSPONDER`, `PLATES`, `GAUGES`, `ADF_RECEIVER` and `HOBBS` in `analog_panel.py` hold the
  positions and offsets, in meters.

## Joystick profile

The aircraft uses the **Cessna 152** profile of
[`hardware/logitech-pro-flight-yoke`](../../hardware/logitech-pro-flight-yoke/README.md#cessna-152-profile). X-Plane
links profiles by aircraft name, so link it once with the aircraft loaded. The build installs the yoke scripts that
provide its commands. T3/T4 switch the BUS 1 avionics only; turn BUS 2 on in the cockpit for COM 2/NAV 2.

## Flight model

`flight_model.py` turns the numbers of the copied `.acf` into those of a 152 and replaces the fuel selector and airspeed
scripts with those of `scripts/`. Its constants name their sources: POH, type certificate, three-view, estimate or
flight test.

Measured by an automatic pilot in X-Plane 12.4.4, ISA, no wind, 1,670 lb, against the POH (D1170-13). The static rpm
range is the one of the type certificate:

| | POH | Simulator |
|---|---|---|
| Static rpm | 2280-2380 | 2390 |
| Takeoff, ground roll / over 50 ft | 725 / 1340 ft | 875 / 1487 ft |
| Climb at sea level / 4000 / 8000 ft | 715 / 550 / 380 ft/min | 642 / 577 / 435 ft/min |
| Cruise at 4000 ft, 2450 rpm | 103 KTAS, 75 %, 6.1 gal/h | 106 KTAS, 78 %, 6.4 gal/h |
| Cruise at 8000 ft, 2550 rpm | 107 KTAS, 75 %, 6.1 gal/h | 110 KTAS, 78 %, 6.1 gal/h |
| Glide ratio at 60 KIAS | 9.4 | 10.6 (engine idling) |
| Landing, ground roll / over 50 ft | 475 / 1200 ft | 346 / 1095 ft |
| Stall, flaps 0 / 10 / 30, forward CG | 40 / 40 / 35 KIAS | 37 / 37 / 37 KIAS |
| Stall, flaps 0 / 10 / 30, aft CG | 36 / 36 / 31 KIAS | 37 / 37 / 36 KIAS |

The takeoff roll is the largest difference: about 20 % too long. In the forward CG stalls the simulator held the CG
1 in behind the limit. Spins were not flown.

- Fuel knob up is on and down is off; the red knob works the same valve. There is no fuel pump.
- CG values read 8.2 in larger than in the POH, because the wheels of the 3D model stay where they are.
- There is no primer control in the cockpit.

## Known differences

- The 3D model, sounds and cockpit are those of the 172, with its proportions, four seats and control layout.
- Two placards are still the 172's: `AVOID SLIPS WITH FLAPS EXTENDED` and the baggage placard in the rear.

## Copyright and license

- **Scripts and documentation in this folder:** © the PP-A contributors, licensed [CC BY-NC-SA 4.0](LICENSE.md), and
  **never for commercial purposes**.
- **The aircraft** (model, textures, flight model, sounds, scripts) is © Laminar Research and is not included. What these
  scripts build is a derivative of it: keep it for personal use and do not redistribute it.
- **Aeroclube do Paraná name, logo and paint schemes** belong to their owner. The liveries are a non-commercial tribute,
  with no affiliation with or endorsement by the club.
- **Cessna and Skyhawk** are marks of Textron Aviation.
- **Registrations** are used only to match the real aircraft the schemes are based on.

Simulation use only: nothing here is valid for real flight operations.
