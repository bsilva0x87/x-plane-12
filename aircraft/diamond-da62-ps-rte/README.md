# Diamond DA62 PS-RTE livery

Diamond blue over graphite, with a chrome line, white stripes and lightly mirrored windows, for the payware
[Aerobask DA62](https://www.aerobask.com) 12.2r1. The layout was traced from side photos of the real PS-RTE.

The script needs the aircraft installed: it takes the shading from its White livery and the paint mask from its White and
Deep Blue liveries. The result contains Aerobask textures, so it stays on your computer and out of this repository.

```bash
python3 -m venv .venv && .venv/bin/pip install pillow numpy
DA62="/path/to/X-Plane 12/Aircraft/Aerobask/Diamond DA62"
.venv/bin/python paint_ps_rte.py "$DA62" "$DA62/liveries/PS-RTE"
```

It uses Helvetica Neue Condensed Bold, which comes with macOS. Then load the livery in X-Plane and run
`sim/operation/make_single_icon` to create its menu picture.

| Constant | What it changes |
|---|---|
| `BLUE`, `GRAPHITE`, `CHROME`, `WHITE` | Color, metalness and gloss of each paint |
| `BORDER`, `LINE`, `STRIPE_1`, `STRIPE_2`, `TEXT` | The layout, in pixels of the traced photo |
| `CALIPER` | The red brake calipers inside the main wheels |
| `GLASS` | Color and opacity of the outer glass. It shows only from outside; the view from the cockpit does not change |
