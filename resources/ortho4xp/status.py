#!/usr/bin/env python3
"""Progress of the Ortho4XP builds started by build_tiles.py.

    ORTHO4XP_DIR=/path/to/Ortho4XP python3 status.py [--watch SECONDS]

For each tile it shows the current step (from the build log) and, during step
3, a bar of finished textures against the textures the tile's DSF needs.
"""
import argparse
import glob
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from areas import TILES  # noqa: E402

TEX = re.compile(r"^(\d+_\d+_[A-Za-z0-9]+?\d+)(?:_water_overlay|_sea_overlay|_overlay)?\.ter$")
STEPS = {
    "Step 1": "1/4 vector data",
    "Step 2 ": "2/4 mesh",
    "Step 2.5": "2/4 masks",
    "Step 3": "3/4 imagery",
    "Step 4": "4/4 overlays",
}


def tile_name(lat, lon):
    return f"{lat:+03d}{lon:+04d}"


def bar(done, total, width=30):
    frac = done / total if total else 0
    fill = int(round(frac * width))
    return "[" + "#" * fill + "-" * (width - fill) + f"] {frac * 100:5.1f}%"


def human(nbytes):
    for unit in ("B", "KB", "MB", "GB"):
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} TB"


def tile_status(o4, name):
    tile_dir = os.path.join(o4, "Tiles", f"zOrtho4XP_{name}")
    log = os.path.join(o4, f"build_{name}.log")
    step, finished, error = "waiting", False, None
    if os.path.isfile(log):
        text = open(log, errors="replace").read()
        for key, label in STEPS.items():
            if key in text:
                step = label
        finished = text.rstrip().endswith("done")
        if "Crash" in text or "Traceback" in text:
            error = "crashed, see " + os.path.basename(log)
    needed = set()
    for ter in glob.glob(os.path.join(tile_dir, "terrain", "*.ter")):
        m = TEX.match(os.path.basename(ter))
        if m:
            needed.add(m.group(1))
    dds = glob.glob(os.path.join(tile_dir, "textures", "*.dds"))
    done = len({os.path.basename(p)[:-4] for p in dds} & needed)
    size = sum(os.path.getsize(p) for p in dds)
    return step, finished, error, done, len(needed), size


def report(o4):
    lines = [time.strftime("%H:%M:%S") + "  Ortho4XP build"]
    all_done = all_needed = 0
    for lat, lon in TILES:
        name = tile_name(lat, lon)
        step, finished, error, done, needed, size = tile_status(o4, name)
        all_done += done
        all_needed += needed
        state = "finished" if finished else (error or step)
        lines.append(f"{name}  {bar(done, needed)}  {done}/{needed} textures  {human(size):>9}  {state}")
    lines.append(f"total    {bar(all_done, all_needed)}  {all_done}/{all_needed} textures")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", type=int, metavar="SECONDS", help="refresh every SECONDS")
    args = parser.parse_args()
    o4 = os.environ["ORTHO4XP_DIR"]
    while True:
        out = report(o4)
        if args.watch:
            print("\033[2J\033[H" + out, flush=True)
            time.sleep(args.watch)
        else:
            print(out)
            break


if __name__ == "__main__":
    main()
