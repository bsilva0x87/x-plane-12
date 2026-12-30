"""The two paint schemes, traced from photos of the real aircraft and fitted to the Cessna 172.

The photos show Cessna 150/152s, so every shape was warped onto the 172 through common landmarks (spinner, cowling,
windshield, door, wing strut, tail) and then written down in meters: `z` aft, `y` up, as in the OBJ files.
"""

from __future__ import annotations

import numpy as np

from shapes import Canvas, curve, offset, unit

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


# The club eagle on the fin and rudder of PR-JSS, traced from a photo of the tail. The front wing hangs from the shoulder
# along the leading edge; the rear one opens over the rudder. Shapes that reach the trailing edge run past it.
FIN_FRONT_WING = [
    [(5.640, 1.011), (5.652, 1.010), (5.460, 0.745), (5.393, 0.765)],
    [(5.668, 1.010), (5.688, 1.011), (5.560, 0.724), (5.492, 0.739)],
    [(5.708, 1.008), (5.732, 0.996), (5.662, 0.713), (5.602, 0.718)],
    [(5.750, 0.988), (5.768, 0.970), (5.753, 0.711), (5.693, 0.711)],
    [(5.785, 0.962), (5.810, 0.935), (5.842, 0.712), (5.788, 0.712)],
    [(5.368, 0.737), (5.430, 0.718), (5.400, 0.685), (5.335, 0.702)],
    [(5.473, 0.706), (5.550, 0.693), (5.533, 0.661), (5.448, 0.671)],
    [(5.585, 0.688), (5.658, 0.680), (5.655, 0.648), (5.575, 0.651)],
    [(5.685, 0.675), (5.753, 0.676), (5.753, 0.652), (5.685, 0.648)]]
FIN_REAR_WING = [
    [(6.235, 1.207), (6.760, 1.326), (6.740, 1.254), (6.250, 1.201)],
    [(6.250, 1.190), (6.730, 1.221), (6.730, 1.169), (6.300, 1.170), (6.250, 1.183)],
    [(6.250, 1.160), (6.480, 1.145), (6.460, 1.107), (6.300, 1.142), (6.250, 1.155)],
    [(6.510, 1.140), (6.720, 1.140), (6.700, 1.073), (6.490, 1.102)],
    [(6.210, 1.114), (6.280, 1.110), (6.450, 1.081), (6.435, 1.052), (6.270, 1.101)],
    [(6.480, 1.075), (6.680, 1.035), (6.670, 0.975), (6.465, 1.040)],
    [(6.125, 1.112), (6.250, 1.079), (6.385, 1.027), (6.368, 0.994), (6.250, 1.057), (6.130, 1.104)],
    [(6.410, 1.016), (6.525, 0.975), (6.470, 0.940), (6.390, 0.978)],
    [(6.115, 1.096), (6.235, 1.050), (6.360, 0.978), (6.342, 0.948), (6.220, 1.024), (6.100, 1.085)],
    [(6.385, 0.965), (6.455, 0.930), (6.415, 0.902), (6.368, 0.932)],
    [(6.095, 1.065), (6.210, 1.008), (6.340, 0.932), (6.320, 0.898), (6.200, 0.980), (6.095, 1.047)],
    [(6.355, 0.920), (6.405, 0.892), (6.363, 0.862), (6.338, 0.885)],
    [(6.115, 1.003), (6.190, 0.957), (6.295, 0.863), (6.270, 0.828), (6.170, 0.932), (6.118, 0.978)],
    [(6.105, 0.952), (6.160, 0.911), (6.255, 0.815), (6.220, 0.782), (6.142, 0.890), (6.100, 0.928)],
    [(6.080, 0.905), (6.130, 0.860), (6.195, 0.766), (6.150, 0.746), (6.106, 0.834), (6.065, 0.888)],
    [(6.035, 0.865), (6.088, 0.805), (6.125, 0.735), (6.065, 0.730), (6.058, 0.760), (6.032, 0.855)],
    [(6.005, 0.838), (6.040, 0.715), (5.960, 0.713), *curve([(5.945, 0.745), (5.952, 0.775), (5.972, 0.802)])]]
