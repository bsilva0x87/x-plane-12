"""Rework the metal sheet of the stock Cessna 172 SP panel, for `analog_panel.py`.

The sheet has real holes for the round gauges and painted black areas behind the other units. To move or repeat
something, a piece of the sheet with its holes and screws is copied to the new place, flush, and the sheet there is
cut away. The textures get a copy of the same piece, with the shade of the paint around the new place, so no edge
shows. Flat covers in the paint of the sheet close what was left open.
"""

import sys

import numpy as np

FLUSH = 0.0010          # how far a corner may be from the plane of the sheet
RELIEF = -0.0060, 0.0080        # how far the edges of the holes reach behind it, screws and breakers in front
RAISED = 0.0020         # thickness of the covers
TEXTURE = 4096          # pixels, the size of the stock panel textures
EDGE = 9                # pixels averaged along the edges of a piece, against the grain of the paint


def clip(polygon, axis, limit, keep_above):
    """The part of a convex polygon on one side of x or y = limit; every vertex value is interpolated."""
    out = []
    for a, b in zip(polygon, np.roll(polygon, -1, axis=0)):
        inside_a, inside_b = ((p[axis] >= limit) == keep_above for p in (a, b))
        if inside_a:
            out.append(a)
        if inside_a != inside_b:
            cut = a + (b - a) * (limit - a[axis]) / (b[axis] - a[axis])
            cut[axis] = limit
            out.append(cut)
    return np.array(out).reshape(-1, len(polygon[0]))


def inside(polygon, x0, y0, x1, y1):
    for axis, limit, above in ((0, x0, True), (0, x1, False), (1, y0, True), (1, y1, False)):
        if len(polygon):
            polygon = clip(polygon, axis, limit, above)
    return polygon


def outside(polygon, x0, y0, x1, y1):
    """The parts of a polygon left, right, below and above a rectangle."""
    middle = inside(polygon, x0, -9, x1, 9)
    parts = [clip(polygon, 0, x0, False), clip(polygon, 0, x1, True)]
    if len(middle):
        parts += [clip(middle, 1, y0, False), clip(middle, 1, y1, True)]
    return [p for p in parts if len(p) > 2]


