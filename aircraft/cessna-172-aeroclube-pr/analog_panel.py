"""Add an analog-panel variant to the stock Cessna 172 SP: no Garmin 530 and 430, black blanking plates instead.

Usage: python3 analog_panel.py "<aircraft folder>"

A livery can only replace textures, so the panel needs its own .acf. The new variant is derived from the steam-gauge
one on your disk and shares its folder, objects, sounds, plugins and liveries; no stock file is changed. Files written:

  Cessna_172SP_analog.acf            the stock aircraft with plates where the two units were
  Cessna_172SP_analog_cockpit.obj    the stock click areas without those of the two units
  Cessna_172SP_analog*, fmod/...     copies of the other files X-Plane looks up by the .acf name
  objects/instruments/blanking_plates/  the two plates and their texture
"""

import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STOCK, ANALOG = "Cessna_172SP", "Cessna_172SP_analog"
NAME, DESCRIPTION = "Cessna Skyhawk (Analog)", "Cessna 172 SP Skyhawk - 180HP - analog panel, no GPS"
PLATES = "instruments/blanking_plates"
# Outline of each unit on the panel (x0, y0, x1, y1), in meters; x right, y up, as in the OBJ files.
OUTLINES = {"garmin530_n1": ("plate_530", (0.0010, 0.1984, 0.1732, 0.3215)),
            "garmin430_n2": ("plate_430", (0.0010, 0.1224, 0.1732, 0.1970))}
SCREENS = ("garmin530_screen", "garmin430_screen")
BACK, FRONT, BEVEL = 0.3560, 0.3695, 0.0012     # depth (z aft): just behind the panel sheet, the face, its rounded edge
SCREW, INSET = 0.0032, 0.0085                   # radius of the screw heads and distance from the plate edges
CLICK = re.compile(r"sim/GPS/g430n[12]_|audio_volume_(?:nav|com)[12]\b")
PAINT_UV, SCREW_UV, SLOT_UV = (0.25, 0.5), (0.625, 0.5), (0.9, 0.5)


def swap(text, old, new):
    """Replace a line that must exist exactly once, so a changed stock file stops the build."""
    if text.count(f"\n{old}\n") != 1:
        sys.exit(f"unexpected stock file, no single line: {old}")
    return text.replace(f"\n{old}\n", f"\n{new}\n")


def aircraft(text):
    """The stock .acf with plates for the two units and without their screens."""
    count = int(re.search(r"^P _obja/count (\d+)$", text, re.M)[1])
    files = dict((m[2], int(m[1])) for m in re.finditer(r"^P _obja/(\d+)/_v10_att_file_stl (.+)$", text, re.M))
    for unit, (plate, _) in OUTLINES.items():
        folder = unit.split("_")[0]
        n = files[f"instruments/{folder}/{unit}.obj"]
        text = swap(text, f"P _obja/{n}/_v10_att_file_stl instruments/{folder}/{unit}.obj",
                    f"P _obja/{n}/_v10_att_file_stl {PLATES}/{plate}.obj")
    screens = {files[f"instruments/{s.split('_')[0]}/{s}.obj"] for s in SCREENS}
    if screens != {count - 1, count - 2}:       # dropping them from the end keeps every other index
        sys.exit("unexpected stock file: the two screens are not the last objects")
    for n in screens:
        text = re.sub(rf"^P _obja/{n}/.*\n", "", text, flags=re.M)
    text = swap(text, f"P _obja/count {count}", f"P _obja/count {count - 2}")
    text = swap(text, f"P _obja/0/_v10_att_file_stl ../{STOCK}_cockpit.obj",
                f"P _obja/0/_v10_att_file_stl ../{ANALOG}_cockpit.obj")
    text = swap(text, "P acf/_name Cessna Skyhawk", f"P acf/_name {NAME}")
    return swap(text, "P acf/_descrip Cessna 172 SP Skyhawk - 180HP", f"P acf/_descrip {DESCRIPTION}")


def cockpit(text):
    """The stock cockpit object without the click areas of the two units."""
    kept, active, dropped = [], False, 0
    for line in text.split("\n"):
        if line.startswith("ATTR_manip"):
            active = bool(CLICK.search(line))
        if active and line.startswith(("ATTR_manip", "TRIS")):
            dropped += line.startswith("TRIS")
        else:
            kept.append(line)
    if CLICK.search("\n".join(kept)) or not dropped:
        sys.exit("unexpected stock file: click areas of the two units not found or left behind")
    return "\n".join(kept), dropped


