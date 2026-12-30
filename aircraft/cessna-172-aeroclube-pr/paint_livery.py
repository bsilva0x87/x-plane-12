#!/usr/bin/env python3
"""Paint the Aeroclube do Paraná PR-JSS and PR-BBE schemes as liveries of the stock Laminar Cessna 172 SP.

No aircraft file ships with the script. It reads the plain `full_white` livery that comes with X-Plane from the
user's own disk, whose texture holds only shading, rivets and panel lines, and multiplies the new paint into it:

  * `schemes.py` draws each side of the aircraft in a side view, in meters
  * every texel of the fuselage, wheel fairing, spinner and wing tip textures knows the 3D point it lands on
    (`obj8.py`, shared with the SR22 liveries), so the side views are projected back through those points
  * dark and colored parts of the stock texture (tires, vents, placards) are kept as they are
  * `glass.py` makes the windows clearer and more reflective and repaints the lenses of the lamps
  * `spinner_finish.py` turns the polished metal of the spinner into matte paint

See README.md for the full procedure.
"""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "cirrus-sr22-flyuni")]
import glass  # noqa: E402
import obj8  # noqa: E402
import spinner_finish  # noqa: E402
from schemes import SCHEMES  # noqa: E402
from shapes import PPM, Y1, Z0, Canvas, Emblem  # noqa: E402

BASE_LIVERY = "full_white"
WING_TIP_X = 5.2          # the wing tip fairings start here, meters from the centerline
STAB_TIP_X = 1.50         # and the tips of the horizontal stabilizer here, for schemes with a `stab_tip` color
WING_SCALE = 2            # the wing texture is enlarged so the small title on the tips stays legible
BLEED = 10                # texels painted past the edge of each UV island, so mipmaps do not show seams
LOGO = HERE.parent.parent / "resources" / "branding" / "logo-aeroclube-pr.png"


def clone(src, dst):
    """Copy a file the livery reuses unchanged; on APFS the copy is a clone that takes no extra space."""
    dst.unlink(missing_ok=True)
    if sys.platform == "darwin" and subprocess.run(["cp", "-c", str(src), str(dst)], capture_output=True).returncode == 0:
        return
    shutil.copy2(src, dst)


def load_schemes(path):
    """The SCHEMES of another `schemes.py`. It is loaded by path, under its own module name, as it shares its file name
    with the one here; like that one it may import `shapes`, and `schemes` to reuse the shared design."""
    spec = importlib.util.spec_from_file_location("extra_schemes", path)
    if spec is None or not Path(path).is_file():
        raise SystemExit(f"schemes file not found: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.SCHEMES


def parts(pos):
    """Label the triangles by connected part: triangles that share a vertex position belong together."""
    key = np.round(pos.reshape(-1, 3) * 2000).astype(int)
    _, ids = np.unique(key, axis=0, return_inverse=True)
    ids = ids.reshape(-1, 3)
    a, b = np.r_[ids[:, 0], ids[:, 1]], np.r_[ids[:, 1], ids[:, 2]]
    n = ids.max() + 1
    labels = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)[1]
    return labels[ids[:, 0]]


def select_parts(mesh, test):
    """Keep only the parts whose bounding box passes the test(lo, hi)."""
    pos = mesh[0]
    labels = parts(pos)
    keep = np.zeros(len(pos), bool)
    for k in np.unique(labels):
        m = labels == k
        v = pos[m].reshape(-1, 3)
        if test(v.min(0), v.max(0)):
            keep |= m
    if not keep.any():
        raise SystemExit("the model does not have the expected parts: this X-Plane version needs new selections")
    return tuple(a[keep] for a in mesh)


def finder(mesh):
    """Function that returns the parts lying whole between two corners, given in meters."""
    labels = parts(mesh[0])
    n = labels.max() + 1
    lo, hi = np.full((n, 3), np.inf), np.full((n, 3), -np.inf)
    np.minimum.at(lo, labels, mesh[0].min(1))
    np.maximum.at(hi, labels, mesh[0].max(1))

    def find(a, b):
        k = ((lo >= a) & (hi <= b)).all(1)[labels]
        if not k.any():
            raise SystemExit("a lamp was not found: this X-Plane version needs new positions")
        return tuple(m[k] for m in mesh)
    return find


