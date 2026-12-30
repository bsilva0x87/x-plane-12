"""Make the cockpit of the Cessna 152 agree with its flight model; run after `analog_panel.py`.

Usage: python3 cockpit.py "<aircraft folder>" "<Piper PA-18 folder>" [livery key]...

  carburetor heat   a push-pull knob left of the throttle, out = hot, with the knob of the stock Piper PA-18
  fuel pump         the 152 has none: switch, label and click area are removed
  fuel valve        the placard and the tooltip of the 172 selector say ON and OFF
  gauge markings    airspeed arcs, tachometer and oil pressure, painted with the scale of each needle; the fuel
                    flow gauge loses the green arc of the 172
  placards          flap limit 85 KIAS, maneuvering speed 104 KIAS, the operating limitations of the utility category,
                    and no N172SP on the panel
  registration      for each livery key of `schemes.py`, a panel texture in the livery with its registration under
                    CESSNA on the glareshield plate and on the small plate above the airspeed; the first livery's is
                    also that of the default paint

Only the aircraft folder is written. Painted textures get new names (`*_c152*`) and are always derived from the
untouched ones; an object that was already edited carries a marker line and is left alone, so running twice gives the
same files.
"""

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.append(str(Path(__file__).resolve().parent))
import schemes
from analog_panel import Mesh, swap, tables
from glareshield import paint_plate
from panel_sheet import shade

MARK = "# Cessna 152 cockpit"
PLACE = "# carburetor heat knob painted at"
CARB = "sim/cockpit2/engine/actuators/carb_heat_ratio[0]"
CARB_TIP = "Carburetor heat - pull for ON (hot), push for OFF"
# In meters, x right, y up and z aft as in the OBJ files.
KNOB_X, KNOB_Y, PANEL_Z = -0.0385, -0.0320, 0.3560
LABEL_Y = -0.0595
KNOB_SCALE = 0.85
KNOB_GAP, KNOB_TRAVEL = 0.0080, 0.0450          # from the panel to the knob pushed in, and the pull
PUMP = (-0.3859, -0.0460)                       # center of the fuel pump switch
REGISTRATION = (950, 2555, 1080, 2585)          # inside the frame of the N172SP plate on the panel texture
PIPER_KNOB = (34776, 504)                       # TRIS of the carburetor heat knob on the Piper panel object
# KIAS of the POH (also in flight_model.py), RPM and psi
WHITE_ARC, GREEN_ARC, YELLOW_ARC, RED_LINE = (35, 85), (40, 111), (111, 149), 149
TACH_GREEN, TACH_RED = (1900, 2550), 2550
OIL_GREEN, OIL_RED = (60, 90), (25, 100)
# 1978 POH: flaps at any setting 85 KIAS; maneuvering speed at 1670 lb.
MANEUVERING_KIAS = 104
LIMITATIONS = f"""Max. takeoff and landing weight 1670 LB
Maneuvering speed at 1670 LB: {MANEUVERING_KIAS} KIAS
Flight load factors
Flaps up: +4.4 g, -1.76 g
Flaps down: +3.5 g
Spins approved with flaps up and no
baggage or child seat.
Spins with flaps extended prohibited.
SPIN RECOVERY
Ailerons neutral - throttle idle
Full opposite rudder
Control wheel briskly forward
Neutralize rudder - recover"""

ASI = "airspeed/airspeed_ga_tas"
TACH = "engine_RPM/engine_RPM_ag"
OIL = "fuel_egt_ff_oil_vac_amp/fuel_egt_ff_oil_vac_amp"
FUEL_FLOW_DIAL = (slice(245, 470), slice(245, 470))     # of the same texture, rows and columns


def edited(path, change):
    """Apply `change` to the text of an object, once."""
    text = path.read_text(encoding="utf-8")
    if MARK not in text:
        path.write_text(change(text).rstrip() + f"\n{MARK}\n", encoding="utf-8")


def retexture(text, old, new):
    """Point an object at new day and night textures; already pointing there is fine."""
    for key, suffix in (("TEXTURE", ""), ("TEXTURE_LIT", "_LIT")):
        text, found = re.subn(rf"^({key}\s+\S*?)(?:{old}|{new}){suffix}\.png$", rf"\g<1>{new}{suffix}.png", text,
                              flags=re.M)
        if found != 1:
            sys.exit(f"unexpected stock file: no {key} {old}{suffix}.png")
    return text


def load(folder, name):
    """A texture as an RGBA array; X-Plane takes a .dds or .png for the same name."""
    for suffix in (".dds", ".png"):
        if (folder / f"{name}{suffix}").exists():
            return np.array(Image.open(folder / f"{name}{suffix}").convert("RGBA"))
    sys.exit(f"not found: {folder / name}")


