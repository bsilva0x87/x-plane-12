#!/usr/bin/env python3
"""Paint the green and silver PR-BMD scheme on the Laminar Research Cirrus SR22.

It uses the canvases, the shading and the finish of `paint_pp_cpm.py`, so it needs the same three stock liveries and
ships no artwork either:

  * metallic green over metallic silver, split by a black belt line with a thin line on each side
  * black arrow on the aft fuselage, with thin lines inside and outside, that opens into the green tail
  * gray PR-BMD registration with a black drop shadow, "PLATINUM" on the fin, "22 GTS" behind the rear window
  * green spinner, dark strip on the leading edge of the fin, wheel fairings with a green tail

Every curve is a list of (z aft, y up) or (z, y, width) in meters. They were traced on the left side from a photo of
the real aircraft fitted to the 3D model, and mirrored; a photo of the right side shows the same scheme.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

import paint_livery as pl
import paint_pp_cpm as cpm

GREEN, SILVER = (110, 164, 114), (190, 192, 198)
BLACK, SLATE, PALE = (24, 25, 28), (98, 106, 122), (196, 220, 200)

# ---------------------------------------------------------------- curves --------------------------
# Belt line: green above, silver below.
BELT = [(-2.52, 1.135, .005), (-2.41, 1.153, .006), (-2.20, 1.191, .008), (-1.90, 1.220, .009), (-1.60, 1.252, .010),
        (-1.38, 1.270, .013), (-1.00, 1.308, .016), (-0.70, 1.333, .017), (-0.40, 1.351, .018), (-0.10, 1.368, .020),
        (0.20, 1.387, .021), (0.50, 1.401, .020), (1.00, 1.414, .018), (1.50, 1.408, .015), (2.00, 1.389, .013),
        (2.50, 1.367, .011), (3.00, 1.340, .007), (3.20, 1.331, .004)]
BELT_BELOW = [(-1.89, 1.203, .003), (-1.60, 1.224, .005), (-1.38, 1.242, .006), (-1.00, 1.281, .006),
              (-0.70, 1.306, .006), (-0.40, 1.324, .006), (-0.10, 1.345, .006), (0.20, 1.361, .006),
              (0.50, 1.375, .006), (1.00, 1.387, .006), (1.50, 1.374, .006), (1.90, 1.361, .006), (2.30, 1.354, .003)]
BELT_ABOVE = [(-1.78, 1.254, .003), (-1.38, 1.290, .005), (-1.00, 1.325, .005), (-0.40, 1.367, .005),
              (0.20, 1.405, .005), (1.00, 1.430, .005), (1.50, 1.423, .005), (2.00, 1.403, .005), (3.00, 1.353, .005),
              (3.50, 1.334, .005), (4.75, 1.306, .005)]
# Arrow: closed on the left by its tip, open toward the tail. Upper arm from the tail to the tip, then the lower arm.
ARROW_OUTER = [(2.70, 1.336), (2.00, 1.339), (1.58, 1.331), (1.36, 1.317), (1.20, 1.297), (1.078, 1.261),
               (1.002, 1.205), (1.078, 1.133), (1.20, 1.061), (1.50, 0.913), (1.70, 0.833), (1.93, 0.764),
               (2.20, 0.690)]
ARROW_INNER = [(2.70, 1.325), (2.00, 1.324), (1.58, 1.309), (1.36, 1.289), (1.22, 1.260), (1.158, 1.232),
               (1.142, 1.202), (1.178, 1.158), (1.30, 1.091), (1.50, 0.989), (1.70, 0.900), (1.90, 0.822),
               (2.25, 0.690)]
ARROW_EDGE = [(1.90, 1.362, .004), (1.50, 1.351, .007), (1.31, 1.336, .008), (1.20, 1.318, .008), (1.089, 1.286, .008),
              (1.022, 1.254, .010), (0.980, 1.206, .011), (1.022, 1.153, .010), (1.089, 1.109, .008),
              (1.30, 0.998, .008), (1.50, 0.900, .008), (1.70, 0.816, .008), (1.93, 0.748, .008), (2.14, 0.690, .008)]
ARROW_LINE = [(4.75, 1.264, .006), (4.00, 1.277, .007), (3.50, 1.285, .007), (3.00, 1.297, .007), (2.40, 1.309, .007),
              (2.00, 1.312, .007), (1.58, 1.297, .007), (1.36, 1.276, .007), (1.24, 1.250, .007), (1.180, 1.226, .007),
              (1.163, 1.202, .007), (1.195, 1.165, .007), (1.30, 1.107, .007), (1.50, 1.006, .007), (1.70, 0.917, .007),
              (1.90, 0.840, .007), (2.29, 0.690, .007)]
TAIL_LINE = [(2.60, 1.331, .011), (3.00, 1.326, .013), (3.50, 1.313, .016), (4.00, 1.303, .017), (4.75, 1.284, .018)]
GAP = 0.010                                # pale line between the arrow and its inner line
FIN_STRIP = [(3.86, 1.900), (3.955, 1.905), (4.335, 2.530), (4.20, 2.530)]
FIN_STRIP_EDGE = [(3.955, 1.905, .008), (4.145, 2.2175, .008), (4.335, 2.530, .008)]
STRIP = (92, 95, 108)

# Wheel fairings, nose then main: line, thin line above it, green tail and the black tip in front of it.
FAIRINGS = [
    ([(-2.38, 0.232, .004), (-2.10, 0.240, .007), (-1.85, 0.250, .008), (-1.48, 0.268, .006)],
     [(-2.38, 0.245, .003), (-2.10, 0.253, .003), (-1.85, 0.264, .003), (-1.48, 0.282, .003)],
     [(-1.90, 0.246), (-1.745, 0.220), (-1.80, 0.185), (-1.93, 0.140), (-2.00, 0.0), (-1.40, 0.0), (-1.40, 0.272)],
     [(-1.92, 0.244, .005), (-1.80, 0.236, .013), (-1.757, 0.217, .022), (-1.80, 0.188, .013), (-1.94, 0.140, .005)]),
    ([(-0.27, 0.197, .004), (-0.05, 0.200, .007), (0.20, 0.204, .008), (0.40, 0.212, .007), (0.67, 0.219, .006)],
     [(-0.27, 0.209, .003), (-0.05, 0.213, .003), (0.20, 0.217, .003), (0.40, 0.225, .003), (0.67, 0.233, .003)],
     [(0.26, 0.206), (0.41, 0.183), (0.36, 0.150), (0.27, 0.105), (0.20, 0.0), (0.75, 0.0), (0.75, 0.221)],
     [(0.24, 0.203, .005), (0.36, 0.198, .013), (0.40, 0.181, .022), (0.36, 0.153, .013), (0.25, 0.105, .005)]),
]

# ---------------------------------------------------------------- lettering -----------------------
DIN = ["/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf", "C:/Windows/Fonts/bahnschrift.ttf",
       *pl.SANS_BOLD]
REG_Y, REG_SLANT = (0.965, 1.269), 0.11
REG_GLYPHS = [("P", 1.848, 2.028), ("R", 2.087, 2.275), ("-", 2.342, 2.530), ("B", 2.572, 2.765), ("M", 2.825, 3.100),
              ("D", 3.163, 3.358)]         # z at the foot of each letter, left side
DASH_Y = (1.083, 1.137)
REG_COLOR, SHADOW = ((172, 174, 183), (132, 133, 142)), 0.017
PLATINUM = (3.705, 4.228), (1.405, 1.456)
ANTENNA = [(0.36, 2.045), (0.90, 1.995), (1.08, 2.150), (1.08, 2.60), (0.36, 2.60)]     # stays white
BADGE = (1.360, 1.500), (1.633, 1.667)     # "22" and, in the last 55 %, "GTS" in a black box

# ---------------------------------------------------------------- spinner -------------------------
SPINNER_AXIS_Y, SPINNER_END = 1.335, -2.487
SPINNER = [(-2.96, .025), (-2.92, .055), (-2.84, .094), (-2.72, .142), (-2.60, .172), (-2.49, .200)]  # z, radius


def spinner(P, N):
    """Texels of the spinner; the blade roots inside it do not face away from its axis."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    profile = np.array(SPINNER)
    r = np.hypot(x, y - SPINNER_AXIS_Y)
    outward = (N[..., 0] * x + N[..., 1] * (y - SPINNER_AXIS_Y)) / np.maximum(r, 1e-3)
    return (z < SPINNER_END) & (r < np.interp(z, profile[:, 0], profile[:, 1])) & ((outward > 0.7) | (r < 0.05))


