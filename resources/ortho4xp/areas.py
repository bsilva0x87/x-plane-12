"""Areas covered by the Curitiba region orthophotos.

Each area is a circle (centre in decimal degrees, radius in km) drawn at a
higher zoom level over a lower-resolution base that fills the rest of the tile.
"""

AREAS = [
    # name, latitude (°), longitude (°), radius (km), zoom level
    # Earlier areas win where they overlap, so small high-zoom spots go first.
    ("Quatro Barras", -25.3672, -49.0767, 1.852, 19),
    ("Curitiba", -25.4284, -49.2733, 50, 18),
    ("Ponta Grossa", -25.0950, -50.1619, 10, 18),
    ("Paranagua", -25.5205, -48.5095, 10, 18),
]

# Ortho4XP tiles (south-west corner) that the circles touch. The Curitiba
# circle reaches about 2 km into -25-050 at its northern edge; that sliver is
# left to the default scenery.
TILES = [(-26, -51), (-26, -50), (-26, -49), (-26, -55), (-27, -49)]

# Tiles where every airport with an ICAO code gets AIRPORT_ZL within
# AIRPORT_EXTENT_KM of its boundary (Guaratuba, SSGB, is covered this way in
# -26-049). Other tiles only get the airports listed in AIRPORTS.
AIRPORT_COVER_TILES = [(-26, -51), (-26, -50), (-26, -49)]

# Single aerodromes on their own tiles, centred on the runway midpoint: ZL18
# out to half the longest runway plus 1 NM, then a ZL17 ring out to half the
# runway plus 5 km.
AIRPORTS = [
    # ICAO, latitude (°), longitude (°), longest runway (km)
    ("SBFI", -25.59583, -54.48729, 2.20),  # Foz do Iguaçu, tile -26-055
    ("SBJV", -26.22444, -48.79741, 1.64),  # Joinville, tile -27-049
]

PROVIDER = "BI"     # Bing imagery, as listed in Ortho4XP's Providers/Global
BASE_ZL = 14        # rest of each tile
AIRPORT_ZL = 19     # airports with an ICAO code, 1 NM around the boundary
AIRPORT_EXTENT_KM = 1.852

SINGLE_AIRPORT_ZL = 18
SINGLE_AIRPORT_RING_ZL = 17
SINGLE_AIRPORT_RING_KM = 5.0