def save(image, folder, name):
    Image.fromarray(image).save(folder / f"{name}.png", compress_level=3)


# ---------------------------------------------------------------------------------------------------- gauges
class Needle:
    """One needle of a gauge object: its pivot on the texture and its angle for each value."""

    def __init__(self, text, dataref, pivot_hint):
        lines = [x.split() for x in text.split("\n")]
        vertices, index = tables(text)
        vertices = np.array([x.split()[1:9] for x in vertices], float)
        at = next(i for i, x in enumerate(lines) if x[:1] == ["ANIM_rotate_begin"] and x[-1] == dataref)
        pivot = np.array(next(x for x in reversed(lines[:at]) if x[:1] == ["ANIM_trans"])[1:3], float)
        self.turn = -np.sign(float(lines[at][3]))       # clockwise for the pilot per degree of a key
        keys = []
        for words in lines[at + 1:]:
            if words[:1] != ["ANIM_rotate_key"]:
                break
            keys.append((float(words[1]), float(words[2])))
        self.values, self.keys = zip(*keys)
        # the needle itself: its farthest point from the pivot gives the direction at a key of 0
        start, count = next(map(int, x[1:3]) for x in lines[at:] if x[:1] == ["TRIS"])
        out = vertices[index[start: start + count], :2] - pivot
        tip = out[np.argmax(np.hypot(*out.T))]
        self.rest = np.degrees(np.arctan2(tip[0], tip[1]))
        self.pivot = face_pixel(vertices[index].reshape(-1, 3, 8), pivot, pivot_hint)

    def angle(self, value):
        """Degrees clockwise from 12 o'clock."""
        return (self.rest + self.turn * np.interp(value, self.values, self.keys)) % 360


def face_pixel(triangles, pivot, hint):
    """The texture pixel (512 wide) under a needle pivot, from the triangle of the dial that puts it nearest to hint."""
    best = None
    for t in triangles:
        a = np.c_[t[:, :2], np.ones(3)]
        if t[:, 5].mean() < 0.99 or abs(np.linalg.det(a)) < 4e-5 or np.hypot(*(t[:, :2].mean(0) - pivot)) > 0.06:
            continue
        pixel = np.array([*pivot, 1]) @ np.linalg.solve(a, np.c_[t[:, 6], 1 - t[:, 7]] * 512)
        if best is None or np.hypot(*(pixel - hint)) < np.hypot(*(best - hint)):
            best = pixel
    if best is None or np.hypot(*(best - hint)) > 6:
        sys.exit(f"unexpected stock file: a gauge face is not where it was (near {hint})")
    return best


