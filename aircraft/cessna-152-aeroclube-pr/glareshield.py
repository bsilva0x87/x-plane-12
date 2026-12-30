"""The raised center of a Cessna 152 glareshield with its CESSNA plate, for `analog_panel.py`.

The bulge is modeled on top of the stock glareshield, which stays as it is below it. It takes the paint of the
glareshield under it, so the grain matches. What stands there moves: the compass goes up with the surface, and the
optional bobblehead goes beside the bulge. All measures are in meters, in the axes of the aircraft (z points aft).
"""

import sys

import numpy as np
from PIL import Image, ImageDraw

from shapes import font

LIFT, SUNK = 0.0450, 0.0020             # height of the bulge; its skirt starts this much inside the glareshield
FLAT, SIDE = 0.0850, 0.1500             # half widths, where the shoulders start and end
FRONT, BACK = (0.2000, 0.3000), 0.4620  # it rises between these two stations and ends in a rounded lip
FACE, FACE_BOTTOM, LIP = 0.4600, 0.3870, 0.0080
PLATE = 0.1150, 0.0265, 0.0025          # width, height, thickness
PLATE_PIXELS = 1524, 360, 740, 170      # left, top, width, height; a part of the texture the panel does not use
LINE_GAP = 64                           # between the two lines of the plate, in quarters of a texture pixel


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Surface:
    """Height and texture coordinates of the top of the stock glareshield."""

    def __init__(self, triangles):
        a, b, c = (triangles[:, i][:, [0, 2]] for i in range(3))
        area = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]) / 2
        center = triangles[:, :, :3].mean(1)
        keep = ((triangles[:, :, 4] > 0.7).all(1) & (area > 2e-5) & (np.abs(center[:, 0]) < 0.4)
                & (center[:, 1] > 0.33) & (center[:, 1] < 0.3935) & (center[:, 2] > 0.05) & (center[:, 2] < 0.49))
        self.triangles, self.center = triangles[keep], center[keep]
        if len(self.triangles) < 10:
            sys.exit("unexpected stock file: the glareshield is not where it was")
        self.maps = [np.linalg.solve(np.c_[t[:, [0, 2]], np.ones(3)], t[:, [1, 6, 7]]) for t in self.triangles]

    def at(self, x, z):
        """The linear map (x, z, 1) -> (y, u, v) of the uppermost triangle over a point."""
        inside = []
        for k, t in enumerate(self.triangles):
            weights = np.linalg.solve(np.c_[t[:, [0, 2]], np.ones(3)].T, (x, z, 1))
            if weights.min() > -1e-6:
                inside.append((np.array((x, z, 1)) @ self.maps[k][:, 0], k))
        nearest = np.hypot(self.center[:, 0] - x, self.center[:, 2] - z).argmin()
        return self.maps[max(inside)[1] if inside else nearest]


