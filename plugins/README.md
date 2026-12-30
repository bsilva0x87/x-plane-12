# Plugins and scenery

Reference setup: X-Plane 12.4 on macOS (Apple Silicon). Binaries are not in this repo;
download each one from its official source, or build it from the source here (Reset Flight, X-Plane Head Tracking).

## Plugins (`X-Plane 12/Resources/plugins/`)

| Plugin | Version | Source | Used for |
|---|---|---|---|
| LiveTraffic | 4.8.1 | forums.x-plane.org (TwinFan) | Real-world AI traffic; CSL models: Bluebell |
| openSAM | 5.5.2 | github.com/hotbso/openSAM | Jetways and docking guidance (replaces SAM) |
| xPilot | 3.0.2 | xpilot-project.org | VATSIM client (app in `/Applications/xPilot`, plugin in `plugins/xPilot`) |
| Little Xpconnect | 1.2.2 (Little Navmap 3.0.18) | albar965.github.io | Live position in Little Navmap |
| HeadShake | — | forums.x-plane.org | Camera movement |
| [BLU-fx](#blu-fx) | 2.1.0 | forums.x-plane.org, github.com/slgoldberg/BLU-fx | Color, shadows, highlights and sharpening of the final image |
| [Reset Flight](reset-flight/README.md) | — | Built from this repo | Restart an approach without reloading the flight (Option + Enter) |
| [X-Plane Head Tracking](head-tracking/README.md) | opentrack 2026.1.1 | Built from this repo and github.com/matatata/opentrack | Look around by moving the head, with a webcam (C922, 1280×720 at 60 fps) |

## Scenery and libraries (`X-Plane 12/Custom Scenery/`)

| Package | Version | Notes |
|---|---|---|
| SBBI_2.0_12 | 2.0 | Curitiba Bacacheri (home base), openSAM config included |
| SBCT_7.0_12 | 7.0 | Curitiba Afonso Pena |
| MisterX Library | 2.0c | Library for gateway airports |
| OpenSceneryX | 4.4.0 | Library for gateway airports |
| openSAM_Library | 5.5.2 | openSAM objects |
| [simHeaven X-WORLD America](https://simheaven.com/package/x-world-america/) | 3.0 | Buildings, forests, roads and details from OpenStreetMap, eight layers; see [southern-brazil-scenery.md](../docs/southern-brazil-scenery.md#simheaven-x-world-america) |
| [simHeaven X-WORLD Vegetation Library](https://simheaven.com/package/x-world-vegetation-library/) | — | Required by X-WORLD America |
| yOrtho4XP_Overlays + zOrtho4XP_-26-049/050/051 | — | Curitiba region orthophotos, built from [resources/ortho4xp](../resources/ortho4xp/README.md) |
| Campo Largo Balloons | — | Hot air balloons only at Campo Largo, in the morning; built from [resources/campo-largo-balloons](../resources/campo-largo-balloons/README.md) |

Order in `scenery_packs.ini`: airports first, then X-WORLD America, then libraries, then Ortho4XP overlays and tiles
at the bottom.

### SBCT without RescueX

SBCT references the RescueX library, which is not freely available. Without it, X-Plane cancels the DSF and the
airport loads empty. Point the RescueX exports to an empty object instead of installing the library:

1. Create an empty OBJ8 file `Custom Scenery/SBCT_7.0_12/objects/blank.obj`:
   ```
   A
   800
   OBJ

   POINT_COUNTS 0 0 0 0
   ```
2. In `Custom Scenery/SBCT_7.0_12/library.txt`, map each `RescueX/...` path to it (back up the file first):
   `EXPORT_BACKUP RescueX/lights/flood_helipad.obj objects/blank.obj`
3. Check `Log.txt` after loading SBCT: no `DSF canceled` lines should remain.

## Visual enhancements

A visual add-on is worth adding only if it improves flying in southern Brazil; one that mainly benefits other regions is
left out. Test one at a time, at SBBI, with the same weather, time and view, and compare the frame rate before and after.

### BLU-fx

Part of the reference setup. It adjusts the final image, so it works in any region. Downloads:
[forums.x-plane.org](https://forums.x-plane.org/files/file/96492-blu-fx-a-simple-cross-platform-alternative-to-reshade-for-x-plane/)
or [github.com/slgoldberg/BLU-fx](https://github.com/slgoldberg/BLU-fx) (GPL-2.0).

1. With X-Plane closed, copy the `blu_fx` folder into `Resources/plugins/`. The macOS plugin is a universal binary.
2. Open **Plugins → BLU-fx → Settings window**. The `XP12 Cockpit Lift` preset is a good start for dark cockpits.
3. To remove it, delete `Resources/plugins/blu_fx/`.

### Under evaluation: Bay's Lighting Mod

Downloaded for testing, not part of the reference setup yet.

| Add-on | Version | Source | What it does |
|---|---|---|---|
| Bay's Lighting Mod | 2.40 | [forums.x-plane.org](https://forums.x-plane.org/files/file/97497-bays-lighting-mod/) | Replaces the simulator's light definitions and distant city lights, and changes haze, bloom and color by day and night, in any region |

- Needs [FlyWithLua NG+](https://forums.x-plane.org/files/file/82888-flywithlua-ng-next-generation-plus-edition-for-x-plane-12-win-lin-mac/),
  which is not in the reference setup.
- It overwrites `lights.txt`, `1000_lights_close.png` and nine `urban_FAR` textures under `Resources/`. Before
  installing, save those files from the current X-Plane version: the originals bundled with the mod may come from
  another version. An X-Plane update or a Steam file check can restore the default files, so the mod must be
  installed again afterwards.
- `Bays_Lighting.lua` goes in `Resources/plugins/FlyWithLua/Scripts/`. To remove the mod, restore the saved files and
  delete the script.
- Distant city lights are never drawn over orthophotos, with or without the mod. Its author recommends turning
  orthophotos off at night, which affects the Curitiba, Ponta Grossa, Paranaguá, Joinville and Foz do Iguaçu tiles.

## Base setup

1. **Install** each plugin folder into `Resources/plugins/` and each scenery package into `Custom Scenery/`.
   On macOS, clear quarantine if X-Plane refuses a plugin:
   `xattr -dr com.apple.quarantine "Resources/plugins/<plugin>"`.
2. **LiveTraffic**: copy the Bluebell CSL package into `Resources/plugins/LiveTraffic/Resources/CSL/`.
   Turn off LiveTraffic before connecting to VATSIM (both inject traffic). Auto-start off is recommended.
   Bluebell comes as several zips, and some unpack to the same folder name (`BB_Airbus`, `BB_Boeing`): merge those
   folders; each part ships the same `xsb_aircraft.txt`, and the aircraft folders do not overlap.
   Input channels in the reference setup are the free ones only: **adsb.fi** (no account) and **OpenSky Network**.
   For OpenSky, create an **API Client** under *Account* on opensky-network.org, download its `credentials.json`
   (the secret is shown only once) and pick it in **Plugins → LiveTraffic → Settings → Input Channels → OpenSky**;
   LiveTraffic stores the credentials in its own preferences. Keep `credentials.json` out of this repo. All other
   channels (RealTraffic, ADS-B Exchange, airplanes.live, FSCharter, SayIntentions, synthetic traffic) stay off.
3. **xPilot**: open `/Applications/xPilot`, set the X-Plane path, log in with your VATSIM CID and password.
   xPilot needs no account of its own; it uses the VATSIM account (CID + password). Share LiveTraffic's Bluebell
   models instead of copying 4 GB: in X-Plane open **Plugins → xPilot → Settings → CSL Configuration**, add
   `$XPLANE_ROOT/Resources/plugins/LiveTraffic/Resources/CSL` as an enabled path, and restart X-Plane. xPilot only
   loads the paths listed there (the `CSL` array in `plugins/xPilot/Resources/Config.json`, entries
   `{"Enabled": true, "Path": "..."}`); with the list empty it shows *"There are no valid CSL paths configured"*,
   even if models sit in its own `CSL` folder. Edit `Config.json` only with X-Plane closed.
   If the installer skips the plugin (empty X-Plane path), write the X-Plane folder to
   `~/Library/Application Support/org.vatsim.xpilot/xplane12path.txt` and run the installer again.
4. **Little Navmap**: if the archive was downloaded with a browser, run `Prepare Little Xpconnect.command` once
   (it clears the quarantine flag; downloads made with `curl` have none). Copy the `Little Xpconnect arm64`
   folder to `Resources/plugins/Little Xpconnect`, load the X-Plane 12 scenery library
   (**Scenery Library → Load Scenery Library**), then *Connect* in Little Navmap.
   X-Plane's own airspace data (`Resources/default data/airspaces/airspace.txt`) already covers the Curitiba CTR
   and TMA sectors; see [Brazilian REA/REH routes](#brazilian-reareh-routes-little-navmap) for VFR routes.
5. **openSAM**: no setup; scenery with `sam.xml` / `opensam.xml` (like SBBI) is detected automatically.
6. **Flight plans and situations**: copy from `resources/SBBI/` (see the main README).

## Accounts

Some downloads and services need an account. Examples in this repo always use the placeholder
`my-personal-email@gmail.com`; replace it with your own e-mail and never commit real credentials.

| Service | Needed for | Sign up with |
|---|---|---|
| VATSIM | xPilot (CID + password), online ATC | `my-personal-email@gmail.com` |
| X-Plane.org forums | LiveTraffic, HeadShake, Bluebell CSL, BLU-fx and Bay's Lighting Mod downloads | `my-personal-email@gmail.com` |
| flightsim.to | REA/REH routes for Little Navmap | `my-personal-email@gmail.com` |
| Navigraph (optional) | Updated navigation data and charts (paid) | `my-personal-email@gmail.com` |
| GitHub | Contributing to this repo | `my-personal-email@gmail.com` (keep it private; commit with the GitHub `noreply` address) |

- Use a **unique, strong password** per service: 16+ characters, or a passphrase of 5+ random words.
- Keep them in a **password vault** such as Bitwarden, 1Password, KeePassXC or Apple Passwords, and let it generate them.
- Turn on **two-factor authentication** where available (GitHub, VATSIM, Navigraph).
- Never put passwords, CIDs or tokens in this repo, in config files you copy here, or in screenshots.

## Brazilian REA/REH routes (Little Navmap)

REA (Rotas Especiais de Aeronaves) are VFR corridors published by DECEA on AISWEB. They are not part of X-Plane's
airspace data. The community package
[Charts and Waypoints REA/REH Brazil for Little Navmap](https://flightsim.to/addon/78836/charts-and-waypoints-rea-reh-brazil-v1-0-11-07-2024-for-little-navmap)
(freeware, by heliopiovezan; flightsim.to login required) covers them, including **REA WT Curitiba** and the
Curitiba TMA points. It is not redistributed here. For simulator VFR planning only.

1. Download and unzip it into `~/Documents/Little Navmap Files/` (keep the `REA/`, `REH/` and `cartas/` structure;
   the KML files reference the chart images by relative path).
2. Waypoints: **Userpoints → Import CSV** → `Posicoes_REA_V<version> CSV.csv`
   (or `Posicoes_REA_REH_...` to add helicopter routes).
3. Charts: **File → Add Google Earth KML** → `REA/PR.CCV_REA_WT_CURITIBA_<date>.kml`
   (or `0. Estadual - Cartas REA PR Parana.kml` for the whole state).
4. Updating: delete the old `REA/` and `REH/` folders, then in **Userpoints → Search** filter remarks by `CCVBR`,
   select all and remove, and import the new CSV.

## Not used

- **AviTab**: removed from the reference setup; checklists are read as PDFs from `outputs/checklists/`.
- **SayIntentions.AI**: paid subscription and Windows-only; Portuguese ATC is done on VATSIM via xPilot instead.
- **[X-Plane Map Enhancement](https://github.com/derekhe/xplane-map-enhancement-release)**: streams satellite images in
  flight. The region already has Ortho4XP tiles, it needs FUSE-T on macOS, and
  [freezes on Apple Silicon](https://github.com/derekhe/xplane-map-enhancement-release/issues/679) have been reported.
