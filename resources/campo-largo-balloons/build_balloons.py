#!/usr/bin/env python3
"""Build a scenery pack with morning hot air balloons over Campo Largo only.

X-Plane draws random balloons everywhere, and its graphics option hides boats
too. The pack replaces those balloons with an empty object and places its own,
flown by the simulator's local time. Standard library only.

Usage: build_balloons.py "$XPLANE_ROOT" [--output DIR]
"""

import argparse
import hashlib
import math
import shutil
import struct
from pathlib import Path

PACK_NAME = "Campo Largo Balloons"
STOCK_OBJECTS = "Resources/default scenery/sim objects/dynamic"
LOCAL_TIME = "sim/time/local_time_sec"

WEST, SOUTH = -50, -26  # 1 x 1 degree tile -26-050
FLIGHT_SECONDS = 50 * 60
GROUND_SECONDS = 10 * 60  # standing on the ground before launch and after landing
STEPS = 20

# launch (local h, min), latitude, longitude, stock model 1-4,
# maximum height above the launch point (m), loop radius (m), loop heading (degrees)
FLIGHTS = [
    ((5, 45), -25.4840, -49.5620, 1, 330, 1100, 60),
    ((5, 50), -25.4846, -49.5611, 2, 260, 1000, 75),
    ((6, 0), -25.4836, -49.5607, 3, 420, 1300, 50),
    ((7, 0), -25.4842, -49.5624, 4, 300, 1200, 120),
    ((7, 5), -25.4849, -49.5618, 1, 380, 1000, 100),
    ((7, 15), -25.4833, -49.5614, 2, 240, 1400, 80),
]


def flight_animation(launch, height, radius, heading):
    """OBJ8 commands that show the balloon and fly it in a loop back to its launch point."""
    landing = launch + FLIGHT_SECONDS
    first, last = launch - GROUND_SECONDS, landing + GROUND_SECONDS
    course = math.radians(heading)
    keys = [(first, 0, 0, 0), (launch, 0, 0, 0)]
    for step in range(1, STEPS):
        progress = step / STEPS
        angle = 2 * math.pi * progress
        along = radius * (1 - math.cos(angle))
        across = radius * math.sin(angle)
        x = along * math.sin(course) + across * math.cos(course)
        z = -(along * math.cos(course) - across * math.sin(course))
        y = height * min(1, progress / 0.25, (1 - progress) / 0.25)
        keys.append((launch + FLIGHT_SECONDS * progress, x, y, z))
    keys += [(landing, 0, 0, 0), (last, 0, 0, 0)]
    return [
        "ANIM_begin",
        f"ANIM_hide 0 86400 {LOCAL_TIME}",
        f"ANIM_show {first} {last} {LOCAL_TIME}",
        f"ANIM_trans_begin {LOCAL_TIME}",
        *(f"ANIM_trans_key {t:.1f} {x:.2f} {y:.2f} {z:.2f}" for t, x, y, z in keys),
        "ANIM_trans_end",
    ]


def animate_object(source, animation):
    """Wrap every level of detail of a stock object in the flight animation."""
    lines, inside = [], False
    for line in source.splitlines():
        if line.startswith("ATTR_LOD"):
            if inside:
                lines.append("ANIM_end")
            lines += [line, *animation]
            inside = True
        else:
            lines.append(line)
    if not inside:
        raise SystemExit("Stock balloon has no ATTR_LOD: the X-Plane object format changed.")
    return "\n".join([*lines, "ANIM_end"]) + "\n"


def atom(name, body):
    return name[::-1].encode() + struct.pack("<I", len(body) + 8) + body


def strings(*values):
    return b"".join(value.encode() + b"\0" for value in values)


def build_dsf(objects):
    """Overlay DSF that places each object once, always drawn (sim/require_object)."""
    count = len(FLIGHTS)
    planes = [
        [round((flight[2] - WEST) * 65535) for flight in FLIGHTS],
        [round((flight[1] - SOUTH) * 65535) for flight in FLIGHTS],
        [0] * count,  # rotation
    ]
    pool = struct.pack("<IB", count, len(planes)) + b"".join(
        b"\0" + struct.pack(f"<{count}H", *plane) for plane in planes
    )
    properties = strings(
        "sim/planet", "earth", "sim/overlay", "1", "sim/require_object", "1/0",
        "sim/creation_agent", "custom", "sim/west", str(WEST), "sim/east", str(WEST + 1),
        "sim/north", str(SOUTH + 1), "sim/south", str(SOUTH),
    )
    definitions = (
        atom("TERT", b"") + atom("OBJT", strings(*objects))
        + atom("POLY", b"") + atom("NETW", b"") + atom("DEMN", b"")
    )
    geometry = atom("POOL", pool) + atom("SCAL", struct.pack("<6f", 1, WEST, 1, SOUTH, 360, 0))
    commands = struct.pack("<BH", 1, 0) + b"".join(  # 1 = select pool, 3 = set object, 7 = place
        struct.pack("<BBBH", 3, index, 7, index) for index in range(count)
    )
    data = (
        b"XPLNEDSF" + struct.pack("<I", 1) + atom("HEAD", atom("PROP", properties))
        + atom("DEFN", definitions) + atom("GEOD", geometry) + atom("CMDS", commands)
    )
    return data + hashlib.md5(data).digest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("xplane_root", type=Path)
    parser.add_argument("--output", type=Path, help=f"default: Custom Scenery/{PACK_NAME}")
    args = parser.parse_args()

    stock = args.xplane_root / STOCK_OBJECTS
    if not stock.is_dir():
        parser.error(f"X-Plane objects not found in {stock}")
    pack = args.output or args.xplane_root / "Custom Scenery" / PACK_NAME
    if pack.exists():
        parser.error(f"{pack} already exists: delete it first")

    (pack / "objects").mkdir(parents=True)
    for name in ("balloon.dds", "blank.obj"):
        shutil.copyfile(stock / name, pack / "objects" / name)

    objects = []
    for number, ((hour, minute), _, _, model, height, radius, heading) in enumerate(FLIGHTS, 1):
        animation = flight_animation(hour * 3600 + minute * 60, height, radius, heading)
        source = (stock / f"balloon{model}.obj").read_text()
        objects.append(f"objects/balloon_{number}.obj")
        (pack / objects[-1]).write_text(animate_object(source, animation))

    (pack / "library.txt").write_text(
        "A\n800\nLIBRARY\n\n"
        "# Hide the random balloons drawn by X-Plane; boats are untouched\n"
        + "".join(
            f"EXPORT_EXCLUDE lib/dynamic/balloon{suffix}.obj objects/blank.obj\n"
            for suffix in ("", 1, 2, 3, 4)
        )
    )
    tiles = pack / "Earth nav data" / "-30-050"
    tiles.mkdir(parents=True)
    (tiles / f"{SOUTH}-0{-WEST}.dsf").write_bytes(build_dsf(objects))
    print(f"Built {pack}")


if __name__ == "__main__":
    main()
