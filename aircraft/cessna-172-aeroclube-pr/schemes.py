"""The two paint schemes, traced from photos of the real aircraft and fitted to the Cessna 172.

The photos show Cessna 150/152s, so every shape was warped onto the 172 through common landmarks (spinner, cowling,
windshield, door, wing strut, tail) and then written down in meters: `z` aft, `y` up, as in the OBJ files.
"""

from __future__ import annotations

from shapes import Canvas, curve, unit

FAR = 9.0                                    # beyond the canvas on any side
NOSE_PANT = (-0.67, 0.10, -1.20, -0.915)     # z0, z1, y0, y1 of the wheel fairings
MAIN_PANT = (0.93, 1.87, -1.17, -0.775)

# ---------------------------------------------------------------- shared design -------------------
# Both aircraft wear the same eagle: an outlined head on the cowling whose feathers run back over the door.
BEAK = (-0.622, -0.140)
EAGLE_TOP = [BEAK, *curve([(-0.612, -0.065), (-0.596, -0.018), (-0.568, 0.012), (-0.530, 0.024), (-0.510, 0.042),
                           (-0.502, 0.085), (-0.494, 0.130), (-0.474, 0.166), (-0.435, 0.184), (-0.350, 0.195)]),
             (-0.252, 0.206), (-0.287, 0.172), *curve([(-0.200, 0.108), (-0.100, 0.052), (0.000, -0.006), (0.090, -0.056)]),
             (0.172, -0.103)]
EAGLE_BACK = [(0.172, -0.103), *curve([(0.080, -0.116), (0.000, -0.142), (-0.055, -0.182), (-0.086, -0.240),
                                       (-0.094, -0.320), (-0.082, -0.420), (-0.062, -0.520), (-0.050, -0.590)])]
EAGLE_THROAT = [BEAK, *curve([(-0.600, -0.092), (-0.555, -0.074), (-0.505, -0.068), (-0.462, -0.080), (-0.430, -0.112),
                              (-0.412, -0.165), (-0.405, -0.225), (-0.412, -0.300)]), (-0.416, -0.315), (-0.383, -0.385)]
EAGLE_EYE = [(-0.474, 0.092), (-0.430, 0.097), (-0.388, 0.112), (-0.412, 0.072), (-0.432, 0.060), (-0.448, 0.068)]
NECK_FRONT = [(-0.405, -0.310), (-0.240, -0.640)]   # edge between the chin color and the white neck
OUTLINE = 0.024


def shift(points, dy):
    return [(p[0], p[1] + dy) for p in points]


def eagle(c, color, dy=0.0, tail=()):
    """Outlined eagle head in one stroke: throat, beak, crown, nape and the back of the neck, plus `tail` points."""
    c.stroke(shift([*EAGLE_THROAT[::-1], *EAGLE_TOP[1:], *EAGLE_BACK[1:], *tail], dy), OUTLINE, color)
    c.polygon(shift(EAGLE_EYE, dy), color)


# The club eagle, redrawn for the fin of PR-JSS, where it is far larger than the logo file allows. Points are in
# sevenths of a logo pixel, eagle facing left as in the logo; feathers are cut out of the wings by tapered gaps.
FIN_REAR_WING = [(788, 36), (1400, 20), (1335, 96), (1278, 156), (1206, 212), (1150, 246), (1104, 280), (1012, 238),
                 *curve([(1012, 246), (962, 282), (900, 312), (840, 332), (780, 340), (716, 334)]), (690, 166),
                 (716, 134), (770, 108), (786, 82)]
FIN_REAR_GAPS = [  # from the shoulder to the tip of the feathers
    [(800, 62), (1345, 97)], [(850, 92), (1290, 159)], [(850, 112), (1218, 214)], [(840, 126), (1162, 250)],
    [(822, 134), (1016, 244)], [(800, 136), (972, 288)], [(778, 142), (918, 314)], [(752, 148), (858, 336)],
    [(728, 158), (800, 346)], [(706, 170), (752, 346)]]
FIN_REAR_ARCS = [curve([(1108, 118), (1082, 176), (1030, 232), (1008, 252)]),
                 curve([(976, 212), (930, 252), (860, 284), (790, 302), (706, 306)])]
