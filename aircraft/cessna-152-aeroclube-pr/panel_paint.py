"""Cream paint with a fine grain for the metal sheet of the panel, for `analog_panel.py`.

The gray of the stock texture is read as light and shadow and multiplied into the new color, so the shadows around
gauges, seams and screws stay. White lettering on the sheet turns dark, to be readable; black panels keep theirs.
"""

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

CREAM, INK = (200, 190, 164), (30, 28, 26)
GRAY, CONTRAST = 140.0, 0.85            # the stock gray that becomes CREAM, and how much of the shading is kept
GRAIN, BUMP, GLOSS = 0.040, 13.0, 45    # spread of the grain in the color and in the normal map; a satin finish
# Lettering painted on the sheet: x0, y0, x1, y1 in meters.
LETTERING = (
    (-0.4424, 0.3129, -0.3919, 0.3259), (-0.5086, 0.2394, -0.4409, 0.2920), (-0.3773, 0.1149, -0.2862, 0.1452),
    (0.2878, 0.1149, 0.3789, 0.1452), (-0.1346, 0.3373, -0.1190, 0.3462), (0.4258, 0.2967, 0.4378, 0.3045),
    (0.4096, 0.2722, 0.4185, 0.2910), (0.4430, 0.2712, 0.4518, 0.2936), (0.4211, 0.2608, 0.4424, 0.2681))


def pixels(sheet, size, rectangle):
    x0, y0, x1, y1 = rectangle
    (u0, v0), (u1, v1) = (np.array((x, y, 1)) @ sheet.uv for x, y in ((x0, y0), (x1, y1)))
    return slice(round((1 - v1) * size), round((1 - v0) * size)), slice(max(round(u0 * size), 0), round(u1 * size))


def area(sheet, size, black):
    """Where the sheet is painted, without the black panels on it."""
    mask = Image.new("L", (size, size))
    draw = ImageDraw.Draw(mask)
    flat, points = sheet.triangles, np.ones(sheet.triangles.shape[:2] + (3,))
    points[..., :2] = flat[..., :2]
    near = np.abs(flat[..., 2] - sheet.z(flat[..., 0], flat[..., 1])) < 0.004           # the clock is in a recess
    planar = np.abs(points @ sheet.uv - flat[..., 6:8]).max(-1) < 0.002
    for triangle in flat[(near & planar & (flat[..., 5] > 0.99) & (flat[..., 1] > 0.0395)).all(1)]:
        draw.polygon([(u * size, (1 - v) * size) for u, v in triangle[:, 6:8]], fill=1)
    for (x, y, radius), _ in sheet.covers:
        u, v = np.array((x, y, 1)) @ sheet.uv
        r = radius * sheet.uv[0, 0] * size + 3
        draw.ellipse((u * size - r, (1 - v) * size - r, u * size + r, (1 - v) * size + r), fill=1)
    mask = ndimage.binary_dilation(np.asarray(mask) > 0, iterations=2)
    for rectangle in black:
        mask[pixels(sheet, size, rectangle)] = False
    return mask


def cream(image, kind, sheet, black):
    """Paint the sheet in one of the panel textures: "" (color), "_LIT" (unchanged) or "_NRM"."""
    if kind == "_LIT":
        return image
    size = len(image)
    mask = area(sheet, size, black)
    rows, columns = np.where(mask)
    box = slice(rows.min(), rows.max() + 1), slice(columns.min(), columns.max() + 1)
    mask, part = mask[box], image[box].astype(float)
    noise = np.random.default_rng(152).standard_normal(mask.shape)
    grain = ndimage.gaussian_filter(noise, 0.6) - ndimage.gaussian_filter(noise, 1.6)
    grain /= grain.std()
    if kind == "":
        light = part[..., :3].mean(-1)
        ink = np.zeros(light.shape)
        for rectangle in LETTERING:
            place = tuple(slice(a.start - b.start, a.stop - b.start) for a, b in zip(pixels(sheet, size, rectangle), box))
            here = light[place]
            under = ndimage.gaussian_filter(ndimage.grey_opening(here, 9), 2)
            above = np.clip(here - under - 4, 0, None)
            ink[place] = np.clip(above / (0.6 * np.percentile(above[above > 8], 95)), 0, 1)
            light[place] = np.minimum(here, under + 4)
        paint = (light / GRAY)[..., None] ** CONTRAST * CREAM * (1 + GRAIN * grain[..., None])
        part[mask, :3] = (paint * (1 - ink[..., None]) + np.array(INK) * ink[..., None])[mask]
    else:
        slope = np.stack(np.gradient(grain)[::-1], -1)
        part[mask, :2] += (BUMP * slope / slope.std())[mask]
        part[mask, 2:] = 0, GLOSS
    out = image.copy()
    out[box] = np.clip(np.round(part), 0, 255)
    return out
