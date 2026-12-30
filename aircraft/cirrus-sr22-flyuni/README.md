# Cirrus SR22 liveries (PR-LIB, PR-CPD, PP-CPM and PR-BMD)

Four liveries for the Laminar Research Cirrus SR22 that ships with X-Plane 12: two in the FlyUni style, plus PP-CPM
and PR-BMD, with no FlyUni branding. They are variations of the stock aircraft, not copies of it: pick **Cirrus SR-22**
in the aircraft picker and choose the livery. The stock liveries are next to them, unless
[`gray_only.sh`](#one-gray-stock-paint) moved them out.

| Livery | Tail | Scheme | Painter |
| --- | --- | --- | --- |
| **FlyUni PR-LIB** | PR-LIB | satin silver, red window outline, `TRANSPORTE PÚBLICO`, Cirrus tail stripe | `paint_livery.py` |
| **FlyUni PR-CPD** | PR-CPD | white, dark belt line and swoosh, small Brazilian flag on the fin | `paint_pr_cpd.py` |
| **PP-CPM** | PP-CPM | white and metallic light blue, gray band, thin black lines, small Brazilian flag | `paint_pp_cpm.py` |
| **PR-BMD** | PR-BMD | metallic green over metallic silver, black belt line and arrow | `paint_pr_bmd.py` |

Being liveries of the stock SR22, all four keep everything tied to it: flight model, systems, the **Cirrus SR22** joystick
profile (yoke buttons, castering nosewheel, rudder and toe-brake curves, see
`hardware/logitech-flight-rudder-pedals/README.md`) and the yoke xlua scripts from `hardware/logitech-pro-flight-yoke`.

The tables below describe PR-LIB; [PR-CPD](#pr-cpd-white), [PP-CPM](#pp-cpm-white-and-light-blue) and
[PR-BMD](#pr-bmd-green-and-silver) list what differs.

This folder holds **no aircraft files and no artwork**: only the scripts that paint the liveries from files already on
your disk, plus this documentation. See [Copyright and license](#copyright-and-license) below.

## What it changes

| Item | Value |
|---|---|
| Folder | `$XPLANE_ROOT/Aircraft/Laminar Research/Cirrus SR22/liveries/FlyUni PR-LIB` |
| Registration | `PR-LIB`, painted, and in the livery's `tailnum.txt` for ATC |
| Base paint | the stock **Rhodium Sterling** livery, its silver lightened by 50 % (`BODY_LIGHTEN`, 25 % and then 20 % more): satin metallic finish, original Cirrus stripe kept |
| Front side windows | red outline, both doors |
| Under the rear side windows | `TRANSPORTE PÚBLICO`, both sides |
| Just ahead of the doors | `CIRRUS` badge over the FlyUni wordmark, **without** the "Unindo distâncias" tagline, both sides |
| Tail stripe | Cirrus wide navy band over a thin carbon-gray line (50 % black) that runs 8 mm under it, rising from the registration to the rudder, both sides; replaces the stock thin line aft of the registration |
| Wavy Cirrus line | thin gray wavy line under the main stripe, ahead of the wing and under the registration, both sides |
| Aft fuselage | `PR-LIB` in navy, replacing the stock registration; the `RHODIUM` fin title is painted over |
| Picker icon | stock-style render of the livery, in the livery folder |

## Build

Requirements: X-Plane 12 with the Laminar Cirrus SR22, Python 3 with Pillow and numpy, Blender for the picker icons,
and, for the FlyUni liveries, the FlyUni logo as a PNG with transparency (white "FLY", red "uni"). The logo is not
distributed here: use a copy you are allowed to use. PP-CPM and PR-BMD need no logo.

```bash
python3 -m pip install pillow numpy
XPLANE_ROOT="$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12" \
  ./install.sh /path/to/flyuni-logo.png             # all four liveries
./install.sh /path/to/flyuni-logo.png pr-cpd        # one of them: pr-lib, pr-cpd, pp-cpm or pr-bmd
./install.sh pp-cpm                                 # PP-CPM alone, without the logo
./install.sh pr-bmd                                 # PR-BMD alone, without the logo
```

For each livery `install.sh`:

1. creates `liveries/FlyUni <tail>` (`liveries/PP-CPM` and `liveries/PR-BMD` for the other two) in the
   stock SR22 folder;
2. runs the painter, which writes `objects/ext.png`, `ext_NML.png` and `int1.png` (X-Plane only looks in the livery
   and the aircraft folders, so all three must be there). The FlyUni painters reuse the last two from the base livery;
   on APFS they are clones that take no extra disk space;
3. writes `tailnum.txt` with the registration;
4. runs `blender_icon.py` for the picker icons in the stock style (front three-quarter view, transparent background,
   mirror reflection). `BLENDER` overrides the Blender path; without Blender the livery shows the aircraft's own icon.
   For PP-CPM and PR-BMD it passes `--materials`, which takes metalness and gloss from the livery's
   `ext_NML.png`.

The painters look for the base livery in the aircraft's `liveries` folder first, then in the reserve (`SR22_RESERVE`,
default `~/X-Plane 12 Reserva/Cirrus SR22`, under `liveries/`), so they also work after `gray_only.sh`.

Running it again repaints from the stock liveries; it never paints on top of its own output. It touches nothing outside
the livery folders it builds. If an X-Plane update ever removes them, run it again.

## One gray stock paint

Optional. `gray_only.sh` leaves a single stock paint on the SR22, the all-gray **Rhodium Sterling**, next to the liveries
built here. Quit X-Plane first.

```bash
./gray_only.sh             # apply
./gray_only.sh --restore   # put the stock default paint and the five stock liveries back
```

It copies Rhodium Sterling (textures and picker icons) over the default paint and moves the five stock liveries
(Carbon CorsoWhite, Carbon FrostWhite, Carbon ZanzibarWhite, Platinum BajaWhite, Rhodium Sterling) to the reserve. The
replaced default files are kept in `default/` there. It honors `XPLANE_ROOT` and `SR22_RESERVE`, verifies every copy,
touches no other livery and does nothing when run twice. `--restore` never overwrites a newer stock file: in that case
the older copy stays in the reserve.

An X-Plane update, by the Laminar updater or by Steam (including "Verify integrity of game files"), can bring the stock
paints back: run the script again.

## PR-CPD (white)

`./install.sh <logo> pr-cpd` builds the **FlyUni PR-CPD** livery the same way (`tailnum.txt`, icons) and paints it
with `paint_pr_cpd.py`:

| Item | Value |
| --- | --- |
| Base livery | `Platinum BajaWhite`, whose dark belt line and swoosh around the registration match the real aircraft |
| Body | the teal paint turned white, keeping its shading and grime; the dark lines and window frames stay |
| Removed | stock registration and the `PLATINUM` fin title |
| Wordmark | FlyUni (no tagline, no `CIRRUS`) on the cowling below the windshield, ahead of the oil door, both sides |
| Registration | `PR-CPD` inside the swoosh, both sides |
| Flag | small Brazilian flag (10 cm, 20:14) on the fixed fin cap above the rudder, both sides |

Positions are the constants at the top of `paint_pr_cpd.py`; it reuses the projection and helpers of `paint_livery.py`.

## PP-CPM (white and light blue)

`./install.sh pp-cpm` builds the **PP-CPM** livery the same way (`tailnum.txt`, icons) and paints it with
`paint_pp_cpm.py`. It carries no FlyUni branding and needs no logo. The positions were traced from photos of the real
aircraft; the photos are not included.

| Item | Value |
| --- | --- |
| Base liveries | the stock `Rhodium Sterling` for the shading, `Platinum BajaWhite` for the normal map and the cabin; `Carbon CorsoWhite` only to tell the stock stripes from the shadows |
| Body | opaque white |
| Light blue | metallic, on the aft fuselage, fin, rudder, lower cowling and nose gear |
| Trim | gray band and thin black lines |
| Registration | gray `PP-CPM`, darker toward the bottom |
| Lettering | `SR22 GRAND` on the fin, `CIRRUS AIRCRAFT` on the cowling |
| Flag | small Brazilian flag |

## PR-BMD (green and silver)

`./install.sh pr-bmd` builds the **PR-BMD** livery the same way (`tailnum.txt`, icons) and paints it with
`paint_pr_bmd.py`, which reuses the shading and canvas code of `paint_pp_cpm.py`. It carries no FlyUni branding and
needs no logo. The positions were traced from photos of the real aircraft; the photos are not included.

| Item | Value |
| --- | --- |
| Base liveries | the same three stock liveries as PP-CPM |
| Metallic green | upper cowling, cabin, aft fuselage, fin, rudder and spinner |
| Metallic silver | lower fuselage, wings, tailplane and gear |
| Trim | black belt line with thin companion lines, black arrow (chevron) on the aft fuselage |
| Registration | silver-gray `PR-BMD` with a black drop shadow |
| Lettering | `PLATINUM` on the fin, small `22 GTS` badge behind the rear window |
| Fin | dark strip on the leading edge |
| Wheel fairings | silver with a green tail |

## How the painting works

`obj8.py` reads `objects/SR22_exterior.obj` (vertices, indices and the parked pose of every animation) and rasterizes
each triangle in texture space, so every texel of `ext.png` knows the 3D point it lands on. `paint_livery.py` lays out
the decals in a side view, in meters, and projects them on the texture through those points; the left and right sides
are told apart by the surface normal. The red window outline is found from the geometry itself: the opening of the
front side window is traced in the side view and grown by 45 mm.

All positions are constants at the top of `paint_livery.py` (meters, `z` aft and `y` up, as in the OBJ). To nudge a
decal, edit the constant, run the script again and check the result with:

```bash
python3 render_preview.py "$XPLANE_ROOT/Aircraft/Laminar Research/Cirrus SR22" --livery "FlyUni PR-LIB" \
  --out /tmp/sr22-preview
```

On the FlyUni liveries `ext_NML.png` and `int1.png` come from the same stock livery as the paint, so the finish stays
satin metallic.

The stock registration and the `RHODIUM` fin title are painted over row by row: each 1 cm row of the box takes the
silver found just ahead of and behind it, and only the lettering, its outline and its shadow are replaced, so the
original stripe and grime stay untouched.

On PR-CPD the stabilizer root and the stripes sit too close to the stock registration for that, so
`paint_pr_cpd.py` masks its gray letters against the teal of the stock texture and fills them from the clean paint
around and between them.

## Review in Blender

`blender_review.py` loads the exterior and the cabin objects with their textures into Blender (headless), lights them
with a sun and a sky and renders both sides, the front and rear three-quarters, and close-ups of the cabin, the aft
fuselage and the fin, among others:

```bash
blender -b --factory-startup --python blender_review.py -- \
  "$XPLANE_ROOT/Aircraft/Laminar Research/Cirrus SR22" /tmp/sr22-review --livery "FlyUni PR-LIB"
```

On macOS, `blender` is `/Applications/Blender.app/Contents/MacOS/Blender`. The cabin objects matter: the inner skin of
the doors shares texture space with the outside, so without them the decals of the far door show through the
windows. In X-Plane the cabin covers them, as in the review. Pass `--exterior-only` after the output folder to see the
bare shell, `--materials` to take metalness and gloss from `ext_NML.png` (use it for PP-CPM and PR-BMD, with
`--livery "PP-CPM"` or `--livery "PR-BMD"`), and `--only name1,name2` to render just those views.

## Copyright and license

- **Scripts and documentation in this folder:** © the PP-A contributors, licensed
  [CC BY-NC-SA 4.0](LICENSE.md). You may share and adapt them with credit, under the same license, and
  **never for commercial purposes**: no selling, bundling with paid products, paid downloads, donations-for-access or
  any other paid distribution, of these files or of a livery built with them. This is the same practice followed
  by freeware liveries for X-Plane and other simulators.
- **The aircraft** (model, textures, liveries, flight model, sounds, manuals) is © Laminar Research and is not
  included. It comes with your X-Plane 12 license and stays under its terms. A livery built with these scripts is a
  derivative of the Laminar textures: keep it for personal use and do not redistribute it.
- **FlyUni name and logo** belong to their owner. They are not included and are not licensed by this repository. The
  scheme is a non-commercial tribute for flight-simulator use, with no affiliation with or endorsement by FlyUni.
- **Cirrus, SR22 and related marks** belong to Cirrus Design Corporation. The badge drawn next to `CIRRUS` is a
  generic shape, not a copy of the Cirrus emblem.
- **Registrations PR-LIB, PR-CPD, PP-CPM and PR-BMD** are used only to match the real aircraft the schemes are based on.

Simulation use only: nothing here is valid for real flight operations.