class Sheet:
    @staticmethod
    def tables(lines):
        return (np.array([x.split()[1:9] for x in lines if x.startswith("VT")], float),
                np.array([int(i) for x in lines if x.startswith("IDX") for i in x.split()[1:]]))

    @classmethod
    def read(cls, text):
        """All triangles of an object: 3 vertices of x, y, z, normal, u, v."""
        vertices, index = cls.tables(text.split("\n"))
        return vertices[index.reshape(-1, 3)]

    def __init__(self, text):
        self.lines = text.rstrip().split("\n")
        self.vertices, self.index = self.tables(self.lines)
        triangles = self.read(text)
        # The plane of the sheet and its texture mapping, from the large corner triangles right of the radios.
        flat = (triangles[:, :, 5] > 0.99).all(1) & (np.abs(triangles[:, :, 2] - 0.358) < 0.0035).all(1)
        u, v = triangles[:, 1, :2] - triangles[:, 0, :2], triangles[:, 2, :2] - triangles[:, 0, :2]
        area = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2
        right = triangles[flat & (area > 4e-4) & (triangles[:, :, 0] > 0.17).all(1)
                          & (triangles[:, :, 1] > 0.0395).all(1)].reshape(-1, 8)
        fit = np.c_[right[:, :2], np.ones(len(right))]
        self.depth = np.linalg.lstsq(fit, right[:, 2], rcond=None)[0]
        self.uv = np.linalg.lstsq(fit, right[:, 6:8], rcond=None)[0]
        self.normal = right[0, 3:6]
        if len(right) < 9 or np.abs(fit @ self.depth - right[:, 2]).max() > FLUSH or np.abs(fit @ self.uv - right[:, 6:8]).max() > 0.002:
            sys.exit("unexpected stock file: the panel sheet is not where it was")
        above = triangles[:, :, 2] - self.z(triangles[:, :, 0], triangles[:, :, 1])
        self.on_sheet = flat & (np.abs(above) < FLUSH).all(1)
        self.relief = ~self.on_sheet & ((above > RELIEF[0]) & (above < RELIEF[1])).all(1)      # screws, breakers, edges of the holes
        self.triangles, self.holes, self.added = triangles, [], []
        self.copies, self.covers = [], []

    def z(self, x, y):
        return self.depth[0] * x + self.depth[1] * y + self.depth[2]

    def overlapping(self, x0, y0, x1, y1):
        low, high = self.triangles[:, :, :2].min(1), self.triangles[:, :, :2].max(1)
        hit = (low[:, 0] < x1) & (high[:, 0] > x0) & (low[:, 1] < y1) & (high[:, 1] > y0)
        return np.where(hit & self.on_sheet)[0]

    def polygon(self, corners):
        self.added += [corners[[0, i, i + 1]] for i in range(1, len(corners) - 1)]

    def rim(self, corners, paint):
        """Side walls from a raised outline (clockwise, seen by the pilot) back to the sheet."""
        for (ax, ay), (bx, by) in zip(corners, np.roll(corners, -1, axis=0)):
            n = np.array([ay - by, bx - ax, 0]) / np.hypot(bx - ax, by - ay)
            uv = [np.array([x + paint[0], y + paint[1], 1]) @ self.uv for x, y in ((ax, ay), (bx, by))]
            front, back = RAISED, -0.0005
            self.polygon(np.array([[bx, by, self.z(bx, by) + back, *n, *uv[1]], [bx, by, self.z(bx, by) + front, *n, *uv[1]],
                                   [ax, ay, self.z(ax, ay) + front, *n, *uv[0]], [ax, ay, self.z(ax, ay) + back, *n, *uv[0]]]))

    def move(self, piece, dx, dy, blend=True):
        """Copy a rectangle of the sheet, holes included, in place of the sheet at the new position."""
        x0, y0, x1, y1 = piece
        x, y = self.triangles[:, :, 0], self.triangles[:, :, 1]
        parts = [inside(self.triangles[k], *piece) for k in self.overlapping(*piece)]
        parts += list(self.triangles[self.relief & ((x > x0) & (x < x1) & (y > y0) & (y < y1)).all(1)])
        shift = np.round((np.array([dx, dy]) @ self.uv[:2]) * TEXTURE) / TEXTURE        # whole pixels stay sharp
        for part in parts:
            if len(part) > 2:
                part = part + np.array([dx, dy, self.z(dx, dy) - self.z(0, 0), 0, 0, 0, 0, 0])
                planar = np.c_[part[:, 0] - dx, part[:, 1] - dy, np.ones(len(part))] @ self.uv
                if np.abs(planar - part[:, 6:8]).max() < 0.002:         # not the parts with a texture of their own
                    part[:, 6:8] += shift
                self.polygon(part)
        self.holes.append((x0 + dx, y0 + dy, x1 + dx, y1 + dy))
        self.copies.append((piece, shift, blend))

    def paint(self, image, blend):
        """Copy the moved pieces in one of the textures; `blend` gives them the shade of the paint around them."""
        source, out = image.astype(float), image.copy()
        for (x0, y0, x1, y1), shift, blend_piece in self.copies:
            (u0, v0), (u1, v1) = (np.array([x, y, 1]) @ self.uv for x, y in ((x0, y0), (x1, y1)))
            left, right = (round(u * TEXTURE) for u in (u0, u1))
            top, bottom = (round((1 - v) * TEXTURE) for v in (v1, v0))
            across, down = (np.round(shift * (TEXTURE, -TEXTURE))).astype(int)
            old = source[top:bottom, left:right]
            new = source[top + down:bottom + down, left + across:right + across]
            if blend and blend_piece:
                old = np.dstack([old[..., :3] / np.maximum(shade(old), 1) * shade(new), old[..., 3:]])
            out[top + down:bottom + down, left + across:right + across] = np.clip(np.round(old), 0, 255)
        rows, columns = np.mgrid[:TEXTURE, :TEXTURE]
        for (x, y, radius), shift in self.covers:
            u, v = np.array([x, y, 1]) @ self.uv
            reach = radius * self.uv[0, 0] * TEXTURE + 3
            disc = np.hypot(columns - u * TEXTURE, rows - (1 - v) * TEXTURE) < reach
            across, down = (np.round(shift * (TEXTURE, -TEXTURE))).astype(int)
            out[disc] = image[rows[disc] + down, columns[disc] + across]
        return out

    def cut(self):
        """Cut every hole out of the sheet; returns the triangles replaced by what is left of them."""
        gone = sorted({int(k) for hole in self.holes for k in self.overlapping(*hole)})
        for k in gone:
            parts = [self.triangles[k]]
            for hole in self.holes:
                parts = [left for part in parts for left in outside(part, *hole)]
            for part in parts:
                self.polygon(part)
        x, y = self.triangles[:, :, 0], self.triangles[:, :, 1]
        for x0, y0, x1, y1 in self.holes:           # screws of what was there before
            gone += np.where(self.relief & ((x > x0) & (x < x1) & (y > y0) & (y < y1)).all(1))[0].tolist()
        return gone

    def cover(self, x, y, radius, paint):
        """A flat disc over a hole of the sheet, painted like the sheet at an offset from it."""
        outline = circle(x, y, radius)
        uv = np.c_[outline, np.ones(len(outline))] @ self.uv
        self.polygon(np.c_[outline, self.z(*outline.T) + RAISED, np.tile(self.normal, (len(outline), 1)), uv])
        self.rim(outline, (0, 0))
        self.covers.append(((x, y, radius), np.array(paint) @ self.uv[:2]))

    def text(self):
        """The object with the cut triangles collapsed and the new ones drawn right after the batch they came from."""
        gone = self.cut()
        index = self.index.reshape(-1, 3).copy()
        index[gone] = index[gone][:, :1]
        new = np.concatenate(self.added)
        batch = None
        for i, line in enumerate(self.lines):
            if line.startswith("TRIS"):
                start, count = map(int, line.split()[1:3])
                if all(start <= 3 * k < start + count for k in gone):
                    batch = i
        if batch is None:
            sys.exit("unexpected stock file: the panel sheet is drawn in several parts")
        flat, extra = index.ravel(), np.arange(len(new)) + len(self.vertices)
        order = np.concatenate([flat, extra])
        head = [x for x in self.lines[:batch + 1] if not x.startswith(("VT", "IDX"))]
        at = next(i for i, x in enumerate(head) if x.startswith("POINT_COUNTS"))
        head[at] = f"POINT_COUNTS {len(self.vertices) + len(new)} 0 0 {len(order)}"
        vertices = [x for x in self.lines if x.startswith("VT")]
        vertices += ["VT " + " ".join(f"{v:.6f}" for v in p) for p in new]
        tens = len(order) // 10 * 10
        indices = ["IDX10 " + " ".join(map(str, order[i:i + 10])) for i in range(0, tens, 10)]
        indices += [f"IDX {i}" for i in order[tens:]]
        return "\n".join([*head[:at + 1], *vertices, *indices, *head[at + 1:], f"TRIS {len(flat)} {len(extra)}",
                          *self.lines[batch + 1:], ""])