FIN_HINGE = [(6.335, 1.190), (6.310, 1.160), (6.085, 0.712)]     # the feathers stop short of the rudder hinge
FIN_LINES = [
    # nape, crown and beak
    curve([(5.665, 1.040), (5.700, 1.068), (5.760, 1.108), (5.800, 1.142), (5.840, 1.175), (5.868, 1.203), (5.882, 1.227)]),
    [(5.860, 1.232), *curve([(5.882, 1.227), (5.930, 1.234), (5.980, 1.244), (6.020, 1.246), (6.055, 1.236),
                             (6.080, 1.212), (6.103, 1.191)]),
     *curve([(6.103, 1.191), (6.150, 1.191), (6.180, 1.188), (6.205, 1.172), (6.220, 1.152), (6.234, 1.138)])],
    # throat, breast and leg
    [*curve([(6.222, 1.148), (6.170, 1.145), (6.120, 1.136), (6.075, 1.115), (6.057, 1.085), (6.058, 1.045),
             (6.070, 1.018), (6.083, 1.003)]),
     *curve([(6.083, 1.003), (6.070, 0.975), (6.045, 0.935), (6.000, 0.868), (5.950, 0.802), (5.920, 0.772),
             (5.912, 0.755), (5.917, 0.730), (5.930, 0.706)])],
    # shoulder, back of the front wing and the other leg
    [*curve([(5.612, 1.041), (5.680, 1.043), (5.730, 1.036), (5.775, 1.015), (5.815, 0.975), (5.845, 0.915),
             (5.862, 0.845), (5.870, 0.780), (5.876, 0.743)]), (5.930, 0.703), (5.985, 0.650)],
    [(5.827, 0.712), (5.868, 0.652)]]
FIN_DETAILS = [
    [(5.950, 1.199), (6.040, 1.202), (6.025, 1.188), (6.010, 1.176), (5.995, 1.175), (5.980, 1.184), (5.968, 1.196)],
    [(5.826, 0.630), (5.845, 0.650), (5.868, 0.658), (5.900, 0.650), (5.935, 0.637), (5.900, 0.641), (5.866, 0.645),
     (5.842, 0.642)],
    [(5.960, 0.642), (5.975, 0.658), (6.040, 0.655), (6.070, 0.638), (6.085, 0.600), (6.050, 0.622), (6.010, 0.643),
     (5.975, 0.646)],
    # tail feathers
    [(5.300, 0.668), (5.350, 0.650), (5.420, 0.632), (5.470, 0.622), (5.510, 0.620), (5.460, 0.578), (5.435, 0.550),
     (5.418, 0.525), (5.412, 0.562), (5.345, 0.538), (5.352, 0.586), (5.260, 0.567), (5.275, 0.597), (5.235, 0.601)]]


def fin_eagle(c, ink, paint):
    """The club eagle across the fin and rudder, its tail feathers at the leading edge and its head aft."""
    for feather in FIN_FRONT_WING + FIN_REAR_WING:
        c.polygon(feather, ink)
    c.stroke(FIN_HINGE, 0.030, paint)
    for line in FIN_LINES:
        c.stroke(line, 0.011, ink)
    for shape in FIN_DETAILS:
        c.polygon(shape, ink)


