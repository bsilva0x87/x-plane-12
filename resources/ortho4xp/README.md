# Ortho4XP tiles: Curitiba region

Orthophoto tiles for VFR flights from SBBI, built with [Ortho4XP](https://github.com/oscarpilote/Ortho4XP). This
folder holds only what is needed to rebuild them. The imagery itself is not in the repo: it takes several GB and the
imagery provider's terms do not allow redistributing it.

## Coverage

| Area | Radius | Zoom level | Ortho4XP tiles |
|---|---|---|---|
| Curitiba (SBBI, SBCT) | 50 km | ZL18 | `-26-050`, `-26-049` |
| Quatro Barras, town centre | 1 NM | ZL19 | `-26-050` |
| Ponta Grossa (SBPG) | 10 km | ZL18 | `-26-051` |
| Paranaguá (SSPG) | 10 km | ZL18 | `-26-049` |
| Rest of each tile | — | ZL14 | all five |
| Airports with an ICAO code, plus 1 NM (includes Guaratuba, SSGB) | — | ZL19 (Bing's maximum here) | `-26-049`, `-26-050`, `-26-051` |
| Foz do Iguaçu (SBFI): half the runway plus 1 NM, then a ring to half the runway plus 5 km | 2.95 km, 6.1 km | ZL18, ZL17 | `-26-055` |
| Joinville (SBJV): half the runway plus 1 NM, then a ring to half the runway plus 5 km | 2.67 km, 5.8 km | ZL18, ZL17 | `-27-049` |

The areas, provider and zoom levels live in [areas.py](areas.py). The Curitiba circle reaches about 2 km into tile
`-25-050` at its northern edge; that sliver keeps the default scenery.

## What makes it less static

- **Elevation**: the mesh uses the [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/) 30 m DEM
  instead of Ortho4XP's default 90 m data, so the Serra do Mar and the valleys around Curitiba keep their relief.
- **Trees, houses, buildings and towers**: Ortho4XP replaces only the terrain mesh and its texture. The objects come
  back through the overlays (`yOrtho4XP_Overlays`), extracted from X-Plane 12's own global scenery: autogen
  buildings, forests, roads, power lines and obstacles stay where X-Plane puts them.
- **Water**: `water_tech` is `XP12`, so the bay of Paranaguá uses X-Plane 12 water.

## Run it again

Use this to rebuild after a fresh install, to pick up newer imagery or OpenStreetMap data, or after changing
[areas.py](areas.py). Expect about 1 hour with the three tiles in parallel, almost all of it imagery download.

### 1. Prerequisites (once)

- Python 3, Git, [GDAL](https://gdal.org) (command-line tools and `gdal-config`), and
  [osmium-tool](https://osmcode.org/osmium-tool/), from your package manager.
- About 45 GB free on the drive that holds Ortho4XP: about 24 GB of finished tiles (Curitiba 16 GB, Paranaguá
  5 GB, Ponta Grossa 1.5 GB), the downloaded imagery cache and the source data.

### 2. Ortho4XP (once)

```bash
git clone https://github.com/oscarpilote/Ortho4XP.git
cd Ortho4XP
python3 -m venv .venv
.venv/bin/pip install numpy shapely rtree pillow requests pyproj scikit-fmm setuptools wheel
.venv/bin/pip install --no-build-isolation "gdal==$(gdal-config --version)"
```

Python needs Tk support (Ortho4XP imports it even without the GUI). The GDAL bindings read the GeoTIFF DEM; without
them Ortho4XP flattens the terrain to sea level with only a warning in the log.

### 3. Source data (once, or to refresh)

```bash
# Elevation: Copernicus GLO-30, 30 m, one file per tile
mkdir -p Elevation_data/copernicus-glo30 && cd Elevation_data/copernicus-glo30
for n in S26_00_W049 S26_00_W050 S26_00_W051 S26_00_W055 S27_00_W049; do
  n=Copernicus_DSM_COG_10_${n}_00_DEM
  curl -fO "https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif"
done
cd ../..

# Roads, water and airports: Geofabrik extract of southern Brazil (about 450 MB, updated daily)
mkdir -p OSM_extract
curl -fL -o OSM_extract/sul-latest.osm.pbf \
  https://download.geofabrik.de/south-america/brazil/sul-latest.osm.pbf
```

Ortho4XP normally asks public Overpass servers for the OpenStreetMap data, but they rate-limit whole-tile queries.
With `OSM_PBF` set, `build_tiles.py` answers those queries from the Geofabrik file through osmium instead.

To refresh OpenStreetMap data, download the extract again and delete `OSM_extract/tile_*.osm.pbf` and
`OSM_data/`. To refresh imagery, delete `Orthophotos/` and the tiles' `textures/` folders.

### 4. Build

Close X-Plane first if the tiles are already installed: the build rewrites files X-Plane reads. Then, from the
Ortho4XP folder, start one process per tile:

```bash
export ORTHO4XP_DIR="$PWD"
export XPLANE_ROOT="/path/to/X-Plane 12"
export DEM_DIR="$PWD/Elevation_data/copernicus-glo30"
export OSM_PBF="$PWD/OSM_extract/sul-latest.osm.pbf"
REPO=/path/to/x-plane-12
for t in -26-049 -26-050 -26-051 -26-055 -27-049; do
  .venv/bin/python -u "$REPO/resources/ortho4xp/build_tiles.py" --tiles "$t" > "build_$t.log" 2>&1 &
done
wait
```

Each log ends with `done`. Look for `Crash` or `Traceback` if one does not; a rerun skips the textures that are
already finished. Other options: `--overlays-only` redoes only the overlays, `--skip-overlays` skips them. The
script also writes each tile's config (`Tiles/zOrtho4XP_-26-0xx/Ortho4XP_-26-0xx.cfg`), so the Ortho4XP GUI can
reopen and tweak a tile.

Ortho4XP leaves `.bak` copies of the configs and DSFs; delete them when the build is done:

```bash
find Tiles yOrtho4XP_Overlays -name "*.bak" -delete
```

### 5. Install

With X-Plane closed, link the tiles and copy the overlays into `$XPLANE_ROOT/Custom Scenery/`:

```bash
CS="$XPLANE_ROOT/Custom Scenery"
for t in -26-049 -26-050 -26-051 -26-055 -27-049; do ln -sfn "$PWD/Tiles/zOrtho4XP_$t" "$CS/zOrtho4XP_$t"; done
mkdir -p "$CS/yOrtho4XP_Overlays/Earth nav data"
cp -R "yOrtho4XP_Overlays/Earth nav data/" "$CS/yOrtho4XP_Overlays/Earth nav data/"
```

Order in `scenery_packs.ini`, top to bottom: custom airports, `*GLOBAL_AIRPORTS*`,
[X-WORLD America](../../docs/southern-brazil-scenery.md#simheaven-x-world-america) if installed, libraries,
`yOrtho4XP_Overlays`, then the `zOrtho4XP_...` tiles:

```
SCENERY_PACK Custom Scenery/yOrtho4XP_Overlays/
SCENERY_PACK Custom Scenery/zOrtho4XP_-26-049/
SCENERY_PACK Custom Scenery/zOrtho4XP_-26-050/
SCENERY_PACK Custom Scenery/zOrtho4XP_-26-051/
SCENERY_PACK Custom Scenery/zOrtho4XP_-26-055/
SCENERY_PACK Custom Scenery/zOrtho4XP_-27-049/
```

Set texture quality to the maximum (see [graphics-settings.md](../../docs/graphics-settings.md)). After the first
flight, `Log.txt` should list a `DSF load time` line for each `zOrtho4XP` tile and no `E/SCN` errors.

### Known issues

The Geofabrik extract covers Brazil only, so on tile `-26-055` the Argentine and Paraguayan side of the border has
no OpenStreetMap water or roads in the mesh; the imagery still shows them.

OpenStreetMap's coastline is cut at the eastern edge of tile `-26-049` (near 48° W, east of Ilha do Mel), and
Ortho4XP reports it during step 1. Check the sea there; the bay of Paranaguá is not affected.