def registration(c):
    first, last = REG_GLYPHS[0][1], REG_GLYPHS[-1][2]
    toward = 1 if c.side == "left" else -1  # the shadow falls to the reader's right
    for shift, color, metal in ((SHADOW, BLACK, 0), (SHADOW * 0.4, PALE, 255), (0, REG_COLOR, 160)):
        for glyph, z0, z1 in REG_GLYPHS:
            if c.side == "right":
                z0, z1 = first + last - z1, first + last - z0
            y0, y1 = DASH_Y if glyph == "-" else REG_Y
            c.text(glyph, (z0 + toward * shift, z1 + toward * shift), (y0 - shift, y1 - shift), DIN, ["Bold"], color,
                   REG_SLANT, metal=metal)


def badge(c):
    (z0, z1), (y0, y1) = BADGE
    split = z0 + 0.45 * (z1 - z0) if c.side == "left" else z1 - 0.45 * (z1 - z0)
    number, box = ((z0, split), (split, z1)) if c.side == "left" else ((split, z1), (z0, split))
    c.polygon([(box[0], y0), (box[1], y0), (box[1], y1), (box[0], y1)], BLACK, 0)
    c.text("22", (number[0] + .006, number[1] - .006), (y0 + .005, y1 - .005), pl.SANS_BOLD, ["Medium"], SLATE)
    c.text("GTS", (box[0] + .006, box[1] - .006), (y0 + .007, y1 - .007), pl.SANS_BOLD, ["Bold"], (232, 233, 236))


