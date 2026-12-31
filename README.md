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

Flight-school style training for X-Plane 12, based at **SBBI (Curitiba Bacacheri)**: an RNAV training route with
flight plans for each aircraft, saved situations, POH-based checklists, the reference plugin and hardware setup, and
the Claude Code skills used to maintain it.

## Layout

| Path | What |
|---|---|
| `skills/aircraft-checklist/` | Claude Code skill that builds the checklist PDFs |
| `.claude/skills/git/` | Claude Code skill for the git flow of this repository (branches, commits, PRs, squash merge) |
| `outputs/checklists/` | Generated checklist PDFs (A5, black & white) |
| `resources/SBBI/` | Flight plans (`.fms`) and situations (`.sit`) for SBBI |
| `resources/ortho4xp/` | Recipe to rebuild the Curitiba, Ponta Grossa and Paranaguá orthophotos with Ortho4XP |
| `resources/campo-largo-balloons/` | Script that limits hot air balloons to Campo Largo in the morning |
| `resources/branding/` | Aeroclube do Paraná logo used by the checklists and the C172 liveries |
| `plugins/` | Plugins and scenery of the reference setup, plus base setup; source of the Reset Flight plugin (`reset-flight/`) |
| `hardware/` | Controller configs and setup (Logitech/Saitek Pro Flight Yoke) |
| `aircraft/` | Liveries and a derived aircraft, built by script from stock X-Plane aircraft (`cirrus-sr22-flyuni/`: FlyUni PR-LIB and PR-CPD, plus PP-CPM and PR-BMD, on the SR22; `cessna-172-aeroclube-pr/`: Aeroclube do Paraná PR-JSS and PR-BBE on the C172; `cessna-152-aeroclube-pr/`: a Cessna 152 with analog panel and the PP-PHM and PR-ACP liveries), plus scripts that paint payware aircraft you own, without their files: PS-RTE on the Aerobask DA62 (`diamond-da62-ps-rte/`) and PT-IYQ on the vFlyteAir Cherokee 140 (`piper-cherokee-140-pt-iyq/`) |
| `docs/` | Setup guides (graphics settings for Apple Silicon at 1080p, add-on aircraft in `docs/add-on-aircraft.md`) |
| `REQUIREMENTS.md` | Minimum and recommended hardware and software |
| `AGENTS.md` | Project rules for contributors and coding agents (`CLAUDE.md` imports it) |

## Quick start

1. Copy `resources/SBBI/flight-plans/*.fms` to `X-Plane 12/Output/FMS plans/` and
   `resources/SBBI/situations/*.sit` to `X-Plane 12/Output/situations/`.
2. In X-Plane: **Load Flight → Situations → `PP-A SBBI - C172`** (or the situation for your aircraft).
3. Load the matching `SBBI_*.fms` flight plan in the GPS/FMS and fly the route with the checklist from
   `outputs/checklists/` on the AviTab tablet or printed.

Situations and flight plans exist for the Cessna 172SP (analog and G1000), Cirrus SR22, King Air C90B,
Citation X and Lancair Evolution.

## Training route

SBBI → KIBOG → UTGED → RORIB → OGMAB → GEMOD → LOMIB → LUPTA → SBBI, about 110 NM, RNAV fixes only.

Before departure, set the heading indicator from the **magnetic compass**, NAV1 to VOR CTB 116.50 with OBS radial 355
as a cross-check, and confirm the GPS route is loaded.

## Skills

- **aircraft-checklist** (`skills/aircraft-checklist/`): builds POH-based checklists (cold and dark through shutdown,
  emergency memory items and speeds) as A5 PDFs with `go run skills/aircraft-checklist/scripts/build_checklist.go`.
- **git** (`.claude/skills/git/`, also linked from `.agents/skills/git`): the branch, commit, pull request and
  squash-merge flow, with `scripts/git_check.sh` checking identity, branch names, messages and staged content.

## Notices

- **License.** Original content is CC BY-NC-SA 4.0 (no commercial use); logos and third-party items are excluded.
  See [LICENSE.md](LICENSE.md).
- **Open source, mostly.** Most plugins this kit uses are open source (see `plugins/README.md`); each keeps its own
  license. Navigation data and plugin binaries are not included.
- **Club logo.** The Aeroclube do Paraná logo (`resources/branding/`) is copyrighted. It is used only to put the
  checklists in a real flight-school context and must not be reused or misused by contributors.
- **Checklists are not valid for professional and/or commercial use**, nor for real flight operations.
  They are X-Plane training aids only; always use the manufacturer's POH/AFM.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CONTRIBUTORS.md](CONTRIBUTORS.md).
