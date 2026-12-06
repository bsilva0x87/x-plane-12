# Graphics settings (Apple Silicon, 1080p)

A starting point for VFR training around Curitiba (SBBI/SBCT) with dense scenery, on an Apple Silicon Mac with
16 GB of unified memory and a 1920 × 1080 monitor. Use it as a baseline and tune with the frame-rate counter.

Change these in **Settings → Graphics**. They are stored in `Output/preferences/X-Plane.prf` (`renopt_*` keys) and
`X-Plane Window Positions.prf` (monitor and FOV). If you edit the files directly, quit X-Plane first and keep a
backup: X-Plane rewrites preferences on exit.

## Settings

| Setting | Value | `X-Plane.prf` key | Why |
|---|---|---|---|
| Texture quality | High | `renopt_tex_res_04 3` | Maximum can push 16 GB into swap with dense scenery |
| Ambient occlusion | Medium | `renopt_SSAO_04 2` | Cockpit depth at low GPU cost |
| Rendering resolution (FSR) | Off (full resolution) | `renopt_FSR_04 0` | Sharp gauges and GPS text; try Ultra Quality only if GPU-bound |
| Anti-aliasing | 2× | `renopt_MSAA 1` | Higher MSAA costs memory bandwidth at little visual gain |
| Anisotropic filtering | 16× | `renopt_ANISO` (set in the UI) | Nearly free on Apple GPUs; sharp runway markings on final |
| Cloud quality | Medium | `renopt_clouds_02 1` | Volumetric clouds are the main GPU cost on overcast days |
| Shadow quality | Low | `renopt_shadow_quality_04 1` | Scenery shadows redraw dense geometry; cockpit shadows remain |
| Rendering distance | High | `renopt_draw_distance04 3` | See VFR reporting points, highways and runways early |
| World objects density | High | `renopt_draw_3d_04 3` | Hangars and city mesh; avoid Maximum over dense cities |
| Vegetation density | Medium | `renopt_vegetation_quality_04 2` | Enough forest cover without overloading the CPU |
| Draw parked aircraft | Off | `renopt_static_acf 0` | Avoids generic aircraft on stands when traffic plugins run |
| V-Sync | Off | `_use_vsync1 0` in `X-Plane Screen Res.prf` | Avoids locking to half rate below 60 fps |

The key names come from the preference files. The value-to-label mapping is inferred from each key's range
(`_04` = 0–4, `_02` = 0–2), so confirm the labels in the UI once. Anisotropic filtering has no obvious
range, so set it in the UI.

## Monitor and field of view

- **Monitor usage:** full-screen simulator at the monitor's native resolution.
- **Lateral FOV:** 78° on a 16:9 screen (`monitor/0/proj/FOVx_renopt 78.000000`). This shows the six-pack, the
  tachometer, the windscreen and the left side window together, which helps in the traffic pattern. Set the
  vertical FOV from the aspect ratio: for 16:9, `FOVy = 2·atan(tan(FOVx/2) · 9/16)` ≈ 49°.

## Checking performance

1. **Settings → Data Output**: row **0 – Frame rate**, tick **Show in Cockpit**.
2. Hold short of an SBBI runway in real weather and watch `f-act`, `cpu` and `gpu`.
   - Aim for 30+ fps on the ground; it climbs in flight.
   - `gpu` well above `cpu`: set FSR to Ultra Quality.
   - `cpu` above `gpu`: lower world objects density to Medium.
