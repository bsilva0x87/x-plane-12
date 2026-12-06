<p align="left"><img src="resources/branding/x-plane-12-logo.png" alt="X-Plane 12" width="180"></p>

# PP-A · X-Plane 12 flight training kit

> [!IMPORTANT]
> **X-Plane 12 is commercial software.** X-Plane 12 (12.4 in the reference setup) is a paid product by Laminar
> Research and is **not** included here; buy it from x-plane.com or Steam. The X-Plane name and logo are trademarks
> of Laminar Research, used only to identify the simulator. Aircraft, scenery, plugins and data referenced here belong
> to their authors and keep their own licenses.
>
> **Private simulator use only.** Everything in this repository is for private flight-simulator training toward the
> PP-A (private pilot) and **must not be sold or used commercially**: no paid courses, paid add-ons or resale. It is
> not valid for real flight operations or for professional training. See [LICENSE.md](LICENSE.md) (CC BY-NC-SA 4.0).

Flight-school style training for X-Plane 12 on macOS, based at **SBBI (Curitiba Bacacheri)**:
a narrated instructor, an RNAV training route, saved situations and POH-based checklists.

The sim stays in **en-US**. The instructor speaks **Brazilian Portuguese** over it with an offline neural voice.

## Layout

| Path | What |
|---|---|
| `instructor/` | Instructor (`instructor.py`), aircraft profiles, route, narrated ground school (pt-BR) |
| `instructor/voice/` | Piper TTS server and pt-BR voices (`faber`, `cadu`, CC0 datasets) |
| `skills/aircraft-checklist/` | Claude Code skill that builds the checklist PDFs |
| `outputs/checklists/` | Generated checklist PDFs (A5, black & white) |
| `outputs/debriefs/` | One debrief per flight, written by the instructor |
| `resources/SBBI/` | Flight plans (`.fms`) and situations (`.sit`) for SBBI |
| `resources/branding/` | Aeroclube do Paraná logo used by the checklists |
| `plugins/` | Plugins and scenery of the reference setup, plus base setup |
| `hardware/` | Controller configs and setup (Logitech/Saitek Pro Flight Yoke) |
| `docs/` | Setup guides (graphics settings for Apple Silicon at 1080p) |
| `REQUIREMENTS.md` | Minimum and recommended hardware and software |
| `AGENTS.md` | Project rules for contributors and coding agents (`CLAUDE.md` imports it) |

## Quick start

1. Copy `resources/SBBI/flight-plans/*.fms` to `X-Plane 12/Output/FMS plans/` and
   `resources/SBBI/situations/*.sit` to `X-Plane 12/Output/situations/`
   (or clone this repo inside the `X-Plane 12` folder and run `instructor.py gerar`).
2. Voice (once):
   ```bash
   python3.12 -m venv instructor/voice/.venv && instructor/voice/.venv/bin/pip install -r instructor/voice/requirements.txt
   ```
   Without it, the instructor falls back to the macOS voice `Eddy`.
3. In X-Plane: **Load Flight → Situations → `PP-A SBBI - C172`**.
4. Run the instructor (or double-click `instructor.command`):
   ```bash
   cd instructor && python3 instructor.py voar c172
   ```

Other commands: `aula <aircraft>` (ground school), `demo <aircraft> --mudo` (offline test flight), `gerar` (rewrite flight plans).
Aircraft: `c172`, `c172g`, `sr22`, `be9l`, `c750`, `evot`.

## Training route

SBBI → KIBOG → UTGED → RORIB → OGMAB → GEMOD → LOMIB → LUPTA → SBBI, about 110 NM, RNAV fixes only.

## Instructor features

All aircraft: briefing, takeoff and landing callouts, waypoint calls, top of descent (3:1), debrief.
**C172 only, in validation** (`"instrucao_v2": true` in `profiles.json`):

- Step-by-step initial check with verification: aircraft status and position (ramp or runway), parking brake, battery,
  altimeter (QNH), start, avionics, heading indicator set to the **magnetic compass**, attitude indicator, NAV1 on
  VOR CTB 116.50, OBS radial 355, **GPS route loaded**, takeoff flaps. It re-checks everything until takeoff.
- Takeoff: centerline alignment, rudder calls, rotation pitch.
- Power, mixture (EGT) and flap stages from the POH; wind components and drift correction; cloud layers vs VFR altitude.
- Vectoring when off route; praise or correction for altitude, speed and route, with hysteresis.
- Final approach: dynamic 3° glide path to the touchdown point, centerline offset, target speed and descent rate.

## Notices

- **License.** Original content is CC BY-NC-SA 4.0 (no commercial use); logos and third-party items are excluded.
  See [LICENSE.md](LICENSE.md).
- **Open source, mostly.** Most files and plugins this kit uses are open source (Piper TTS and its CC0-trained voices,
  most plugins in `plugins/README.md`); each keeps its own license. Navigation data and plugin binaries are not included.
- **Club logo.** The Aeroclube do Paraná logo (`resources/branding/`) is copyrighted. It is used only to put the
  checklists in a real flight-school context and must not be reused or misused by contributors.
- **Checklists are not valid for professional and/or commercial use**, nor for real flight operations.
  They are X-Plane training aids only; always use the manufacturer's POH/AFM.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CONTRIBUTORS.md](CONTRIBUTORS.md).
