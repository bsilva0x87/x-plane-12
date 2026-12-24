"""Add an analog-panel variant to the stock Cessna 172 SP: simple COM/NAV radios instead of the Garmin
530 and 430, and no autopilot.

Usage: python3 analog_panel.py "<aircraft folder>"

A livery can only replace textures, so the panel needs its own .acf. The new variant is derived from the steam-gauge
one on your disk and shares its folder, objects, sounds, plugins and liveries; no stock file is changed. The slot of the
530 gets two COM/NAV radios, the ones of the stock Piper PA-18, and black blanking plates close the slots of the 430
and of the autopilot. Files written:

  Cessna_172SP_analog.acf            the stock aircraft without autopilot, with the radios and plates on the panel
  Cessna_172SP_analog_cockpit.obj    the stock click areas, with those of the radios instead of the removed units'
  Cessna_172SP_analog*, fmod/...     copies of the other files X-Plane looks up by the .acf name
  objects/instruments/analog_panel/  the radios, the plates and their textures
"""

import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STOCK, ANALOG = "Cessna_172SP", "Cessna_172SP_analog"
NAME, DESCRIPTION = "Cessna Skyhawk (Analog)", "Cessna 172 SP Skyhawk - 180HP - analog panel, no GPS, no autopilot"
PIPER, PIPER_RADIO = "Piper PA-18 Super Cub", "objects/instruments/com_nav_bking"
PARTS = "instruments/analog_panel"
REPLACED = {"garmin530/garmin530_n1": "com_nav_radios", "garmin430/garmin430_n2": "blanking_plate_430",
            "autopilot_s-tec/autopilot_s-tec": "blanking_plate_autopilot"}
SCREENS = ("garmin530/garmin530_screen", "garmin430/garmin430_screen")
# In meters, x right, y up and z aft as in the OBJ files. The offsets take the radio of the Piper to this panel.
RADIOS = {1: (0.0870, 0.1850, 0.5999), 2: (0.0870, 0.1310, 0.5999)}
PLATES = {"blanking_plate_430": (0.0010, 0.1224, 0.1732, 0.2130),         # x0, y0, x1, y1; up to the lower radio
          "blanking_plate_autopilot": (0.0010, 0.0326, 0.1732, 0.0768)}   # below the transponder
BACK, FRONT, BEVEL = 0.3560, 0.3695, 0.0012     # depth: just behind the panel sheet, the face, its rounded edge
SCREW, INSET = 0.0032, 0.0085                   # radius of the screw heads and distance from the plate edges
CLICK = re.compile(r"sim/GPS/g430n[12]_|audio_volume_(?:nav|com)[12]\b"
                   # the heading bug and the NAV/GPS switch belong to other instruments
                   r"|sim/autopilot/(?!heading_(?:up|down)|hsi_select)")
PAINT_UV, SCREW_UV, SLOT_UV = (0.25, 0.5), (0.625, 0.5), (0.9, 0.5)


def swap(text, old, new):
    """Replace a line that must exist exactly once, so a changed stock file stops the build."""
    if text.count(f"\n{old}\n") != 1:
        sys.exit(f"unexpected stock file, no single line: {old}")
    return text.replace(f"\n{old}\n", f"\n{new}\n")


def aircraft(text):
    """The stock .acf with the radios and plates for the removed units, no screens and no autopilot."""
    count = int(re.search(r"^P _obja/count (\d+)$", text, re.M)[1])
    files = dict((m[2], int(m[1])) for m in re.finditer(r"^P _obja/(\d+)/_v10_att_file_stl (.+)$", text, re.M))
    for unit, part in REPLACED.items():
        n = files[f"instruments/{unit}.obj"]
        text = swap(text, f"P _obja/{n}/_v10_att_file_stl instruments/{unit}.obj",
                    f"P _obja/{n}/_v10_att_file_stl {PARTS}/{part}.obj")
    screens = {files[f"instruments/{s}.obj"] for s in SCREENS}
    if screens != {count - 1, count - 2}:       # dropping them from the end keeps every other index
        sys.exit("unexpected stock file: the two screens are not the last objects")
    for n in screens:
        text = re.sub(rf"^P _obja/{n}/.*\n", "", text, flags=re.M)
    text = swap(text, f"P _obja/count {count}", f"P _obja/count {count - 2}")
    text = swap(text, f"P _obja/0/_v10_att_file_stl ../{STOCK}_cockpit.obj",
                f"P _obja/0/_v10_att_file_stl ../{ANALOG}_cockpit.obj")
    # As in the stock aircraft that have no autopilot, so joystick buttons cannot engage it either.
    text = swap(text, "P acf/_custom_autopilot 1", "P acf/_custom_autopilot 0")
    text = swap(text, "P acf/_autopilot_logic 3", "P acf/_autopilot_logic 0")
    text = swap(text, "P acf/_name Cessna Skyhawk", f"P acf/_name {NAME}")
    return swap(text, "P acf/_descrip Cessna 172 SP Skyhawk - 180HP", f"P acf/_descrip {DESCRIPTION}")


def tables(text):
    """The VT lines and the indices of an OBJ8 file."""
    lines = text.split("\n")
    return ([x for x in lines if x.startswith("VT")],
            [int(i) for x in lines if x.startswith("IDX") for i in x.split()[1:]])


