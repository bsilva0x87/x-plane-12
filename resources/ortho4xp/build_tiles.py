#!/usr/bin/env python3
"""Build the Curitiba region Ortho4XP tiles and their overlays.

Run from anywhere:

    ORTHO4XP_DIR=/path/to/Ortho4XP \
    XPLANE_ROOT="/path/to/X-Plane 12" \
    DEM_DIR=/path/to/copernicus-glo30 \
    OSM_PBF=/path/to/sul-latest.osm.pbf \
    python3 build_tiles.py [--tiles -26-050 ...] [--overlays-only]

ORTHO4XP_DIR is an Ortho4XP checkout (github.com/oscarpilote/Ortho4XP) with its
Python dependencies installed. DEM_DIR holds the Copernicus GLO-30 tiles named
Copernicus_DSM_COG_10_S26_00_W0xx_00_DEM.tif and OSM_PBF is a Geofabrik
extract that covers the tiles (see README.md); without OSM_PBF the public
Overpass servers are used. osmium-tool must be on the PATH. Nothing here
writes into X-Plane: copy or link the results into Custom Scenery afterwards.
"""
import argparse
import math
import subprocess
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from areas import (AREAS, TILES, AIRPORT_COVER_TILES, AIRPORTS, PROVIDER, BASE_ZL, AIRPORT_ZL,
                   AIRPORT_EXTENT_KM, SINGLE_AIRPORT_ZL, SINGLE_AIRPORT_RING_ZL,
                   SINGLE_AIRPORT_RING_KM)  # noqa: E402

TILE_SETTINGS = {
    "default_website": PROVIDER,
    "default_zl": BASE_ZL,
    "cover_airports_with_highres": "ICAO",
    "cover_zl": AIRPORT_ZL,
    "cover_extent": AIRPORT_EXTENT_KM,
    "water_tech": "XP12",
    "mesh_zl": 19,
    "curvature_tol": 2.0,
    "limit_tris": 3.0,
    "road_level": 1,
}


def circle(lat, lon, radius_km, points=72):
    """Closed polygon as Ortho4XP wants it: [lat0, lon0, lat1, lon1, ...]."""
    dlat = radius_km / 111.32
    dlon = radius_km / (111.32 * math.cos(math.radians(lat)))
    poly = []
    for i in range(points + 1):
        a = 2 * math.pi * i / points
        poly += [round(lat + dlat * math.sin(a), 6), round(lon + dlon * math.cos(a), 6)]
    return poly


def touches(poly, lat, lon):
    lats, lons = poly[0::2], poly[1::2]
    return min(lats) < lat + 1 and max(lats) > lat and min(lons) < lon + 1 and max(lons) > lon


def tile_name(lat, lon):
    return f"{lat:+03d}{lon:+04d}"


def dem_file(dem_dir, lat, lon):
    ns = "S" if lat < 0 else "N"
    ew = "W" if lon < 0 else "E"
    return os.path.join(
        dem_dir, f"Copernicus_DSM_COG_10_{ns}{abs(lat):02d}_00_{ew}{abs(lon):03d}_00_DEM.tif"
    )


