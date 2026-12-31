#!/usr/bin/env python3
"""Paint the PT-IYQ livery (Aeroclube do Parana) for the vFlyteAir Piper Cherokee 140.

The layout is drawn in the right side view of the aircraft and projected onto the textures with the UV maps of the
model. The base is the aircraft's own 11_PlainWhite livery, which brings the panel lines and the shading. Nothing of
vFlyteAir's is in this repository, and the result must not be shared either.

Usage: paint_pt_iyq.py <aircraft folder> <output livery folder>
"""

from __future__ import annotations

import io
import shutil
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cirrus-sr22-flyuni"))
from obj8 import read_obj8, uv_maps  # noqa: E402

REGISTRATION = "PT-IYQ"
LOGO = HERE.parent.parent / "resources/branding/logo-aeroclube-pr.png"
LOGO_EAGLE = (48, 0, 222, 116)      # the eagle and the monogram, without the name below
FONTS = "/System/Library/Fonts/Supplemental/"

# sRGB colors, sampled from the photos
GREEN = (24, 42, 33)
GOLD = (172, 128, 66)
WHITE = (236, 236, 234)
BLACK = (22, 22, 24)
RED = (190, 30, 38)
BLUE = (36, 44, 120)
GLASS = (104, 122, 138)              # the panes seen from outside, at their average brightness
BLADE = (3717, 10, 3893, 1570)       # the back of the propeller in the 4096 px texture
BLADE_BLACK = (30, 31, 33)
BLADE_GLOSS = 50                     # of 255; the original has 166
GLASS_OPACITY = 1.0                 # times the original

# The side view: 300 units per meter, x forward from the tail, y down.
UNIT, Z_TAIL, Y_TOP = 300, 4.7, 1.7
SS, KEEP = 8, 4                     # drawn at 8 pixels per unit, kept at 4

# --- layout ----------------------------------------------------------------------------------------------------------
# Center of the green band, from the tail to the nose. The gold lines and the registration follow it.
BAND = [(150, 462), (345, 465), (600, 473), (960, 485), (1200, 492), (1320, 493.5), (1650, 498.5), (2060, 507),
        (2130, 508.5)]
BAND_HALF, GOLD_IN, GOLD_OUT = 6.5, 12.2, 18.0
THIN_GREEN, THIN_GOLD = (-37.5, -34), (-30.3, -26.5)      # the two short lines above the band, from its center
FIN_GREEN = [(158, 234), (380, 243), (408, 261), (167, 263)]
FIN_GOLD = [(100, 218), (403, 230), (436, 275), (100, 274.5)], [(100, 224), (400, 236), (424, 269), (100, 268.5)]
MAIN_GREEN = [(1230, 727), (1300, 731), (1370, 736), (1451, 739.5), (1451, 747.5), (1350, 746.5), (1230, 740.5)]
MAIN_GOLD = ([(1230, 718.5), (1290, 722), (1400, 730.5), (1458, 734.5), (1460, 757), (1340, 754), (1230, 748)],
             [(1230, 722.5), (1290, 726), (1400, 734.5), (1454.5, 737), (1455, 752), (1340, 750), (1230, 744)])
NOSE_GREEN = [(1790, 744), (2038, 752), (2047, 764), (1790, 761)]
NOSE_GOLD = ([(1790, 738), (2035, 745.5), (2063, 773), (1790, 769.5)],
             [(1790, 741.8), (2032, 749.3), (2053, 768.8), (1790, 765.5)])

# The block letters, without the slant: outlines and holes in units, 72 high.
CAP, SLANT, S = 72, 0.36, 15
LETTERS = {
    "P": (0, [(0, 0), (44, 0), (61, 14), (61, 30), (44, 44), (S, 44), (S, 72), (0, 72)],
          [(S, 12), (39, 12), (46, 18), (46, 26), (39, 32), (S, 32)]),
    "T": (81, [(0, 0), (60, 0), (60, 12), (37.5, 12), (37.5, 72), (22.5, 72), (22.5, 12), (0, 12)], None),
    "-": (149, [(0, 32), (41, 32), (41, 43), (0, 43)], None),
    "I": (208, [(0, 0), (S, 0), (S, 72), (0, 72)], None),
    "Y": (240, [(0, 0), (17, 0), (31.5, 28), (46, 0), (63, 0), (39, 44), (39, 72), (24, 72), (24, 44)], None),
    "Q": (320, [(16, 0), (46, 0), (62, 15), (62, 57), (57, 62), (66, 71), (57, 79), (47, 70), (45, 72), (16, 72),
                (0, 57), (0, 15)],
          [(20, 12), (42, 12), (47, 17), (47, 52), (41, 46), (34, 53), (41, 60), (20, 60), (S, 55), (S, 17)]),
}
TEXT_X, TEXT_DROP = 648, 25         # first letter, and the top of the letters below the center of the band
STICKERS = (335, 458, 420, 495)
SHADOW, SHADOW_GAP = (-4.2, 4.6), 1.1


