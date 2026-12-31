#!/usr/bin/env python3
"""Caramel instrument panels for the PT-IYQ livery of the vFlyteAir Piper Cherokee 140.

Makes a copy of the finished livery with two of the aircraft's own panels in caramel: the simple training one (Panel
Option 3) and the complete one with the Aspen E5 (Panel Option 1). Only the padded cover, the glove box door and the
gray vinyl of the side walls change color. Instruments, placards, screws and switches stay as and where vFlyteAir put
them. The result has vFlyteAir textures and must not be shared.

Usage: paint_caramel_panels.py <aircraft folder> <PT-IYQ livery folder> <output livery folder>
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from paint_pt_iyq import save_dds

CARAMEL = (124, 87, 60)        # between the shaded and the sunlit parts of a photo of a real panel
GRAIN = 0.8                     # leather grain on the Aspen panel, times that of the black one

# Pixels of the 4096 x 2048 textures.
LEFT = [(0, 720), (0, 640), (40, 520), (100, 405), (200, 310), (340, 212), (500, 142), (680, 82), (960, 32), (1200, 8),
        (1928, 0), (1928, 966), (945, 966), (945, 1276), (486, 1276), (486, 1092), (100, 1092), (100, 720)]
RIGHT_TOP = [(2572, 0), (3180, 0), (3450, 72), (3600, 117), (3750, 187),
             (3900, 282), (4030, 392), (4088, 465), (4088, 704)]
CLEAN = (2980, 765, 3305, 940)          # plain leather on the black panel, for the grain

SIMPLE = {
    "name": "panel_PanelOption_3", "box": [(3868, 704), (3868, 446), (3326, 446), (3326, 1280), (2572, 1280)],
    "door": (3398, 808, 3800, 1298),
    "worn": [(860, 740, 1060, 820)],
    "circles": [(288, 480, 94), (702, 306, 128), (826, 426, 30), (1142, 304, 134), (1652, 310, 120), (702, 714, 130),
                (336, 876, 110), (240, 950, 26), (1188, 692, 92), (964, 678, 34), (1658, 748, 130), (1570, 858, 18), (704, 1076, 114),
                (2838, 226, 138), (3148, 230, 130), (3590, 308, 92), (2758, 964, 128)],
    "screws": [(1850, 58), (954, 556), (112, 630), (544, 1016), (2662, 62), (3458, 144), (3992, 630), (2928, 866),
               (2928, 1194), (3134, 1194), (3770, 906), (3770, 1208)],
    "placards": [(620, 478, 782, 542), (622, 664, 794, 728), (1314, 222, 1472, 386), (1314, 458, 1472, 612),
                 (1722, 516, 1884, 582), (1308, 804, 1480, 886), (1538, 56, 1718, 126), (848, 822, 1140, 934), (1064, 948, 1260, 968),
                 (3018, 1070, 3058, 1290)],
    "corner": 0,
}
ASPEN = {
    "name": "panel_PanelOptions_1_1a_white", "box": [(3345, 712), (3326, 740), (3326, 1280), (2572, 1280)],
    "door": (3398, 808, 3806, 1300),
    "circles": [(3507, 50, 50)],
    "screws": [(122, 551), (910, 108), (1005, 594), (1452, 873), (1845, 65), (496, 1022), (2660, 61), (3417, 150),
               (3978, 595), (2977, 905), (3771, 905), (3771, 1209)],
    "placards": [(622, 475, 784, 540), (622, 665, 793, 727), (852, 383, 1008, 544), (1433, 438, 1590, 594),
                 (1722, 532, 1883, 596), (1182, 826, 1353, 909), (1538, 56, 1718, 126), (848, 825, 1140, 933),
                 (419, 288, 494, 446), (1599, 264, 1703, 346), (1040, 62, 1402, 754)],
    "corner": 9,
}
# The gray vinyl of the side walls and of the door, in pixels of the textures divided by SIDE_SCALE. The white pleats, the
# carpet, the upper window frames and the headliner keep their colors.
SIDE_SCALE = 4096 / 1400
SIDES = {
    "cabinlower": [
        [(10, 55), (45, 55), (70, 185), (159, 185), (159, 37), (184, 36), (184, 767), (111, 767), (111, 773), (152, 773),
         (182, 1085), (76, 1088), (76, 270), (36, 262)],
        [(1205, 172), (1240, 42), (1264, 38), (1238, 137), (1237, 233), (1200, 240)],
        [(997, 183), (1201, 183), (1201, 240), (1040, 237), (1020, 240), (1011, 247), (1000, 247)],
        [(1131, 239), (1189, 239), (1237, 268), (1237, 297), (1194, 297), (1194, 350), (1207, 351), (1207, 624),
         (1190, 624), (1237, 663), (1237, 684), (1131, 684)],
        [(1019, 668), (1026, 668), (1036, 677), (1053, 686), (1160, 684), (1200, 683), (1200, 1089), (1089, 1089),
         (1089, 763), (1160, 763), (1160, 757), (1021, 757)]],
    "cabinupper": [
        [(16, 851), (174, 907), (174, 1003), (16, 1003)],
        [(791, 914), (939, 860), (939, 1003), (791, 1003)]],
}
CHAMFERED = {(1314, 458, 1472, 612), (1433, 438, 1590, 594)}        # the TAKEOFF placard has cut corners
CUT = 26
ROUND_TOP = {(620, 478, 782, 542), (1722, 516, 1884, 582), (622, 475, 784, 540), (1722, 532, 1883, 596)}


def cover_mask(panel, size):
    """The padded cover and the glove box door, without what is mounted on them."""
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon(LEFT, fill=255)
    draw.polygon(RIGHT_TOP + panel["box"], fill=255)
    draw.rounded_rectangle(panel["door"], 16, fill=255)
    for x, y, r in panel["circles"] + [(x, y, 19) for x, y in panel["screws"]]:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=0)
    for box in panel["placards"]:
        x0, y0, x1, y1 = box
        if box in CHAMFERED:
            draw.polygon([(x0, y0 + CUT), (x0 + CUT, y0), (x1 - CUT, y0), (x1, y0 + CUT), (x1, y1), (x0, y1)], fill=0)
        elif box in ROUND_TOP:
            draw.rounded_rectangle(box, 24, fill=0, corners=(True, True, False, False))
        else:
            draw.rounded_rectangle(box, panel["corner"], fill=0)
    return np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8)), np.float32)[..., None] / 255


def tiled(piece, shape):
    """A clean piece mirrored over the whole texture."""
    rows, columns = (np.pad(np.arange(n), (0, max(0, m - n)), "symmetric")[:m] for n, m in zip(piece.shape, shape))
    return piece[rows][:, columns]


def paint_panel(aircraft, out, panel, grain=None):
    source = aircraft / f"objects/interior/{panel['name']}.dds"
    a = np.asarray(Image.open(source).convert("RGBA"), np.float32)
    mask = cover_mask(panel, (a.shape[1], a.shape[0]))
    light = a[..., :3].mean(-1)
    x0, y0, x1, y1 = CLEAN
    shade = light / np.median(light[y0:y1, x0:x1])
    for x0, y0, x1, y1 in panel.get("worn", []):                     # bare spots of the black paint
        shade[y0:y1, x0:x1] = shade[y0:y1, x0:x1].clip(0, 1)
    if grain is not None:
        shade = shade * tiled(grain, shade.shape)
    shade = np.where(shade > 1, 1 + 0.6 * (shade - 1), shade).clip(0, 1.9)[..., None]
    a[..., :3] += (np.array(CARAMEL, np.float32) * shade - a[..., :3]) * mask
    save_dds(Image.fromarray(a.clip(0, 255).round().astype(np.uint8)), out / f"objects/interior/{panel['name']}.dds",
             source.read_bytes()[84:88].decode())


def paint_sides(aircraft, out, name):
    """The side walls next to the panel, in the same caramel."""
    source = aircraft / f"objects/interior/{name}.dds"
    a = np.asarray(Image.open(source).convert("RGBA"), np.float32).copy()
    mask = Image.new("L", (a.shape[1], a.shape[0]), 0)
    for area in SIDES[name]:
        ImageDraw.Draw(mask).polygon([(x * SIDE_SCALE, y * SIDE_SCALE) for x, y in area], fill=255)
    mask = np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8)), np.float32)[..., None] / 255
    light = a[..., :3].mean(-1, keepdims=True)
    gray = np.median(light[(mask > 0.99) & (light > 90)])
    a[..., :3] += (np.array(CARAMEL, np.float32) * light / gray - a[..., :3]) * mask
    save_dds(Image.fromarray(a.clip(0, 255).round().astype(np.uint8)), out / f"objects/interior/{name}.dds",
             source.read_bytes()[84:88].decode())


def leather_relief(aircraft, out):
    """The Aspen panel is smooth in white. Give its cover the relief and the shine of the leather on the black one."""
    folder = aircraft / "objects/interior"
    x0, y0, x1, y1 = CLEAN
    leather = np.asarray(Image.open(folder / "panel_PanelOption_3_normal.png").convert("RGBA"), np.float32)[y0:y1, x0:x1]
    a = np.asarray(Image.open(folder / f"{ASPEN['name']}_normal.png").convert("RGBA"), np.float32).copy()
    mask = cover_mask(ASPEN, (a.shape[1], a.shape[0]))[..., 0]
    for channel in (0, 1):
        piece = leather[..., channel]
        a[..., channel] += tiled(piece - piece.mean(), a.shape[:2]) * mask
    a[..., 3] += (tiled(leather[..., 3], a.shape[:2]) - a[..., 3]) * mask
    Image.fromarray(a.clip(0, 255).round().astype(np.uint8)).save(out / f"objects/interior/{ASPEN['name']}_normal.png")


def main():
    aircraft, livery, out = map(Path, sys.argv[1:4])
    shutil.copytree(livery, out, dirs_exist_ok=True)
    for old in (out / "objects/interior").glob("panel_*"):          # the black Aspen panel of the first livery
        old.unlink()
    leather = Image.open(aircraft / "objects/interior/panel_PanelOption_3.dds").convert("L").crop(CLEAN)
    leather = leather.point(lambda v: min(255, v * 4))              # more levels for the blur
    even = np.asarray(leather.filter(ImageFilter.GaussianBlur(12)), np.float32)
    grain = 1 + GRAIN * (np.asarray(leather, np.float32) / even - 1)
    paint_panel(aircraft, out, SIMPLE)
    paint_panel(aircraft, out, ASPEN, grain)
    leather_relief(aircraft, out)
    for name in SIDES:
        paint_sides(aircraft, out, name)


if __name__ == "__main__":
    main()
