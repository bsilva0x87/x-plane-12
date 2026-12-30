# Graphics settings (Apple Silicon, 1080p)

A starting point for VFR training around Curitiba (SBBI/SBCT) with dense scenery, on an Apple Silicon Mac with
16 GB of unified memory and a 1920 × 1080 monitor. Use it as a baseline and tune with the frame-rate counter.

Change these in **Settings → Graphics**. They are stored in `Output/preferences/X-Plane.prf` (`renopt_*` keys) and
`X-Plane Window Positions.prf` (monitor and FOV). If you edit the files directly, quit X-Plane first: it rewrites
preferences on exit.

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

## Variant: Apple Silicon, 1440p, parked aircraft on

A second baseline for a 2560 × 1440 monitor at 60 Hz on an Apple M-series Mac with 16 GB of unified memory and a
12-core GPU, keeping parked aircraft on the ramp. Only the rows that differ from the table above are listed.

| Setting | Value | `X-Plane.prf` key | Why |
|---|---|---|---|
| Texture quality | Maximum | `renopt_tex_res_04 4` | Default scenery fits in memory; drop to High (`3`) when adding orthophotos |
| Shadow quality | Medium | `renopt_shadow_quality_04 2` | Cheaper than High with scenery shadows still on |
| Rendering distance | Medium | `renopt_draw_distance04 2` | Leaves CPU room for LiveTraffic |
| World objects density | Medium | `renopt_draw_3d_04 2` | Same reason; dense cities cost CPU at 1440p |
| Draw parked aircraft | On | `renopt_static_acf 1` | Ramp traffic at the gates; turn it off first if the frame rate drops at SBCT |
| V-Sync | On | `_use_vsync1 1` in `X-Plane Screen Res.prf` | Locks to 60 Hz without tearing; turn it off if the rate falls well below 60 fps |

Everything else matches the 1080p table (SSAO Medium, FSR off, MSAA 2×, FXAA on, anisotropic 16×, clouds Medium,
vegetation Medium). Above about 45 fps, raise clouds to High and shadows to High; below 30 fps, try FSR Ultra Quality.

## Monitor and field of view

- **Monitor usage:** full-screen simulator at the monitor's native resolution.
- **Default view (`W`):** forward with the 3-D cockpit (`_default_view 2` in `X-Plane.prf`).
- **Lateral FOV:** 65°, vertical FOV derived from the aspect ratio (39.43° at 16:9), *Set vertical FOV manually*
  off (`monitor/0/proj/FOVx_renopt 65.000000`, `diff_FOV 0`).
- **Wraparound offsets:** vertical rotation −4.5° (`monitor/0/proj/off_vrt_deg -4.500000`) so the nose shows over
  the panel; lateral and roll 0°. Flat (fractional) offsets off.
- The view is global: it applies to every aircraft and no aircraft script overrides the FOV. The C172SP and SR22
  raise the eye three steps on top of it, and so does the Evolution; the King Air and the Baron 58 have their own heights (see `hardware/logitech-pro-flight-yoke`).

## Checking performance

1. **Settings → Data Output**: row **0 – Frame rate**, tick **Show in Cockpit**.
2. Hold short of an SBBI runway in real weather and watch `f-act`, `cpu` and `gpu`.
   - Aim for 30+ fps on the ground; it climbs in flight.
   - `gpu` well above `cpu`: set FSR to Ultra Quality.
   - `cpu` above `gpu`: lower world objects density to Medium.