FIN_FRONT_WING = [(50, 20), (468, 40), (456, 76), (470, 92), (532, 96), (556, 126), (560, 168), (612, 226), (680, 292),
                  (672, 318), *curve([(660, 320), (580, 322), (520, 300), (470, 262)]), (446, 268), (318, 206), (262, 224)]
FIN_FRONT_GAPS = [
    [(450, 62), (112, 84)], [(452, 78), (156, 134)], [(464, 92), (206, 184)], [(480, 104), (300, 208)],
    [(500, 108), (376, 240)], [(520, 112), (430, 272)], [(540, 130), (476, 290)], [(556, 160), (524, 312)],
    [(588, 204), (572, 328)], [(622, 240), (628, 328)]]
FIN_FRONT_ARCS = [curve([(326, 96), (380, 168), (430, 226), (470, 272)])]
FIN_LINES = [
    [*curve([(476, 98), (462, 74), (480, 56), (512, 46), (516, 26), (540, 10), (580, 8), (614, 10)]), (628, 2)],
    [(612, 8), (650, 42), (744, 100)],
    [*curve([(744, 100), (700, 122), (686, 158)]), (690, 190), (712, 300)],
    [(476, 98), (500, 90), (532, 92)]]
FIN_EYE = [(528, 34), (576, 36), (550, 56)]
FIN_TAIL = [(1004, 280), (1118, 310), (1050, 324), (1066, 336), (1012, 338), (1036, 354), (972, 350), (996, 380),
            (948, 366), (956, 394), (880, 336), (950, 306)]


def fin_eagle(c, z0, y_top, scale, ink, paint):
    """Draw the club eagle with its tail feathers at (z0, ...) and its head aft, `scale` meters per unit."""
    def at(points):
        return [(z0 + (1118 - x) * scale, y_top - y * scale) for x, y in points]

    def gap(a, b, w0, w1):
        (z1, y1), (z2, y2) = at([a, b])
        n = ((z2 - z1) ** 2 + (y2 - y1) ** 2) ** 0.5
        u, v = -(y2 - y1) / n * scale / 2, (z2 - z1) / n * scale / 2
        c.polygon([(z1 + u * w0, y1 + v * w0), (z2 + u * w1, y2 + v * w1), (z2 - u * w1, y2 - v * w1),
                   (z1 - u * w0, y1 - v * w0)], paint)

    for wing, gaps, arcs in ((FIN_REAR_WING, FIN_REAR_GAPS, FIN_REAR_ARCS),
                             (FIN_FRONT_WING, FIN_FRONT_GAPS, FIN_FRONT_ARCS)):
        c.polygon(at(wing), ink)
        for a, b in gaps:
            gap(a, b, 3, 17)
        for arc in arcs:
            c.stroke(at(arc), 15 * scale, paint)
    for line in FIN_LINES:
        c.stroke(at(line), 8 * scale, ink)
    c.polygon(at(FIN_EYE), ink)
    c.polygon(at(FIN_TAIL), ink)


