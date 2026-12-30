#!/usr/bin/env python3
"""Paint the white and light blue PP-CPM scheme on the Laminar Research Cirrus SR22.

It reads the stock liveries from the user's own disk and writes a new livery; no artwork is shipped or needed:

  * shading: the plain gray "Rhodium Sterling" livery, with its stripes and lettering removed. The texels that
    are marks and not shadows are found by comparing it with "Carbon CorsoWhite" and "Platinum BajaWhite"
  * opaque white body; metallic light blue aft fuselage, fin, rudder, lower cowling and nose gear
  * gray band over the blue, thin black lines on the cowling, the cabin and the aft fuselage
  * gray PP-CPM registration that darkens toward the bottom, "SR22 GRAND" and a small flag on the fin

Every curve is a list of (z aft, y up, width) in meters, traced from photos of both sides of the real aircraft
that were fitted to the 3D model. The finish goes to the normal map: X-Plane reads metalness from its blue channel.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obj8  # noqa: E402
import paint_livery as pl  # noqa: E402
import paint_pr_cpd as cpd  # noqa: E402

REGISTRATION = "PP-CPM"
WHITE, BLUE = (240, 241, 242), (92, 182, 232)
BAND, BLACK = (158, 161, 168), (24, 25, 28)
SHADE_GAMMA = 0.5                          # softens the shading baked in the stock paint, dark for a solid white

# ---------------------------------------------------------------- curves --------------------------
BLUE_TOP = [(0.55, 1.168), (0.80, 1.228), (1.10, 1.288), (1.60, 1.392), (2.00, 1.468), (2.30, 1.527), (2.62, 1.556)]
BAND_TOP = [(0.20, 1.090), (0.56, 1.190), (1.00, 1.302), (1.35, 1.400), (1.85, 1.500), (2.15, 1.570), (2.32, 1.588),
            (2.62, 1.580)]
# Thick black line from the door to the belly; it closes the blue area underneath.
KEEL = [(-0.56, 1.461, .004), (-0.10, 1.337, .010), (0.20, 1.260, .012), (0.52, 1.175, .016), (0.85, 1.085, .022),
        (1.20, 0.992, .030), (1.50, 0.910, .042), (1.80, 0.832, .052), (2.00, 0.788, .055), (2.25, 0.745, .050)]
CHIN = [(-2.75, 1.420), (-2.52, 1.322), (-2.245, 1.190), (-2.00, 1.052), (-1.80, 0.960), (-1.55, 0.860),
        (-1.30, 0.775), (-1.05, 0.715), (-0.90, 0.660)]
CHIN_BAND = 0.024
GRAY_LINES = [
    [(2.18, 1.624, .020), (1.90, 1.570, .017), (1.50, 1.475, .012), (1.30, 1.420, .008), (0.98, 1.339, .002)],
    [(0.94, 1.286, .022), (0.50, 1.335, .015), (0.20, 1.372, .010), (-0.28, 1.430, .003)],
]
DARK_LINES = [[(1.36, 1.394, .016), (1.15, 1.397, .014), (0.53, 1.428, .003)]]
DARK = (92, 95, 102)
BLACK_LINES = [
    # in the blue
    [(0.60, 1.150, .005), (1.05, 1.222, .009), (1.60, 1.335, .010), (2.00, 1.420, .012), (2.30, 1.475, .015),
     (2.55, 1.510, .018), (2.70, 1.522, .016), (2.90, 1.555, .014)],
    [(2.35, 1.472, .002), (2.60, 1.496, .005), (2.75, 1.512, .009), (2.97, 1.545, .010)],
    [(0.37, 1.091, .003), (0.70, 1.127, .012), (1.05, 1.174, .014), (1.60, 1.253, .010), (2.00, 1.325, .006),
     (2.27, 1.364, .002)],
    # on the cowling
    [(-2.35, 1.296, .004), (-2.00, 1.184, .014), (-1.70, 1.088, .022), (-1.40, 0.998, .028), (-1.10, 0.892, .036),
     (-0.76, 0.812, .042)],
    [(-2.29, 1.228, .003), (-2.00, 1.085, .006), (-1.72, 0.957, .009), (-1.50, 0.870, .010), (-1.30, 0.803, .009),
     (-1.10, 0.747, .006), (-0.90, 0.700, .003)],
    [(-1.55, 0.956, .003), (-1.35, 0.889, .005), (-1.10, 0.812, .008), (-0.90, 0.770, .009)],
    [(-0.87, 1.069, .004), (-1.20, 0.995, .010), (-1.40, 0.950, .013), (-1.60, 0.903, .014), (-1.80, 0.876, .013),
     (-2.00, 0.885, .010), (-2.12, 0.915, .004)],
    [(-1.54, 0.999, .003), (-1.75, 0.967, .007), (-2.00, 0.950, .009), (-2.15, 0.970, .006), (-2.25, 1.000, .003)],
    # wheel fairings: nose, then main
    [(-2.19, 0.357, .003), (-1.85, 0.290, .012), (-1.50, 0.214, .018)],
    [(-0.07, 0.316, .003), (0.30, 0.245, .010), (0.65, 0.180, .016)],
]
FAIRING_BANDS = [
    [(-2.10, 0.200, .004), (-1.90, 0.255, .015), (-1.64, 0.320, .020)],
    [(-0.11, 0.077, .003), (0.11, 0.170, .012), (0.32, 0.237, .020), (0.49, 0.291, .022)],
]

# ---------------------------------------------------------------- lettering -----------------------
HELVETICA = ["/System/Library/Fonts/HelveticaNeue.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "C:/Windows/Fonts/arialbd.ttf"]
AVENIR = pl.SANS_BOLD
REG = dict(z=(1.80, 3.17), y=(0.950, 1.245), slant=0.38)
REG_TOP, REG_BOTTOM = (166, 168, 174), (52, 53, 58)
# (text, z span on the left side, z span on the right side, y span, fonts, face words, color)
TITLES = [
    ("SR", (4.150, 4.340), (4.565, 4.757), (1.968, 2.068), AVENIR, ["Bold"], BLACK),
    ("22", (4.358, 4.658), (4.267, 4.558), (1.905, 2.124), AVENIR, ["Regular"], BLACK),
    ("GRAND", (4.308, 4.658), (4.262, 4.600), (1.836, 1.886), AVENIR, ["Demi"], (244, 246, 248)),
    ("CIRRUS", (-1.376, -1.123), (-1.376, -1.123), (1.421, 1.457), AVENIR, ["Medium"], (88, 90, 96)),
    ("AIRCRAFT", (-1.376, -1.123), (-1.376, -1.123), (1.388, 1.408), AVENIR, ["Medium"], (150, 152, 158)),
    ("GRAND", (1.300, 1.515), (1.295, 1.510), (1.600, 1.621), AVENIR, ["Medium"], (88, 90, 96)),
]
FLAG_CENTER, FLAG_WIDTH = (4.875, 2.545), 0.110

# ---------------------------------------------------------------- stock marks ---------------------
MARK_BOXES = [                             # lettering that all the stock liveries carry at about the same place
    (1.85, 3.36, 0.96, 1.33),              # registration
    (3.68, 4.42, 1.44, 1.74),              # fin title
]
DARK_BOXES = [                             # dark stripes that every stock livery has here: box and darkness limit
    ((1.70, 5.40, 1.355, 1.415), 0.93),    # tail line
    ((0.70, 1.90, 0.980, 1.340), 0.60),    # around the baggage door, sparing its seams
]
STRIPES = (-1.45, 1.46)                    # the other stock stripes are aft of this z and below this y
FAIRINGS_Y = 0.50                          # below it, wheel fairings, with black tips in the gray livery
PROP_Z = -2.50                             # ahead of it, propeller and spinner, left as they are
SCREW = (0.0787, 0.1069, 0.0168)           # center and radius on the texture of the screw head all the screws share
RECOLOR_REACH = 30                         # texels
WING_X = 0.66                              # beyond this distance from the axis it is wing, not fuselage
TAILPLANE = (3.36, 0.97, 1.32)             # z from, y from, y to
TAIL_CONE = [(3.35, .130), (3.65, .097), (3.95, .070), (4.25, .050), (4.60, .035)]  # z, half width of the fuselage


def path_with_width(points):
    """Smooth curve through (z, y, width) points."""
    p = np.array(points, float)
    line = pl.catmull_rom([tuple(q[:2]) for q in p])
    t = np.linspace(0, len(p) - 1, len(line))
    return line, np.interp(t, np.arange(len(p)), p[:, 2])


class Side:
    """Side view of one side: a color canvas and a metalness canvas with the same shapes."""

    def __init__(self, side, color=WHITE, metal=0):
        self.side = side
        self.size = int((pl.Z1 - pl.Z0) * pl.PPM), int((pl.Y1 - pl.Y0) * pl.PPM)
        self.color = Image.new("RGBA", self.size, color + (255,))
        self.metal = Image.new("RGBA", self.size, (metal,) * 3 + (255,))

    def px(self, z, y):
        x = (z - pl.Z0) * pl.PPM
        return (x if self.side == "left" else self.size[0] - 1 - x), (pl.Y1 - y) * pl.PPM

    def polygon(self, points, color, metal):
        pts = [self.px(z, y) for z, y in points]
        ImageDraw.Draw(self.color).polygon(pts, fill=color + (255,))
        ImageDraw.Draw(self.metal).polygon(pts, fill=(metal,) * 3 + (255,))

    def stroke(self, points, color, metal=0):
        line, width = path_with_width(points)
        d = np.gradient(line, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        off = np.c_[-d[:, 1], d[:, 0]] * width[:, None] / 2
        self.polygon([tuple(q) for q in np.r_[line + off, (line - off)[::-1]]], color, metal)

    def text(self, txt, z, y, fonts, words, color, slant=0.0, spacing=0.0, metal=0):
        """Text stretched to its box; `slant` leans it aft, so it mirrors between sides. `color` may be a
        (top, bottom) pair for a vertical fade."""
        f = pl.font(fonts, words, 600)
        layer = Image.new("RGBA", (int(f.getlength(txt) * (1.3 + spacing)) + 400, 1000), (0, 0, 0, 0))
        pl.text_layer(layer, txt, f, 100, 800, (255, 255, 255, 255), anchor="ls", spacing=spacing)
        mask = layer.getchannel("A")
        w, h = (round((b - a) * pl.PPM) for a, b in (z, y))
        mask = mask.crop(mask.getbbox()).resize((w, h), Image.LANCZOS)
        lean = round(h * slant)
        if lean:
            wide = Image.new("L", (w + lean, h), 0)
            wide.paste(mask, (0, 0))
            back = self.side == "right"    # the top goes aft: to the right on the left side, and the other way round
            shear = (1, -slant, 0, 0, 1, 0) if back else (1, slant, -lean, 0, 1, 0)
            mask = wide.transform(wide.size, Image.AFFINE, shear, Image.BICUBIC)
        x0 = self.px(z[0] if self.side == "left" else z[1], 0)[0]
        if lean and self.side == "right":
            x0 -= lean
        at = round(x0), round(self.px(0, y[1])[1])
        top, bottom = color if isinstance(color[0], tuple) else (color, color)
        t = np.linspace(0, 1, h)[:, None, None] ** 1.3
        fill = np.array(top) * (1 - t) + np.array(bottom) * t
        fill = Image.fromarray(np.broadcast_to(fill, (h, mask.width, 3)).astype(np.uint8), "RGB")
        self.color.paste(fill, at, mask)
        self.metal.paste((metal,) * 3 + (255,), (*at, at[0] + mask.width, at[1] + h), mask)


def draw(side):
    c = Side(side)
    blue_top, band_top = (pl.catmull_rom(k) for k in (BLUE_TOP, BAND_TOP))
    keel, _ = path_with_width(KEEL)
    keel = keel[keel[:, 0] >= BLUE_TOP[0][0]]
    far, low, high = pl.Z1, pl.Y0, pl.Y1

    c.polygon([*band_top, (2.72, 1.60), (2.72, 1.50), *blue_top[::-1]], BAND, 160)
    c.polygon([*blue_top, (2.66, 1.60), (2.66, high), (far, high), (far, low), (2.25, low), *keel[::-1]], BLUE, 255)
    chin = pl.catmull_rom(CHIN)
    c.polygon([*chin, (-0.90, low), (pl.Z0, low), (pl.Z0, 1.42)], BLUE, 255)
    c.stroke([(z, y + CHIN_BAND / 2, CHIN_BAND) for z, y in CHIN[1:]], BAND, 160)

    for lines, color, metal in ((GRAY_LINES, BAND, 160), (DARK_LINES, DARK, 0), (BLACK_LINES + [KEEL], BLACK, 0),
                                (FAIRING_BANDS, BAND, 160)):
        for line in lines:
            c.stroke(line, color, metal)

    shadow = {k: tuple(v + 0.005 * s for v in REG[k]) for k, s in (("z", 1), ("y", -1))}
    c.text(REGISTRATION, shadow["z"], shadow["y"], HELVETICA, ["Bold"], (34, 38, 46), REG["slant"])
    c.text(REGISTRATION, REG["z"], REG["y"], HELVETICA, ["Bold"], (REG_TOP, REG_BOTTOM), REG["slant"], metal=120)
    for txt, zl, zr, y, fonts, words, color in TITLES:
        c.text(txt, zl if side == "left" else zr, y, fonts, words, color, spacing=0.12 if y[0] < 1.5 else 0.03)
    flag = cpd.brazil_flag(int(FLAG_WIDTH * pl.PPM))
    x, y = c.px(*FLAG_CENTER)
    c.color.paste(flag, (int(x - flag.width / 2), int(y - flag.height / 2)))
    c.metal.paste((0, 0, 0, 255), (int(x - flag.width / 2), int(y - flag.height / 2), int(x + flag.width / 2),
                                   int(y + flag.height / 2)))
    return c


# ---------------------------------------------------------------- shading -------------------------
def gauss(a, radius):
    h, w = a.shape[0] + 3 * radius, a.shape[1] + 3 * radius
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    g = np.exp(-2 * (np.pi * radius) ** 2 * (fy ** 2 + fx ** 2))
    return np.fft.irfft2(np.fft.rfft2(a, (h, w)) * g, (h, w))[: a.shape[0], : a.shape[1]].astype(np.float32)


def grow(mask, size):
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(size))) > 0


def plain_shading(aircraft, P, cov):
    """Luminance of the plain gray livery without its stripes and lettering, 1.0 in full light."""
    def stock(name):
        return np.asarray(Image.open(pl.base_objects(aircraft, name) / "ext.png").convert("RGB")).astype(np.float32)

    base = stock("Rhodium Sterling")
    gray = base.mean(-1)
    # The red paint of CorsoWhite is as bright as its white in the red channel, and the teal of BajaWhite turns white:
    # what is dark in the gray livery and light in either of them is a mark.
    other = np.maximum(stock("Carbon CorsoWhite")[..., 0], cpd.teal_to_white(stock("Platinum BajaWhite")).mean(-1))
    size = gray.shape[0]
    small = Image.fromarray(gray.astype(np.uint8)).resize((size // 8, size // 8), Image.BOX)
    local = np.asarray(small.filter(ImageFilter.MedianFilter(21)).resize((size, size), Image.BILINEAR), np.float32)
    mark = cov & (gray < 0.88 * local) & (other > 1.12 * gray) & (other > 100) & (local > 80)
    z, y = P[..., 2], P[..., 1]
    mark &= (z > STRIPES[0]) & (y < STRIPES[1])
    mark |= cov & (y < FAIRINGS_Y) & (gray < 90) & (other > 100)
    body = np.abs(P[..., 0]) < WING_X
    for (z0, z1, y0, y1), limit in DARK_BOXES:
        mark |= cov & body & (z > z0) & (z < z1) & (y > y0) & (y < y1) & (gray < limit * local)
    for z0, z1, y0, y1 in MARK_BOXES:
        box = cov & body & (z > z0) & (z < z1) & (y > y0) & (y < y1)
        ref = np.median(gray[box])
        mark |= box & (np.abs(gray - ref) > 7)
    mark = grow(mark, 9) & cov
    clean = cov & ~mark & (gray > 70)
    fill, todo, w0 = gray.copy(), mark.copy(), clean.astype(np.float32)
    for radius in (5, 12, 30, 70):         # the smallest neighborhood with enough clean paint wins
        weight = gauss(w0, radius)
        ok = todo & (weight > 0.12)
        fill[ok] = gauss(gray * w0, radius)[ok] / weight[ok]
        todo &= ~ok
    paint = np.clip((fill - 62) / 22, 0, 1) * np.clip((34 - (base.max(-1) - base.min(-1))) / 16, 0, 1)
    paint[mark & ~todo] = 1
    paint[z < PROP_Z] = 0
    u, v, radius = SCREW
    row, col = np.ogrid[:size, :size]
    paint[np.hypot(col - u * size, row - v * size) < radius * size] = 0
    white = np.percentile(gray[cov], 90)
    return base, np.clip(fill / white, 0, 1.06), paint


def paint(aircraft, livery, cache=None, draw=draw, body=(WHITE, 0), recolor=None):
    """Write the livery. `draw(side)` returns the Side canvases, `body` is the color and metalness (0 to 255) of the
    wings and the tailplane, and `recolor(P, N)` returns a mask of black parts to paint over, such as the spinner."""
    objects = aircraft / "objects"
    out_dir = aircraft / "liveries" / livery / "objects"
    finish_dir = pl.base_objects(aircraft, "Platinum BajaWhite")
    size = Image.open(finish_dir / "ext.png").width
    if cache and Path(cache).exists():
        maps = np.load(cache)
        P, N, cov = maps["P"], maps["N"], maps["cov"]
    else:
        P, N, cov = obj8.uv_maps(*obj8.read_obj8(objects / "SR22_exterior.obj"), size)
        if cache:
            np.savez_compressed(cache, P=P, N=N, cov=cov)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    base, shade, k = plain_shading(aircraft, P, cov)
    if recolor:
        # Part of the spinner repeats the texture (u above 1), which the maps leave out: reach it through the gaps.
        extra = cov & recolor(P, N)
        gap = grow(extra, 2 * RECOLOR_REACH + 1) & ~grow(cov & ~extra, 5) & ~cov
        k[extra | gap], shade[extra | gap] = 1, 1

    color = np.empty(base.shape, np.float32)
    color[:] = body[0]
    metal = np.full(cov.shape, body[1] / 255, np.float32)
    wing = (np.abs(x) > WING_X) & (y > 0.5)
    z0, y0, y1 = TAILPLANE
    tailplane = (z > z0) & (y > y0) & (y < y1) & (np.abs(x) > np.interp(z, *np.transpose(TAIL_CONE)))
    for side, sel in (("left", x < 0), ("right", x >= 0)):
        sel = cov & sel & ~wing & ~tailplane
        view = draw(side)
        color[sel] = pl.sample(view.color, z[sel], y[sel], side)[:, :3]
        metal[sel] = pl.sample(view.metal, z[sel], y[sel], side)[:, 0] / 255

    # Paint a few texels past the edge of every UV island, so no stock paint shows at the seams.
    if recolor:
        weight = gauss(extra.astype(np.float32), RECOLOR_REACH)
        for a in (color[..., 0], color[..., 1], color[..., 2], metal):
            a[gap] = gauss(np.where(extra, a, 0), RECOLOR_REACH)[gap] / np.maximum(weight[gap], 1e-3)
        cov = cov | gap
    k = np.where(cov, k, 0)
    weight = gauss(cov.astype(np.float32), 3)
    near = ~cov & (weight > 0.05)
    for a in (color[..., 0], color[..., 1], color[..., 2], metal):
        a[near] = gauss(np.where(cov, a, 0), 3)[near] / weight[near]
    k[near] = np.clip((base.mean(-1)[near] - 62) / 22, 0, 1) * (gauss(k, 3)[near] / weight[near])
    lit = color * (shade ** SHADE_GAMMA)[..., None]
    out = base * (1 - k[..., None]) + lit * k[..., None]

    out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(out_dir / "ext.png")
    nml = np.array(Image.open(finish_dir / "ext_NML.png").convert("RGBA"))
    blue = nml[..., 2].astype(np.float32)
    nml[..., 2] = np.where(cov | near, blue * (1 - k * (1 - metal)), blue).astype(np.uint8)
    Image.fromarray(nml, "RGBA").save(out_dir / "ext_NML.png")
    pl.clone_texture(finish_dir / "int1.png", out_dir / "int1.png")
    print("wrote", out_dir)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("aircraft", type=Path, help="the aircraft folder (Aircraft/Laminar Research/Cirrus SR22)")
    ap.add_argument("--livery", default="PP-CPM", help="name of the livery folder")
    ap.add_argument("--cache", help="optional .npz cache for the UV maps")
    a = ap.parse_args()
    paint(a.aircraft, a.livery, a.cache)


if __name__ == "__main__":
    main()
