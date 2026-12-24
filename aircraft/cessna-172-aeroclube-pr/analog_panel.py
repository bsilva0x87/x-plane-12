"""Add an analog-panel variant to the stock Cessna 172 SP: simple COM/NAV radios instead of the Garmin
530 and 430, an older transponder with four code knobs, and no autopilot.

Usage: python3 analog_panel.py "<aircraft folder>"

A livery can only replace textures, so the panel needs its own .acf. The new variant is derived from the steam-gauge
one on your disk and shares its folder, objects, sounds, plugins and liveries; no stock file is changed. The slot of the
530 gets two COM/NAV radios and the transponder is replaced, all with units of the stock Piper PA-18, and black blanking
plates close the slots of the 430 and of the autopilot. Files written:

  Cessna_172SP_analog.acf            the stock aircraft without autopilot, with the radios and plates on the panel
  Cessna_172SP_analog_cockpit.obj    the stock click areas, with those of the new units instead of the removed ones
  Cessna_172SP_analog*, fmod/...     copies of the other files X-Plane looks up by the .acf name
  objects/instruments/analog_panel/  the new units, the plates and their textures
"""

import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STOCK, ANALOG = "Cessna_172SP", "Cessna_172SP_analog"
NAME, DESCRIPTION = "Cessna Skyhawk (Analog)", "Cessna 172 SP Skyhawk - 180HP - analog panel, no GPS, no autopilot"
PIPER = "Piper PA-18 Super Cub"
PARTS = "instruments/analog_panel"
REPLACED = {"garmin530/garmin530_n1": "com_nav_radios", "garmin430/garmin430_n2": "blanking_plate_430",
            "garmin_xpndr/transponder": "transponder_knobs", "autopilot_s-tec/autopilot_s-tec": "blanking_plate_autopilot"}
SCREENS = ("garmin530/garmin530_screen", "garmin430/garmin430_screen")
# In meters, x right, y up and z aft as in the OBJ files. The offsets take the units of the Piper to this panel.
RADIOS = {1: (0.0870, 0.1850, 0.5999), 2: (0.0870, 0.1310, 0.5999)}
TRANSPONDER = (0.0873, 0.0833, 0.6030)
PLATES = {"blanking_plate_430": (0.0010, 0.1207, 0.1732, 0.2130),         # x0, y0, x1, y1; transponder to radio
          "blanking_plate_autopilot": (0.0010, 0.0326, 0.1732, 0.0790)}   # below the transponder
BACK, FRONT, BEVEL = 0.3560, 0.3695, 0.0012     # depth: just behind the panel sheet, the face, its rounded edge
SCREW, INSET = 0.0032, 0.0085                   # radius of the screw heads and distance from the plate edges
CLICK = re.compile(r"sim/GPS/g430n[12]_|audio_volume_(?:nav|com)[12]\b"
                   # the heading bug and the NAV/GPS switch belong to other instruments
                   r"|sim/transponder/|sim/autopilot/(?!heading_(?:up|down)|hsi_select)")