def per_radio(commands):
    """The commands of the Piper's radio, once for each radio: moved to its place, number 2 working COM 2 and NAV 2."""
    out = []
    for number, (x, y, z) in RADIOS.items():
        out += ["ANIM_begin", f"ANIM_trans {x} {y} {z} {x} {y} {z} 0 0 none"]
        out += [re.sub(r"(com|nav)1(?!\d)", rf"\g<1>{number}", c, flags=re.I) for c in commands]
        out.append("ANIM_end")
    return out


def radios(text):
    """Both radios in one object: they share the geometry and differ in place and in the radio they work."""
    lines = text.rstrip().split("\n")
    first = 1 + max(i for i, x in enumerate(lines) if x.startswith("IDX"))
    # dimmed by the radio light knob, like the ADF and the transponder of this panel
    commands = [x.replace("instrument_brightness_ratio_manual[0]", "instrument_brightness_ratio_manual[1]")
                for x in lines[first:] if x.strip()]
    if not any("com1_frequency" in x for x in commands):
        sys.exit("unexpected stock file: the Piper radio does not show COM 1")
    return "\n".join([*lines[:first], *per_radio(commands), ""])


def add_radio_clicks(text, piper):
    """Append the click areas of the Piper's radio to a cockpit object, once for each radio."""
    lines = piper.split("\n")
    pairs = [(a, b.split()) for a, b in zip(lines, lines[1:])
             if a.startswith("ATTR_manip") and re.search(r"(?:com|nav)1(?!\d)", a) and b.startswith("TRIS")]
    if len(pairs) != 9:
        sys.exit(f"unexpected stock file: {len(pairs)} click areas on the Piper radio instead of 9")
    vertices, index = tables(text)
    piper_vertices, piper_index = tables(piper)
    new_vertices, new_index, place, commands = [], [], {}, []
    for manipulator, (_, start, count) in pairs:
        commands += [manipulator, f"TRIS {len(index) + len(new_index)} {count}"]
        for i in piper_index[int(start): int(start) + int(count)]:
            if i not in place:
                place[i] = len(vertices) + len(new_vertices)
                new_vertices.append(piper_vertices[i])
            new_index.append(place[i])
    old = f"POINT_COUNTS {len(vertices)} 0 0 {len(index)}"
    text = swap(text, old, f"POINT_COUNTS {len(vertices) + len(new_vertices)} 0 0 {len(index) + len(new_index)}")
    lines = text.rstrip().split("\n")
    for key, extra in (("IDX", [f"IDX {i}" for i in new_index]), ("VT", new_vertices)):
        end = 1 + max(i for i, x in enumerate(lines) if x.startswith(key))
        lines[end:end] = extra
    return "\n".join([*lines, *per_radio(commands), ""])


def cockpit(text):
    """The stock cockpit object without the click areas of the removed units."""
    kept, active, dropped = [], False, 0
    for line in text.split("\n"):
        if line.startswith("ATTR_manip"):
            active = bool(CLICK.search(line))
        if active and line.startswith(("ATTR_manip", "TRIS")):
            dropped += line.startswith("TRIS")
        else:
            kept.append(line)
    if not dropped:
        sys.exit("unexpected stock file: click areas of the removed units not found")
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
    piper = folder.parent / PIPER
    for needed in (folder / f"{STOCK}.acf", piper / PIPER_RADIO):
        if not needed.exists():
            sys.exit(f"not found, install the stock aircraft: {needed}")
    acf = aircraft((folder / f"{STOCK}.acf").read_text(encoding="utf-8"))
    clicks, dropped = cockpit((folder / f"{STOCK}_cockpit.obj").read_text(encoding="utf-8"))

    clicks = add_radio_clicks(clicks, (piper / "PA-18-150_cockpit.obj").read_text(encoding="utf-8"))

    parts = folder / "objects" / PARTS
    parts.mkdir(parents=True, exist_ok=True)
    texture = np.zeros((16, 64, 3), np.uint8)           # paint, screw head, slot
    texture[:, :32], texture[:, 32:48], texture[:, 48:] = (17, 17, 18), (42, 42, 44), (5, 5, 5)
    Image.fromarray(texture).save(parts / "blanking_plate.png")
    for name, outline in PLATES.items():
        (parts / f"{name}.obj").write_text(plate(*outline), encoding="utf-8")
    radio = (piper / PIPER_RADIO / "com_nav_bking.obj").read_text(encoding="utf-8")
    (parts / "com_nav_radios.obj").write_text(radios(radio), encoding="utf-8")
    for texture_file in (piper / PIPER_RADIO).glob("com_nav_bking*"):
        if texture_file.suffix in (".dds", ".png"):
            shutil.copyfile(texture_file, parts / texture_file.name)

    (folder / f"{ANALOG}_cockpit.obj").write_text(clicks, encoding="utf-8")
    for suffix in ("_vrconfig.txt", "_prop_disc_2.png", "_icon11.png", "_icon11_thumb.png"):
        shutil.copyfile(folder / f"{STOCK}{suffix}", folder / f"{ANALOG}{suffix}")
    shutil.copyfile(folder / "fmod" / f"{STOCK}.snd", folder / "fmod" / f"{ANALOG}.snd")
    (folder / f"{ANALOG}.acf").write_text(acf, encoding="utf-8")        # last, so a failed build adds no aircraft
    print(f"wrote {ANALOG}.acf ({NAME}), {dropped} click areas removed, 2 radios added")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