def band_y(x):
    xs, ys = zip(*BAND)
    return np.interp(x, xs, ys)


class Canvas:
    """A piece of the side view: color and coverage."""

    def __init__(self, box, flip):
        self.box, self.flip = box, flip
        self.size = (int((box[2] - box[0]) * SS), int((box[3] - box[1]) * SS))
        self.image = Image.new("RGBA", self.size, WHITE + (0,))

    def points(self, points):
        return [((x - self.box[0]) * SS, (y - self.box[1]) * SS) for x, y in points]

    def mask(self, outline, hole=None):
        m = Image.new("L", self.size)
        d = ImageDraw.Draw(m)
        d.polygon(self.points(outline), fill=255)
        if hole:
            d.polygon(self.points(hole), fill=0)
        return m

    def paint(self, mask, color):
        self.image.paste(color + (255,), (0, 0), mask)

    def picture(self, picture, box):
        """Paste an RGBA picture that has to be read from both sides of the aircraft."""
        w, h = int((box[2] - box[0]) * SS), int((box[3] - box[1]) * SS)
        picture = picture.resize((w, h), Image.LANCZOS)
        if self.flip:
            picture = picture.transpose(Image.FLIP_LEFT_RIGHT)
        at = tuple(int(v) for v in self.points([box[:2]])[0])
        self.image.paste(Image.new("RGB", picture.size), at, Image.new("L", picture.size))
        self.image.paste(picture.convert("RGB").convert("RGBA"), at, picture.getchannel("A"))

    def sample(self, x, y):
        """Premultiplied color and coverage at side view points."""
        k = SS // KEEP
        a = np.asarray(self.image, np.float32) / 255
        a = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)
        h, w = a.shape[0] // k * k, a.shape[1] // k * k
        a = a[:h, :w].reshape(h // k, k, w // k, k, 4).mean((1, 3))
        u, v = (x - self.box[0]) * KEEP - 0.5, (y - self.box[1]) * KEEP - 0.5
        out = np.zeros(x.shape + (4,), np.float32)
        ok = (u >= 0) & (v >= 0) & (u < a.shape[1] - 1) & (v < a.shape[0] - 1)
        u, v = u[ok], v[ok]
        i, j = u.astype(int), v.astype(int)
        fu, fv = (u - i)[:, None], (v - j)[:, None]
        out[ok] = ((a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv)
                   + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv)
        return out


def lettering(text, font, color, size=400):
    f = ImageFont.truetype(font, size)
    b = f.getbbox(text)
    im = Image.new("RGBA", (b[2] - b[0], b[3] - b[1]), color + (0,))
    ImageDraw.Draw(im).text((-b[0], -b[1]), text, font=f, fill=color + (255,))
    return im


def club_logo():
    """The eagle in black. The white inside the wings stays clear, as on the aircraft."""
    im = Image.open(LOGO).convert("RGBA")
    flat = Image.new("RGBA", im.size, (255, 255, 255, 255))
    flat.alpha_composite(im)
    ink = ImageChops.invert(flat.convert("L").crop(LOGO_EAGLE))
    ink = ink.resize((ink.width * 8, ink.height * 8), Image.LANCZOS)
    ink = ink.point(lambda v: max(0, min(255, int((v - 90) * 3))))
    out = Image.new("RGBA", ink.size, BLACK + (0,))
    out.putalpha(ink)
    return out


def piper_logo():
    word = lettering("Piper", FONTS + "Arial Bold Italic.ttf", BLACK)
    w, h = word.size
    out = Image.new("RGBA", (w, int(h * 1.42)), BLACK + (0,))
    top = out.height - h
    d = ImageDraw.Draw(out)
    peak, base = (w * 0.66, 0), top + h * 0.17
    d.polygon([peak, (w * 0.50, base), (w * 0.645, base)], fill=RED + (255,))
    d.polygon([(w * 0.69, h * 0.10), (w * 0.685, base), (w * 0.80, base)], fill=BLUE + (255,))
    out.alpha_composite(word, (0, top))
    return out


def draw_fuselage(flip):
    c = Canvas((150, 400, 2130, 600), flip)

    def strip(a, b, x0, x1, lean0=0.0, lean1=0.0):
        """Between two distances from the center of the band; lean slants the ends."""
        xs = np.linspace(x0, x1, 60)
        half = (b - a) / 2
        top = [(x, band_y(x) + a) for x in xs]
        low = [(x, band_y(x) + b) for x in xs[::-1]]
        top[0], top[-1] = (x0 - lean0 * half, top[0][1]), (x1 - lean1 * half, top[-1][1])
        low[-1], low[0] = (x0 + lean0 * half, low[-1][1]), (x1 + lean1 * half, low[0][1])
        return c.mask(top + low)

    c.paint(strip(-BAND_HALF, BAND_HALF, 338, 2076, -0.3, 1.1), GREEN)
    c.paint(strip(-GOLD_OUT, -GOLD_IN, 150, 2064), GOLD)
    c.paint(strip(GOLD_IN, GOLD_OUT, 333, 2106), GOLD)
    y = band_y(2064)
    c.paint(c.mask([(2063, y - GOLD_OUT), (2067, y - GOLD_OUT), (2107, y + GOLD_OUT), (2099, y + GOLD_OUT),
                    (2063, y - GOLD_IN)]), GOLD)
    c.paint(strip(*THIN_GREEN, 276, 982, 0, 0.6), GREEN)
    c.paint(strip(*THIN_GOLD, 276, 986, 0, 0.6), GOLD)

    # The registration leans aft on both sides, with the gold shadow behind and below.
    top = band_y(TEXT_X + 180) + TEXT_DROP
    slope = (band_y(TEXT_X + 360) - band_y(TEXT_X)) / 360
    whole = Image.new("L", c.size)
    end = max(x0 + max(p[0] for p in outline) for x0, outline, _ in LETTERS.values())
    for x0, outline, hole in LETTERS.values():
        def place(points):
            out = []
            for px, py in points:
                x = x0 + px
                # read from the left side the letters run from the nose to the tail
                x = end - x if flip else x
                out.append((TEXT_X + x + SLANT * py, top + py + slope * (x - 180)))
            return out
        whole = ImageChops.lighter(whole, c.mask(place(outline), hole and place(hole)))
    shadow = Image.new("L", c.size)
    for t in np.linspace(0, 1, 24):
        shadow = ImageChops.lighter(shadow, ImageChops.offset(whole, round(SHADOW[0] * t * SS), round(SHADOW[1] * t * SS)))
    c.paint(shadow, GOLD)
    c.paint(whole.filter(ImageFilter.MaxFilter(int(SHADOW_GAP * SS) * 2 + 1)), WHITE)
    c.paint(whole, GREEN)

    c.picture(lettering("INSTRUÇÃO", FONTS + "Arial Bold Italic.ttf", BLACK), (1228, 516, 1348, 541))
    c.picture(lettering("Piper", FONTS + "SnellRoundhand.ttc" if Path(FONTS + "SnellRoundhand.ttc").exists()
                        else FONTS + "Brush Script.ttf", BLACK), (998, 447, 1044, 462))
    return c


def draw_fin(flip):
    c = Canvas((100, 40, 520, 420), flip)
    c.paint(c.mask(*FIN_GOLD), GOLD)
    c.paint(c.mask(FIN_GREEN), GREEN)
    c.picture(club_logo(), (243, 116, 329, 173.5))
    c.picture(piper_logo(), (341, 297, 395, 318.5))
    return c


def draw_main_pant(flip):
    c = Canvas((1230, 680, 1490, 780), flip)
    c.paint(c.mask(*MAIN_GOLD), GOLD)
    c.paint(c.mask(MAIN_GREEN), GREEN)
    return c


def draw_nose_pant(flip):
    c = Canvas((1790, 690, 2090, 810), flip)
    c.paint(c.mask(*NOSE_GOLD), GOLD)
    c.paint(c.mask(NOSE_GREEN), GREEN)
    return c


# --- projection ------------------------------------------------------------------------------------------------------
def outer_depth(meshes, side, step=2):
    """Largest |x| seen from one side, on a grid of the side view, to leave the inside of the cabin alone."""
    w, h = 2250 // step, 900 // step
    depth = np.full((h, w), -9.0, np.float32)
    for pos, _, _ in meshes:
        size = np.linalg.norm(pos.max(1) - pos.min(1), axis=1)
        for n in np.unique(k := np.clip(np.ceil(size * UNIT / step * 1.3), 1, 400).astype(int)):
            tri = pos[k == n]
            i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
            m = i + j <= n
            b = np.stack([i[m], j[m], n - i[m] - j[m]], 1) / n
            p = np.einsum("kb,tbc->tkc", b, tri).reshape(-1, 3)
            u = np.clip((Z_TAIL - p[:, 2]) * UNIT / step, 0, w - 1).astype(int)
            v = np.clip((Y_TOP - p[:, 1]) * UNIT / step, 0, h - 1).astype(int)
            np.maximum.at(depth, (v, u), p[:, 0] * side)
    return depth


def save_dds(im, path, kind):
    """DXT texture with mipmaps, as the originals."""
    data, w, h, level = b"", *im.size, im
    count = 0
    while True:
        buf = io.BytesIO()
        level.save(buf, "DDS", pixel_format=kind)
        raw = buf.getvalue()
        header = header if count else bytearray(raw[:128])
        data += raw[128:]
        count += 1
        if level.size == (1, 1):
            break
        level = level.resize((max(1, level.width // 2), max(1, level.height // 2)), Image.BOX)
    struct.pack_into("<I", header, 8, struct.unpack_from("<I", header, 8)[0] | 0x20000)      # has mipmaps
    struct.pack_into("<I", header, 28, count)
    struct.pack_into("<I", header, 108, 0x401008)
    path.write_bytes(bytes(header) + data)


def blade_mask(size):
    """The side of the propeller that the pilot sees, in the texture of the forward fuselage."""
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rectangle(BLADE, fill=255)
    return np.asarray(mask, np.float32) / 255


def clean_blade(a):
    """Even black paint, without the big light chips, which look like torn edges from the cockpit."""
    x0, y0, x1, y1 = BLADE
    part = a[y0:y1, x0:x1].mean(-1)
    column = np.median(part[:, 40:100], 1)[:, None]           # the clean middle of the blade
    shade = np.clip(part / column, 0.9, 1.1)
    shade[part > 1.35 * column] = 1
    a = a.copy()
    a[y0:y1, x0:x1] = np.array(BLADE_BLACK, np.float32) * shade[..., None]
    return a


def matte_blade(aircraft, out):
    """Less shine on the same side, as the anti-glare paint of a real propeller."""
    name = "objects/exterior/fuse_fwd_normal.png"
    a = np.asarray(Image.open(aircraft / name).convert("RGBA"), np.float32).copy()
    a[..., 3] += (np.minimum(a[..., 3], BLADE_GLOSS) - a[..., 3]) * blade_mask((a.shape[1], a.shape[0]))
    Image.fromarray(a.round().astype(np.uint8)).save(out / name)


def paint(aircraft, out, name, canvases, depth, darkest=150):
    source = out / f"objects/exterior/{name}.dds"
    white = aircraft / f"liveries/11_PlainWhite/objects/exterior/{name}.dds"
    kind = white.read_bytes()[84:88].decode()
    base = np.asarray(Image.open(white).convert("RGBA"), np.float32)
    P, N, covered = uv_maps(*read_obj8(aircraft / f"objects/exterior/{name}.obj"), base.shape[0])
    x = (Z_TAIL - P[..., 2]) * UNIT
    y = (Y_TOP - P[..., 1]) * UNIT
    if name == "fuse_aft":
        # the maker's stickers, which the real aircraft does not have, become white paint
        x0, y0, x1, y1 = STICKERS
        base = base.copy()
        base[covered & (x > x0) & (x < x1) & (y > y0) & (y < y1) & (np.abs(N[..., 0]) > 0.3), :3] = 232
    # white paint only: handles, labels, lights and tires keep their own color
    light = base[..., :3].min(-1)
    paintable = np.clip((light - darkest) / 40, 0, 1) * covered
    result = base[..., :3].copy()
    shade = np.clip(base[..., :3] / 232, 0, 1.06)
    for side, flip in ((1, False), (-1, True)):
        if depth is not None:
            seen = depth[side][np.clip(y / 2, 0, 449).astype(int), np.clip(x / 2, 0, 1124).astype(int)]
            here = (P[..., 0] * side > seen - 0.03) & (N[..., 0] * side > 0.02)
        else:
            here = N[..., 0] * side > 0.02
        for draw in canvases:
            c = draw(flip).sample(x, y) * (paintable * here)[..., None]
            result = result * (1 - c[..., 3:]) + c[..., :3] * 255 * shade
    if name == "fuse_fwd":
        result = clean_blade(result)
    im = np.dstack([result, base[..., 3]]).clip(0, 255).round().astype(np.uint8)
    save_dds(Image.fromarray(im), source, kind)
    print(f"{name}: {base.shape[0]} px, {kind}")


def tint_glass(aircraft, out):
    """Blue panes from outside. The dark seals and the view from the cockpit, on another texture, stay as they are."""
    source = aircraft / "objects/exterior/glass_ext.dds"
    a = np.asarray(Image.open(source).convert("RGBA"), np.float32)
    pane = np.clip((a[..., 2] - a[..., 0] - 4) / 16, 0, 1) * (a[..., 3] > 40) * (a[..., 3] < 200)
    light = a[..., :3].mean(-1)
    level = light / np.average(light, weights=pane)
    blue = np.array(GLASS, np.float32) * (0.45 + 0.55 * level)[..., None]
    result = a.copy()
    result[..., :3] += (blue - a[..., :3]) * pane[..., None]
    result[..., 3] *= 1 + (GLASS_OPACITY - 1) * pane
    save_dds(Image.fromarray(result.clip(0, 255).round().astype(np.uint8)), out / "objects/exterior/glass_ext.dds",
             source.read_bytes()[84:88].decode())


def panel_placard(aircraft, out):
    """The registration on the instrument panel, in the size of the original."""
    old = Image.open(aircraft / "liveries/11_PlainWhite/objects/interior/tailnumbers.png").convert("RGBA")
    a = np.asarray(old)
    solid = a[a[..., 3] > 200][:, :3]
    color = tuple(int(v) for v in np.median(solid, 0)) if len(solid) else (255, 255, 255)
    box = old.getchannel("A").getbbox()
    new = Image.new("RGBA", old.size, color + (0,))
    word = lettering(REGISTRATION, FONTS + "Arial Bold.ttf", color)
    k = min((box[2] - box[0]) / word.width, (box[3] - box[1]) / word.height)
    word = word.resize((int(word.width * k), int(word.height * k)), Image.LANCZOS)
    new.paste(word, ((old.width - word.width) // 2, (old.height - word.height) // 2))
    new.save(out / "objects/interior/tailnumbers.png")


def black_panel(aircraft, out):
    """The aircraft's own black textures for the Aspen E5 panel (Panel Option 1), copied as they are."""
    for end in (".dds", "_LIT.dds", "_normal.png"):
        shutil.copy2(aircraft / f"objects/interior/panel_PanelOptions_1_1a{end}",
                     out / f"objects/interior/panel_PanelOptions_1_1a_white{end}")


def main():
    aircraft, out = Path(sys.argv[1]), Path(sys.argv[2])
    shutil.copytree(aircraft / "liveries/11_PlainWhite", out, dirs_exist_ok=True)
    body = [read_obj8(aircraft / f"objects/exterior/{n}.obj") for n in ("fuse_fwd", "fuse_aft")]
    depth = {side: outer_depth(body, side) for side in (1, -1)}
    with ProcessPoolExecutor(4) as pool:
        jobs = [pool.submit(paint, aircraft, out, "fuse_fwd", [draw_fuselage], depth),
                pool.submit(paint, aircraft, out, "fuse_aft", [draw_fuselage], depth),
                pool.submit(paint, aircraft, out, "empennage", [draw_fin], None, 60),     # keeps the ribs over the paint
                pool.submit(paint, aircraft, out, "gear", [draw_main_pant, draw_nose_pant], None)]
        for job in jobs:
            job.result()
    tint_glass(aircraft, out)
    panel_placard(aircraft, out)
    black_panel(aircraft, out)
    matte_blade(aircraft, out)
    (out / "tailnum.txt").write_text(REGISTRATION)


if __name__ == "__main__":
    main()