def shade(area):
    """The paint of a rectangle without what is on it, interpolated from its four edges (a Coons patch)."""
    def smooth(line):
        padded = np.pad(line, ((EDGE, EDGE), (0, 0)), mode="edge")
        return np.stack([np.convolve(c, np.ones(2 * EDGE + 1) / (2 * EDGE + 1), "valid") for c in padded.T], -1)

    area = area[..., :3]
    top, bottom, left, right = (smooth(np.median(x, axis=axis)) for x, axis in (
        (area[:3], 0), (area[-3:], 0), (area[:, :3], 1), (area[:, -3:], 1)))
    s, t = np.linspace(0, 1, len(top))[None, :, None], np.linspace(0, 1, len(left))[:, None, None]
    corners = [(a + b) / 2 for a, b in ((top[0], left[0]), (top[-1], right[0]), (bottom[0], left[-1]),
                                        (bottom[-1], right[-1]))]
    return ((1 - t) * top[None] + t * bottom[None] + (1 - s) * left[:, None] + s * right[:, None]
            - (1 - t) * ((1 - s) * corners[0] + s * corners[1]) - t * ((1 - s) * corners[2] + s * corners[3]))


def circle(x, y, radius, sides=32):
    a = -np.arange(sides) * 2 * np.pi / sides           # clockwise, seen by the pilot
    return np.c_[x + radius * np.cos(a), y + radius * np.sin(a)]