# ---------------------------------------------------------------- PR-JSS --------------------------
class JSS:
    livery = "Aeroclube PR-JSS"
    WHITE, YELLOW, BLUE, GOLD, BLACK = (250, 250, 250), (250, 184, 18), (20, 52, 124), (222, 154, 22), (22, 20, 22)
    GRAY = (196, 196, 188)
    spinner = YELLOW
    wing_tip = None
    DY = -0.045                               # the eagle sits a little lower than on PR-BBE

    # lower edge of the yellow on the cowling, from the air intake to a point at the windshield
    COWL_TOP = curve([(-0.95, -0.165), (-0.90, -0.075), (-0.82, 0.010), (-0.72, 0.090), (-0.60, 0.165), (-0.48, 0.215),
                      (-0.34, 0.255), (-0.18, 0.290), (0.02, 0.330)])
    CHIN = curve([(-0.95, -0.165), (-0.91, -0.255), (-0.84, -0.320), (-0.74, -0.362), (-0.60, -0.390), (-0.48, -0.410),
                  (-0.385, -0.430)])
    BAND_TOP = curve([(0.30, -0.735), (0.70, -0.680), (1.00, -0.615), (1.25, -0.540), (1.50, -0.430), (2.00, -0.195),
                      (2.50, 0.022), (2.80, 0.118), (3.00, 0.170), (3.25, 0.250), (3.50, 0.310), (3.75, 0.350),
                      (4.00, 0.378), (4.50, 0.432), (4.85, 0.468)])
    BAND_BOTTOM = curve([(0.30, -0.780), (0.80, -0.735), (1.10, -0.680), (1.30, -0.640), (1.50, -0.585), (2.00, -0.350),
                         (2.50, -0.110), (2.80, -0.012), (3.00, 0.045), (3.25, 0.140), (3.50, 0.215), (3.75, 0.275),
                         (4.00, 0.322), (4.50, 0.408), (4.85, 0.466)])
    TAIL_BASE = [(3.00, 0.303), (3.50, 0.288), (4.10, 0.264), (5.12, 0.224), (5.50, 0.170), (5.80, 0.105), (5.80, -0.40)]
    # blue feathers: blunt, slanted front ends and a long taper aft
    FEATHERS = [
        [(0.505, -0.008), (1.00, -0.012), (1.93, -0.026), (1.00, -0.052), (0.465, -0.048)],
        [(0.440, -0.066), (1.00, -0.108), (1.66, -0.188), (1.00, -0.148), (0.395, -0.102)],
        [(0.375, -0.120), (0.85, -0.205), (1.33, -0.316), (0.83, -0.244), (0.325, -0.150)],
        [(0.265, -0.172), (0.60, -0.292), (0.95, -0.432), (0.58, -0.332), (0.200, -0.190)],
        [(0.120, -0.214), (0.38, -0.365), (0.66, -0.530), (0.36, -0.402), (0.070, -0.240)],
        [(0.000, -0.258), (0.18, -0.418), (0.34, -0.575), (0.15, -0.448), (-0.028, -0.288)],
        [(-0.040, -0.345), (0.06, -0.470), (0.21, -0.612), (0.02, -0.488), (-0.034, -0.408)],
    ]

    @classmethod
    def paint(cls, side, emblem):
        c = Canvas(side, cls.WHITE)
        dy = cls.DY
        # nose
        c.polygon([(-FAR, cls.COWL_TOP[0][1]), *cls.COWL_TOP, (0.02, FAR), (-FAR, FAR)], cls.YELLOW)
        neck = shift(NECK_FRONT, dy)
        c.polygon([(-FAR, cls.CHIN[0][1]), *cls.CHIN, *neck, (-0.215, -0.86), (-FAR, -0.86)], cls.BLUE)
        # tail, then the blue band that crosses it
        c.polygon([*cls.TAIL_BASE, (FAR, -0.40), (FAR, FAR), (3.00, FAR)], cls.YELLOW)
        c.polygon([*cls.BAND_TOP, *cls.BAND_BOTTOM[::-1]], cls.BLUE)
        # eagle and feathers
        eagle(c, cls.BLUE, dy, tail=curve([(-0.050, -0.590), (-0.052, -0.625), (-0.075, -0.655)])[1:])
        for f in cls.FEATHERS:
            c.polygon(f, cls.BLUE)
        # club eagle, cropped by the fin: tail feathers at the leading edge, head toward the rudder
        fin_eagle(c, 5.36, 1.165, 0.00153, cls.BLACK, cls.YELLOW)
        c.text("AEROCLUBE DO PARANÁ", 5.78, 0.420, 0.048, cls.GRAY, "DIN Alternate Bold.ttf", spacing=0.05)
        # lettering
        c.letters("PR-JSS", 4.05, -0.225, cls.GOLD, height=0.32, width=0.220, weight=0.052, gap=0.058, cut=0.075,
                  rounded=True, slant=0.22)
        c.text("INSTRUÇÃO", 1.95, 0.062, 0.045, cls.GOLD, "Arial Narrow Bold Italic.ttf", spacing=0.05)
        c.polygon([(0.78, -0.013), (1.02, -0.013), (1.02, -0.042), (0.78, -0.042)], cls.BLACK)
        c.text("CESSNA 172", 0.90, -0.0275, 0.016, cls.GOLD, "Arial Narrow Bold.ttf", spacing=0.08)
        for box in (NOSE_PANT, MAIN_PANT):
            cls.wheel_fairing(c, box, emblem, side)
        return c.img

    @classmethod
    def wheel_fairing(cls, c, box, emblem, side):
        c.polygon(unit([(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)], box), cls.WHITE)
        edge = curve([(0.36, 1.10), (0.285, 0.92), (0.25, 0.70), (0.27, 0.50), (0.36, 0.34), (0.52, 0.24), (0.72, 0.18),
                      (0.90, 0.15), (1.10, 0.14)])
        c.polygon(unit([(-0.1, 1.10), *edge, (1.1, -0.1), (-0.1, -0.1)], box), cls.BLUE)
        c.stroke(unit(edge, box), 0.030, cls.YELLOW)
        m = emblem.mask(emblem.eagle, (box[1] - box[0]) * 0.27)
        (z, y), = unit([(0.56, 0.52)], box)
        c.paste(m, z, y, cls.BLUE, mirror=side == "right")


