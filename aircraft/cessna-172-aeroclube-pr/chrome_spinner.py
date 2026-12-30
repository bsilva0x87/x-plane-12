#!/usr/bin/env python3
"""Give the stock `old_style` livery of the Laminar Cessna 172 SP a silver chrome spinner instead of a red one.

The stock normal map already makes the spinner polished metal, so only its color has to change. The two stock liveries
share one texture layout, and the spinner of `full_white` is light gray, which shows as chrome. This script copies its
texels as they are, in the mipmaps where it can be told apart, so nothing is compressed again and the rest of the livery stays identical.

It changes a stock file, `liveries/old_style/objects/fuselage.dds`. Pass --backup to keep a copy of the original first,
or get it back with **Verify integrity of files** in Steam.
"""

import argparse
import shutil
import struct
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "cirrus-sr22-flyuni")]
import obj8  # noqa: E402
from paint_livery import select_parts  # noqa: E402

SOURCE, TARGET = "full_white", "old_style"
HEADER = 128      # bytes before the first mipmap of a DDS file
BLOCK = 8         # bytes of one 4x4 block in DXT1
LARGEST_STEP = 64 # texels of the full image under one block; past this a block mixes the spinner with other parts
BLEED = 40        # texels past the edge of the UV island: the red of `old_style` goes a little beyond it


def spinner_texels(aircraft, size):
    """Mask of the texels the spinner uses, with a margin."""
    mesh = select_parts(obj8.read_obj8(aircraft / "objects" / "fuselage_prop.obj"),
                        lambda lo, hi: max(abs(lo[:2]).max(), abs(hi[:2]).max()) < 0.2)
    return ndimage.binary_dilation(obj8.uv_maps(*mesh, size)[2], iterations=BLEED)


def layout(dds):
    """(size, mipmaps) of a square DXT1 texture."""
    height, width = struct.unpack("<2I", dds[12:20])
    mipmaps, = struct.unpack("<I", dds[28:32])
    if dds[:4] != b"DDS " or dds[84:88] != b"DXT1" or height != width:
        raise SystemExit("unexpected texture format: X-Plane may have changed this livery")
    return width, max(mipmaps, 1)


def copy_blocks(source, target, mask):
    """Return `target` with the 4x4 blocks under `mask` taken from `source`, mipmap by mipmap."""
    out, offset = bytearray(target), HEADER
    size, mipmaps = layout(target)
    for level in range(mipmaps):
        n = max((size >> level) // 4, 1)
        step = size // n
        if step > LARGEST_STEP:
            break
        used = mask.reshape(n, step, n, step).any(axis=(1, 3))
        for i in np.flatnonzero(used):
            at = offset + int(i) * BLOCK
            out[at:at + BLOCK] = source[at:at + BLOCK]
        offset += n * n * BLOCK
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("aircraft", type=Path, help="the aircraft folder (Aircraft/Laminar Research/Cessna 172 SP)")
    ap.add_argument("--backup", type=Path, help="copy the original texture to this path, if nothing is there yet")
    ap.add_argument("--out", type=Path, help="write here instead of changing the livery")
    a = ap.parse_args()
    source, path = (a.aircraft / "liveries" / n / "objects" / "fuselage.dds" for n in (SOURCE, TARGET))
    white, target = source.read_bytes(), path.read_bytes()
    if layout(white) != layout(target) or len(white) != len(target):
        raise SystemExit(f"{SOURCE} and {TARGET} no longer share one texture layout")
    result = copy_blocks(white, target, spinner_texels(a.aircraft, layout(target)[0]))
    if result == target and not a.out:
        print("already chrome")
        return
    if a.backup and not a.backup.exists():
        a.backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, a.backup)
    (a.out or path).write_bytes(result)
    print(f"wrote {a.out or path}")


if __name__ == "__main__":
    main()
