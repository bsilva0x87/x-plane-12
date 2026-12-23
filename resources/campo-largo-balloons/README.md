# Campo Largo balloons

Hot air balloons only where they really fly near Curitiba: over **Campo Largo**, in the morning. The script builds a
small scenery pack that hides X-Plane's random balloons and adds six of its own.

X-Plane 12 has a single graphics option for this, *Draw boats and balloons*, which hides the boats too. Leave it on.

## What the pack does

- **Hides the random balloons worldwide.** `library.txt` points `lib/dynamic/balloon*.obj` to an empty object. A
  library region cannot limit this to Curitiba, because X-Plane places these balloons itself. Boats stay.
- **Adds six balloons at Campo Largo**, driven by the simulator's local time. Each one flies a 50 min loop and lands
  where it took off.

| Launch (local time) | Balloons | Maximum height above the launch point |
|---|---|---|
| 05:45, 05:50, 06:00 | 3 | 260 to 420 m (about 850 to 1,380 ft) |
| 07:00, 07:05, 07:15 | 3 | 240 to 380 m (about 790 to 1,250 ft) |

Each balloon stands on the ground for 10 min before launch and after landing, so the last one disappears at 08:15.
The paths are fixed and ignore the simulated wind. The launch point (−25.484°, −49.562°) is an approximation south-west
of the city, not a surveyed site.

## Build and install

Needs Python 3 only. Close X-Plane first.

```bash
python3 resources/campo-largo-balloons/build_balloons.py "$XPLANE_ROOT"
```

This creates `Custom Scenery/Campo Largo Balloons`; X-Plane adds it to `scenery_packs.ini` on the next start. To change
times, heights or the launch point, edit `FLIGHTS` in the script, delete the pack and build again. The launch points must
stay inside tile `-26-050`. To undo everything, delete the pack.

The balloon models and texture are copied from your own X-Plane install. They belong to Laminar Research and are not in
this repository: do not redistribute the generated pack.

## Check in the simulator

Set the local time to 07:30 and fly west from SBBI to Campo Largo, about 18 NM: three balloons are in the air. After 08:15
there are none.