# Off, standby, on, altitude and test are 0 to 4 in both.
PIPER_MODE, MODE = "laminar/pa18/transponder/mode", "sim/cockpit2/radios/actuators/transponder_mode"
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
    for old, part in REPLACED.items():
        n = files[f"instruments/{old}.obj"]
        text = swap(text, f"P _obja/{n}/_v10_att_file_stl instruments/{old}.obj",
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


def moved(commands, offset, number=1):
    """The commands of a Piper unit in their new place; radio number 2 works COM 2 and NAV 2."""
    at = "{} {} {}".format(*offset)
    renamed = [re.sub(r"(com|nav)1(?!\d)", rf"\g<1>{number}", c, flags=re.I) for c in commands]
    return ["ANIM_begin", f"ANIM_trans {at} {at} 0 0 none", *renamed, "ANIM_end"]


def unit(text, expected, places):
    """An object of the Piper drawn at each of the places, (offset, radio number); all share the geometry."""
    lines = text.rstrip().split("\n")
    first = 1 + max(i for i, x in enumerate(lines) if x.startswith("IDX"))
    # dimmed by the radio light knob, like the ADF of this panel
    commands = [x.replace("instrument_brightness_ratio_manual[0]", "instrument_brightness_ratio_manual[1]")
                .replace(PIPER_MODE, MODE) for x in lines[first:] if x.strip() and not x.startswith("#")]
    if not any(expected in x for x in commands):
        sys.exit(f"unexpected stock file: a Piper unit does not use {expected}")
    return "\n".join([*lines[:first], *(c for place in places for c in moved(commands, *place)), ""])


def add_clicks(text, piper, wanted, expected, places):
    """Append click areas of the Piper's cockpit object to another one, once for each of the places."""
    lines = piper.split("\n")
    pairs = [(a, b.split()) for a, b in zip(lines, lines[1:])
             if a.startswith("ATTR_manip") and re.search(wanted, a) and b.startswith("TRIS")]
    if len(pairs) != expected:
        sys.exit(f"unexpected stock file: {len(pairs)} click areas for {wanted} on the Piper instead of {expected}")
    vertices, index = tables(text)
    piper_vertices, piper_index = tables(piper)
    new_vertices, new_index, known, commands = [], [], {}, []
    for manipulator, (_, start, count) in pairs:
        if "transponder_up" in manipulator:     # the Piper has a script for this knob; here it turns the mode itself
            manipulator = f"ATTR_manip_axis_knob rotate_small 0 4 1 1 {MODE} Transponder mode"
        commands += [manipulator, f"TRIS {len(index) + len(new_index)} {count}"]
        for i in piper_index[int(start): int(start) + int(count)]:
            if i not in known:
                known[i] = len(vertices) + len(new_vertices)
                new_vertices.append(piper_vertices[i])
            new_index.append(known[i])
    text = swap(text, f"POINT_COUNTS {len(vertices)} 0 0 {len(index)}",
                f"POINT_COUNTS {len(vertices) + len(new_vertices)} 0 0 {len(index) + len(new_index)}")
    lines = text.rstrip().split("\n")
    for key, extra in (("IDX", [f"IDX {i}" for i in new_index]), ("VT", new_vertices)):
        end = 1 + max(i for i, x in enumerate(lines) if x.startswith(key))
        lines[end:end] = extra
    return "\n".join([*lines, *(c for place in places for c in moved(commands, *place)), ""])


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
    for needed in (folder / f"{STOCK}.acf", piper / "PA-18-150_cockpit.obj"):
        if not needed.exists():
            sys.exit(f"not found, install the stock aircraft: {needed}")
    acf = aircraft((folder / f"{STOCK}.acf").read_text(encoding="utf-8"))
    clicks, dropped = cockpit((folder / f"{STOCK}_cockpit.obj").read_text(encoding="utf-8"))
    piper_cockpit = (piper / "PA-18-150_cockpit.obj").read_text(encoding="utf-8")
    radio_places = [(offset, number) for number, offset in RADIOS.items()]
    clicks = add_clicks(clicks, piper_cockpit, r"(?:com|nav)1(?!\d)", 9, radio_places)
    clicks = add_clicks(clicks, piper_cockpit, r"sim/transponder/", 6, [(TRANSPONDER,)])

    parts = folder / "objects" / PARTS
    parts.mkdir(parents=True, exist_ok=True)
    texture = np.zeros((16, 64, 3), np.uint8)           # paint, screw head, slot
    texture[:, :32], texture[:, 32:48], texture[:, 48:] = (17, 17, 18), (42, 42, 44), (5, 5, 5)
    Image.fromarray(texture).save(parts / "blanking_plate.png")
    for name, outline in PLATES.items():
        (parts / f"{name}.obj").write_text(plate(*outline), encoding="utf-8")
    for source, part, expected, places in (
            ("com_nav_bking", "com_nav_radios", "com1_frequency", radio_places),
            ("transponder_bking", "transponder_knobs", "transponder_code", [(TRANSPONDER,)])):
        stock = piper / "objects" / "instruments" / source
        text = (stock / f"{source}.obj").read_text(encoding="utf-8")
        (parts / f"{part}.obj").write_text(unit(text, expected, places), encoding="utf-8")
        for texture_file in stock.glob(f"{source}*"):
            if texture_file.suffix in (".dds", ".png"):
                shutil.copyfile(texture_file, parts / texture_file.name)

    (folder / f"{ANALOG}_cockpit.obj").write_text(clicks, encoding="utf-8")
    for suffix in ("_vrconfig.txt", "_prop_disc_2.png", "_icon11.png", "_icon11_thumb.png"):
        shutil.copyfile(folder / f"{STOCK}{suffix}", folder / f"{ANALOG}{suffix}")
    shutil.copyfile(folder / "fmod" / f"{STOCK}.snd", folder / "fmod" / f"{ANALOG}.snd")
    (folder / f"{ANALOG}.acf").write_text(acf, encoding="utf-8")        # last, so a failed build adds no aircraft
    print(f"wrote {ANALOG}.acf ({NAME}), {dropped} click areas removed, 2 radios and a transponder added")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
