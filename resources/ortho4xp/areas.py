"""Areas covered by the Curitiba region orthophotos.

Each area is a circle (centre in decimal degrees, radius in km) drawn at a
higher zoom level over a lower-resolution base that fills the rest of the tile.
"""

AREAS = [
    # name, latitude (°), longitude (°), radius (km), zoom level
    ("Curitiba", -25.4284, -49.2733, 50, 18),
    ("Ponta Grossa", -25.0950, -50.1619, 10, 18),
    ("Paranagua", -25.5205, -48.5095, 10, 18),
]

# Ortho4XP tiles (south-west corner) that the circles touch. The Curitiba
# circle reaches about 2 km into -25-050 at its northern edge; that sliver is
# left to the default scenery.
TILES = [(-26, -51), (-26, -50), (-26, -49)]

PROVIDER = "BI"     # Bing imagery, as listed in Ortho4XP's Providers/Global
BASE_ZL = 14        # rest of each tile
AIRPORT_ZL = 19     # airports with an ICAO code, 1 NM around the boundary
AIRPORT_EXTENT_KM = 1.852