class Dial:
    """Antialiased arcs and ticks around a pivot, on an RGBA texture. Angles clockwise from 12 o'clock."""

    def __init__(self, image, pivot, radius, sub=4):
        self.image, self.sub = image.astype(float), sub
        self.pivot = cx, cy = pivot
        self.box = (slice(int(cy - radius), int(cy + radius) + 1), slice(int(cx - radius), int(cx + radius) + 1))
        offsets = (np.arange(sub) + 0.5) / sub
        rows, columns = (np.arange(s.start, s.stop) for s in self.box)
        x = (columns[:, None] + offsets).ravel() - cx
        y = (rows[:, None] + offsets).ravel() - cy
        self.x, self.y = np.meshgrid(x, y)
        self.r = np.hypot(self.x, self.y)
        self.a = np.degrees(np.arctan2(self.x, -self.y)) % 360

    def coverage(self, mask):
        h, w = (s.stop - s.start for s in self.box)
        return mask.reshape(h, self.sub, w, self.sub).mean((1, 3))

    def within(self, a0, a1):
        return (self.a - a0) % 360 <= (a1 - a0) % 360

    def fill(self, mask, color):
        alpha = self.coverage(mask)[..., None]
        part = self.image[self.box][..., :3]
        part[:] = part * (1 - alpha) + np.asarray(color, float) * alpha

    def arc(self, a0, a1, r0, r1, color):
        self.fill(self.within(a0, a1) & (self.r >= r0) & (self.r < r1), color)

    def tick(self, angle, r0, r1, width, color):
        a = np.radians(angle)
        along = self.x * np.sin(a) - self.y * np.cos(a)
        across = self.x * np.cos(a) + self.y * np.sin(a)
        self.fill((along >= r0) & (along <= r1) & (np.abs(across) <= width / 2), color)

    def sample(self, angle, radius, rank=50):
        """The color of the stock texture at a place of the dial."""
        a = np.radians(angle)
        x, y = int(self.pivot[0] + radius * np.sin(a)), int(self.pivot[1] - radius * np.cos(a))
        return np.percentile(self.image[y - 1: y + 2, x - 1: x + 2, :3].reshape(-1, 3), rank, axis=0)

    def clear_ring(self, a0, a1, r0, r1):
        """Paint a ring sector with the face color, which changes only with the radius."""
        part = self.image[self.box][..., :3]
        h, w = part.shape[:2]
        center = (slice(self.sub // 2, None, self.sub),) * 2
        r, inside = self.r[center][:h, :w], self.within(a0, a1)[center][:h, :w]
        light = part.max(-1)
        plain = inside & (light - part.min(-1) < 8) & (light < 90) & ((light > 15) | (light.max() < 200))
        radii = np.arange(int(r0), int(r1) + 2)
        profile = np.array([np.median(part[plain & (np.abs(r - v) < 1.5)], 0) for v in radii])
        ring = self.coverage((self.r >= r0) & (self.r < r1) & self.within(a0, a1))
        face = np.stack([np.interp(r, radii, profile[:, k]) for k in range(3)], -1)
        window = (light < 15) & (r > 115) & (light.max() > 200)         # the black cut-out of the day face
        alpha = np.where(window, 0, ring)[..., None]
        part[:] = part * (1 - alpha) + face * alpha

    def result(self):
        return np.clip(np.round(self.image), 0, 255).astype(np.uint8)


def airspeed(image, needle):
    """White, green and yellow arcs and the red line in the places of those of the 172."""
    dial, at = Dial(image, needle.pivot, 150), needle.angle
    white, green = dial.sample(80, 124), dial.sample(76, 106)
    yellow, red, line = dial.sample(234, 106), dial.sample(274.5, 125), dial.sample(at(200), 135, 90)
    dial.clear_ring(at(35) - 2.5, at(200) + 4, 97.6, 146)
    dial.arc(at(WHITE_ARC[0]), at(WHITE_ARC[1]), 115.3, 132.5, white)
    dial.arc(at(GREEN_ARC[0]), at(GREEN_ARC[1]), 98, 115.3, green)
    dial.arc(at(YELLOW_ARC[0]), at(YELLOW_ARC[1]), 98, 115.3, yellow)
    for kias in range(40, 201, 5):              # the ticks of the stock face
        minor = kias % 10 == 5 and (kias < 90 or kias > 150)
        dial.tick(at(kias), 108 if minor else 99, 145, 3.0 if minor else 3.8, line)
    dial.tick(at(RED_LINE), 98, 144, 5.5, red)
    return dial.result()


def tachometer(image, needle):
    dial, at = Dial(image, needle.pivot, 142), needle.angle
    green, red, line = dial.sample(at(2150), 101), dial.sample(70.5, 125), dial.sample(at(1500), 125, 90)
    dial.clear_ring(at(0) - 3, at(3500) + 3, 93.5, 140)
    dial.arc(at(TACH_GREEN[0]), at(TACH_GREEN[1]), 98, 119, green)
    for rpm in range(0, 3501, 100):
        major = rpm % 500 == 0
        dial.tick(at(rpm), 95 if major else 108, 137, 3.8 if major else 2.8, line)
    dial.tick(at(TACH_RED), 96, 138, 5.0, red)
    return dial.result()


def oil_pressure(image, needle):
    """Only the colored marks of the 172 change; the scale and its numbers stay."""
    dial, at = Dial(image, needle.pivot, 86), needle.angle
    green, red, line = dial.sample(284, 70), dial.sample(at(20), 72), dial.sample(at(0), 70, 90)
    part = dial.image[dial.box][..., :3]
    h, w = part.shape[:2]
    center = (slice(dial.sub // 2, None, dial.sub),) * 2
    # right of x = -79 only: the green arc of the oil temperature, further left, stays
    ring = ((dial.r >= 54) & (dial.r < 87) & (dial.x > -79)
            & dial.within(at(0) + 8, at(115) + 8))[center][:h, :w]
    erase_colors(part, ring)
    dial.arc(at(OIL_GREEN[0]), at(OIL_GREEN[1]), 64, 76, green)
    for psi in (20, 60, 80, 115):
        dial.tick(at(psi), 62, 78, 3.0 if psi == 20 else 4.0, line)
    for psi in OIL_RED:
        dial.tick(at(psi), 62, 81, 4.5, red)
    return dial.result()


def erase_colors(part, where):
    """Paint the green and red marks of a part of a dial with the face around them; white on them stays."""
    limit = 0.2 * part.max(-1) + 4
    colored = where & ((part[..., 1] - part[..., 2] > limit) | (part[..., 0] - part[..., 1] > limit))  # green, red
    marks = ndimage.binary_dilation(colored, iterations=2) & where
    neutral = ~marks & (part.max(-1) - part.min(-1) < 6)
    level = np.median(part.max(-1)[neutral & ndimage.binary_dilation(marks, iterations=5)])      # the face there
    face = neutral & (np.abs(part.max(-1) - level) < max(0.2 * level, 4))
    nearest = ndimage.distance_transform_edt(~face, return_distances=False, return_indices=True)
    # ticks and numbers are much bluer than the marks: their share of each pixel stays
    blue, ground = part[..., 2], np.median(part[colored][:, 2])
    share = np.clip((blue - ground) / max(np.percentile(blue[where], 99.5) - ground, 1), 0, 1)[marks][:, None]
    clean = ndimage.uniform_filter(part[tuple(nearest)], (5, 5, 1))[marks]
    part[marks] = clean * (1 - share) + np.percentile(part[where], 99.5, axis=0) * share


def engine_gauges(image, needle):
    """The oil pressure marks of the 152, and no green arc on the fuel flow, a gauge it does not have."""
    image = oil_pressure(image, needle)
    part = image[FUEL_FLOW_DIAL][..., :3].astype(float)
    erase_colors(part, np.ones(part.shape[:2], bool))
    image[FUEL_FLOW_DIAL][..., :3] = np.clip(np.round(part), 0, 255)
    return image


def gauges(objects):
    instruments, parts = objects / "instruments", objects / "instruments" / "analog_panel"
    for source, obj, dataref, hint, paint, name in (
            (ASI, instruments / f"{ASI}.obj", "sim/cockpit2/gauges/indicators/airspeed_kts_pilot", (184, 183),
             airspeed, "airspeed_c152"),
            (TACH, parts / "engine_RPM_ag.obj", "sim/cockpit2/engine/indicators/engine_speed_rpm[0]", (194, 184),
             tachometer, "engine_RPM_c152"),
            (OIL, instruments / f"{OIL}.obj", "sim/cockpit2/engine/indicators/oil_pressure_psi[0]", (194, 346),
             engine_gauges, "fuel_egt_oil_c152")):
        folder = instruments / Path(source).parent
        stem = Path(source).name
        needle = Needle(obj.read_text(encoding="utf-8"), dataref, np.array(hint, float))
        for suffix in ("", "_LIT"):
            save(paint(load(folder, stem + suffix), needle), folder, name + suffix)
        obj.write_text(retexture(obj.read_text(encoding="utf-8"), stem, name), encoding="utf-8")


# ---------------------------------------------------------------------------------------------------- fuel valve
PLACARD = (355, 2870, 720, 3150)        # of the pedestal top on the 4096 pixel cockpit texture


def text_layer(size, center, text, height, color, squeeze=0.88, bold=0):
    """Centered lines of text as an RGBA image of `size`, drawn large and scaled down."""
    k = 4
    font = ImageFont.load_default(size=height * k)
    big = Image.new("L", (round(size[0] * k / squeeze), size[1] * k))
    ImageDraw.Draw(big).multiline_text((center[0] * k / squeeze, center[1] * k), text, 255, font, anchor="mm",
                                       align="center", spacing=k, stroke_width=bold)
    layer = Image.new("RGBA", size, (*(int(v) for v in color), 0))
    layer.putalpha(big.resize(size, Image.LANCZOS))
    return layer


def placard(image):
    """Texts and outline of the 172 selector replaced by those of a shutoff valve."""
    x0, y0, x1, y1 = PLACARD
    part = image[y0:y1, x0:x1].astype(float)
    light = part[..., :3].max(-1)
    bright = light.max()
    # boxes in thirds of a texture pixel, around the texts and the right arm of the outline
    erase = np.zeros((3 * (y1 - y0), 3 * (x1 - x0)), bool)
    for left, top, right, bottom in ((320, 80, 800, 160), (835, 210, 990, 300), (75, 400, 195, 585),
                                     (880, 400, 1000, 585), (650, 395, 885, 612), (606, 560, 660, 612)):
        erase[top:bottom, left:right] = True
    erase = erase[1::3, 1::3]
    paint = ndimage.binary_dilation(erase & (light > 0.2 * bright), iterations=2)
    keep = paint | (light > 0.2 * bright)
    nearest = ndimage.distance_transform_edt(keep, return_distances=False, return_indices=True)
    part[paint] = ndimage.uniform_filter(part[tuple(nearest)], (7, 7, 1))[paint]
    out = Image.fromarray(np.clip(part, 0, 255).astype(np.uint8))
    size = out.size
    stroke = Image.new("L", (size[0] * 12, size[1] * 12))       # 4 times the thirds
    ImageDraw.Draw(stroke).line([(625 * 4, 398 * 4), (627 * 4, 470 * 4), (612 * 4, 598 * 4)], 255, 24 * 4, "curve")
    line = Image.new("RGBA", size, (*[int(0.78 * bright)] * 3, 0))
    line.putalpha(stroke.resize(size, Image.LANCZOS))
    out.alpha_composite(line)
    color = [int(0.88 * bright)] * 3
    for center, text, height in (((412, 122), "ON", 16), ((690, 122), "24.5 GAL", 12), ((135, 492), "OFF", 16),
                                 ((900, 255), "FUEL\nSHUTOFF\nVALVE", 13)):
        layer = text_layer(size, (center[0] / 3, center[1] / 3), text, height, color)
        layer.putalpha(Image.fromarray((np.asarray(layer)[..., 3] * (part[..., 3] > 0)).astype(np.uint8)))
        out.alpha_composite(layer)
    image = image.copy()
    image[y0:y1, x0:x1, :3] = np.asarray(out)[..., :3]
    return image


def relabel(image, rect, text="", height=0, keep=(), bold=0):
    """Replace the lettering in a rectangle of a texture; `keep` are discs (screws) to leave alone."""
    x0, y0, x1, y1 = rect
    area = image[y0:y1, x0:x1].astype(float)
    rgb = area[..., :3]
    away = np.abs(rgb - np.median(rgb.reshape(-1, 3), 0)).max(-1)
    if away.max() < 8:                  # no lettering here, as on parts of the night textures
        return
    rows, columns = np.mgrid[y0:y1, x0:x1]
    free = np.ones(away.shape, bool)
    for x, y, radius in keep:
        free &= np.hypot(columns - x, rows - y) > radius
    letters = (away > 0.22 * away.max()) & free
    ink = np.median(rgb[free & (away > 0.6 * away[free].max())], 0)
    paint = ndimage.binary_dilation(letters, iterations=2) & free
    nearest = ndimage.distance_transform_edt(paint, return_distances=False, return_indices=True)
    rgb[paint] = ndimage.uniform_filter(rgb[tuple(nearest)], (5, 5, 1))[paint]
    out = Image.fromarray(np.clip(np.round(area), 0, 255).astype(np.uint8))
    if text:
        alpha = out.getchannel("A")
        out.alpha_composite(text_layer(out.size, (out.width / 2, out.height / 2), text, height, ink, bold=bold))
        out.putalpha(alpha)
    image[y0:y1, x0:x1] = np.asarray(out)


def limitations(image):
    """The operating limitations placard by the left door, of the 172 on the stock texture."""
    screws = [(x, y, 13) for x in (2235, 2606) for y in (1933, 2218)]
    relabel(image, (2229, 1928, 2610, 2224), f"UTILITY CATEGORY\n{LIMITATIONS}", 15, screws)
    return image


def cockpit_texture(folder):
    objects = folder / "objects"
    for suffix in ("", "_LIT"):
        save(limitations(placard(load(objects, "cockpit" + suffix))), objects, "cockpit_c152" + suffix)
    for path in (objects / "cockpit_1.obj", objects / "cockpit_2.obj"):
        path.write_text(retexture(path.read_text(encoding="utf-8"), "cockpit", "cockpit_c152"), encoding="utf-8")


# ---------------------------------------------------------------------------------------------------- panel
def panel_pixel(objects_text, x, y):
    """The texture pixel of a point of the black lower panel, from the triangle of it that is there."""
    vertices, index = tables(objects_text)
    t = np.array([v.split()[1:9] for v in vertices], float)[index].reshape(-1, 3, 8)
    for tri in t[(np.abs(t[..., 2] - PANEL_Z) < 0.002).all(1) & (t[..., 5] > 0.99).all(1)]:
        a = np.c_[tri[:, :2], np.ones(3)]
        if abs(np.linalg.det(a)) < 1e-4:
            continue
        weights = np.linalg.solve(a.T, (x, y, 1))
        if (weights > -0.01).all():
            matrix = np.linalg.solve(a, np.c_[tri[:, 6], 1 - tri[:, 7]] * 4096)
            return np.array((x, y, 1)) @ matrix, np.hypot(*matrix[0])
    sys.exit(f"unexpected stock file: no panel surface at {x}, {y}")


def sheet_rect(text, x0, y0, x1, y1):
    """The texture rectangle of a rectangle of the metal sheet, x0 < x1 and y0 < y1 in meters."""
    vertices, index = tables(text)
    t = np.array([v.split()[1:9] for v in vertices], float)[index].reshape(-1, 3, 8)
    middle = ((x0 + x1) / 2, (y0 + y1) / 2)
    front = None
    for tri in t[((t[..., 2] > 0.354) & (t[..., 2] < 0.364)).all(1) & (t[..., 5] > 0.99).all(1)]:
        a = np.c_[tri[:, :2], np.ones(3)]
        if abs(np.linalg.det(a)) < 1e-5 or not (np.linalg.solve(a.T, (*middle, 1)) > -0.01).all():
            continue
        if front is None or tri[:, 2].mean() > front[:, 2].mean():
            front = tri
    if front is None:
        sys.exit(f"unexpected stock file: no panel sheet at {middle}")
    matrix = np.linalg.solve(np.c_[front[:, :2], np.ones(3)], np.c_[front[:, 6], 1 - front[:, 7]] * 4096)
    (u0, v0), (u1, v1) = np.array((x0, y1, 1)) @ matrix, np.array((x1, y0, 1)) @ matrix
    return int(u0), int(v0), int(np.ceil(u1)), int(np.ceil(v1))


def blank(image, rect):
    """Fill a rectangle row by row with the shades of the columns at its two sides."""
    x0, y0, x1, y1 = rect
    share = np.linspace(0, 1, x1 - x0)[None, :, None]
    left, right = (image[y0:y1, x][:, None].astype(float) for x in (x0 - 1, x1))
    image[y0:y1, x0:x1] = np.round(left * (1 - share) + right * share)


def flap_limit(image):
    """The blue 110 KIAS part of the flap lever placard in the white of the 85 KIAS one below it."""
    search = image[3830:3920, 1368:1415].astype(int)
    rows, columns = np.nonzero(search[..., 2] - search[..., 0] > 0.35 * search[..., 2] + 8)
    if len(rows) < 200:
        sys.exit("unexpected stock file: the flap placard is not where it was")
    left, right = 1368 + columns.min(), 1368 + columns.max() + 1
    top, bottom = 3830 + rows.min(), 3830 + rows.max() + 1
    image[top:bottom + 1, left - 1:right] = image[bottom + 4, left - 1:right]


def free_block(text, size):
    """A square of the panel textures that no triangle of the panel object uses: its left and top pixel."""
    vertices, index = tables(text)
    uv = np.array([v.split()[7:9] for v in vertices], float)[index].reshape(-1, 3, 2)
    px = np.stack([uv[..., 0], 1 - uv[..., 1]], -1) * 4096
    used = np.zeros((4096, 4096), bool)
    for low, high in zip(np.floor(px.min(1)).astype(int) - 4, np.ceil(px.max(1)).astype(int) + 4):
        used[max(low[1], 0):max(high[1], 0), max(low[0], 0):max(high[0], 0)] = True
    for top in range(0, 4096 - size + 1, size // 2):
        for left in range(0, 4096 - size + 1, size // 2):
            if not used[top:top + size, left:left + size].any():
                return left, top
    sys.exit("no free place left on the panel texture")


def knob_meshes(piper, left, top):
    """The Piper knob, a shaft behind it and the nut on the panel, with their part of the panel texture at left, top."""
    text = (piper / "objects" / "panel.obj").read_text(encoding="utf-8")
    vertices, index = tables(text)
    vertices = np.array([v.split()[1:9] for v in vertices], float)
    start, count = PIPER_KNOB
    if f"carb_heat_ratio[0]\nTRIS {start} {count}\n" not in text:
        sys.exit("unexpected stock file: the carburetor heat knob of the Piper is not where it was")
    used, order = np.unique(index[start: start + count], return_inverse=True)
    points = vertices[used].copy()
    # On the Piper the knob faces sideways (+x); turned about the vertical, it faces the pilot.
    for a in (0, 3):
        points[:, [a, a + 2]] = np.c_[-points[:, a + 2], points[:, a]]
    low, high = points[:, :3].min(0), points[:, :3].max(0)
    points[:, :3] = ((points[:, :3] - (*((low + high)[:2] / 2), low[2])) * KNOB_SCALE
                     + (KNOB_X, KNOB_Y, PANEL_Z + KNOB_GAP))
    uv = points[:, 6:8]
    u0, v0, u1, v1 = *uv.min(0), *uv.max(0)
    source = load(piper / "objects", "panel")
    h, w = source.shape[:2]
    box = (int(u0 * w), int((1 - v1) * h), int(np.ceil(u1 * w)), int(np.ceil((1 - v0) * h)))
    crop = Image.fromarray(source).crop(box)
    pixels = (np.c_[uv[:, 0] * w - box[0], (1 - uv[:, 1]) * h - box[1]] / crop.size) * 96 + (left + 8, top + 8)
    points[:, 6:8] = np.c_[pixels[:, 0] / 4096, 1 - pixels[:, 1] / 4096]
    knob = Mesh()
    knob.points, knob.index = [tuple(p) for p in points], order.ravel().tolist()
    metal = ((left + 116) / 4096, 1 - (top + 16) / 4096)
    shaft, nut = Mesh(), Mesh()
    shaft.disc(KNOB_X, KNOB_Y, PANEL_Z - KNOB_TRAVEL, PANEL_Z + KNOB_GAP, 0.0028, metal, 12)
    nut.disc(KNOB_X, KNOB_Y, PANEL_Z - 0.0005, PANEL_Z + 0.0030, 0.0075, metal, 8)
    return knob, shaft, nut, np.array(crop.resize((96, 96), Image.LANCZOS))


def append(text, meshes, batches):
    """Add the vertices and indices of meshes to an object; `batches` gets the TRIS line of each, in order."""
    vertices, index = tables(text)
    new_vertices, new_index, commands = [], [], []
    for mesh in meshes:
        commands.append(f"TRIS {len(index) + len(new_index)} {len(mesh.index)}")
        new_index += [len(vertices) + len(new_vertices) + i for i in mesh.index]
        new_vertices += ["VT " + " ".join(f"{v:.6f}" for v in p) for p in mesh.points]
    text = swap(text, f"POINT_COUNTS {len(vertices)} 0 0 {len(index)}",
                f"POINT_COUNTS {len(vertices) + len(new_vertices)} 0 0 {len(index) + len(new_index)}")
    lines = text.rstrip().split("\n")
    for key, extra in (("IDX", [f"IDX {i}" for i in new_index]), ("VT", new_vertices)):
        end = 1 + max(i for i, x in enumerate(lines) if x.startswith(key))
        lines[end:end] = extra
    return "\n".join(lines), batches(commands)


def pulled(commands):
    return ["ANIM_begin", f"ANIM_trans 0 0 0 0 0 {KNOB_TRAVEL} 0 1 {CARB}", *commands, "ANIM_end"]


def without_switch(text):
    """Collapse the triangles of the fuel pump switch, lever and nut, so that they are not drawn."""
    vertices, index = tables(text)
    xyz = np.array([v.split()[1:4] for v in vertices], float)
    t = xyz[index].reshape(-1, 3, 3)
    gone = ((np.abs(t[..., 0] - PUMP[0]) < 0.011) & (np.abs(t[..., 1] - PUMP[1]) < 0.012)
            & (t[..., 2] > 0.3560) & (t[..., 2] < 0.40)).all(1)
    if gone.sum() < 100:
        sys.exit("unexpected stock file: the fuel pump switch is not where it was")
    index = np.array(index)
    triangles = index.reshape(-1, 3).copy()
    triangles[gone] = triangles[gone][:, :1]
    flat = triangles.ravel()
    tens = len(flat) // 10 * 10
    new = ["IDX10 " + " ".join(map(str, flat[i:i + 10])) for i in range(0, tens, 10)]
    new += [f"IDX {i}" for i in flat[tens:]]
    lines, out = text.split("\n"), []
    for line in lines:
        if line.startswith("IDX"):
            out += new
            new = []
        else:
            out.append(line)
    return "\n".join(out)


def patch(image, rect):
    """Blank a rectangle of the plain black panel: the shade of its edges, with the grain of the paint."""
    x0, y0, x1, y1 = rect
    area = image[y0:y1, x0:x1].astype(float)
    flat = shade(area)
    grain = area[:4] - ndimage.uniform_filter(area[:4], (1, 9, 1))[..., :]
    noise = np.random.default_rng(152).normal(0, grain[..., :3].std((0, 1)), flat.shape)
    image[y0:y1, x0:x1, :3] = np.clip(np.round(flat + noise.mean(-1, keepdims=True)), 0, 255)


def panel(folder, piper):
    objects = folder / "objects"
    path = objects / "cockpit_panel_analog.obj"
    text = path.read_text(encoding="utf-8")
    pump, scale = panel_pixel(text, *PUMP)
    label, _ = panel_pixel(text, KNOB_X, LABEL_Y)
    # a place of the textures for the knob; an edited object says where it is, since the knob now uses it
    known = re.search(rf"^{PLACE} (\d+) (\d+)$", text, re.M)
    left, top = map(int, known.groups()) if known else free_block(text, 128)
    knob, shaft, nut, crop = knob_meshes(piper, left, top)
    maneuvering = sheet_rect(text, -0.4300, 0.3138, -0.4040, 0.3201)         # the second line of the placard
    hole = tuple(int(v) for v in (pump[0] - 0.0110 * scale, pump[1] - 0.0260 * scale,
                                  pump[0] + 0.0115 * scale, pump[1] + 0.0200 * scale))
    for suffix in ("", "_LIT", "_NRM"):
        image = load(objects, "cockpit_panel_analog" + suffix)
        patch(image, hole)
        block = image[top:top + 128, left:left + 128]
        if suffix == "_NRM":            # flat, a little glossy
            block[:] = (128, 128, block[0, 0, 2], 140)
        else:
            night = 0.15 if suffix else 1.0
            block[:] = (0, 0, 0, 255)
            block[:112, :112, :3] = np.round(np.pad(crop[..., :3], ((8, 8), (8, 8), (0, 0)), mode="edge")
                                             * 0.28 * night)         # black knob
            block[:32, 100:, :3] = round(150 * night)                # shaft and nut
            # the label, in the color of the other ones
            x, y = (int(v) for v in label)
            sx, sy = (int(v) for v in (pump[0] - 0.012 * scale, pump[1] - 0.030 * scale))
            near = load(objects, "cockpit_panel_analog" + suffix)[sy:sy + 30, sx:sx + 48, :3]
            color = np.percentile(near.reshape(-1, 3), 99, axis=0)
            out = Image.fromarray(image[y - 24:y + 24, x - 48:x + 48])
            out.alpha_composite(text_layer(out.size, (48, 24), "CARB HEAT\nPULL ON", 12, color, bold=1))
            image[y - 24:y + 24, x - 48:x + 48, :3] = np.asarray(out)[..., :3]
            flap_limit(image)
            relabel(image, maneuvering, f"{MANEUVERING_KIAS} KIAS", 9)
            blank(image, REGISTRATION)
        save(image, objects, "cockpit_panel_c152" + suffix)

    def change(text):
        text = without_switch(text)
        text, commands = append(text, (nut, knob, shaft), lambda c: [c[0], *pulled(c[1:])])
        lines = text.split("\n")
        first = next(i for i, x in enumerate(lines) if x.startswith("TRIS"))    # lit like the panel itself
        lines[first + 1:first + 1] = commands
        text = "\n".join(lines)
        for suffix in ("", "_LIT", "_NORMAL"):
            old = "_NRM" if suffix == "_NORMAL" else suffix
            text = swap(text, f"TEXTURE{suffix} cockpit_panel_analog{old}.png",
                        f"TEXTURE{suffix} cockpit_panel_c152{old}.png")
        return f"{text.rstrip()}\n{PLACE} {left} {top}"

    edited(path, change)


# ---------------------------------------------------------------------------------------------------- registration
def registrations(folder, keys):
    """The day panel texture of each livery, with its registration on both plates. Neither shows at night."""
    table = {**schemes.base.SCHEMES, **schemes.SCHEMES}
    objects, name = folder / "objects", "cockpit_panel_c152"
    x0, y0, x1, y1 = REGISTRATION
    ink = np.percentile(load(objects, "cockpit_panel_analog")[y0:y1, x0:x1, :3].reshape(-1, 3), 98, axis=0)
    plain = load(objects, name)
    for n, key in enumerate(keys):
        livery = folder / "liveries" / table[key].livery
        if not (livery / "objects").is_dir():
            sys.exit(f"paint the liveries first, no {livery / 'objects'}")
        registration = table[key].livery.split()[-1]
        image = Image.fromarray(paint_plate(plain, "", registration))
        image.alpha_composite(text_layer((x1 - x0, y1 - y0), ((x1 - x0) / 2, (y1 - y0) / 2), registration, 28, ink),
                              (x0, y0))
        image.putalpha(Image.fromarray(plain[..., 3]))
        image.save(livery / "objects" / f"{name}.png", compress_level=3)
        if n == 0:                                  # the default paint
            image.save(objects / f"{name}.png", compress_level=3)


# ---------------------------------------------------------------------------------------------------- click areas
def clicks(folder, piper):
    path = folder / "Cessna_152_cockpit.obj"

    def change(text):
        text, found = re.subn(r"\nATTR_manip_command\S* \S+ sim/fuel/fuel_pumps_on [^\n]*\nTRIS \d+ \d+", "", text)
        text, named = re.subn(r"(laminar/c172/fuel_selector_up laminar/c172/fuel_selector_dwn) .*",
                              r"\1 Fuel shutoff valve - ON / OFF", text)
        if (found, named) != (1, 1):
            sys.exit("unexpected stock file: click areas of the fuel pump and selector not found")
        knob = knob_meshes(piper, 0, 0)[0]
        text, commands = append(text, (knob,), lambda c: pulled(
            [f"ATTR_manip_drag_axis hand 0 0 {KNOB_TRAVEL} 0 1 {CARB} {CARB_TIP}", "ATTR_manip_wheel 0.1", *c]))
        return "\n".join([text, *commands])

    edited(path, change)


def apply_cockpit(aircraft_dir, piper_dir=None, liveries=()):
    folder = Path(aircraft_dir)
    piper = Path(piper_dir) if piper_dir else folder.parent / "Laminar Research" / "Piper PA-18 Super Cub"
    for needed in (folder / "objects" / "cockpit_panel_analog.obj", piper / "objects" / "panel.obj"):
        if not needed.exists():
            sys.exit(f"not found (run analog_panel.py first; the stock Piper PA-18 is needed): {needed}")
    gauges(folder / "objects")
    cockpit_texture(folder)
    panel(folder, piper)
    clicks(folder, piper)
    registrations(folder, liveries)
    print("cockpit: carburetor heat knob added, fuel pump removed, fuel valve placard, 152 markings and placards")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    apply_cockpit(sys.argv[1], sys.argv[2], sys.argv[3:])