class Mesh:
    def __init__(self):
        self.points, self.index = [], []

    def polygon(self, corners, uv, normals=None):
        """A convex polygon seen from its front, corners clockwise as X-Plane wants them."""
        corners = np.asarray(corners, float)
        if normals is None:
            n = np.cross(corners[2] - corners[0], corners[1] - corners[0])
            normals = [n / np.linalg.norm(n)] * len(corners)
        first = len(self.points)
        self.points += [(*c, *n, *uv) for c, n in zip(corners, normals)]
        for i in range(1, len(corners) - 1):
            self.index += [first, first + i, first + i + 1]

    def disc(self, x, y, z0, z1, radius, uv, sides=20):
        a = -np.arange(sides) * 2 * np.pi / sides       # clockwise, seen by the pilot
        ring = np.stack([np.cos(a), np.sin(a)], -1)
        at = lambda k, z: (x + radius * ring[k % sides][0], y + radius * ring[k % sides][1], z)  # noqa: E731
        self.polygon([at(k, z1) for k in range(sides)], uv)
        for k in range(sides):
            self.polygon([at(k, z1), at(k, z0), at(k + 1, z0), at(k + 1, z1)], uv)

    def text(self):
        lines = ["A", "800", "OBJ", "", "TEXTURE blanking_plate.png", "GLOBAL_specular 0.25", "",
                 f"POINT_COUNTS {len(self.points)} 0 0 {len(self.index)}"]
        lines += ["VT " + " ".join(f"{v:.6f}" for v in p) for p in self.points]
        tens = len(self.index) // 10 * 10
        lines += ["IDX10 " + " ".join(map(str, self.index[i:i + 10])) for i in range(0, tens, 10)]
        lines += [f"IDX {i}" for i in self.index[tens:]]
        return "\n".join([*lines, "", f"TRIS 0 {len(self.index)}", ""])


def plate(x0, y0, x1, y1):
    """A flat cover with a beveled edge and a slotted screw in each corner."""
    mesh = Mesh()
    ring = lambda d, z: [(x0 + d, y1 - d, z), (x1 - d, y1 - d, z), (x1 - d, y0 + d, z), (x0 + d, y0 + d, z)]  # noqa: E731
    back, edge, face = ring(0, BACK), ring(0, FRONT - BEVEL), ring(BEVEL, FRONT)
    mesh.polygon(face, PAINT_UV)
    for outer, inner in ((edge, face), (back, edge)):
        for i in range(4):
            j = (i + 1) % 4
            mesh.polygon([outer[i], outer[j], inner[j], inner[i]], PAINT_UV)
    for k, (x, y) in enumerate((x, y) for x in (x0 + INSET, x1 - INSET) for y in (y0 + INSET, y1 - INSET)):
        mesh.disc(x, y, FRONT, FRONT + 0.0010, SCREW, SCREW_UV)
        a = np.radians((20, 75, 130, 160)[k])           # nobody lines up the slots
        along, across = np.array([np.cos(a), np.sin(a)]) * SCREW * 0.85, np.array([-np.sin(a), np.cos(a)]) * 0.0004
        slot = [along + across, along - across, -along - across, -along + across]
        mesh.polygon([(x + d[0], y + d[1], FRONT + 0.0011) for d in slot], SLOT_UV)
    return mesh.text()


def main(folder):
    if not (folder / f"{STOCK}.acf").exists():
        sys.exit(f"Laminar Cessna 172 SP not found at {folder}")
    acf = aircraft((folder / f"{STOCK}.acf").read_text(encoding="utf-8"))
    clicks, dropped = cockpit((folder / f"{STOCK}_cockpit.obj").read_text(encoding="utf-8"))

    plates = folder / "objects" / PLATES
    plates.mkdir(parents=True, exist_ok=True)
    texture = np.zeros((16, 64, 3), np.uint8)           # paint, screw head, slot
    texture[:, :32], texture[:, 32:48], texture[:, 48:] = (17, 17, 18), (42, 42, 44), (5, 5, 5)
    Image.fromarray(texture).save(plates / "blanking_plate.png")
    for name, outline in OUTLINES.values():
        (plates / f"{name}.obj").write_text(plate(*outline), encoding="utf-8")

    (folder / f"{ANALOG}_cockpit.obj").write_text(clicks, encoding="utf-8")
    for suffix in ("_vrconfig.txt", "_prop_disc_2.png", "_icon11.png", "_icon11_thumb.png"):
        shutil.copyfile(folder / f"{STOCK}{suffix}", folder / f"{ANALOG}{suffix}")
    shutil.copyfile(folder / "fmod" / f"{STOCK}.snd", folder / "fmod" / f"{ANALOG}.snd")
    (folder / f"{ANALOG}.acf").write_text(acf, encoding="utf-8")        # last, so a failed build adds no aircraft
    print(f"wrote {ANALOG}.acf ({NAME}), {dropped} click areas removed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
