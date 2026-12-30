#!/usr/bin/env python3
"""Paint the PS-RTE livery for the Aerobask DA62: Diamond blue over graphite, chrome line, white stripes.

Everything is laid out in the side view of the aircraft, in meters, and projected onto the textures with the UV maps
of the model. The coordinates were traced from a side photo of the real PS-RTE. The base is the aircraft's own White
livery, which brings the baked shading, and the paint mask is the difference between the material maps of its Deep Blue
and White liveries. Nothing of Aerobask's is in this repository, and the result must not be shared either.

Usage: paint_ps_rte.py <Diamond DA62 folder> <output livery folder> [cache folder]
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cirrus-sr22-flyuni"))
from obj8 import read_obj8, uv_maps  # noqa: E402

REGISTRATION = "PS-RTE"
FONT = ("/System/Library/Fonts/HelveticaNeue.ttc", "Condensed Bold")

# color (sRGB), metalness and gloss (0-255) of every paint
BLUE = ((12, 46, 158), 150, 230)
GRAPHITE = ((106, 114, 120), 110, 222)
WHITE = ((238, 240, 240), 0, 250)
CHROME = ((225, 226, 220), 255, 250)
BLACK = ((8, 8, 10), 0, 250)
CALIPER = (214, 30, 24)

# --- photo to aircraft -----------------------------------------------------------------------------------------------
# The same points in the photo (pixels) and in the model (z aft and y up, in meters).
PX = 1782 / 1160
_model = [(32, 350), (1558, 398), (1728, 363), (1743, 83), (918, 262), (988, 235), (917, 213), (697, 276), (860, 205)]
_photo = [(14, 259), (1545, 408), (1713, 383), (1752, 95), (888, 225), (957, 209), (893, 174), (653, 227), (824, 155)]
MODEL = np.array([(u / 180 - 0.2, 2.1 - v / 180) for u, v in _model])
PHOTO = np.array([(x / PX + 20, y / PX + 130) for x, y in _photo])


def fit(photo, model):
    """Affine map photo -> (z, y), by least squares."""
    a = np.c_[photo, np.ones(len(photo))]
    return np.linalg.lstsq(a, model, rcond=None)[0]


AFFINE = fit(PHOTO, MODEL)


def to_model(points):
    p = np.asarray(points, float)
    return np.c_[p, np.ones(len(p))] @ AFFINE


# --- layout, in photo pixels -----------------------------------------------------------------------------------------
BORDER = [(60, 345), (84, 332), (105, 321), (130, 316), (164, 314), (300, 313), (420, 315), (508, 319), (606, 323),
          (671, 326), (782, 330), (860, 332.5), (910, 334.3), (950, 335.8), (975, 335.4), (1007, 327.6), (1039, 314),
          (1149, 258.6), (1175, 245)]
LINE = [(84, 301), (100, 302), (164, 302), (300, 301), (410, 302.5), (476, 303.8), (541, 309), (606, 321), (671, 333),
        (736, 339.7), (801, 340.6), (866, 337.8), (931, 325.4), (996, 303.9), (1062, 273), (1148, 223.8)]
STRIPE_1 = [(448, 318, 0), (500, 315.3, 2.2), (549, 313.2, 3.6), (610, 311.2, 4.8), (657, 310.6, 5)]
STRIPE_2 = [(817, 332.5, 0), (845, 337.5, 3.2), (880, 344.5, 5), (930, 358, 4), (975, 373.5, 2.2), (1014, 388, 0)]
TEXT = {"start": (659, 322), "end": (822, 329.2), "height": 38.2, "slant": 0.21}
LINE_WIDTH = 0.016       # meters
LINE_SHADOW = 0.014      # the dark edge under the chrome
STAB_Y = 1.70            # the horizontal tail, all blue
# Blue above this line (z, y in meters): the propeller axis in front, then down to the wing, so the tail end is blue on top.
NACELLE = [(1.9, 0.27), (2.9, 0.26), (3.3, 0.18), (3.7, 0.08), (4.9, 0.0)]
# The outer glass is one flat color over a full metal. Lighter reflects more, and more opaque hides the cabin more.
GLASS = (128, 134, 140, 184)   # Aerobask: (76, 75, 76, 166)


def smooth(points, n=60):
    """Dense curve through the points (Catmull-Rom)."""
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack(out + [p[-2:-1]])


def as_function(points):
    m = to_model(smooth(points))
    order = np.argsort(m[:, 0])
    z, y = m[order, 0], m[order, 1]
    slope = np.gradient(y, z + np.arange(len(z)) * 1e-9)
    return z, y, np.sqrt(1 + slope**2)


# --- masks -----------------------------------------------------------------------------------------------------------
def ramp(x, soft):
    return np.clip(x / soft + 0.5, 0, 1)


def curve_gap(z, y, curve):
    """Distance above the curve, and whether z is inside its span."""
    cz, cy, cn = curve
    return (y - np.interp(z, cz, cy)) / np.interp(z, cz, cn), (z >= cz[0]) & (z <= cz[-1])


def stripe_mask(z, y, points, soft):
    p = smooth(points)
    m = to_model(p[:, :2])
    scale = abs(AFFINE[1, 1])
    slope = np.gradient(m[:, 1], m[:, 0])
    center = np.interp(z, m[:, 0], m[:, 1])
    half = np.interp(z, m[:, 0], np.maximum(p[:, 2], 0) * scale / 2)
    gap = np.abs(y - center) / np.interp(z, m[:, 0], np.sqrt(1 + slope**2))
    return ramp(half - gap, soft) * ((z >= m[0, 0]) & (z <= m[-1, 0]))


def text_image(ppm):
    path, style = FONT
    for i in range(20):
        f = ImageFont.truetype(path, int(0.5 * ppm), index=i)
        if f.getname()[1] == style:
            break
    else:
        raise SystemExit(f"font not found: {FONT}")
    box = f.getbbox(REGISTRATION)
    im = Image.new("L", (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(im).text((-box[0], -box[1]), REGISTRATION, font=f, fill=255)
    return np.asarray(im, np.float32) / 255


def text_mask(z, y, side, soft):
    """Registration on one side: it reads towards the tail on the left (-1) and towards the nose on the right (1)."""
    a, b = to_model([TEXT["start"], TEXT["end"]])
    height = TEXT["height"] * abs(AFFINE[1, 1])
    slope = (b[1] - a[1]) / (b[0] - a[0])
    up = y - (a[1] + (z - a[0]) * slope)
    along = z - a[0] if side < 0 else b[0] - z
    width = b[0] - a[0]
    im = text_image(1500)
    u = (along - TEXT["slant"] * up) / width * im.shape[1] - 0.5
    v = (1 - up / height) * im.shape[0] - 0.5
    inside = (u > -1) & (u < im.shape[1]) & (v > -1) & (v < im.shape[0])
    out = np.zeros(z.shape, np.float32)
    # average a texel's worth of the glyph image
    k = max(1, int(soft * 1500 / 2))
    uu, vv = u[inside], v[inside]
    acc = 0
    offsets = np.linspace(-k, k, 3)
    pad = np.pad(im, 1)
    for du in offsets:
        for dv in offsets:
            acc = acc + pad[np.clip(np.rint(vv + dv).astype(int) + 1, 0, pad.shape[0] - 1),
                            np.clip(np.rint(uu + du).astype(int) + 1, 0, pad.shape[1] - 1)]
    out[inside] = acc / 9
    return out


# --- painting --------------------------------------------------------------------------------------------------------
def layers_fuselage(P, N, soft):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    side = np.where(N[..., 0] < 0, -1, 1)
    flank = (np.abs(N[..., 0]) > 0.25) & (np.abs(x) < 0.75) & (y < STAB_Y)
    gap, _ = curve_gap(z, y, as_function(BORDER))
    nose = to_model([BORDER[0]])[0, 0]
    grey = ramp(-gap, soft) * (y < STAB_Y) * (z > nose)
    out = [(BLUE, np.ones_like(grey)), (GRAPHITE, grey)]
    gap, inside = curve_gap(z, y, as_function(LINE))
    out.append((BLACK, ramp(gap + LINE_WIDTH / 2 + LINE_SHADOW, soft) * ramp(-gap, soft) * inside * flank))
    out.append((CHROME, ramp(LINE_WIDTH / 2 - np.abs(gap), soft) * inside * flank))
    for s in (STRIPE_1, STRIPE_2):
        out.append((WHITE, stripe_mask(z, y, s, soft) * flank))
    text = np.where(side < 0, text_mask(z, y, -1, soft), text_mask(z, y, 1, soft))
    out.append((WHITE, text * flank))
    return out


def layers_wings(P, N, soft):
    x, nx, ny = P[..., 0], N[..., 0], N[..., 1]
    outward = nx * np.sign(x)
    # the winglet's outer face carries on from the lower side of the wing
    under = np.where(np.abs(ny) > 0.35, ny < 0, outward > 0) & (np.abs(x) > 6.4) | (np.abs(x) <= 6.4) & (ny < -0.05)
    # both faces of the main gear doors
    y, z = P[..., 1], P[..., 2]
    under |= (np.abs(x) > 0.9) & (np.abs(x) < 1.62) & (y < -0.025) & (z > 3.37) & (z < 3.77)
    return [(BLUE, np.ones(x.shape, np.float32)), (GRAPHITE, under.astype(np.float32))]


def layers_engine(P, N, soft):
    y, z = P[..., 1], P[..., 2]
    line = np.interp(z, *zip(*NACELLE))
    return [(BLUE, np.ones(y.shape, np.float32)), (GRAPHITE, ramp(line - y, soft))]


PARTS = [("fuselage", "fuselage", layers_fuselage), ("wings", "wings_ALPHA", layers_wings),
         ("engn1", "engn1", layers_engine), ("engn2", "engn2", layers_engine)]


def to_linear(c):
    return (np.asarray(c, np.float32) / 255) ** 2.2


def paint(aircraft, out, name, texture, layers, cache):
    base = np.asarray(Image.open(aircraft / f"liveries/White/objects/{texture}.dds").convert("RGBA"), np.float32)
    white_nrm = np.asarray(Image.open(aircraft / f"liveries/White/objects/{name}_NRM.png").convert("RGBA"), np.float32)
    nrm = np.array(Image.open(aircraft / f"liveries/Deep Blue/objects/{name}_NRM.png").convert("RGBA"), np.float32)
    size = base.shape[0]
    saved = cache / f"{name}_{size}.npz" if cache else None
    if saved and saved.exists():
        maps = np.load(saved)
        P, N = maps["P"], maps["N"].astype(np.float32)
    else:
        P, N, c = uv_maps(*read_obj8(str(aircraft / f"objects/{name}.obj")), size)
        if saved:
            np.savez(saved, P=P, N=N.astype("f2"), c=c)
    soft = 0.0035 if name == "fuselage" else 0.006
    mask = np.clip((nrm[..., 2] - white_nrm[..., 2]) / 230, 0, 1)
    color = np.zeros(base.shape[:2] + (3,), np.float32)
    metal = np.zeros(base.shape[:2], np.float32)
    gloss = np.zeros(base.shape[:2], np.float32)
    for (rgb, m, g), a in layers(P, N, soft):
        a = a.astype(np.float32)
        color += (to_linear(rgb) - color) * a[..., None]
        metal += (m - metal) * a
        gloss += (g - gloss) * a
    shade = np.clip(base[..., :3].mean(-1) / 240, 0, 1) ** 2.2
    painted = (color * shade[..., None]) ** (1 / 2.2) * 255
    result = base.copy()
    result[..., :3] += (painted - base[..., :3]) * mask[..., None]
    nrm[..., 2] += (metal - nrm[..., 2]) * mask
    nrm[..., 3] += (gloss - nrm[..., 3]) * mask
    (out / "objects").mkdir(parents=True, exist_ok=True)
    keep_alpha = base[..., 3].min() < 255
    im = Image.fromarray(result.round().astype(np.uint8))
    (im if keep_alpha else im.convert("RGB")).save(out / f"objects/{texture}.png", compress_level=4)
    Image.fromarray(nrm.round().astype(np.uint8)).save(out / f"objects/{name}_NRM.png", compress_level=4)
    print(f"{texture}: {size} px, {mask.mean():.0%} painted")


def paint_calipers(aircraft, out):
    """The red brake calipers inside the main wheels, brighter than Aerobask's, as on the real one."""
    a = np.array(Image.open(aircraft / "objects/gear.dds").convert("RGBA"), np.float32)
    red = np.clip((a[..., 0] - 1.6 * np.maximum(a[..., 1], a[..., 2])) / 20, 0, 1)[..., None]
    lit = a[..., :1] / 145 * np.array(CALIPER, np.float32) + a[..., 1:2] * 0.5
    a[..., :3] += (np.clip(lit, 0, 255) - a[..., :3]) * red
    Image.fromarray(a.round().astype(np.uint8)).save(out / "objects/gear.png", compress_level=4)


def main():
    aircraft, out = Path(sys.argv[1]), Path(sys.argv[2])
    cache = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    only = sys.argv[4:]
    for name, texture, layers in PARTS:
        if not only or name in only:
            paint(aircraft, out, name, texture, layers, cache)
    if not only or "gear" in only:
        (out / "objects").mkdir(parents=True, exist_ok=True)
        paint_calipers(aircraft, out)
    if not only:
        Image.new("RGBA", (64, 64), GLASS).save(out / "objects/glass_ext_ALPHA.png")
    (out / "tailnum.txt").write_text(REGISTRATION)


if __name__ == "__main__":
    main()
