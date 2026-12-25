#!/usr/bin/env python3
"""Paint the FlyUni PR-LIB scheme on a copy of the Laminar Research Cirrus SR22.

The script never ships third-party art. It reads the Laminar textures and the FlyUni logo from the
user's own disk, paints on top of them and writes the result into the aircraft copy:

  * base: the "Rhodium Sterling" livery that ships with X-Plane (satin silver, original Cirrus stripe)
  * the stock registration and the "RHODIUM" tail title are painted over
  * red outline around the front side windows (both doors)
  * "TRANSPORTE PÚBLICO" under the rear side windows, both sides
  * "CIRRUS" + FlyUni wordmark (no tagline) just ahead of the doors, both sides
  * registration PR-LIB on the aft fuselage, both sides
  * thin wavy Cirrus line under the main stripe, both sides
  * Cirrus tail stripe (wide band over a thin line) from the registration to the rudder

Decals are laid out in a side view, in meters (z forward/aft, y up, as in the OBJ), and projected on
the texture through the 3D position of every texel. See README.md for the full procedure.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obj8  # noqa: E402

# ---------------------------------------------------------------- scheme --------------------------
REGISTRATION = "PR-LIB"
TITLE = "TRANSPORTE PÚBLICO"
NAVY = (26, 34, 51)
RED = (222, 44, 56)
FLY_BLUE = (36, 92, 170)

# Side-view canvas, meters. z grows aft, y up.
Z0, Z1, Y0, Y1 = -3.4, 5.6, -0.3, 3.0
PPM = 1000  # canvas pixels per meter

# Geometry of the Laminar SR22 exterior, measured on side renders (meters).
FRONT_WINDOW_SEED = (-0.10, 1.73)          # a point inside the front (door) side window
WINDOW_RING = 0.045                        # red outline width
REAR_WINDOW_CENTER_Z = 0.78
TITLE_TOP_Y = 1.43
TITLE_HEIGHT = 0.055                       # cap height
LOGO_BOX = (-1.40, -0.84, 1.17)            # z front, z aft, y bottom of the wordmark
REG_BOX = (1.62, 3.36, 1.05, 1.355)       # z0, z1, y0, y1 of the registration
ERASE_BOXES = [
    (1.85, 3.45, 0.98, 1.36),              # stock registration (with its outline and shadow)
    (3.70, 4.40, 1.45, 1.72),              # "RHODIUM" title on the fin
]
# Thin wavy Cirrus line under the main stripe, as on the real aircraft. The wing root hides the middle,
# so it is drawn in two runs: ahead of the wing, and from the tail cone until it meets the lower swoosh.
WAVE_COLOR = (58, 62, 72)
WAVE_WIDTH = 0.012
WAVE_RUNS = [
    [(-1.48, 1.000), (-1.20, 0.975), (-0.90, 0.982), (-0.60, 1.010)],
    [(3.70, 0.885), (3.25, 0.912), (2.85, 0.920), (2.50, 0.893), (2.30, 0.845)],
]
WAVE_TAPER = 0.25                          # meters over which a free end narrows to nothing
# Cirrus tail stripe: a wide band with a thin line under it, rising from the registration to the
# rudder trailing edge (measured on the reference photos). It replaces the single thin line of the
# stock livery aft of the registration.
STRIPE_COLOR = (24, 30, 42)
THIN_COLOR = (128, 128, 128)              # 50 % black, carbon gray; runs 8 mm under the band
STRIPE_RUNS = [
    (0.110, [(3.41, 1.345), (3.94, 1.435), (4.29, 1.505), (4.64, 1.600), (5.07, 1.705), (5.30, 1.765)], STRIPE_COLOR),
    (0.0275, [(3.41, 1.268), (3.94, 1.358), (4.29, 1.428), (4.64, 1.523), (5.07, 1.628), (5.30, 1.688)], THIN_COLOR),
]
STOCK_TAIL_LINE = (3.40, 5.40, 1.30, 1.48)  # z0, z1, y0, y1 of the stock thin line to remove

# The stock Rhodium silver reads too dark next to the real aircraft: lighten the gray paint by 50 % (25 %, then 20 % more).
# Stripes, tires and other dark parts (luminance under ~60) are left alone.
BODY_LIGHTEN = 1.50  # 1.25 x 1.20


# ---------------------------------------------------------------- helpers -------------------------
def clone_texture(src, dst):
    """Copy a texture the livery reuses unchanged. On APFS (macOS) the copy is a clone: it shares the
    blocks of the stock file and takes no extra disk space; elsewhere it is a plain copy."""
    dst.unlink(missing_ok=True)
    if sys.platform == "darwin" and subprocess.run(["cp", "-c", str(src), str(dst)],
                                                   capture_output=True).returncode == 0:
        return
    shutil.copy2(src, dst)


def base_objects(aircraft, base_livery):
    """The objects folder of a stock base livery: in the aircraft's liveries, else in the reserve that
    gray_only.sh moves the stock liveries to (SR22_RESERVE)."""
    reserve = Path(os.environ.get("SR22_RESERVE") or Path.home() / "X-Plane 12 Reserva" / "Cirrus SR22")
    places = [root / "liveries" / base_livery / "objects" for root in (aircraft, reserve)]
    for place in places:
        if all((place / name).is_file() for name in ("ext.png", "ext_NML.png", "int1.png")):
            return place
    raise SystemExit(f"base livery '{base_livery}' not found in {places[0]} or {places[1]}")


def font(path_candidates, style_words, size):
    for path in path_candidates:
        p = Path(path)
        if not p.exists():
            continue
        for index in range(0, 20):
            try:
                f = ImageFont.truetype(str(p), size=size, index=index)
            except OSError:
                break
            if all(w.lower() in " ".join(f.getname()).lower() for w in style_words):
                return f
        try:
            return ImageFont.truetype(str(p), size=size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


SANS_BOLD = ["/System/Library/Fonts/Avenir Next.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "C:/Windows/Fonts/arialbd.ttf"]


def to_px(z, y):
    return (z - Z0) * PPM, (Y1 - y) * PPM


def text_layer(canvas, txt, f, x, y, fill, anchor="la", spacing=0.0):
    """Draw text with optional letter spacing (fraction of the font size)."""
    d = ImageDraw.Draw(canvas)
    if not spacing:
        d.text((x, y), txt, font=f, fill=fill, anchor=anchor)
        return
    widths = [f.getlength(c) for c in txt]
    gap = f.size * spacing
    total = sum(widths) + gap * (len(txt) - 1)
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for c, w in zip(txt, widths):
        d.text((x, y), c, font=f, fill=fill, anchor="l" + anchor[1])
        x += w + gap


def wordmark(logo_path):
    """FlyUni wordmark without the tagline: 'FLY' recolored blue, 'uni' kept red."""
    im = Image.open(logo_path).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    alpha = a[..., 3]
    rows = np.where(alpha.max(1) > 20)[0]
    # The tagline sits under a blank band: keep the first block of rows only.
    cut = rows[0]
    for r0, r1 in zip(rows, rows[1:]):
        if r1 - r0 > 2:
            cut = r0
            break
    else:
        cut = rows[-1]
    a = a[: cut + 1]
    white = (a[..., :3].min(-1) > 180) & (a[..., 3] > 0)
    a[white, 0:3] = FLY_BLUE
    cols = np.where(a[..., 3].max(0) > 20)[0]
    a = a[:, cols[0]: cols[-1] + 1]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def emblem(size):
    """Generic square badge (navy square with a light swoosh), not a copy of any trademark."""
    s = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=size // 8, fill=NAVY + (255,))
    w = max(2, size // 9)
    d.arc([size * 0.15, size * 0.25, size * 1.3, size * 1.4], 190, 260, fill=(220, 224, 230, 255), width=w)
    return s


# ---------------------------------------------------------------- canvases ------------------------
def catmull_rom(points, n=60):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = (np.array(pts[j], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(points[-1], float))
    return np.array(out)


def draw_stripes(canvas, X, Y):
    """Tail stripe runs: constant width, square ends, filled as one polygon for clean edges."""
    d = ImageDraw.Draw(canvas)
    for width, run, color in STRIPE_RUNS:
        path = np.array([(X(z), Y(y)) for z, y in catmull_rom(run)])
        tang = np.gradient(path, axis=0)
        tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-9)
        normal = np.c_[-tang[:, 1], tang[:, 0]] * (width * PPM / 2)
        outline = np.r_[path + normal, (path - normal)[::-1]]
        d.polygon([tuple(p) for p in outline], fill=color + (255,))


def erase_line(rgb, side, z, y, box, rng, step=0.01):
    """Remove a thin dark line: each marked texel takes the median silver of its own 1 cm column."""
    z0, z1, y0, y1 = box
    inside = side & (z >= z0) & (z <= z1) & (y >= y0) & (y <= y1)
    if not inside.any():
        return rgb
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    dark = np.zeros(inside.shape, bool)
    dark[inside] = lum[inside] < np.median(lum[inside]) - 12
    dark = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    dark &= inside
    clean = inside & ~dark
    zc, cc = z[clean], rgb[clean]
    cols = np.arange(z0, z1 + step, step)
    med = np.full((len(cols), 3), np.nan)
    order = np.argsort(zc)
    zc, cc = zc[order], cc[order]
    lo = np.searchsorted(zc, cols - step)
    hi = np.searchsorted(zc, cols + step)
    for i, (a, b) in enumerate(zip(lo, hi)):
        if b - a > 10:
            med[i] = np.median(cc[a:b], 0)
    good = ~np.isnan(med[:, 0])
    if not good.any():
        return rgb
    for ch in range(3):
        med[:, ch] = np.interp(cols, cols[good], med[good, ch])
    out = rgb.copy()
    zi = z[dark]
    out[dark] = np.stack([np.interp(zi, cols, med[:, c]) for c in range(3)], -1) + rng.normal(0, 1.0, (dark.sum(), 3))
    return out


def draw_wave(canvas, X, Y):
    """Draw the wavy line runs; the first point of each run is a free end that tapers."""
    d = ImageDraw.Draw(canvas)
    for run in WAVE_RUNS:
        path = catmull_rom(run)
        dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        for (p0, p1, s_) in zip(path, path[1:], dist):
            w = WAVE_WIDTH * PPM * min(1.0, s_ / WAVE_TAPER)
            if w < 0.5:
                continue
            a, b = (X(p0[0]), Y(p0[1])), (X(p1[0]), Y(p1[1]))
            d.line([a, b], fill=WAVE_COLOR + (255,), width=max(1, round(w)))
            r = w / 2
            d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=WAVE_COLOR + (255,))


def side_canvas(side, logo_path, window_ring):
    """RGBA canvas in side-view pixels for one side. Right side is drawn as seen from the right."""
    W, H = int((Z1 - Z0) * PPM), int((Y1 - Y0) * PPM)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def X(z):  # canvas x for a given z, as seen from that side
        x = (z - Z0) * PPM
        return x if side == "left" else W - 1 - x

    def Y(y):
        return (Y1 - y) * PPM

    # red window outline
    ring = window_ring if side == "left" else window_ring.transpose(Image.FLIP_LEFT_RIGHT)
    red = Image.new("RGBA", (W, H), RED + (255,))
    c.paste(red, (0, 0), ring)

    draw_wave(c, X, Y)
    draw_stripes(c, X, Y)

    # TRANSPORTE PÚBLICO
    f = font(SANS_BOLD, ["Demi"], int(TITLE_HEIGHT * PPM / 0.72))
    text_layer(c, TITLE, f, X(REAR_WINDOW_CENTER_Z), Y(TITLE_TOP_Y), NAVY + (255,), anchor="ma", spacing=0.06)

    # registration
    z0, z1, y0, y1 = REG_BOX
    fr = font(SANS_BOLD, ["Bold"], 10)
    target_h = (y1 - y0) * PPM
    cap = fr.getbbox("PRLIB")
    size = int(10 * target_h / (cap[3] - cap[1]))
    fr = font(SANS_BOLD, ["Bold"], size)
    width = fr.getlength(REGISTRATION) + size * 0.05 * (len(REGISTRATION) - 1)
    max_w = (z1 - z0) * PPM
    if width > max_w:
        size = int(size * max_w / width)
        fr = font(SANS_BOLD, ["Bold"], size)
    zc = (z0 + z1) / 2
    text_layer(c, REGISTRATION, fr, X(zc), Y(y0), NAVY + (255,), anchor="ms", spacing=0.05)

    # CIRRUS + FlyUni wordmark, ahead of the door
    lz0, lz1, ly0 = LOGO_BOX
    wm = wordmark(logo_path)
    wm_w = int((lz1 - lz0) * PPM)
    wm_h = int(wm.height * wm_w / wm.width)
    wm = wm.resize((wm_w, wm_h), Image.LANCZOS)
    if side == "left":
        x_left = int(X(lz0))
    else:
        x_left = int(X(lz1))
    y_top = int(Y(ly0) - wm_h)
    c.alpha_composite(wm, (x_left, y_top))

    cap_h = int(wm_h * 0.42)
    fc = font(SANS_BOLD, ["Demi"], int(cap_h / 0.72))
    em = emblem(int(cap_h * 1.25))
    gap = int(cap_h * 0.5)
    base = y_top - int(cap_h * 0.45)
    if side == "left":
        # badge then CIRRUS, left aligned over FLY
        c.alpha_composite(em, (x_left, base - em.height))
        text_layer(c, "CIRRUS", fc, x_left + em.width + gap, base, NAVY + (255,), anchor="ls", spacing=0.18)
    else:
        # CIRRUS then badge, right aligned over uni (as on the real aircraft)
        x_right = x_left + wm_w
        c.alpha_composite(em, (x_right - em.width, base - em.height))
        text_layer(c, "CIRRUS", fc, x_right - em.width - gap, base, NAVY + (255,), anchor="rs", spacing=0.18)
    return c


def window_ring_mask(pos, nrm):
    """Mask of the red outline: a band around the front side window opening (left side view)."""
    W, H = int((Z1 - Z0) * PPM), int((Y1 - Y0) * PPM)
    s = 0.25  # work at a quarter of the canvas resolution, then scale up
    m = Image.new("L", (int(W * s), int(H * s)), 0)
    d = ImageDraw.Draw(m)
    cen = pos.mean(1)
    nx = nrm.mean(1)[:, 0]
    sel = (cen[:, 0] < -0.15) & (nx < 0.2)
    for tri in pos[sel]:
        d.polygon([((p[2] - Z0) * PPM * s, (Y1 - p[1]) * PPM * s) for p in tri], fill=255)
    m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))  # close pinholes
    seed = (int((FRONT_WINDOW_SEED[0] - Z0) * PPM * s), int((Y1 - FRONT_WINDOW_SEED[1]) * PPM * s))
    if m.getpixel(seed) != 0:
        raise SystemExit("window seed is not inside the window opening; check FRONT_WINDOW_SEED")
    ImageDraw.floodfill(m, seed, 128)
    hole = np.asarray(m) == 128
    hole_img = Image.fromarray((hole * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    r = int(WINDOW_RING * PPM)
    grown = hole_img.filter(ImageFilter.GaussianBlur(r / 2)).point(lambda v: 255 if v > 3 else 0)
    grown = grown.filter(ImageFilter.MaxFilter(2 * (r // 3) + 1))
    ring = np.asarray(grown).astype(np.int16) - (np.asarray(hole_img) > 250) * 255
    ring = np.clip(ring, 0, 255).astype(np.uint8)
    return Image.fromarray(ring).filter(ImageFilter.GaussianBlur(1.5))


# ---------------------------------------------------------------- projection ----------------------
def sample(canvas, z, y, side):
    """Bilinear lookup of the canvas, softened to about one texel so thin lines do not alias."""
    W, H = canvas.size
    soft = canvas.convert("RGBa").filter(ImageFilter.GaussianBlur(1.0)).convert("RGBA")
    a = np.asarray(soft)
    x = (z - Z0) * PPM
    if side == "right":
        x = W - 1 - x
    yy = (Y1 - y) * PPM
    x0 = np.clip(np.floor(x).astype(int), 0, W - 2)
    y0 = np.clip(np.floor(yy).astype(int), 0, H - 2)
    fx = np.clip(x - x0, 0, 1)[:, None]
    fy = np.clip(yy - y0, 0, 1)[:, None]
    out = (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy)
           + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)
    outside = (x < 0) | (x >= W) | (yy < 0) | (yy >= H)
    out[outside] = 0
    return out


def erase_box(rgb, side, z, y, box, rng, band=0.3, step=0.01):
    """Paint over markings inside a side-view box with the silver found just ahead of and behind it.

    On a fuselage or fin side the paint shade changes mostly with height, so each 1 cm row of the box
    gets the median color of the same row in the clean bands next to it, blended along z. Only texels
    that differ from that estimate (lettering, its outline and shadow) are replaced, so the original
    grime around them stays.
    """
    z0, z1, y0, y1 = box
    inside = side & (z >= z0) & (z <= z1) & (y >= y0) & (y <= y1)
    if not inside.any():
        return rgb
    rows = np.arange(y0, y1 + step, step)
    est = {}
    for name, bmask in (("a", side & (z >= z0 - band) & (z < z0) & (y >= y0) & (y <= y1)),
                        ("b", side & (z > z1) & (z <= z1 + band) & (y >= y0) & (y <= y1))):
        col, yy = rgb[bmask], y[bmask]
        ref = np.median(col, 0)
        ok = np.abs(col - ref).max(-1) < 25  # skip stripes and other markings in the band
        col, yy = col[ok], yy[ok]
        med = np.full((len(rows), 3), np.nan)
        for i, r in enumerate(rows):
            m = np.abs(yy - r) <= step
            if m.sum() > 20:
                med[i] = np.median(col[m], 0)
        for ch in range(3):  # fill rows with no samples
            good = ~np.isnan(med[:, ch])
            med[:, ch] = np.interp(rows, rows[good], med[good, ch]) if good.any() else ref[ch]
        est[name] = med
    zi, yi = z[inside], y[inside]
    t = np.clip((zi - z0) / (z1 - z0), 0, 1)[:, None]
    ea = np.stack([np.interp(yi, rows, est["a"][:, c]) for c in range(3)], -1)
    eb = np.stack([np.interp(yi, rows, est["b"][:, c]) for c in range(3)], -1)
    guess = ea * (1 - t) + eb * t
    cur = rgb[inside]
    off = np.abs(cur - guess).max(-1)
    mark = np.zeros(inside.shape, bool)
    mark[inside] = off > 10
    mark = np.asarray(Image.fromarray((mark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    mark &= inside
    soft = np.asarray(Image.fromarray((mark * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))) / 255.0
    soft = np.where(inside, soft, 0)[..., None]
    full = np.zeros_like(rgb)
    full[inside] = guess
    full += rng.normal(0, 1.2, rgb.shape)
    return rgb * (1 - soft) + full * soft


def paint(aircraft, logo, base_livery, cache=None, livery=None):
    objects = aircraft / "objects"
    out_dir = aircraft / "liveries" / livery / "objects" if livery else objects
    out_dir.mkdir(parents=True, exist_ok=True)
    base_dir = base_objects(aircraft, base_livery)
    tex = Image.open(base_dir / "ext.png").convert("RGBA")
    size = tex.width
    print("reading", objects / "SR22_exterior.obj")
    pos, nrm, uv = obj8.read_obj8(objects / "SR22_exterior.obj")
    if cache and Path(cache).exists():
        mp = np.load(cache)
        P, N, cov = mp["P"], mp["N"], mp["cov"]
    else:
        print("rasterizing UV maps at", size)
        P, N, cov = obj8.uv_maps(pos, nrm, uv, size)
        if cache:
            np.savez_compressed(cache, P=P, N=N, cov=cov)

    img = np.asarray(tex).astype(np.float32)
    rgb = img[..., :3]
    z, y = P[..., 2], P[..., 1]
    sides = {
        "left": cov & (N[..., 0] < -0.15) & (P[..., 0] < 0.0),
        "right": cov & (N[..., 0] > 0.15) & (P[..., 0] > 0.0),
    }

    # 1. paint over the stock registration and tail title
    rng = np.random.default_rng(7)
    for box in ERASE_BOXES:
        for sel in sides.values():
            rgb = erase_box(rgb, sel, z, y, box, rng)
    for sel in sides.values():
        rgb = erase_line(rgb, sel, z, y, STOCK_TAIL_LINE, rng)

    # 2. lighter silver
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = rgb.max(-1) - rgb.min(-1)
    w = np.clip((lum - 55) / 35, 0, 1) * np.clip((40 - sat) / 20, 0, 1)
    rgb = rgb * (1 + (BODY_LIGHTEN - 1) * w[..., None])

    # 3. decals
    ring = window_ring_mask(pos, nrm)
    for side, sel in sides.items():
        canvas = side_canvas(side, logo, ring)
        d = sample(canvas, z[sel], y[sel], side)
        a = d[:, 3:4] / 255.0
        rgb[sel] = rgb[sel] * (1 - a) + d[:, :3] * a

    img[..., :3] = np.clip(rgb, 0, 255)
    out = Image.fromarray(img.astype(np.uint8), "RGBA")
    if np.asarray(tex)[..., 3].min() == 255:
        out = out.convert("RGB")
    out.save(out_dir / "ext.png", optimize=False)
    for name in ("ext_NML.png", "int1.png"):
        if (base_dir / name).exists():
            clone_texture(base_dir / name, out_dir / name)
    print("wrote", out_dir / "ext.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("aircraft", type=Path, help="the aircraft folder (Aircraft/Laminar Research/Cirrus SR22)")
    ap.add_argument("--logo", type=Path, required=True, help="FlyUni logo PNG with transparency")
    ap.add_argument("--base-livery", default="Rhodium Sterling")
    ap.add_argument("--cache", help="optional .npz cache for the UV maps")
    ap.add_argument("--livery", help="write into liveries/<name>/objects instead of the aircraft's own objects")
    a = ap.parse_args()
    paint(a.aircraft, a.logo, a.base_livery, a.cache, a.livery)


if __name__ == "__main__":
    main()