# ---------------------------------------------------------------- PR-BBE --------------------------
class BBE:
    livery = "Aeroclube PR-BBE"
    WHITE, GREEN, DARK = (250, 250, 250), (0, 142, 50), (9, 54, 35)
    YELLOW, BLACK, GOLD = (226, 190, 30), (18, 18, 18), (205, 170, 80)
    spinner = DARK
    wing_tip = DARK

    COWL_TOP = curve([(-0.96, -0.120), (-0.90, -0.025), (-0.80, 0.050), (-0.70, 0.115), (-0.60, 0.180), (-0.48, 0.232),
                      (-0.34, 0.268), (-0.18, 0.297), (0.02, 0.330)])
    CHIN = curve([(-0.96, -0.120), (-0.90, -0.205), (-0.82, -0.258), (-0.70, -0.300), (-0.60, -0.322), (-0.50, -0.350),
                  (-0.402, -0.376)])
    NECK_BACK = curve([(-0.058, -0.540), (-0.056, -0.590), (-0.078, -0.628), (-0.125, -0.648), (-0.185, -0.650),
                       (-0.240, -0.635)])
    # under the windows: white cabin above, green below
    SILL = [(0.575, 0.104), (1.62, 0.104), (2.36, 0.165), (2.60, 0.262), (2.72, 0.290)]
    # front edge of the green on the door, where the feathers start
    FRONT = [(0.575, 0.104), (0.535, 0.022), (0.505, -0.022), (0.440, -0.066), (0.325, -0.114), (0.180, -0.162),
             (0.040, -0.196), (-0.005, -0.214)]
    FEATHERS = [
        [(0.500, 0.020), (0.80, 0.030), (1.20, 0.004), (1.60, -0.004), (2.02, -0.002), (1.60, -0.030), (1.20, -0.034),
         (0.80, -0.022), (0.470, -0.022)],
        [(0.470, -0.034), (0.85, -0.046), (1.67, -0.150), (0.85, -0.092), (0.400, -0.066)],
        [(0.410, -0.078), (0.75, -0.136), (1.46, -0.272), (0.75, -0.180), (0.300, -0.112)],
        [(0.310, -0.120), (0.60, -0.232), (0.98, -0.366), (0.60, -0.276), (0.210, -0.146)],
        [(0.180, -0.158), (0.40, -0.318), (0.62, -0.475), (0.38, -0.352), (0.080, -0.180)],
        [(0.050, -0.190), (0.18, -0.360), (0.31, -0.512), (0.15, -0.386), (-0.020, -0.214)],
    ]
    CRESCENT = [*curve([(0.060, -0.122), (-0.020, -0.156), (-0.084, -0.240), (-0.090, -0.320), (-0.054, -0.420),
                        (0.024, -0.525)]),
                *curve([(0.024, -0.525), (-0.012, -0.420), (-0.030, -0.330), (-0.022, -0.262), (0.004, -0.212),
                        (0.080, -0.170)])]
    BAND_TOP = curve([(0.30, -0.735), (0.70, -0.675), (1.00, -0.605), (1.25, -0.540), (1.50, -0.445), (2.00, -0.155),
                      (2.50, 0.062), (2.80, 0.180), (3.00, 0.248), (3.25, 0.303), (3.50, 0.338), (4.00, 0.410),
                      (4.60, 0.520), (5.10, 0.700)])
    BAND_BOTTOM = curve([(0.30, -0.760), (0.80, -0.705), (1.10, -0.655), (1.30, -0.625), (1.50, -0.578), (2.00, -0.335),
                         (2.50, -0.100), (2.80, 0.045), (3.00, 0.140), (3.25, 0.215), (3.50, 0.265), (4.00, 0.335),
                         (4.60, 0.418), (4.90, 0.468), (5.10, 0.530)])

    @classmethod
    def paint(cls, side, emblem):
        c = Canvas(side, cls.WHITE)
        # nose
        c.polygon([(-FAR, cls.COWL_TOP[0][1]), *cls.COWL_TOP, (0.02, FAR), (-FAR, FAR)], cls.DARK)
        c.polygon([(-FAR, cls.CHIN[0][1]), *cls.CHIN, *NECK_FRONT, (-0.24, -0.86), (-FAR, -0.86)], cls.GREEN)
        # green cabin sides, spine and belly
        c.polygon([*cls.SILL, (2.72, FAR), (FAR, FAR), (FAR, -0.86), (-0.25, -0.86), *cls.NECK_BACK[::-1],
                   *EAGLE_BACK[:0:-1], *cls.FRONT[::-1]], cls.GREEN)
        c.polygon(cls.CRESCENT, cls.WHITE)
        for f in cls.FEATHERS:
            c.polygon(f, cls.WHITE)
        # dark green tail behind the white band
        c.polygon([*cls.BAND_BOTTOM, (5.10, FAR), (FAR, FAR), (FAR, -0.86), (0.30, -0.86)], cls.DARK)
        c.polygon([*cls.BAND_TOP, *cls.BAND_BOTTOM[::-1]], cls.WHITE)
        eagle(c, cls.GREEN)
        # tail lettering, along the leading edge of the fin, and club emblem on the rudder
        c.text("AEROCLUBE DO PARANÁ", 5.905, 0.800, 0.066, cls.WHITE, "DIN Alternate Bold.ttf", spacing=0.05,
               angle=-57)
        c.paste(emblem.mask(emblem.full, 0.215), 6.525, 1.270, cls.WHITE)
        c.text("Cessna", 6.500, 1.455, 0.048, cls.WHITE, "SnellRoundhand.ttc", words=("Bold",))
        # lettering
        c.letters("PR-BBE", 3.86, -0.225, cls.WHITE, height=0.33, width=0.220, weight=0.053, gap=0.056, cut=0.055)
        c.text("INSTRUÇÃO", 1.95, 0.062, 0.050, cls.WHITE, "Arial Narrow Bold Italic.ttf", spacing=0.05)
        c.polygon([(0.78, 0.020), (1.02, 0.020), (1.02, -0.009), (0.78, -0.009)], cls.BLACK)
        c.text("CESSNA 172", 0.90, 0.0055, 0.016, cls.GOLD, "Arial Narrow Bold.ttf", spacing=0.08)
        c.polygon([(2.80, -0.010), (2.86, -0.010), (2.86, -0.095), (2.80, -0.095)], cls.YELLOW)
        c.stroke([(2.812, -0.070), (2.83, -0.030), (2.848, -0.070), (2.812, -0.070)], 0.004, cls.BLACK)
        for box in (NOSE_PANT, MAIN_PANT):
            cls.wheel_fairing(c, box)
        return c.img

    @classmethod
    def wheel_fairing(cls, c, box):
        top = curve([(-0.10, 0.55), (0.05, 0.56), (0.25, 0.545), (0.50, 0.46), (0.75, 0.37), (1.10, 0.31)])
        low = curve([(-0.10, 0.69), (0.05, 0.71), (0.25, 0.70), (0.50, 0.61), (0.75, 0.51), (1.10, 0.43)])
        c.polygon(unit([(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)], box), cls.GREEN)
        c.polygon(unit([*low, (1.1, 1.1), (-0.1, 1.1)], box), cls.DARK)
        c.polygon(unit([*top, *low[::-1]], box), cls.WHITE)

    @classmethod
    def wing_tip_title(cls, c):
        """`cessna` on the outer edge of the wing tips; the canvas is the same side view."""
        c.letters("cessna", 1.42, 0.780, cls.WHITE, height=0.036, width=0.050, weight=0.0095, gap=0.011, cut=0.011,
                  rounded=True, slant=0.12)


SCHEMES = {"pr-jss": JSS, "pr-bbe": BBE}