def draw(side):
    c = cpm.Side(side, SILVER, 255)
    belt, _ = cpm.path_with_width(BELT)
    outer, inner = pl.catmull_rom(ARROW_OUTER), pl.catmull_rom(ARROW_INNER)
    far, high = pl.Z1, pl.Y1

    c.polygon([(pl.Z0, 1.135), *belt, (3.20, 1.320), (far, 1.270), (far, high), (pl.Z0, high)], GREEN, 255)
    c.polygon([(far, 1.336), *outer, (2.20, pl.Y0), (far, pl.Y0)], BLACK, 0)
    c.polygon([(far, 1.325), *inner, (2.25, pl.Y0), (far, pl.Y0)], GREEN, 255)
    c.polygon([(3.00, 1.326), (far, 1.270), (far, high), (3.40, high), (3.40, 1.40), (3.20, 1.331)], GREEN, 255)
    c.stroke([(z, y, w + 2 * GAP * min(1, (4.0 - z) / 2)) for z, y, w in ARROW_LINE if z <= 4.0], PALE, 255)
    c.polygon([*inner, *outer[::-1]], BLACK, 0)
    for line in (BELT, BELT_BELOW, ARROW_EDGE, ARROW_LINE, TAIL_LINE):
        c.stroke(line, BLACK)
    c.stroke(BELT_ABOVE, SLATE, 160)

    c.polygon(FIN_STRIP, STRIP, 160)
    c.stroke(FIN_STRIP_EDGE, BLACK)
    for line, thin, tail, tip in FAIRINGS:
        c.polygon(tail, GREEN, 255)
        c.stroke(tip, BLACK)
        c.stroke(line, BLACK)
        c.stroke(thin, SLATE, 160)

    c.polygon(ANTENNA, cpm.WHITE, 0)
    registration(c)
    c.text("PLATINUM", *PLATINUM, pl.SANS_BOLD, ["Regular"], SLATE, spacing=0.12)
    badge(c)
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("aircraft", type=Path, help="the aircraft folder (Aircraft/Laminar Research/Cirrus SR22)")
    ap.add_argument("--livery", default="PR-BMD", help="name of the livery folder")
    ap.add_argument("--cache", help="optional .npz cache for the UV maps")
    a = ap.parse_args()
    cpm.paint(a.aircraft, a.livery, a.cache, draw, (SILVER, 255), spinner)


if __name__ == "__main__":
    main()
