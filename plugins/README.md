# Plugins and scenery

What is installed in X-Plane 12.4.4 on this machine (macOS, Apple Silicon). Binaries are not in this repo;
download each one from its official source.

## Plugins (`X-Plane 12/Resources/plugins/`)

| Plugin | Version | Source | Used for |
|---|---|---|---|
| LiveTraffic | 4.7.0 | forums.x-plane.org (TwinFan) | Real-world AI traffic; CSL models: Bluebell |
| openSAM | 5.5.2 | github.com/hotbso/openSAM | Jetways and docking guidance (replaces SAM) |
| xPilot | 3.0.2 | xpilot-project.org | VATSIM client (app in `/Applications/xPilot`, plugin in `plugins/xPilot`) |
| Little Xpconnect | 1.2.2 (Little Navmap 3.0.18) | albar965.github.io | Live position in Little Navmap |
| HeadShake | — | forums.x-plane.org | Camera movement |

The instructor in this repo needs **no plugin**: it reads datarefs over UDP (port 49000).

## Scenery and libraries (`X-Plane 12/Custom Scenery/`)

| Package | Version | Notes |
|---|---|---|
| SBBI_2.0_12 | 2.0 | Curitiba Bacacheri (home base), openSAM config included |
| SBCT_7.0_12 | 7.0 | Curitiba Afonso Pena |
| MisterX Library | 2.0c | Library for gateway airports |
| OpenSceneryX | 4.4.0 | Library for gateway airports |
| openSAM_Library | 5.5.2 | openSAM objects |

Order in `scenery_packs.ini`: airports first, then libraries.

## Base setup

1. **Install** each plugin folder into `Resources/plugins/` and each scenery package into `Custom Scenery/`.
   On macOS, clear quarantine if X-Plane refuses a plugin:
   `xattr -dr com.apple.quarantine "Resources/plugins/<plugin>"`.
2. **LiveTraffic**: copy the Bluebell CSL package into `Resources/plugins/LiveTraffic/Resources/CSL/`.
   Turn off LiveTraffic before connecting to VATSIM (both inject traffic). Auto-start is off on this machine.
3. **xPilot**: open `/Applications/xPilot`, set the X-Plane path, log in with your VATSIM CID and password,
   and point its CSL folder to the Bluebell models.
4. **Little Navmap**: run `Prepare Little Xpconnect.command` once, then *Connect* in Little Navmap.
5. **openSAM**: no setup; scenery with `sam.xml` / `opensam.xml` (like SBBI) is detected automatically.
6. **Network for the instructor**: nothing to enable; X-Plane answers UDP RREF requests on port 49000 by default.
   Run the instructor on the same Mac, or pass `--host <IP>`.
7. **Flight plans and situations**: copy from `resources/SBBI/` (see the main README).
