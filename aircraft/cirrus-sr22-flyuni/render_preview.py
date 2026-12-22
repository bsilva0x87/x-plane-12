#!/usr/bin/env python3
"""Render flat side views of the painted SR22 and, optionally, the aircraft-picker icons.

No lighting, just the texture as it lands on the model: good enough to check decal placement before
starting X-Plane. Icons are a flat fallback for a livery when Blender is not available.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obj8  # noqa: E402

Z0, Z1, Y0, Y1 = -3.2, 5.4, -0.2, 2.8


def side_view(P, cov, tex, side, ppm):
    W, H = int((Z1 - Z0) * ppm), int((Y1 - Y0) * ppm)
    p, c = P[cov], tex[cov]
    o = np.argsort(-p[:, 0]) if side == "left" else np.argsort(p[:, 0])  # nearest texel drawn last
    p, c = p[o], c[o]
    u = ((p[:, 2] - Z0) * ppm).astype(int)
    if side == "right":
        u = W - 1 - u
    v = ((Y1 - p[:, 1]) * ppm).astype(int)
    k = (u >= 0) & (u < W) & (v >= 0) & (v < H)
    img = np.zeros((H, W, 4), np.uint8)
    img[v[k], u[k], :3] = c[k]
    img[v[k], u[k], 3] = 255
    return Image.fromarray(img, "RGBA")


def icon(view, size):
    W, H = size
    bg = np.zeros((H, W, 3), np.float32)
    t = np.linspace(0, 1, H)[:, None]
    bg[:] = ((1 - t) * np.array([150, 185, 225]) + t * np.array([225, 235, 245]))[:, None, :]
    canvas = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
    bbox = view.getbbox()
    plane = view.crop(bbox)
    scale = min(W * 0.94 / plane.width, H * 0.9 / plane.height)
    plane = plane.resize((int(plane.width * scale), int(plane.height * scale)), Image.LANCZOS)
    canvas.alpha_composite(plane, ((W - plane.width) // 2, (H - plane.height) // 2))
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("aircraft", type=Path)
    ap.add_argument("--out", type=Path, default=Path("."), help="folder for the side views")
    ap.add_argument("--ppm", type=float, default=150, help="pixels per meter")
    ap.add_argument("--livery", help="preview liveries/<name> instead of the aircraft's own texture")
    ap.add_argument("--icons", action="store_true", help="also write flat <acf>_icon11.png and _thumb.png into the livery")
    a = ap.parse_args()
    if a.icons and not a.livery:
        ap.error("--icons needs --livery: the stock icons of the aircraft are never replaced")
    tex_dir = a.aircraft / "liveries" / a.livery if a.livery else a.aircraft

    tex_img = Image.open(tex_dir / "objects" / "ext.png").convert("RGB")
    size = 2048
    tex = np.asarray(tex_img.resize((size, size), Image.LANCZOS))
    pos, nrm, uv = obj8.read_obj8(a.aircraft / "objects" / "SR22_exterior.obj")
    P, _, cov = obj8.uv_maps(pos, nrm, uv, size)
    a.out.mkdir(parents=True, exist_ok=True)
    views = {}
    for side in ("left", "right"):
        views[side] = side_view(P, cov, tex, side, a.ppm)
        views[side].save(a.out / f"preview_{side}.png")
        print("wrote", a.out / f"preview_{side}.png")
    if a.icons:
        acf = next(a.aircraft.glob("*.acf"))
        big = side_view(P, cov, tex, "left", 100)  # dense enough to leave no gaps
        icon(big, (800, 450)).save(tex_dir / (acf.stem + "_icon11.png"))
        icon(big, (174, 107)).save(tex_dir / (acf.stem + "_icon11_thumb.png"))
        print("wrote icons in", tex_dir)


if __name__ == "__main__":
    main()
