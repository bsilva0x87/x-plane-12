"""Drawing helpers for the Cessna 172 liveries: side-view canvas, smooth curves, mitred strokes, lettering.

Everything is laid out in a side view, in meters, with the axes of the OBJ files: `z` grows aft and `y` up.
A `Canvas` belongs to one side of the aircraft; it mirrors the shapes for the right side but keeps text readable.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

Z0, Z1, Y0, Y1 = -1.6, 6.9, -1.4, 1.7  # canvas limits, meters
PPM = 1200                              # canvas pixels per meter


def curve(points, n=24):
    """Catmull-Rom curve through the points."""
    p = np.array([points[0], *points, points[-1]], float)
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
           for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return [tuple(q) for q in np.concatenate(out)] + [tuple(points[-1])]


def stroke_quads(path, width, miter_limit=4.0):
    """Outline a polyline with mitred joins: one quad per segment, sharing the mitred corners."""
    p = np.array(path, float)
    d = np.diff(p, axis=0)
    keep = np.r_[True, np.linalg.norm(d, axis=1) > 1e-9]
    p = p[keep]
    d = np.diff(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.c_[-d[:, 1], d[:, 0]]
    off = np.empty_like(p)
    off[0], off[-1] = n[0], n[-1]
    for i in range(1, len(p) - 1):
        m = n[i - 1] + n[i]
        norm = np.linalg.norm(m)
        if norm < 1e-6:
            off[i] = n[i]
            continue
        m /= norm
        off[i] = m * min(1 / max(m @ n[i], 1e-6), miter_limit)
    a, b = p + off * width / 2, p - off * width / 2
    return [[tuple(a[i]), tuple(a[i + 1]), tuple(b[i + 1]), tuple(b[i])] for i in range(len(p) - 1)]


def offset(path, distance):
    """Move a polyline sideways by `distance` (one value or one per point), to the left of its direction."""
    p = np.array(path, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return [tuple(q) for q in p + np.c_[-d[:, 1], d[:, 0]] * np.reshape(distance, (-1, 1))]


def font(name, size, words=()):
    """A system font by file name; `words` picks a face inside a .ttc. Falls back to DejaVu, then Pillow's own."""
    folders = ["/System/Library/Fonts", "/System/Library/Fonts/Supplemental", "/Library/Fonts", "C:/Windows/Fonts",
               "/usr/share/fonts/truetype/dejavu"]
    for candidate in (name, "Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        for folder in folders:
            p = Path(folder) / candidate
            if not p.exists():
                continue
            for index in range(24 if p.suffix == ".ttc" else 1):
                try:
                    f = ImageFont.truetype(str(p), size=size, index=index)
                except OSError:
                    break
                if " ".join(words).lower() == f.getname()[1].lower() or not words:
                    return f
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default(size=size)


# ---------------------------------------------------------------- lettering -----------------------
# Glyphs drawn as strokes on a unit box (x 0..1, y 0..1 up). A third value of 1 marks a cut corner: chamfered on
# PR-BBE, rounded on PR-JSS. The registrations of both aircraft use this kind of squared lettering.
GLYPHS = {
    "P": [[(0, 0), (0, 1), (1, 1, 1), (1, .42, 1), (0, .42)]],
    "R": [[(0, 0), (0, 1), (1, 1, 1), (1, .42, 1), (0, .42)], [(.45, .42), (1.15, -.21)]],
    "B": [[(0, .5), (0, 0), (1, 0, 1), (1, .5, 1), (0, .5), (0, 1), (.96, 1, 1), (.96, .5, 1), (.5, .5)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]],
    "J": [[(1, 1), (1, 0, 1), (0, 0, 1), (0, .28)]],
    "S": [[(1, .76), (1, 1, 1), (0, 1, 1), (0, .5, 1), (1, .5, 1), (1, 0, 1), (0, 0, 1), (0, .24)]],
    "-": [[(.1, .45), (.9, .45)]],
    "c": [[(1, 1), (0, 1, 1), (0, 0, 1), (1, 0)]],
    "e": [[(0, .5), (1, .5), (1, 1, 1), (0, 1, 1), (0, 0, 1), (1, 0)]],
    "s": [[(1, 1), (0, 1, 1), (0, .5, 1), (1, .5, 1), (1, 0, 1), (0, 0)]],
    "n": [[(0, 0), (0, 1), (1, 1, 1), (1, 0)]],
    "a": [[(0, 1), (1, 1, 1), (1, 0), (0, 0, 1), (0, .54, 1), (1, .54)]],
}


def _cut(points, cut, rounded):
    """Replace marked corners by a chamfer or an arc that starts `cut` before them."""
    out = []
    for i, p in enumerate(points):
        q = np.array(p[:2], float)
        if len(p) < 3 or i in (0, len(points) - 1):
            out.append(tuple(q))
            continue
        a, b = np.array(points[i - 1][:2], float), np.array(points[i + 1][:2], float)
        ca, cb = (min(cut, np.linalg.norm(v - q) / 2) for v in (a, b))
        s, e = q + (a - q) / np.linalg.norm(a - q) * ca, q + (b - q) / np.linalg.norm(b - q) * cb
        for t in (np.linspace(0, 1, 9) if rounded else (0, 1)):
            w = ((1 - t) ** 2, 2 * t * (1 - t), t * t) if rounded else (1 - t, 0, t)
            out.append(tuple(w[0] * s + w[1] * q + w[2] * e))
    return out


def clip(polygon, low, high):
    """Cut a polygon at two heights, so slanted strokes end flat on the baseline."""
    for limit, sign in ((low, 1), (high, -1)):
        out = []
        for (x0, y0), (x1, y1) in zip(polygon, polygon[1:] + polygon[:1]):
            a, b = sign * (y0 - limit), sign * (y1 - limit)
            if a >= 0:
                out.append((x0, y0))
            if a * b < 0:
                out.append((x0 + (x1 - x0) * a / (a - b), limit))
        polygon = out
    return polygon


def lettering(text, height, width, weight, gap, cut, rounded=False, slant=0.0):
    """Stroke quads of a text, in meters, baseline at y = 0 and starting at x = 0; returns (quads, total width)."""
    quads, x = [], 0.0
    inner_w, inner_h = width - weight, height - weight
    for ch in text:
        k = 0.62 if ch == "-" else 1.0
        for path in GLYPHS[ch]:
            pts = [(p[0] * inner_w * k, p[1] * inner_h, *p[2:]) for p in path]
            for q in stroke_quads(_cut(pts, cut, rounded), weight):
                q = clip([(a + weight / 2, b + weight / 2) for a, b in q], 0.0, height)
                if len(q) > 2:
                    quads.append([(x + a + b * slant, b) for a, b in q])
        x += width * k + gap
    return quads, x - gap


# ---------------------------------------------------------------- canvas --------------------------
class Canvas:
    """RGB side view of one side of the aircraft. Colors here are paint; shading comes from the stock texture."""

    def __init__(self, side, base):
        self.side = side
        self.size = (int((Z1 - Z0) * PPM), int((Y1 - Y0) * PPM))
        self.img = Image.new("RGB", self.size, base)
        self.draw = ImageDraw.Draw(self.img)

    def px(self, z, y):
        x = (z - Z0) * PPM
        return (x if self.side == "left" else self.size[0] - 1 - x), (Y1 - y) * PPM

    def polygon(self, points, color):
        self.draw.polygon([self.px(*p[:2]) for p in points], fill=color)

    def stroke(self, path, width, color, miter_limit=4.0):
        for q in stroke_quads(path, width, miter_limit):
            self.polygon(q, color)

    def _start(self, z0, z1):
        """Screen x (meters from the left edge) where a text spanning z0..z1 starts, on either side."""
        return z0 - Z0 if self.side == "left" else (self.size[0] - 1) / PPM - (z1 - Z0)

    def letters(self, text, z_center, y_base, color, **style):
        """Squared lettering that reads left to right on both sides."""
        quads, w = lettering(text, **style)
        x0 = self._start(z_center - w / 2, z_center + w / 2)
        for q in quads:
            self.draw.polygon([((x0 + a) * PPM, (Y1 - y_base - b) * PPM) for a, b in q], fill=color)

    def text(self, text, z_center, y_center, height, color, face, words=(), spacing=0.0, angle=0.0, stretch=1.0,
             slant=0.0, outline=None):
        """Text in a system font; `height` is the cap height in meters. `angle` turns it clockwise on the left side
        and counterclockwise on the right one, so it follows the same line of the aircraft. `slant` leans the letters;
        `outline` is a (width in meters, color) border around them."""
        f = font(face, 400, words)
        top, bottom = f.getbbox("H")[1::2]
        widths = [f.getlength(c) for c in text]
        gap = 400 * spacing
        layer = Image.new("L", (int(sum(widths) + gap * len(text)) + 80, 640), 0)
        d, x = ImageDraw.Draw(layer), 40
        for c, w in zip(text, widths):
            d.text((x, 120), c, font=f, fill=255)
            x += w + gap
        k = height * PPM / (bottom - top)
        cy = 120 + (top + bottom) / 2  # center on the capitals, not on accents and cedillas
        layer = layer.crop((0, int(cy - 320), layer.width, int(cy + 320)))
        layer = layer.resize((max(1, int(layer.width * k * stretch)), max(1, int(layer.height * k))), Image.LANCZOS)
        if slant:
            pad = int(layer.height * slant)
            layer = layer.transform((layer.width + pad, layer.height), Image.AFFINE,
                                    (1, slant, -pad, 0, 1, 0), Image.BICUBIC)
        if outline:
            border = layer.filter(ImageFilter.MaxFilter(2 * round(outline[0] * PPM) + 1))
            self.paste(border, z_center, y_center, outline[1], angle)
        self.paste(layer, z_center, y_center, color, angle)

    def paste(self, mask, z_center, y_center, color, angle=0.0, mirror=False):
        """Paint a color through a grayscale mask centered on a point."""
        if mirror:
            mask = mask.transpose(Image.FLIP_LEFT_RIGHT)
        if angle:
            mask = mask.rotate(-angle if self.side == "left" else angle, Image.BICUBIC, expand=True)
        x, y = self.px(z_center, y_center)
        self.img.paste(color, (int(x - mask.width / 2), int(y - mask.height / 2)), mask)


# ---------------------------------------------------------------- club emblem ---------------------
class Emblem:
    """Masks cut from the club logo (`resources/branding/logo-aeroclube-pr.png`), enlarged with clean edges."""

    SCALE = 12
    CIRCLE = (133.6, 79.0, 30.6)      # center and outer radius of the ring, logo pixels
    ROWS = 112                        # the emblem ends here; the club name comes below

    def __init__(self, path):
        from scipy import ndimage

        logo = Image.open(path).convert("RGBA")
        flat = Image.new("RGBA", logo.size, "white")
        flat.alpha_composite(logo)
        dark = Image.fromarray(255 - np.asarray(flat.convert("L"))).crop((0, 0, logo.width, self.ROWS))
        big = dark.resize((dark.width * self.SCALE, dark.height * self.SCALE), Image.BICUBIC)
        a = ndimage.gaussian_filter(np.asarray(big, np.float32) / 255, self.SCALE * 0.35)
        a = np.clip((a - 0.42) / 0.16, 0, 1)
        self.full = a
        yy, xx = np.mgrid[: a.shape[0], : a.shape[1]] / self.SCALE
        cx, cy, r = self.CIRCLE
        eagle = np.where(np.hypot(xx - cx, yy - cy) < r, 0, a)
        eagle[int(cy * self.SCALE):] = 0
        self.eagle = eagle

    @classmethod
    def mask(cls, array, width):
        """Mask `width` meters wide, cropped to the drawing."""
        ys, xs = np.where(array > 0.5)
        im = Image.fromarray((array[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1] * 255).astype(np.uint8))
        w = int(width * PPM)
        return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def unit(points, box):
    """Map (u, v) points, u from the nose of a wheel fairing to its tail and v from its top down, to meters."""
    z0, z1, y0, y1 = box
    return [(z0 + u * (z1 - z0), y1 - v * (y1 - y0)) for u, v in points]
