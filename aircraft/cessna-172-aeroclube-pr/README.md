# Cessna 172 Aeroclube do Paraná liveries (PR-JSS and PR-BBE)

Two liveries for the Laminar Research Cessna 172 SP that ships with X-Plane 12, after the training aircraft of the
Aeroclube do Paraná, plus an [analog panel](#analog-panel) with simple COM/NAV radios instead of the Garmin 530 and 430, and no autopilot. They are variations of the
stock aircraft, not copies of it: pick **Cessna Skyhawk (Analog)** in the aircraft picker and choose the livery. The
liveries also work on the stock variants (steam gauges, G1000 and seaplane). Flight model, systems and yoke scripts are
the stock ones everywhere.

| Livery | Tail | Scheme |
| --- | --- | --- |
| **Aeroclube PR-JSS** | PR-JSS | white, blue and yellow, club eagle across a yellow fin |
| **Aeroclube PR-BBE** | PR-BBE | two greens and white, club name along the fin |

This folder holds **no aircraft files and no textures**: only the scripts that build everything from files already on
your disk, plus this documentation. See [Copyright and license](#copyright-and-license) below.

## Color schemes

The colors are the paint itself, estimated from photos: sunlit and shaded areas of the same color were compared, so
they are close matches and not the club's paint codes.

### PR-JSS

| Color | Hex | Where |
|---|---|---|
| White | `#FAFAFA` | fuselage, wings, stabilizer |
| Yellow | `#FAB812` | spinner, top of the cowling, dorsal fin, fin and rudder, wing tip panel, line on the wheel fairings |
| Blue | `#14347C` | chin, eagle and feathers, band from the belly to the fin, front of the wing tips and wheel fairings |
| Gold | `#DE9A16` | registration, `INSTRUÇÃO` |
| Black | `#161416` | club eagle, `AEROCLUBE DO PARANÁ` (outlined in white) and `Cessna` on the tail, `cessna` on the wing tips |

### PR-BBE

| Color | Hex | Where |
|---|---|---|
| White | `#FAFAFA` | cabin, eagle panel, feathers, band, wings, all lettering |
| Green | `#008E32` | chin, doors, rear deck, eagle outline, top of the wheel fairings |
| Dark green | `#093623` | spinner, top of the cowling, aft fuselage, fin and rudder, wing tips, bottom of the wheel fairings |
| Yellow | `#E2BE1E` | small warning placard ahead of the registration |

Both share one design: an outlined eagle head on the cowling, facing forward on both sides, whose feathers run back
over the door, and a band that rises from the belly to the fin. On PR-JSS the feathers are blue on white; on PR-BBE
they are white on green.

## Analog panel

A livery can only replace textures, so the panel is a fourth variant of the aircraft, **Cessna Skyhawk (Analog)**, in
the same folder. `analog_panel.py` derives it from the steam-gauge variant: the Garmin 530 and 430 and the S-TEC
autopilot are gone, screens and click areas included. Every livery in the folder works on it, and the stock variants stay as they are.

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
  It is only decoration. The compass goes up with it, and the bobblehead, when shown, stands to the right of it.
- **Glass:** the panes of the moved instruments follow them, and those of the removed units are gone.
- **Horizon:** the stock one shows Santa's sleigh on December 24 and 25; this variant leaves it out.
- **Blanking plates:** two black plates with screws close the free space between the ADF receiver and the transponder.
- **Autopilot:** the variant is set up as an aircraft without one, so joystick buttons should not engage it either. The
  heading bug stays, as a reminder on the directional gyro. The disconnect button on the yoke is still there but does
  nothing.
- **Moving things:** `RADIOS`, `TRANSPONDER`, `PLATES`, `GAUGES`, `ADF_RECEIVER` and `HOBBS` in `analog_panel.py` hold the
  positions and offsets, in meters.
- **Joystick profile:** X-Plane ties profiles to the aircraft name. Pick the profile of the Cessna 172SP once for this
  variant in **Settings > Joystick**.

## Build

Requirements: X-Plane 12 with the Laminar Cessna 172 SP and Piper PA-18, Python 3 with Pillow, numpy and scipy, and Blender for the
picker icons.

```bash
python3 -m pip install pillow numpy scipy
XPLANE_ROOT="$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12" ./install.sh   # both liveries
./install.sh pr-bbe                                                                              # one: pr-jss or pr-bbe
```

For each livery `install.sh`:

1. creates `liveries/Aeroclube <tail>` in the stock Cessna 172 SP folder;
2. runs `paint_livery.py`, which writes `objects/fuselage.png` (4096 px), and `objects/wings.png` for the wing
   tips and lamps, and `objects/glass_out.png` with its normal map for the windows; `broken.dds` is copied from the stock
   `full_white` livery;
3. runs `analog_panel.py`, once for both liveries, for the analog variant;
4. runs `blender_render.py --icons` for the picker icons of every variant, in the stock style. `BLENDER`
   overrides the Blender path; without Blender the liveries show the aircraft's own icon.

Running it again repaints from the stock livery; it never paints on top of its own output. Outside the
two livery folders it only adds the files of the analog variant (`Cessna_172SP_analog*`, `fmod/Cessna_172SP_analog.snd`,
`objects/cockpit_panel_analog*`, `objects/glass_inn_analog.obj` and `objects/instruments/analog_panel/`) and changes no stock file. Run it again after an X-Plane update, so the
analog variant follows the stock aircraft.

A livery only changes the paint: ATC keeps using the call sign set for the aircraft in X-Plane (**Customize** in the
aircraft picker). Set it to `PR-JSS` or `PR-BBE` there if you want them to match.

## How the painting works

The stock `full_white` livery holds only shading, rivets, panel lines and grime, so the new paint is multiplied into it
and all of that stays visible. Tires, vents and placards keep their stock look.

- `shapes.py`: drawing helpers. A canvas is a side view of one side of the aircraft, in meters (`z` aft and `y` up, as
  in the OBJ files); the right side is mirrored but its text still reads left to right.
- `schemes.py`: the two schemes. Colors, curves, positions and lettering are the constants of the `JSS` and `BBE`
  classes: edit them and run the script again to nudge anything.
- `spinner_finish.py`: matte paint on the propeller spinner, which the stock normal map makes polished metal. Each club
  livery gets its own `objects/fuselage_NRM.png`. `GLOSS` and `METALNESS` tune it. The stock liveries keep the metal
  spinner.
- `chrome_spinner.py`: optional, and not part of `install.sh`. See below.
- `glass.py`: windows and lamps, the same on both liveries. The panes lose most of the stock gray haze and scratches and
  reflect a little more; the beacon, navigation, landing, taxi and strobe lenses get deeper color and contrast. `CLEAR`,
  `REFLECTANCE` and `SCRATCHES` tune the panes. Light output and night textures stay as in the stock aircraft.
- `paint_livery.py`: finds the 3D point of every texel with `obj8.py` (shared with
  [`../cirrus-sr22-flyuni`](../cirrus-sr22-flyuni/README.md)) and takes its color from the side view.

## Chrome spinner on `old_style`

The spinner of the stock `old_style` livery is red metal. `chrome_spinner.py` makes it silver chrome, by copying the
light gray spinner of `full_white` into its texture. Unlike everything else here, it changes a stock file, so keep a copy
of the original outside the aircraft folder, and run it with X-Plane closed:

```bash
XP="$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12"
python3 chrome_spinner.py "$XP/Aircraft/Laminar Research/Cessna 172 SP" --backup "$HOME/old_style-fuselage.dds"
```

An X-Plane update, or **Verify integrity of files** in Steam, brings the red spinner back. Run the script again if so.

## Differences from the real aircraft

- The photos show Cessna 150/152s. Every shape was fitted to the longer 172 through common landmarks (spinner,
  windshield, door, strut, tail), so proportions differ slightly, and the badge on the door reads `CESSNA 172`.
- The photos show one side of each aircraft: the left of PR-JSS and the right of PR-BBE. The other side is mirrored.
- The eagle on the fin of PR-JSS was traced from a photo of the tail. The gap in its feathers follows the hinge line of
  the 172 rudder.
- The `Cessna` title on the rudder of PR-JSS is an approximation in a system font.

## Review in Blender

```bash
blender -b --factory-startup --python blender_render.py -- \
  "$XPLANE_ROOT/Aircraft/Laminar Research/Cessna 172 SP" "Aeroclube PR-JSS" --review /tmp/c172-review
```

It renders both sides, the three-quarter views, top, belly and close-ups of the cowling, tail, wing tips, windows and lamps. Add
`--only left,tail_left` to render some of them. On macOS, `blender` is
`/Applications/Blender.app/Contents/MacOS/Blender`.

## Copyright and license

- **Scripts and documentation in this folder:** © the PP-A contributors, licensed [CC BY-NC-SA 4.0](LICENSE.md). You
  may share and adapt them with credit, under the same license, and **never for commercial purposes**.
- **The aircraft** (model, textures, liveries, flight model, sounds, manuals) is © Laminar Research and is not
  included. A livery built with these scripts is a derivative of the Laminar textures: keep it for personal use and do
  not redistribute it.
- **Aeroclube do Paraná name, logo and paint schemes** belong to their owner. The logo is read from
  `resources/branding/` under the terms described there. The liveries are a non-commercial tribute for flight-simulator
  use, with no affiliation with or endorsement by the club.
- **Cessna and Skyhawk** are marks of Textron Aviation; the titles are drawn with generic lettering.
- **Registrations PR-JSS and PR-BBE** are used only to match the real aircraft the schemes are based on.

Simulation use only: nothing here is valid for real flight operations.