def sample(img, side, z, y):
    """Bilinear lookup of a side view at points in meters."""
    a = np.asarray(img, np.float32)
    x = (z - Z0) * PPM
    if side == "right":
        x = img.width - 1 - x
    at = np.array([(Y1 - y) * PPM, x])
    return np.stack([ndimage.map_coordinates(a[..., k], at, order=1, mode="nearest") for k in range(3)], -1)


def project(paint, touched, maps, views):
    """Write the paint color of every covered texel, taking each side from its own view."""
    P, _, cov = maps
    for side, view in views.items():
        m = cov & ((P[..., 0] < 0) if side == "left" else (P[..., 0] >= 0))
        paint[m] = sample(view, side, P[..., 2][m], P[..., 1][m])
    touched |= cov


def finish(base, paint, touched):
    """Multiply the paint into the shading of the white base; neutral light texels only."""
    dist, near = ndimage.distance_transform_edt(~touched, return_indices=True)
    reach = dist <= BLEED
    paint = paint[near[0], near[1]]
    lum = base @ np.array([0.299, 0.587, 0.114], np.float32)
    white = np.percentile(lum[touched], 90)
    neutral = np.clip((42 - (base.max(-1) - base.min(-1))) / 20, 0, 1)
    k = (reach * neutral)[..., None]
    out = base * (1 - k) + paint * (np.minimum(lum / white, 1.03))[..., None] * k
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))


def with_lamps(painted, base, lamps):
    """Put the repainted lamps over the finished texture."""
    changed = (lamps != base).any(-1)
    out = np.array(painted)
    out[changed] = lamps[changed] + 0.5
    return Image.fromarray(out)


def stab_tips(painted, base, stab, color):
    """Paint the ends of the horizontal stabilizer, which the side views do not reach; the rest of it stays."""
    P, _, cov = stab
    tip = cov & (np.abs(P[..., 0]) > STAB_TIP_X)
    paint = np.full_like(base, 255)
    paint[tip] = color
    stamp = np.asarray(finish(base, paint, tip))
    reach = (ndimage.distance_transform_edt(~tip) <= BLEED) & ~(cov & ~tip)     # no bleeding inboard
    out = np.array(painted)
    out[reach] = stamp[reach]
    return Image.fromarray(out)


def smooth(img):
    """Soften the hard polygon edges of a view by about one texel."""
    return Image.fromarray(ndimage.gaussian_filter(np.asarray(img), (1.1, 1.1, 0)))


