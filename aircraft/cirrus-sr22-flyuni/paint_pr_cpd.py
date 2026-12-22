#!/usr/bin/env python3
"""Paint the white FlyUni PR-CPD scheme on a copy of the Laminar Research Cirrus SR22.

Like paint_livery.py (PR-LIB), it never ships third-party art: it reads the Laminar textures and the
FlyUni logo from the user's own disk and writes the result into the aircraft copy.

  * base: the "Platinum BajaWhite" livery that ships with X-Plane, whose dark belt line and swoosh
    around the registration match the real aircraft
  * the teal paint is turned white, keeping its shading and grime, so only the dark lines remain
  * the stock registration and the "PLATINUM" fin title are painted over
  * FlyUni wordmark (no tagline, no "CIRRUS") on the cowling, below the windshield, both sides
  * registration PR-CPD inside the swoosh, both sides
  * small Brazilian flag on the fixed fin cap above the rudder, both sides
  * window frames stay dark, with no colored outline

Decals use the same side-view canvas and projection as paint_livery.py.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obj8  # noqa: E402
import paint_livery as pl  # noqa: E402

REGISTRATION = "PR-CPD"
NAVY = pl.NAVY
BASE_LIVERY = "Platinum BajaWhite"

LOGO_BOX = (-1.75, -1.15, 1.345)           # z front, z aft, y bottom of the wordmark (clear of the oil door)
REG_BOX = (1.92, 3.30, 1.00, 1.30)         # z0, z1, y0, y1 of the registration, inside the swoosh
ERASE_BOXES = [
    (1.86, 3.30, 0.96, 1.33),              # stock registration
    (3.84, 4.335, 1.53, 1.635),            # "PLATINUM" title on the fin, ahead of the rudder hinge
]
FLAG_CENTER = (4.80, 2.56)                 # fixed fin cap, above the rudder top (y 2.50) and aft of its hinge
FLAG_WIDTH = 0.10                          # 20:14, the official proportions


def teal_to_white(rgb):
    """Turn the Laminar teal into white with the same shading, keeping dark lines and the white belly."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cyan = np.minimum(g, b) - r
    w = np.clip((cyan - 10) / 40, 0, 1)
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    teal_ref = np.median(lum[cyan > 50])
    sat = rgb.max(-1) - rgb.min(-1)
    white_ref = np.median(rgb[(sat < 12) & (lum > 180)], 0)
    white = white_ref * (lum / teal_ref)[..., None]
    return rgb * (1 - w[..., None]) + np.clip(white, 0, 255) * w[..., None]


def brazil_flag(width_px):
    """Brazilian flag: green field, yellow rhombus, blue disc with a white band (stars are too small)."""
    w, h = width_px, int(round(width_px * 14 / 20))
    s = 4  # supersample
    im = Image.new("RGBA", (w * s, h * s), (0, 148, 64, 255))
    d = ImageDraw.Draw(im)
    W, H = w * s, h * s
    m = W * 1.7 / 20
    d.polygon([(m, H / 2), (W / 2, m), (W - m, H / 2), (W / 2, H - m)], fill=(254, 221, 0, 255))
    rad = W * 3.5 / 20
    cx, cy = W / 2, H / 2
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(0, 39, 118, 255))
    band = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(band)
    bw = max(2, int(W * 0.5 / 20))
    bd.arc([cx - rad * 2.0, cy - rad * 0.55, cx + rad * 2.6, cy + rad * 3.6], 200, 290, fill=255, width=bw)
    disc = Image.new("L", (W, H), 0)
    ImageDraw.Draw(disc).ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=255)
    band = Image.fromarray((np.asarray(band) & np.asarray(disc)).astype(np.uint8))
    im.paste((255, 255, 255, 255), (0, 0), band)
    return im.resize((w, h), Image.LANCZOS)


