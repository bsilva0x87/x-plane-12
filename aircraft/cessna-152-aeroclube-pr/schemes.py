"""The PP-PHM and PR-ACP paint schemes, traced from photos of the real aircraft and fitted to the Cessna 172 model.

Same conventions as the 172 `schemes.py`: side views in meters, `z` aft and `y` up. The eagle on the cowling, the club
eagle across the fin and the wing tip title are the drawings shared with PR-JSS and PR-BBE, imported from that module.

`stab_tip` is the color of the tips of the horizontal stabilizer, which the side views cannot reach.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

SHARED = Path(__file__).resolve().parent.parent / "cessna-172-aeroclube-pr"
if str(SHARED) not in sys.path:
    sys.path.append(str(SHARED))

from shapes import GLYPHS, Canvas, curve, lettering, offset, unit  # noqa: E402

_spec = importlib.util.spec_from_file_location("schemes_172", SHARED / "schemes.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

FAR, NOSE_PANT, MAIN_PANT = base.FAR, base.NOSE_PANT, base.MAIN_PANT
DY = base.JSS.DY                                   # both eagles sit where the one of PR-JSS does

# The feathers that run back over the door, the same on both aircraft: (front top, tip, front bottom).
FEATHERS = [
    [(0.518, -0.006), (2.000, -0.012), (0.488, -0.044)],
    [(0.466, -0.060), (1.690, -0.160), (0.428, -0.098)],
    [(0.410, -0.112), (1.440, -0.300), (0.365, -0.149)],
    [(0.323, -0.158), (1.020, -0.420), (0.273, -0.194)],
    [(0.221, -0.203), (0.730, -0.522), (0.164, -0.236)],
    [(0.111, -0.248), (0.425, -0.580), (0.054, -0.280)],
    [(0.004, -0.308), (0.262, -0.630), (-0.033, -0.366)],
]

# Glyphs the 172 registrations did not need, on the same unit box; the third value marks a cut corner.
GLYPHS.setdefault("A", [[(0, 0), (0, .66), (.28, 1, 1), (.72, 1, 1), (1, .66), (1, 0)], [(0, .34), (1, .34)]])
GLYPHS.setdefault("C", [[(1, .76), (1, 1, 1), (0, 1, 1), (0, 0, 1), (1, 0, 1), (1, .24)]])


def club_eagle_head(c, color):
    """The outlined head on the cowling and its feathers."""
    base.eagle(c, color, DY, tail=curve([(-0.050, -0.590), (-0.052, -0.625), (-0.075, -0.665)])[1:])
    for top, tip, bottom in FEATHERS:
        c.polygon([top, tip, bottom], color)


def nose(c, top, top_color, chin, chin_color):
    """Color of the upper cowling and of the chin, which ends at the throat of the eagle."""
    c.polygon([(-FAR, top[0][1]), *top, (top[-1][0], FAR), (-FAR, FAR)], top_color)
    neck = base.shift(base.NECK_FRONT, DY)
    c.polygon([(-FAR, chin[0][1]), *chin, *neck, (-0.215, -0.86), (-FAR, -0.86)], chin_color)


def ribbon(c, upper, lower, stops):
    """A band between two curves whose color changes along `z`; `stops` is a list of (z, color)."""
    upper, lower = np.array(upper, float), np.array(lower, float)
    z = np.arange(max(upper[0, 0], lower[0, 0]), min(upper[-1, 0], lower[-1, 0]), 0.01)
    z = np.r_[z, min(upper[-1, 0], lower[-1, 0])]
    hi, lo = np.interp(z, upper[:, 0], upper[:, 1]), np.interp(z, lower[:, 0], lower[:, 1])
    at = [s[0] for s in stops]
    for i in range(len(z) - 1):
        color = tuple(int(np.interp(z[i], at, [s[1][k] for s in stops])) for k in range(3))
        c.polygon([(z[i], hi[i]), (z[i + 1], hi[i + 1]), (z[i + 1], lo[i + 1]), (z[i], lo[i])], color)


def door(c, badge, placard, ink):
    """Model lettering on the door."""
    c.polygon([(0.78, -0.013), (1.02, -0.013), (1.02, -0.042), (0.78, -0.042)], placard)
    c.text(badge, 0.90, -0.0275, 0.016, ink, "Arial Narrow Bold.ttf", spacing=0.08)


def tip_title(c, color):
    """`cessna` along the outer face of a wing tip. The face narrows aft, and below y = 0.78 its texels are shared with
    the underside of the tip, so the word has to stay above that and under the upper edge."""
    c.letters("cessna", 1.420, 0.781, color, height=0.033, width=0.046, weight=0.0090, gap=0.013, cut=0.011,
              rounded=True, slant=0.10)


# ---------------------------------------------------------------- PP-PHM --------------------------
class PHM:
    livery = "Aeroclube PP-PHM"
    WHITE, GREEN, ORANGE = (250, 250, 250), (0, 176, 62), (244, 150, 8)
    GOLD, BLACK, DARK_GOLD = (253, 190, 8), (16, 24, 18), (222, 124, 6)
    spinner = GREEN
    wing_tip = GREEN
    stab_tip = GREEN

    COWL_TOP = curve([(-1.09, -0.040), (-0.95, 0.030), (-0.80, 0.100), (-0.60, 0.178), (-0.40, 0.242), (-0.18, 0.292),
                      (0.08, 0.345)])
    CHIN = curve([(-1.09, -0.170), (-0.95, -0.250), (-0.86, -0.335), (-0.72, -0.400), (-0.58, -0.425), (-0.47, -0.435),
                  (-0.385, -0.440)])
    BAND_TOP = base.JSS.BAND_TOP
    BAND_BOTTOM = base.JSS.BAND_BOTTOM
    TAIL_BASE = base.JSS.TAIL_BASE

    @classmethod
    def paint(cls, side, emblem, badge="CESSNA 172"):
        c = Canvas(side, cls.WHITE)
        nose(c, cls.COWL_TOP, cls.GREEN, cls.CHIN, cls.ORANGE)
        # green tail, then the band that sweeps into it, darker at the belly and yellow at the fin
        c.polygon([*cls.TAIL_BASE, (FAR, -0.40), (FAR, FAR), (3.00, FAR)], cls.GREEN)
        ribbon(c, cls.BAND_TOP, cls.BAND_BOTTOM, [(0.3, cls.DARK_GOLD), (1.5, cls.ORANGE), (3.2, cls.GOLD)])
        club_eagle_head(c, cls.ORANGE)
        # fin and rudder: the club eagle, the club name under it and the old title on the cap
        base.fin_eagle(c, cls.BLACK, cls.GREEN)
        c.text("AEROCLUBE DO PARANÁ", 5.75, 0.408, 0.052, cls.BLACK, "DIN Alternate Bold.ttf", spacing=0.07,
               stretch=1.08, slant=0.2, outline=(0.007, cls.WHITE))
        base.JSS.rudder_title.__func__(cls, c)
        # lettering
        c.text("PP-PHM", 4.03, -0.085, 0.310, cls.GREEN, "Arial Italic.ttf", spacing=0.05, stretch=1.02,
               outline=(0.005, cls.GREEN))
        if side == "right":                        # small placard ahead of the registration, on this side only
            c.polygon([(3.09, 0.045), (3.14, 0.045), (3.14, -0.005), (3.09, -0.005)], cls.GOLD)
        c.text("INSTRUÇÃO", 1.95, 0.062, 0.047, cls.GREEN, "Arial Narrow Bold Italic.ttf", spacing=0.05)
        door(c, badge, cls.BLACK, cls.GOLD)
        for box in (NOSE_PANT, MAIN_PANT):
            cls.wheel_fairing(c, box)
        return c.img

    @classmethod
    def wheel_fairing(cls, c, box):
        """Green above, orange below, with a white line that rises toward the tail."""
        line = curve([(-0.10, 0.54), (0.08, 0.60), (0.30, 0.635), (0.55, 0.60), (0.80, 0.52), (1.10, 0.40)])
        c.polygon(unit([(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)], box), cls.GREEN)
        c.polygon(unit([*line, (1.1, 1.1), (-0.1, 1.1)], box), cls.ORANGE)
        c.stroke(unit(line, box), 0.022, cls.WHITE)

    @classmethod
    def wing_tip_art(cls, c):
        """Black `cessna` on the outer edge of the wing tips."""
        tip_title(c, cls.BLACK)


# ---------------------------------------------------------------- PR-ACP --------------------------
class ACP:
    livery = "Aeroclube PR-ACP"
    WHITE, DARK, GREEN = (250, 250, 250), (6, 78, 42), (6, 134, 48)
    BRIGHT = (0, 154, 34)                        # lower half of the wheel fairings
    OLIVE, GOLD, BLACK = (142, 138, 34), (178, 160, 60), (18, 18, 18)
    spinner = DARK
    wing_tip = DARK
    stab_tip = DARK

    COWL_TOP = curve([(-1.09, -0.015), (-0.95, 0.025), (-0.78, 0.078), (-0.58, 0.140), (-0.38, 0.212), (-0.16, 0.284),
                      (0.08, 0.345)])
    CHIN = curve([(-1.09, -0.085), (-0.97, -0.135), (-0.87, -0.215), (-0.74, -0.285), (-0.60, -0.325), (-0.48, -0.355),
                  (-0.385, -0.395)])
    # the dark band leaves the belly, ends in a point over the tail cone, and a second stripe takes over up to the fin
    BAND_TOP = curve([(0.55, -0.722), (0.85, -0.700), (1.35, -0.440), (1.97, -0.135), (2.80, 0.085), (3.30, 0.208)])
    BAND_BOTTOM = curve([(0.55, -0.758), (0.85, -0.742), (1.63, -0.505), (2.48, -0.168), (3.30, 0.200)])
    SECOND = [*curve([(2.36, -0.012), (2.87, 0.142), (3.40, 0.262), (3.80, 0.277)]),
              *curve([(3.80, 0.270), (3.29, 0.100), (2.86, -0.005), (2.37, -0.150)])]
    SLIVER = [*curve([(3.42, 0.298), (4.22, 0.412), (5.15, 0.628)]),
              *curve([(5.15, 0.612), (4.35, 0.362), (3.83, 0.272), (3.44, 0.276)])]
    # the olive line runs under the registration and widens into the band across the fin
    OLIVE_TOP = curve([(1.00, -0.668), (1.96, -0.428), (2.76, -0.150), (3.30, -0.004), (3.80, 0.118), (4.34, 0.160),
                       (4.91, 0.190), (5.30, 0.285), (5.79, 0.470), (6.16, 0.612), (6.52, 0.775), (7.00, 0.990)])
    OLIVE_BOTTOM = curve([(1.00, -0.680), (1.98, -0.485), (2.86, -0.188), (3.80, 0.052), (4.34, 0.098), (4.90, 0.108),
                          (5.42, 0.190), (5.96, 0.290), (6.30, 0.370), (6.54, 0.465), (7.00, 0.650)])

    @classmethod
    def paint(cls, side, emblem, badge="CESSNA 172"):
        c = Canvas(side, cls.WHITE)
        nose(c, cls.COWL_TOP, cls.DARK, cls.CHIN, cls.DARK)
        c.polygon([*cls.BAND_TOP, *cls.BAND_BOTTOM[::-1]], cls.DARK)
        c.polygon(cls.SECOND, cls.DARK)
        c.polygon(cls.SLIVER, cls.DARK)
        c.polygon([*cls.OLIVE_TOP, *cls.OLIVE_BOTTOM[::-1]], cls.OLIVE)
        club_eagle_head(c, cls.GREEN)
        cls.fin(c, emblem)
        # registration in the squared lettering with cut corners, edged in gold
        style = dict(height=0.325, width=0.200, weight=0.050, gap=0.070, cut=0.055, slant=0.24)
        # the dash of this registration is longer than the shared glyph: a second one is laid over it
        dash = lettering("PR", **style)[1] + style["gap"] + 0.62 * style["width"] / 2 - lettering("PR-ACP", **style)[1] / 2
        for dz, color in ((0.007, cls.GOLD), (0.0, cls.DARK)):
            z = 4.03 + (dz if side == "left" else -dz)
            c.letters("PR-ACP", z, -0.245 - dz, color, **style)
            c.letters("-", z + (dash if side == "left" else -dash), -0.245 - dz, color, **{**style, "width": 0.270})
        c.text("INSTRUÇÃO", 1.95, 0.062, 0.047, cls.BLACK, "Arial Narrow Bold Italic.ttf", spacing=0.05)
        door(c, badge, cls.BLACK, cls.GOLD)
        for box in (NOSE_PANT, MAIN_PANT):
            cls.wheel_fairing(c, box)
        return c.img

    @classmethod
    def fin(cls, c, emblem):
        """Club name along the leading edge; the Cessna title and the club emblem near the top."""
        c.text("AEROCLUBE DO PARANÁ", 5.905, 0.905, 0.066, cls.DARK, "DIN Alternate Bold.ttf", spacing=0.05,
               angle=-55, slant=0.18)
        c.text("Cessna", 6.465, 1.458, 0.064, cls.DARK, "SnellRoundhand.ttc", words=("Bold",))
        c.paste(emblem.mask(emblem.full, 0.235), 6.470, 1.295, cls.DARK)

    @classmethod
    def wheel_fairing(cls, c, box):
        """Dark green above, a gold line and a white band that rise toward the tail, bright green below."""
        top = curve([(-0.10, 0.60), (0.08, 0.62), (0.30, 0.575), (0.55, 0.45), (0.80, 0.30), (1.10, 0.17)])
        low = curve([(-0.10, 0.76), (0.08, 0.78), (0.30, 0.745), (0.55, 0.61), (0.80, 0.45), (1.10, 0.31)])
        c.polygon(unit([(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)], box), cls.DARK)
        c.polygon(unit([*low, (1.1, 1.1), (-0.1, 1.1)], box), cls.BRIGHT)
        c.polygon(unit([*top, *low[::-1]], box), cls.WHITE)
        c.stroke(offset(unit(top, box), 0.022), 0.011, cls.GOLD)

    @classmethod
    def wing_tip_art(cls, c):
        """Gold `cessna` on the outer edge of the wing tips."""
        tip_title(c, cls.GOLD)


SCHEMES = {"pp-phm": PHM, "pr-acp": ACP}
