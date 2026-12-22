# Southern Brazil scenery (Latin America only)

A lean X-Plane 12 install for training flights from SBBI over Paraná, Santa Catarina and Rio Grande do Sul. The
setup keeps only Latin American scenery plus what the built-in Flight School needs, uses the Scenery Gateway
airports, and adds orthophotos with Ortho4XP where they help.

## Trimming the install

- **Global Scenery**: keep the South and Central America tiles (`X-Plane 12 Global Scenery`) and `Global Airports`.
  Keep the `+40-130` tile (US Pacific Northwest) until you confirm where the Flight School lessons start. A region
  that is missing loads as water, so a lesson that starts at sea means its region has to come back.
- **Demo Areas** (`Global Scenery/X-Plane 12 Demo Areas`): outside Latin America; safe to remove.
- **Custom Scenery**: remove the bundled airports and landmarks outside the region (Europe, United States, Caribbean,
  Asia, Oceania). Keep libraries you do not recognise.
- **`scenery_packs.ini`**: after removing packages, keep only the lines for what is left. With nothing else
  installed it holds `*GLOBAL_AIRPORTS*` and the Rio de Janeiro landmarks.
- **Steam**: *Verify integrity of game files* downloads the removed default packages again; trim once more after it.
- The Flight School is built into the simulator (`Resources/tutorials`) and needs no Custom Scenery package.

## Airports

