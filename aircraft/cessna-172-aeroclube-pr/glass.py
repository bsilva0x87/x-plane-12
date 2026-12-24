"""Clearer windows and livelier lamps for the Cessna 172 liveries.

The stock windows blend 37% of a mid gray over the cabin and carry a heavily scratched gloss map, so they look milky and
blur the sky they reflect. The lenses are flat, low-contrast pictures. Both are textures, which a livery can replace.

`glass_out.obj` uses BLEND_GLASS: alpha only fades the diffuse color, and reflections stay at full strength. In its
normal map blue is the base reflectance (it acts as metalness above 0.08) and alpha is the gloss.
"""

from __future__ import annotations

import numpy as np
from PIL import Image

import obj8

TINT = (100, 116, 114)     # faint green-gray, the color of thick acrylic
CLEAR = 0.42               # share of the stock opacity that is kept on the panes
REFLECTANCE = 110          # blue channel of the normal map; stock is 51
SCRATCHES = 0.22           # share of the stock scratches and smudges that is kept

RED = ((70, 0, 4), (226, 20, 18))          # lens colors, edge and center
GREEN = ((0, 58, 48), (22, 208, 160))


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def windows(color, normal):
    """New color and normal map for the windows; the dark rubber seal around each pane keeps its opacity."""
    c, n = np.asarray(color, np.float32).copy(), np.asarray(normal, np.float32).copy()
    seal = smoothstep(115, 170, c[..., 3])[..., None]
    c[..., :3] = c[..., :3] * seal + np.array(TINT, np.float32) * (1 - seal)
    c[..., 3:] *= CLEAR + (1 - CLEAR) * seal
    n[..., 2] = REFLECTANCE
    n[..., 3] = 255 - (255 - n[..., 3]) * SCRATCHES
    return tuple(Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), "RGBA") for a in (c, n))


def lamp(img, part, paint):
    """Repaint the texels of a lens; `paint(old, r)` gets the distance to its center, 0 to 1."""
    cov = obj8.uv_maps(*part, img.shape[1])[2]
    ys, xs = np.where(cov)
    cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    r = np.hypot((ys - cy) / (np.ptp(ys) / 2 + 1), (xs - cx) / (np.ptp(xs) / 2 + 1))
    img[ys, xs] = np.clip(paint(img[ys, xs], r[:, None]), 0, 255)


def lens(colors):
    """Colored glass dome: deep at the edge, bright over the bulb, with fine molded rings."""
    edge, center = (np.array(c, np.float32) for c in colors)

    def paint(_, r):
        k = np.clip(1 - r, 0, 1) ** 0.8 * (1 + 0.10 * np.cos(r * 40))
        return edge + (center - edge) * k + 150 * np.exp(-(r / 0.16) ** 2)
    return paint


def reflector(old, r):
    """Sealed beam or strobe tube: a bright mirror with real contrast instead of an even gray."""
    lum = old.mean(-1, keepdims=True)
    return (old - lum.mean()) * 1.9 + 178 - 55 * np.clip(r, 0, 1) ** 3


def beacon(old, _):
    """Red glass whose molded ribs keep their pattern; the metal ring under it is left alone."""
    red = (old[:, :1] - old[:, 1:].mean(-1, keepdims=True)) > 25
    lum = old.mean(-1, keepdims=True)
    k = smoothstep(*np.percentile(lum[red], (3, 97)), lum)
    edge, center = (np.array(c, np.float32) for c in RED)
    return np.where(red, edge + (center - edge) * k, old)


def wing_lamps(img, find):
    """`find(lo, hi)` returns the part of the model that lies whole between two corners, in meters."""
    lamp(img, find((-5.40, 0.74, 0.80), (-5.35, 0.82, 0.92)), lens(RED))
    lamp(img, find((5.37, 0.74, 0.80), (5.42, 0.82, 0.92)), lens(GREEN))
    lamp(img, find((-2.83, 0.65, 0.605), (-2.71, 0.77, 0.650)), reflector)      # landing
    lamp(img, find((-2.70, 0.65, 0.605), (-2.57, 0.77, 0.640)), reflector)      # taxi
    lamp(img, find((-5.49, 0.71, 1.09), (-5.45, 0.75, 1.15)), reflector)        # strobes, one texture for both


def tail_lamps(img, find):
    lamp(img, find((-0.03, 1.52, 6.17), (0.03, 1.58, 6.24)), beacon)
