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

### Ready-made: Orthophoto Curitiba

A freeware orthophoto of Curitiba around SBBI and SBCT is on
[X-Plane.org](https://forums.x-plane.org/files/file/36607-orthophoto-curitiba-brazil/) (login required). It was
made for X-Plane 11 in 2017, so treat it as a trial in X-Plane 12: check `Log.txt` for errors and compare the
imagery with the Gateway airports before keeping it. Install it in `Custom Scenery` below the airports and
libraries. For wider or newer coverage, build the `-26-050` tile with Ortho4XP instead.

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

Order in `scenery_packs.ini`, top to bottom: custom airports, `*GLOBAL_AIRPORTS*`, libraries, `yOrtho4XP_Overlays`,
then the `zOrtho4XP_...` tiles. With orthophotos, set texture quality to High (see
[graphics-settings.md](graphics-settings.md)).

## Live traffic

LiveTraffic with the Bluebell CSL models, using adsb.fi and OpenSky only; see [plugins/README.md](../plugins/README.md).
ADS-B coverage around Curitiba depends on volunteer receivers, and ground traffic shows only where a receiver sits
within about 3 NM of the airport. Start at SBCT for the busiest traffic.

## Sources

- [Install or restore Global Scenery in X-Plane 11/12](https://flyawaysimulation.com/ask/answers/install-restore-global-scenery-x-plane-11-12/)
- [Flight School in X-Plane 12](https://flyawaysimulation.com/ask/answers/use-flight-school-x-plane-12/)
- [Create and install Ortho4XP scenery for X-Plane 12](https://flyawaysimulation.com/ask/answers/create-install-ortho4xp-scenery-x-plane-12/)
- [AutoOrtho in X-Plane 12](https://flyawaysimulation.com/ask/answers/install-use-autoortho-x-plane-12/)
- [LiveTraffic documentation](https://twinfan.gitbook.io/livetraffic/)