No recent payware of SBBI, SBCT, SBFL or SBPA exists for X-Plane 12. The recent payware of SBCT and SBFL is for
MSFS only. Use the **Scenery Gateway** versions that ship in `Global Airports` and update with the simulator; look up
each ICAO on [gateway.x-plane.com/airports](https://gateway.x-plane.com/airports) to see whether it has 3D buildings.

Older freeware made for X-Plane 11 (2017–2018) usually still loads in X-Plane 12, but it predates real changes such
as the SBFL terminal opened in 2019. Compare it with the Gateway version before keeping it:

- [SBBI Bacacheri](https://flyawaysimulation.com/downloads/files/24386/x-plane-11-sbbi-curitiba-bacacheri-airport-scenery)
- [SBCT Afonso Pena](https://www.flightsim.com/files/file/190455-x-plane-scenery-sbct-curitiba-international-airport/)
- [SBFL Florianópolis](https://www.flightsim.com/files/file/190785-x-plane-scenery-sbfl-florianopolis-international-airport/)
- [SBBG Bagé](https://www.flightsim.com/files/file/194547-x-plane-scenery-sbbg-bage-airport/)

Custom airports go in `Custom Scenery/`, above `*GLOBAL_AIRPORTS*` in `scenery_packs.ini`. The reference setup's
SBBI and SBCT packages are listed in [plugins/README.md](../plugins/README.md).

## Orthophotos

### Ready-made packages

The X-Plane.org *Orthophoto Curitiba* package (2017, made for X-Plane 11) is no longer downloadable: its Google
Drive folder is gone. No other ready-made orthophoto of the region exists, so build them with Ortho4XP:
[resources/ortho4xp](../resources/ortho4xp/README.md) rebuilds Curitiba (50 km), Ponta Grossa and Paranaguá (10 km
each) with 30 m elevation and X-Plane 12 overlays.

### Ortho4XP

AutoOrtho runs on Windows and Linux only, so Ortho4XP is the route on macOS. It runs on Python 3 (Homebrew's is
enough) and builds the tiles offline.

| Area | Ortho4XP tile (1° × 1°, named by the south-west corner) |
|---|---|
| Curitiba, SBBI, SBCT | `-26-050` |
| Florianópolis, SBFL | `-28-049` |
| Porto Alegre, SBPA (airport) | `-30-052` |
| Porto Alegre city centre (lat −30.03°) | `-31-052` |

1. Install Ortho4XP in a short path outside `Custom Scenery` and point it to the X-Plane 12 folder.
2. Preview the imagery for clouds and colour seams before building.
3. Zoom level 16 for the region; 17 or 18 only around airports (each level is about 4× the imagery).
4. Build the overlays (`yOrtho4XP_Overlays`) from the X-Plane 12 global scenery so roads, buildings and forests stay.
5. Copy the `zOrtho4XP_...` folders and `yOrtho4XP_Overlays` into `Custom Scenery`.

Order in `scenery_packs.ini`, top to bottom: custom airports, `*GLOBAL_AIRPORTS*`, X-WORLD America (if installed),
libraries, `yOrtho4XP_Overlays`, then the `zOrtho4XP_...` tiles. With orthophotos, set texture quality to High (see
[graphics-settings.md](graphics-settings.md)).

## simHeaven X-WORLD America

Orthophotos only replace the ground image. [X-WORLD America](https://simheaven.com/package/x-world-america/) adds what
stands on it: buildings, forests, roads, railways, power lines and small details placed from OpenStreetMap and
Microsoft building footprints. It is free, for private use only (no redistribution), and comes from the simHeaven site,
not from Steam. There is no separate South America package: the America one covers the continent, including Paraná,
Santa Catarina and Rio Grande do Sul. Detail follows the OpenStreetMap data, so cities are denser than rural areas.

| Download | Size | Notes |
|---|---|---|
| [X-WORLD America 3.0](https://simheaven.com/package/x-world-america/) | 7.7 GiB (15.4 GiB extracted) | Eight layers, `1-vfr` to `8-network` |
| [X-WORLD Vegetation Library](https://simheaven.com/package/x-world-vegetation-library/) | 10 MiB | Required; no other library is needed |

The paid X-WORLD Pro is a different product and is not needed.

### Install

1. Close X-Plane and delete any older X-WORLD America version.
2. Extract both `.7z` archives and move the eight `simHeaven_X-World_America-*` folders and
   `simHeaven_X-World_Vegetation_Library` into `$XPLANE_ROOT/Custom Scenery/`.
3. Link the library to X-Plane's own vegetation (macOS and Linux; on Windows run `install_WIN.bat` instead). A
   `1200 forests` link appears in the library folder:

   ```bash
   sh "$XPLANE_ROOT/Custom Scenery/simHeaven_X-World_Vegetation_Library/install_Linux_Mac.sh"
   ```

   Run it again if the X-Plane folder moves, because the link is absolute.
4. Set the order in `scenery_packs.ini`. X-Plane adds new packages at the top, which is wrong for X-WORLD:

   ```
   SCENERY_PACK *GLOBAL_AIRPORTS*
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-1-vfr/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-2-regions/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-3-details/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-4-extras/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-5-footprints/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-6-scenery/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-7-forests/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_America-8-network/
   SCENERY_PACK Custom Scenery/simHeaven_X-World_Vegetation_Library/
   SCENERY_PACK Custom Scenery/yOrtho4XP_Overlays/
   SCENERY_PACK Custom Scenery/zOrtho4XP_-26-050/
   ```

   Custom airports stay above `*GLOBAL_AIRPORTS*`, and the other `zOrtho4XP_...` tiles follow at the bottom.

### With Ortho4XP

- Keep `yOrtho4XP_Overlays` enabled. Outside Europe, the forest layer shows the vegetation underneath wherever
  OpenStreetMap has none, so the overlays are still needed.
- Optional: to hide the drawn ground areas (golf, beach, sand, grass, pools, soccer, tennis) over the photos, rename
  `library.txt` to `library - standard.txt` and `library - orthos.txt` to `library.txt` in the `6-scenery` folder.

### Performance

If the frame rate drops, change `SCENERY_PACK` to `SCENERY_PACK_DISABLED` for `3-details` and `4-extras` first, then
lower the number of world objects. Never disable `6-scenery`, the main layer.

## Live traffic

LiveTraffic with the Bluebell CSL models, using adsb.fi and OpenSky only; see [plugins/README.md](../plugins/README.md).
ADS-B coverage around Curitiba depends on volunteer receivers, and ground traffic shows only where a receiver sits
within about 3 NM of the airport. Start at SBCT for the busiest traffic.

## Sources

- [Install or restore Global Scenery in X-Plane 11/12](https://flyawaysimulation.com/ask/answers/install-restore-global-scenery-x-plane-11-12/)
- [Flight School in X-Plane 12](https://flyawaysimulation.com/ask/answers/use-flight-school-x-plane-12/)
- [Create and install Ortho4XP scenery for X-Plane 12](https://flyawaysimulation.com/ask/answers/create-install-ortho4xp-scenery-x-plane-12/)
- [AutoOrtho in X-Plane 12](https://flyawaysimulation.com/ask/answers/install-use-autoortho-x-plane-12/)
- [simHeaven X-Plane 12 sceneries](https://simheaven.com/xp12-sceneries/) and the manual inside the X-WORLD archive
- [LiveTraffic documentation](https://twinfan.gitbook.io/livetraffic/)
