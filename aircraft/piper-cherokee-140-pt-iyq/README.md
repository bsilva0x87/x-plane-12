# Piper Cherokee 140 PT-IYQ livery

White with dark green and gold lines, the Aeroclube do Paraná eagle in black and the Piper logo on the fin and bluish windows, for the
payware vFlyteAir Cherokee 140 v12. The layout was traced from side photos of the real PT-IYQ. The photos belong to
their authors and are not in this repository.

The script needs the aircraft installed: it paints over its `11_PlainWhite` livery. The result contains vFlyteAir
textures, so it stays on your computer and out of this repository. The aircraft's own liveries are not changed.

```bash
python3 -m venv .venv && .venv/bin/pip install pillow numpy
C140="/path/to/X-Plane 12/Aircraft/vFlyteAir_Cherokee140_v12"
.venv/bin/python paint_pt_iyq.py "$C140" "$C140/liveries/13_PT-IYQ"
```

It uses Arial and Snell Roundhand, which come with macOS. Turn **Wheel Pants** on in the aircraft's options menu to see
the painted wheel pants. The menu picture stays
the white one until `sim/operation/make_single_icon` is run with the livery loaded; hide the chocks, tie-downs and cowl
plugs first, so that it matches the other liveries.

The Aspen E5 panel (**Panel Option 1** in the options menu) is black in this livery, instead of white. The script copies
the black textures that the aircraft already has. The other liveries keep the white panel.

The ATC call sign does not follow the livery. With X-Plane closed, set `atc/_acf_tailnumber_ PT-IYQ` in the aircraft's
`Cherokee140_prefs.txt` (load the aircraft once first if the line is missing). It then applies to every livery.

| Constant | What it changes |
|---|---|
| `GREEN`, `GOLD`, `WHITE`, `BLACK` | The colors |
| `GLASS`, `GLASS_OPACITY` | The bluish windows. They show only from outside; the view from the cockpit does not change. X-Plane tints everything behind the glass, so a small step away from gray is enough |
| `BAND`, `THIN_GREEN`, `THIN_GOLD` | The lines along the fuselage |
| `FIN_GREEN`, `FIN_GOLD`, `MAIN_*`, `NOSE_*` | The arrows on the fin and on the wheel pants |
| `LETTERS`, `TEXT_X`, `TEXT_DROP`, `SLANT`, `SHADOW` | The registration |

Two things differ from the real aircraft because of the model or the photos: the fin of the model is wider, so its
arrow is longer, and the left side mirrors the right one, which is the side the photos show in detail.
