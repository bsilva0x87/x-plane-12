# Ortho4XP tiles: Curitiba region

Orthophoto tiles for VFR flights from SBBI, built with [Ortho4XP](https://github.com/oscarpilote/Ortho4XP). This
folder holds only what is needed to rebuild them. The imagery itself is not in the repo: it takes several GB and the
imagery provider's terms do not allow redistributing it.

## Coverage

| Area | Radius | Zoom level | Ortho4XP tiles |
|---|---|---|---|
| Curitiba (SBBI, SBCT) | 50 km | ZL18 | `-26-050`, `-26-049` |
| Ponta Grossa (SBPG) | 10 km | ZL18 | `-26-051` |
| Paranaguá (SSPG) | 10 km | ZL18 | `-26-049` |
| Rest of each tile | — | ZL14 | all three |
| Airports with an ICAO code, plus 1 NM | — | ZL19 (Bing's maximum here) | all three |

The areas, provider and zoom levels live in [areas.py](areas.py). The Curitiba circle reaches about 2 km into tile
`-25-050` at its northern edge; that sliver keeps the default scenery.

## What makes it less static

- **Elevation**: the mesh uses the [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/) 30 m DEM
  instead of Ortho4XP's default 90 m data, so the Serra do Mar and the valleys around Curitiba keep their relief.
- **Trees, houses, buildings and towers**: Ortho4XP replaces only the terrain mesh and its texture. The objects come
  back through the overlays (`yOrtho4XP_Overlays`), extracted from X-Plane 12's own global scenery: autogen
  buildings, forests, roads, power lines and obstacles stay where X-Plane puts them.
- **Water**: `water_tech` is `XP12`, so the bay of Paranaguá uses X-Plane 12 water.

## Build

You need Python 3 with Ortho4XP's dependencies (its `requirements.txt` plus GDAL and its Python bindings, for the
GeoTIFF DEM), [osmium-tool](https://osmcode.org/osmium-tool/), and about 45 GB free for the downloaded imagery and
the finished tiles (about 25 GB).

1. Clone Ortho4XP and install its dependencies.
2. Download the three Copernicus DEM tiles into one folder:

   ```bash
   for w in 049 050 051; do
     n=Copernicus_DSM_COG_10_S26_00_W${w}_00_DEM
     curl -fO "https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif"
   done
   ```

3. Download the [Geofabrik extract of southern Brazil](https://download.geofabrik.de/south-america/brazil/sul.html)
   (`sul-latest.osm.pbf`, about 450 MB). Ortho4XP normally asks public Overpass servers for roads, water and
   airports, but they rate-limit whole-tile queries; the script answers those queries from this file instead.
4. Run the build (mostly imagery download):

   ```bash
   ORTHO4XP_DIR=/path/to/Ortho4XP \
   XPLANE_ROOT="$XPLANE_ROOT" \
   DEM_DIR=/path/to/copernicus-dem \
   OSM_PBF=/path/to/sul-latest.osm.pbf \
   python3 build_tiles.py
   ```

   `--tiles -26-051` builds one tile; `--overlays-only` redoes only the overlays. To build faster, start one
   process per tile with `--tiles` and its own log, `> "$ORTHO4XP_DIR/build_-26-0xx.log"`; the tiles share no
   temporary files.
5. Follow the progress with `ORTHO4XP_DIR=/path/to/Ortho4XP python3 status.py --watch 30`: one bar per tile with
   the textures done against those its DSF needs, the size so far and the current step. The script writes the tile
   configs (`Ortho4XP_-26-0xx.cfg`) into Ortho4XP's `Tiles/` folder, so the GUI can reopen and tweak them.


## Install

Copy or link into `$XPLANE_ROOT/Custom Scenery/`:

- `Tiles/zOrtho4XP_-26-049`, `zOrtho4XP_-26-050`, `zOrtho4XP_-26-051`
- `yOrtho4XP_Overlays`

Order in `scenery_packs.ini`, top to bottom: custom airports, `*GLOBAL_AIRPORTS*`, libraries,
`yOrtho4XP_Overlays`, then the `zOrtho4XP_...` tiles. Set texture quality to High (see
[graphics-settings.md](../../docs/graphics-settings.md)).