def side_canvas(side, logo_path):
    W, H = int((pl.Z1 - pl.Z0) * pl.PPM), int((pl.Y1 - pl.Y0) * pl.PPM)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def X(z):
        x = (z - pl.Z0) * pl.PPM
        return x if side == "left" else W - 1 - x

    def Y(y):
        return (pl.Y1 - y) * pl.PPM

    # registration
    z0, z1, y0, y1 = REG_BOX
    fr = pl.font(pl.SANS_BOLD, ["Bold"], 10)
    cap = fr.getbbox("PRCD")
    size = int(10 * (y1 - y0) * pl.PPM / (cap[3] - cap[1]))
    fr = pl.font(pl.SANS_BOLD, ["Bold"], size)
    width = fr.getlength(REGISTRATION) + size * 0.05 * (len(REGISTRATION) - 1)
    if width > (z1 - z0) * pl.PPM:
        size = int(size * (z1 - z0) * pl.PPM / width)
        fr = pl.font(pl.SANS_BOLD, ["Bold"], size)
    pl.text_layer(c, REGISTRATION, fr, X((z0 + z1) / 2), Y(y0), NAVY + (255,), anchor="ms", spacing=0.05)

    # FlyUni wordmark on the cowling
    lz0, lz1, ly0 = LOGO_BOX
    wm = pl.wordmark(logo_path)
    wm_w = int((lz1 - lz0) * pl.PPM)
    wm = wm.resize((wm_w, int(wm.height * wm_w / wm.width)), Image.LANCZOS)
    x_left = int(X(lz0)) if side == "left" else int(X(lz1))
    c.alpha_composite(wm, (x_left, int(Y(ly0) - wm.height)))

    # flag, hoist toward the nose on both sides
    fl = brazil_flag(int(FLAG_WIDTH * pl.PPM))
    fz, fy = FLAG_CENTER
    c.alpha_composite(fl, (int(X(fz) - fl.width / 2), int(Y(fy) - fl.height / 2)))
    return c


def paint(aircraft, logo, base_livery=BASE_LIVERY, cache=None, livery=None):
    objects = aircraft / "objects"
    out_dir = aircraft / "liveries" / livery / "objects" if livery else objects
    out_dir.mkdir(parents=True, exist_ok=True)
    base_dir = aircraft / "liveries" / base_livery / "objects"
    if not base_dir.exists():
        raise SystemExit(f"base livery not found: {base_dir}")
    tex = Image.open(base_dir / "ext.png").convert("RGBA")
    if cache and Path(cache).exists():
        mp = np.load(cache)
        P, N, cov = mp["P"], mp["N"], mp["cov"]
    else:
        pos, nrm, uv = obj8.read_obj8(objects / "SR22_exterior.obj")
        P, N, cov = obj8.uv_maps(pos, nrm, uv, tex.width)
        if cache:
            np.savez_compressed(cache, P=P, N=N, cov=cov)

    img = np.asarray(tex).astype(np.float32)
    rgb = teal_to_white(img[..., :3])
    z, y = P[..., 2], P[..., 1]
    sides = {
        "left": cov & (N[..., 0] < -0.15) & (P[..., 0] < 0.0),
        "right": cov & (N[..., 0] > 0.15) & (P[..., 0] > 0.0),
    }
    rng = np.random.default_rng(7)
    for box in ERASE_BOXES:
        for sel in sides.values():
            rgb = pl.erase_box(rgb, sel, z, y, box, rng)
    for side, sel in sides.items():
        d = pl.sample(side_canvas(side, logo), z[sel], y[sel], side)
        a = d[:, 3:4] / 255.0
        rgb[sel] = rgb[sel] * (1 - a) + d[:, :3] * a

    img[..., :3] = np.clip(rgb, 0, 255)
    out = Image.fromarray(img.astype(np.uint8), "RGBA")
    if np.asarray(tex)[..., 3].min() == 255:
        out = out.convert("RGB")
    out.save(out_dir / "ext.png", optimize=False)
    for name in ("ext_NML.png", "int1.png"):
        if (base_dir / name).exists():
            shutil.copy2(base_dir / name, out_dir / name)
    print("wrote", out_dir / "ext.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("aircraft", type=Path, help="the aircraft folder (Aircraft/Laminar Research/Cirrus SR22)")
    ap.add_argument("--logo", type=Path, required=True, help="FlyUni logo PNG with transparency")
    ap.add_argument("--base-livery", default=BASE_LIVERY)
    ap.add_argument("--cache", help="optional .npz cache for the UV maps")
    ap.add_argument("--livery", help="write into liveries/<name>/objects instead of the aircraft's own objects")
    a = ap.parse_args()
    paint(a.aircraft, a.logo, a.base_livery, a.cache, a.livery)


if __name__ == "__main__":
    main()