def local_overpass(pbf, work_dir):
    """Stand-in for O4_OSM_Utils.get_overpass_data backed by osmium-tool.

    Ortho4XP asks for one tag filter at a time (for example
    'way["highway"="motorway"]') over a whole 1° tile, with members and nodes
    included, and expects OSM XML back. osmium extract cuts the tile once with
    the "smart" strategy (complete ways and multipolygons); osmium
    tags-filter then returns the matching objects plus what they reference.
    """
    os.makedirs(work_dir, exist_ok=True)

    def to_filter(q):
        kind, rest = q.split("[", 1)
        parts = rest.rstrip("]").split('"')
        key = parts[1]
        value = parts[3] if len(parts) > 3 else None
        return kind[0] + "/" + key + ("=" + value if value else "")

    def get(query, bbox, server_code=None):
        lat, lon = int(round(bbox[0])), int(round(bbox[1]))
        tile_pbf = os.path.join(work_dir, f"tile_{tile_name(lat, lon)}.osm.pbf")
        if not os.path.isfile(tile_pbf):
            subprocess.run(
                ["osmium", "extract", "-s", "smart", "-b", f"{lon},{lat},{lon + 1},{lat + 1}",
                 pbf, "-o", tile_pbf, "--overwrite"],
                check=True,
            )
        queries = [query] if isinstance(query, str) else list(query)
        out = subprocess.run(
            ["osmium", "tags-filter", tile_pbf, *[to_filter(q) for q in queries], "-f", "osm", "-o", "-"],
            check=True, capture_output=True,
        ).stdout
        print("        local OSM:", ", ".join(queries), len(out) // 1024, "kB", flush=True)
        return out

    return get


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tiles", nargs="*", help="only these tiles, e.g. -26-050")
    parser.add_argument("--overlays-only", action="store_true")
    parser.add_argument("--skip-overlays", action="store_true")
    args = parser.parse_args()

    o4 = os.environ["ORTHO4XP_DIR"]
    xp = os.environ["XPLANE_ROOT"]
    dem_dir = os.environ["DEM_DIR"]
    osm_pbf = os.environ.get("OSM_PBF")
    overlay_src = os.path.join(xp, "Global Scenery", "X-Plane 12 Global Scenery")

    # Ortho4XP resolves its folders relative to the working directory and
    # reads the global Ortho4XP.cfg at import time.
    os.chdir(o4)
    with open("Ortho4XP.cfg", "w") as f:
        f.write(f"custom_overlay_src={overlay_src}\n")
        f.write("verbosity=1\ncleaning_level=1\nmax_convert_slots=4\n")
    sys.path[:0] = [os.path.join(o4, "src"), os.path.join(o4, "Providers")]
    import O4_Imagery_Utils as IMG
    import O4_Vector_Map as VMAP
    import O4_Mesh_Utils as MESH
    import O4_Mask_Utils as MASK
    import O4_Tile_Utils as TILE
    import O4_Overlay_Utils as OVL
    import O4_OSM_Utils as OSM
    import O4_Config_Utils as CFG

    if osm_pbf:
        # Answer Ortho4XP's Overpass queries from a local OpenStreetMap
        # extract: the public Overpass servers rate-limit whole-tile queries.
        OSM.get_overpass_data = local_overpass(osm_pbf, os.path.join(o4, "OSM_extract"))

    import O4_File_Names as FNAMES

    # Ortho4XP.py's own entry point creates its work folders (tmp, OSM_data,
    # Orthophotos, ...); this script bypasses it, so do the same here.
    for d in (FNAMES.Preview_dir, FNAMES.Provider_dir, FNAMES.Extent_dir, FNAMES.Filter_dir,
              FNAMES.OSM_dir, FNAMES.Mask_dir, FNAMES.Imagery_dir, FNAMES.Elevation_dir,
              FNAMES.Geotiff_dir, FNAMES.Patch_dir, FNAMES.Tile_dir, FNAMES.Tmp_dir):
        os.makedirs(d, exist_ok=True)

    IMG.initialize_extents_dict()
    IMG.initialize_color_filters_dict()
    IMG.initialize_providers_dict()
    IMG.initialize_combined_providers_dict()

    zones = [(circle(lat, lon, r), zl, PROVIDER, name) for name, lat, lon, r, zl in AREAS]
    # Earlier zones win where they overlap, so each aerodrome's inner circle
    # comes before its ring.
    for icao, lat, lon, rwy in AIRPORTS:
        zones.append((circle(lat, lon, rwy / 2 + AIRPORT_EXTENT_KM), SINGLE_AIRPORT_ZL, PROVIDER, icao))
        zones.append(
            (circle(lat, lon, rwy / 2 + SINGLE_AIRPORT_RING_KM), SINGLE_AIRPORT_RING_ZL, PROVIDER, icao + " ring")
        )
    for lat, lon in TILES:
        name = tile_name(lat, lon)
        if args.tiles and name not in args.tiles:
            continue
        if not args.overlays_only:
            tile = CFG.Tile(lat, lon, "")
            for key, value in TILE_SETTINGS.items():
                setattr(tile, key, value)
            if (lat, lon) not in AIRPORT_COVER_TILES:
                tile.cover_airports_with_highres = "False"
            tile.custom_dem = dem_file(dem_dir, lat, lon)
            tile.zone_list = [(p, zl, prov) for p, zl, prov, _ in zones if touches(p, lat, lon)]
            print(name, "zones:", [z[3] for z in zones if touches(z[0], lat, lon)], flush=True)
            tile.make_dirs()
            tile.write_to_config()
            VMAP.build_poly_file(tile)
            MESH.build_mesh(tile)
            MASK.build_masks(tile)
            TILE.build_tile(tile)
        if not args.skip_overlays:
            OVL.build_overlay(lat, lon)
    print("done", flush=True)


if __name__ == "__main__":
    main()