def bulge(triangles):
    """The triangles of the bulge and of the plate; `triangles` are those of the object with the glareshield."""
    surface = Surface(triangles)
    columns = np.linspace(-SIDE, SIDE, 49)
    stations = np.linspace(FRONT[0], BACK - 0.004, 20)
    base = [np.array((0.06, z, 1)) @ surface.at(0.06, z)[:, 0] - SUNK for z in stations]
    grid = []
    for x in columns:
        side = LIFT * smooth((SIDE - abs(x)) / (SIDE - FLAT))
        rows = [(x, y + side * smooth((z - FRONT[0]) / (FRONT[1] - FRONT[0])), z) for y, z in zip(base, stations)]
        top, radius = rows[-1][1], LIP * min(1, side / (3 * LIP))
        rows += [(x, top - radius + radius * np.cos(a), BACK + radius * np.sin(a)) for a in np.linspace(0, np.pi, 9)]
        rows += [(x, top - 2 * radius, FACE), (x, min(FACE_BOTTOM, top - 2 * radius), FACE)]
        grid.append(rows)
    grid = np.array(grid)
    middle = grid[len(columns) // 2]
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(middle, axis=0), axis=1))]
    edge = len(stations) - 1
    # The station whose paint each row takes, mirrored after the edge.
    along = np.r_[stations, stations[-1] - (length[edge + 1:] - length[edge])]

    across, down = np.gradient(grid, axis=0), np.gradient(grid, axis=1)
    normals = np.cross(down, across)
    normals /= np.maximum(np.linalg.norm(normals, axis=2, keepdims=True), 1e-9)
    normals[:, -2:] = 0, 0, 1
    out = []
    for i in range(len(columns) - 1):
        for j in range(grid.shape[1] - 1):
            paint = surface.at((columns[i] + columns[i + 1]) / 2, (along[j] + along[j + 1]) / 2)[:, 1:]
            corners = [np.r_[grid[a, b], normals[a, b], np.array((columns[a], along[b], 1)) @ paint]
                       for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            out += [corners[:3], [corners[0], *corners[2:]]]
    face = (middle[-2][1] + middle[-1][1] + 0.004) / 2          # between the lip and the stock glareshield
    return np.array([clockwise(np.array(t)) for t in [*out, *plate(face)] if thick(np.array(t))])


def thick(t):
    return np.linalg.norm(np.cross(t[1, :3] - t[0, :3], t[2, :3] - t[0, :3])) > 1e-10


def clockwise(t):
    facing = np.cross(t[2, :3] - t[0, :3], t[1, :3] - t[0, :3]) @ t[:, 3:6].sum(0)
    return t if facing > 0 else t[::-1]


def plate(y):
    """The box of the plate, centered at the height y."""
    width, height, depth = PLATE
    left, top, w, h = PLATE_PIXELS
    corners = np.array([(-1, 1), (1, 1), (1, -1), (-1, -1)]) / 2 * (width, height) + (0, y)
    uv = np.array([(left, top), (left + w, top), (left + w, top + h), (left, top + h)]) / 4096
    uv[:, 1] = 1 - uv[:, 1]
    front = [np.r_[c, FACE + depth, 0, 0, 1, t] for c, t in zip(corners, uv)]
    out = [front[:3], [front[0], *front[2:]]]
    rim = np.array((left + 3, 4096 - top - 3)) / 4096
    for a, b in zip(corners, np.roll(corners, -1, axis=0)):
        n = np.array((a[1] - b[1], b[0] - a[0], 0)) / np.hypot(*(b - a))
        side = [np.r_[c, z, n, rim] for c, z in ((a, FACE), (a, FACE + depth), (b, FACE + depth), (b, FACE))]
        out += [side[:3], [side[0], *side[2:]]]
    return out


def paint_plate(image, kind, registration=None):
    """Draw the plate in its place of one of the panel textures: "" (color), "_LIT" or "_NRM". With a registration it
    goes on a second line, under CESSNA."""
    left, top, w, h = PLATE_PIXELS
    if kind == "":
        big = Image.new("RGB", (w * 4, h * 4), (12, 12, 13))
        draw = ImageDraw.Draw(big)
        draw.rectangle((24, 24, w * 4 - 25, h * 4 - 25), outline=(92, 92, 95), width=8)
        face, gap = font("Times New Roman.ttf", 375), 34
        cap = -face.getbbox("H", anchor="ls")[1]
        lines = ["CESSNA"] + ([registration] if registration else [])
        baseline = (h * 4 - cap * len(lines) - LINE_GAP * (len(lines) - 1)) / 2 + cap
        for letters in lines:
            widths = [draw.textlength(c, font=face) for c in letters]
            x = (w * 4 - sum(widths) - gap * (len(letters) - 1)) / 2
            for c, wide in zip(letters, widths):
                draw.text((x, baseline), c, font=face, fill=(205, 205, 205), anchor="ls")
                x += wide + gap
            baseline += cap + LINE_GAP
        patch = np.dstack([np.asarray(big.resize((w, h), Image.LANCZOS)), np.full((h, w), 255)])
    else:
        patch = (0, 0, 0, 255) if kind == "_LIT" else (128, 128, 0, 60)
    out = image.copy()
    out[top:top + h, left:left + w] = patch
    return out