def paint(aircraft, schemes, logo, badge="CESSNA 172", table=SCHEMES):
    objects, base_dir = aircraft / "objects", aircraft / "liveries" / BASE_LIVERY / "objects"
    if not (base_dir / "fuselage.dds").exists():
        raise SystemExit(f"base livery not found: {base_dir}")
    fuselage = Image.open(base_dir / "fuselage.dds").convert("RGB")
    wings = Image.open(base_dir / "wings.dds").convert("RGB")
    wings = wings.resize((wings.width * WING_SCALE, wings.height * WING_SCALE), Image.BICUBIC)

    # fuselage, fin and rudder; the antennas and other small parts keep the stock white
    fuselage_mesh, wings_mesh = obj8.read_obj8(objects / "fuselage.obj"), obj8.read_obj8(objects / "wings.obj")
    body = select_parts(fuselage_mesh, lambda lo, hi: (hi - lo).max() > 1.0)
    pants = select_parts(obj8.read_obj8(objects / "fuselage_gear.obj"),
                         lambda lo, hi: hi[2] - lo[2] > 0.5 and hi[1] < -0.7)
    spinner = select_parts(obj8.read_obj8(objects / "fuselage_prop.obj"),
                           lambda lo, hi: max(abs(lo[:2]).max(), abs(hi[:2]).max()) < 0.2)
    tips = select_parts(wings_mesh,
                        lambda lo, hi: min(abs(lo[0]), abs(hi[0])) > WING_TIP_X and hi[2] - lo[2] > 0.4)  # not the lights
    maps = {k: obj8.uv_maps(*mesh, size) for k, mesh, size in (
        ("body", body, fuselage.width), ("pants", pants, fuselage.width), ("spinner", spinner, fuselage.width),
        ("tips", tips, wings.width))}
    # the stabilizer is part of the wing object
    stab = select_parts(wings_mesh, lambda lo, hi: lo[2] > 4.9 and (hi - lo).max() > 1.0)
    maps["stab"] = obj8.uv_maps(*stab, wings.width)
    emblem = Emblem(logo)
    panes, panes_normal = glass.windows(Image.open(objects / "glass_out.dds").convert("RGBA"),
                                        Image.open(objects / "glass_out_NRM.png").convert("RGBA"))
    normal = spinner_finish.matte(Image.open(objects / "fuselage_NRM.png").convert("RGBA"), maps["spinner"][2])
    fuselage_base, wings_base = np.array(fuselage, np.float32), np.array(wings, np.float32)
    lamps = {"fuselage": fuselage_base.copy(), "wings": wings_base.copy()}
    glass.tail_lamps(lamps["fuselage"], finder(fuselage_mesh))
    glass.wing_lamps(lamps["wings"], finder(wings_mesh))

    for key in schemes:
        s = table[key]
        folder = aircraft / "liveries" / s.livery
        out = folder / "objects"
        out.mkdir(parents=True, exist_ok=True)

        views = {side: smooth(s.paint(side, emblem, badge)) for side in ("left", "right")}
        base = fuselage_base
        color, touched = np.full_like(base, 255), np.zeros(base.shape[:2], bool)
        project(color, touched, maps["body"], views)
        project(color, touched, maps["pants"], views)
        cov = maps["spinner"][2]
        color[cov] = s.spinner
        touched |= cov
        with_lamps(finish(base, color, touched), base, lamps["fuselage"]).save(out / "fuselage.png")

        tip_views = {}
        for side in ("left", "right"):
            c = Canvas(side, s.wing_tip)
            s.wing_tip_art(c)
            tip_views[side] = smooth(c.img)
        base = wings_base
        color, touched = np.full_like(base, 255), np.zeros(base.shape[:2], bool)
        project(color, touched, maps["tips"], tip_views)
        painted = finish(base, color, touched)
        if getattr(s, "stab_tip", None):
            painted = stab_tips(painted, base, maps["stab"], s.stab_tip)
        with_lamps(painted, base, lamps["wings"]).save(out / "wings.png")
        normal.save(out / "fuselage_NRM.png")
        panes.save(out / "glass_out.png")
        panes_normal.save(out / "glass_out_NRM.png")
        (out / "wings.dds").unlink(missing_ok=True)      # left by an earlier version of this script
        clone(base_dir / "broken.dds", out / "broken.dds")
        print("wrote", folder)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("aircraft", type=Path, help="the folder of the Cessna 172 SP or of a copy of it")
    ap.add_argument("schemes", nargs="*", help=f"schemes to paint: {', '.join(SCHEMES)} or those of --schemes-file (default: all)")
    ap.add_argument("--schemes-file", type=Path, help="a schemes.py of another folder, whose schemes can be painted too")
    ap.add_argument("--logo", type=Path, default=LOGO, help="club logo PNG (default: the copy in resources/branding)")
    ap.add_argument("--badge", default="CESSNA 172", help="model lettering on the doors (default: %(default)s)")
    a = ap.parse_args()
    extra = load_schemes(a.schemes_file) if a.schemes_file else {}
    table = {**SCHEMES, **extra}
    unknown = set(a.schemes) - set(table)
    if unknown:
        ap.error(f"unknown scheme: {', '.join(sorted(unknown))}")
    paint(a.aircraft, a.schemes or list(extra or SCHEMES), a.logo, a.badge, table)


if __name__ == "__main__":
    main()