# ---------------------------------------------------------------- PR-JSS --------------------------
class JSS:
    livery = "Aeroclube PR-JSS"
    WHITE, YELLOW, BLUE, GOLD, BLACK = (250, 250, 250), (250, 184, 18), (20, 52, 124), (222, 154, 22), (22, 20, 22)
    spinner = YELLOW
    wing_tip = BLUE
    DY = -0.045                               # the eagle sits a little lower than on PR-BBE

    # lower edge of the yellow on the cowling, from the air intake to a point at the windshield
    COWL_TOP = curve([(-0.95, -0.165), (-0.90, -0.075), (-0.82, 0.010), (-0.72, 0.090), (-0.60, 0.165), (-0.48, 0.215),
                      (-0.34, 0.255), (-0.18, 0.290), (0.02, 0.330)])
    CHIN = curve([(-0.95, -0.165), (-0.91, -0.255), (-0.84, -0.320), (-0.74, -0.362), (-0.60, -0.390), (-0.48, -0.410),
                  (-0.385, -0.430)])
    BAND_TOP = curve([(0.30, -0.735), (0.70, -0.680), (1.00, -0.615), (1.25, -0.540), (1.50, -0.430), (2.00, -0.195),
                      (2.50, 0.022), (2.80, 0.118), (3.00, 0.170), (3.25, 0.250), (3.50, 0.310), (3.75, 0.350),
                      (4.00, 0.378), (4.50, 0.440), (4.85, 0.478), (5.10, 0.506)])
    BAND_BOTTOM = curve([(0.30, -0.780), (0.80, -0.735), (1.10, -0.680), (1.30, -0.640), (1.50, -0.585), (2.00, -0.350),
                         (2.50, -0.110), (2.80, -0.012), (3.00, 0.045), (3.25, 0.140), (3.50, 0.215), (3.75, 0.275),
                         (4.00, 0.322), (4.50, 0.412), (4.85, 0.466), (5.10, 0.504)])
    TAIL_BASE = [(3.00, 0.303), (3.50, 0.288), (4.10, 0.274), (5.12, 0.262), (5.50, 0.212), (5.80, 0.140), (5.80, -0.40)]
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
    def paint(cls, side, emblem, badge="CESSNA 172"):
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
        # fin and rudder
        fin_eagle(c, cls.BLACK, cls.YELLOW)
        c.text("AEROCLUBE DO PARANÁ", 5.75, 0.408, 0.052, cls.BLACK, "DIN Alternate Bold.ttf", spacing=0.07,
               stretch=1.08, slant=0.2, outline=(0.007, cls.WHITE))
        cls.rudder_title(c)
        # lettering
        c.letters("PR-JSS", 4.05, -0.225, cls.GOLD, height=0.32, width=0.220, weight=0.052, gap=0.058, cut=0.052,
                  slant=0.22)
        c.text("INSTRUÇÃO", 1.95, 0.062, 0.045, cls.GOLD, "Arial Narrow Bold Italic.ttf", spacing=0.05)
        c.polygon([(0.78, -0.013), (1.02, -0.013), (1.02, -0.042), (0.78, -0.042)], cls.BLACK)
        c.text(badge, 0.90, -0.0275, 0.016, cls.GOLD, "Arial Narrow Bold.ttf", spacing=0.08)
        for box in (NOSE_PANT, MAIN_PANT):
            cls.wheel_fairing(c, box, emblem, side)
        return c.img

    @classmethod
    def wheel_fairing(cls, c, box, emblem, side):
        c.polygon(unit([(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)], box), cls.WHITE)
        edge = curve([(0.36, 1.10), (0.285, 0.92), (0.25, 0.70), (0.27, 0.50), (0.36, 0.34), (0.52, 0.24), (0.72, 0.18),
                      (0.90, 0.15), (1.10, 0.14)])
        c.polygon(unit([(-0.1, 1.10), *edge, (1.1, -0.1), (-0.1, -0.1)], box), cls.BLUE)
        # thin white line, then a yellow one that tapers aft
        edge = unit(edge, box)
        taper = np.linspace(0.052, 0.010, len(edge))
        c.polygon([*offset(edge, 0.008), *offset(edge, 0.008 + taper)[::-1]], cls.YELLOW)
        m = emblem.mask(emblem.eagle, (box[1] - box[0]) * 0.27)
        (z, y), = unit([(0.56, 0.52)], box)
        c.paste(m, z, y, cls.BLUE, mirror=side == "right")

    @classmethod
    def rudder_title(cls, c):
        """Old-style `Cessna` title with its swoosh, on the cap of the rudder; it reads left to right on both sides."""
        def at(dz):
            return 6.480 + (dz if c.side == "left" else -dz)

        c.text("C", at(-0.092), 1.473, 0.066, cls.BLACK, "Times New Roman.ttf", stretch=0.85)
        c.text("essna", at(0.024), 1.459, 0.050, cls.BLACK, "Times New Roman.ttf", stretch=1.1)
        c.stroke([(at(-0.070), 1.484), (at(0.060), 1.483)], 0.004, cls.BLACK)
        c.polygon([(at(-0.010), 1.527), (at(0.052), 1.488), (at(0.082), 1.483), (at(0.046), 1.481)], cls.BLACK)

    @classmethod
    def wing_tip_art(cls, c):
        """Blue nose, then a yellow panel edged in white with a black `cessna`; the canvas is the same side view."""
        c.polygon([(1.035, 0.60), (1.035, 0.785), *curve([(1.045, 0.812), (1.090, 0.834), (1.200, 0.850),
                                                         (1.450, 0.856)]), (FAR, 0.90), (FAR, 0.60)], cls.WHITE)
        c.polygon([(1.075, 0.60), (1.075, 0.780), *curve([(1.083, 0.804), (1.120, 0.827), (1.300, 0.835), (1.550, 0.818),
                                                         (1.830, 0.765)]), (FAR, 0.765), (FAR, 0.60)], cls.YELLOW)
        c.letters("cessna", 1.400, 0.786, cls.BLACK, height=0.036, width=0.045, weight=0.0095, gap=0.010, cut=0.010,
                  rounded=True, slant=0.12)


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
    def paint(cls, side, emblem, badge="CESSNA 172"):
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
        c.text(badge, 0.90, 0.0055, 0.016, cls.GOLD, "Arial Narrow Bold.ttf", spacing=0.08)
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
    def wing_tip_art(cls, c):
        """`cessna` on the outer edge of the wing tips; the canvas is the same side view."""
        c.letters("cessna", 1.440, 0.786, cls.WHITE, height=0.036, width=0.050, weight=0.0095, gap=0.011, cut=0.011,
                  rounded=True, slant=0.12)


SCHEMES = {"pr-jss": JSS, "pr-bbe": BBE}
