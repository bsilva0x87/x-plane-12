"""Build the Cessna 152 panel from the stock Cessna 172 SP: simple COM/NAV radios instead of the Garmin
530 and 430, an older transponder with four code knobs, and no autopilot.

Usage: python3 analog_panel.py "<aircraft folder>" "<Piper PA-18 folder>" <default tail number>

A livery can only replace textures, so the panel needs its own .acf. The aircraft folder is a copy of the stock Cessna
172 SP made by `install.sh`; the new aircraft is derived from its steam-gauge variant. The slot of the 530 gets two
COM/NAV radios and the transponder is replaced, all with units of the stock Piper PA-18, and black blanking plates close
what is left free. The other instruments follow the layout of a Cessna 152: tachometer, ADF indicator and hour meter go
to the right side, and the ADF receiver joins the radio stack. A raised center with a CESSNA plate, from
`glareshield.py`, tops the panel, and `panel_paint.py` paints it cream. Files written:

  Cessna_152.acf                     the stock aircraft renamed, without autopilot, with the radios and plates
  Cessna_152_cockpit.obj             the stock click areas, with those of the new units instead of the removed ones
  Cessna_152*, fmod/Cessna_152.snd   copies of the other files X-Plane looks up by the .acf name
  objects/cockpit_panel_analog*      the stock panel with its sheet reworked by `panel_sheet.py`, and its textures
  objects/glass_inn_analog.obj       the glass of the instruments, in their new places
  objects/instruments/analog_panel/  the new and the moved units, the plates and the textures these need
"""

import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.append(str(Path(__file__).resolve().parent.parent / "cessna-172-aeroclube-pr"))    # for shapes.py
from glareshield import LIFT, SUNK, bulge, paint_plate
from panel_paint import cream
from panel_sheet import TEXTURE, Sheet

STOCK, OUT = "Cessna_172SP", "Cessna_152"
NAME, DESCRIPTION = "Cessna 152 (Aeroclube PR)", "Cessna 152 (Aeroclube PR) - analog panel, no GPS, no autopilot"
ICAO, CALLSIGN = "C152", "Cessna"
PARTS = "instruments/analog_panel"
REPLACED = {"garmin530/garmin530_n1": "com_nav_radios", "garmin430/garmin430_n2": "blanking_plate_upper",
            "garmin_xpndr/transponder": "transponder_knobs", "autopilot_s-tec/autopilot_s-tec": "blanking_plate_lower"}
SCREENS = ("garmin530/garmin530_screen", "garmin430/garmin430_screen")
# In meters, x right, y up and z aft as in the OBJ files. The offsets take the units of the Piper to this panel.
RADIOS = {1: (0.0870, 0.1850, 0.5999), 2: (0.0870, 0.1310, 0.5999)}
TRANSPONDER = (0.0873, 0.0368, 0.6030)
PLATES = {"blanking_plate_upper": (0.0010, 0.1255, 0.1732, 0.1758),       # x0, y0, x1, y1; between the ADF
          "blanking_plate_lower": (0.0010, 0.0742, 0.1732, 0.1245)}       # receiver and the transponder
# The tachometer and the ADF indicator move together with the piece of the sheet they are mounted on.
GAUGES, GAUGE_PIECE = (0.4000, 0.1950, 0.0024), (-0.2095, 0.0595, -0.0165, 0.1505)
# The breaker panel at the lower left is repeated at the lower right, mirrored in place but not in content.
BREAKERS, BREAKER_PIECE = (0.8015, 0.0), (-0.5082, 0.0588, -0.2928, 0.0990)
# The seat lock warning, repeated for the right seat.
WARNING, WARNING_PIECE = (0.6649, 0.0), (-0.3792, 0.1136, -0.2857, 0.1454)
# Covers for the places left behind, each with the offset to a part of the sheet whose shade matches.
OLD_GAUGES, GAUGE_HOLE = {(-0.1615, 0.1085): (0.4850, -0.0200), (-0.0675, 0.1085): (0.4150, -0.0150)}, 0.0425
ADF_RECEIVER, HOBBS = (-0.1934, -0.1203, 0.0060), (-0.1905, -0.0345, -0.0004)
# A plain piece of the sheet, and the way from it to the old place of the hour meter.
PLAIN_PIECE, OLD_HOBBS = (0.3300, 0.1751, 0.3939, 0.2134), (0.0692, 0.0450)
# Out of the way of the bulge; the compass sits on it, without the 1 cm of its stock post.
COMPASS, BOBBLEHEAD = (0, round(LIFT - SUNK - 0.0100, 4), 0), (0.2700, 0, 0)
SHOWN = "ANIM_hide 0.000000 0.000000 sim/cockpit2/switches/custom_slider_on[19]"        # bobblehead not in the drawer
# Glass panes, by their outline (x0, y0, x1, y1): moved with their instruments, or gone with the removed units.
GLASS = {(-0.200, 0.069, -0.123, 0.146): GAUGES, (-0.107, 0.069, -0.030, 0.146): GAUGES,
         (0.195, 0.311, 0.314, 0.335): ADF_RECEIVER, (-0.024, 0.402, 0.024, 0.449): COMPASS,
         (0.029, 0.226, 0.146, 0.312): None, (0.041, 0.134, 0.138, 0.190): None,
         (0.046, 0.094, 0.140, 0.117): None, (0.009, 0.055, 0.166, 0.070): None}
MOVED = {"engine_RPM/engine_RPM_ag": GAUGES, "vor_glideslope_adf/adf1_ag": GAUGES,
         "adf_receiver_bking/adf_receiver_bking": ADF_RECEIVER, "hobbs_meter/hobbs_meter": HOBBS,
         "compass/compass_mag_glrshld": COMPASS, "horizon/horizon_ga_vac": (0, 0, 0)}
# The stock horizon shows Santa's sleigh on December 24 and 25.
SLEIGH = re.compile(r"(?:ANIM_hide \S+ \S+ sim/cockpit2/clock_timer/current_(?:month|day)\n){3}TRIS \d+ \d+\n")
MOVED_CLICKS = {r"radios/adf1_card_": (GAUGES, 1), r"stby_adf1_|adf1_power|adf1_standy": (ADF_RECEIVER, 6)}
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


def aircraft(text, tail):
    """The stock .acf with the radios and plates for the removed units, no screens and no autopilot."""
    count = int(re.search(r"^P _obja/count (\d+)$", text, re.M)[1])
    files = dict((m[2], int(m[1])) for m in re.finditer(r"^P _obja/(\d+)/_v10_att_file_stl (.+)$", text, re.M))
    for old, part in REPLACED.items():
        n = files[f"instruments/{old}.obj"]
        text = swap(text, f"P _obja/{n}/_v10_att_file_stl instruments/{old}.obj",
                    f"P _obja/{n}/_v10_att_file_stl {PARTS}/{part}.obj")
    for path in MOVED:
        n = files[f"instruments/{path}.obj"]
        text = swap(text, f"P _obja/{n}/_v10_att_file_stl instruments/{path}.obj",
                    f"P _obja/{n}/_v10_att_file_stl {PARTS}/{path.split('/')[1]}.obj")
    for stock, new in (("cockpit_panel.obj", "cockpit_panel_analog.obj"), ("glass_inn.obj", "glass_inn_analog.obj"),
                       ("bobblehead/austin_bobblehead.obj", f"{PARTS}/austin_bobblehead.obj")):
        text = swap(text, f"P _obja/{files[stock]}/_v10_att_file_stl {stock}",
                    f"P _obja/{files[stock]}/_v10_att_file_stl {new}")
    screens = {files[f"instruments/{s}.obj"] for s in SCREENS}
    if screens != {count - 1, count - 2}:       # dropping them from the end keeps every other index
        sys.exit("unexpected stock file: the two screens are not the last objects")
    for n in screens:
        text = re.sub(rf"^P _obja/{n}/.*\n", "", text, flags=re.M)
    text = swap(text, f"P _obja/count {count}", f"P _obja/count {count - 2}")
    text = swap(text, f"P _obja/0/_v10_att_file_stl ../{STOCK}_cockpit.obj",
                f"P _obja/0/_v10_att_file_stl ../{OUT}_cockpit.obj")
    # As in the stock aircraft that have no autopilot.
    text = swap(text, "P acf/_custom_autopilot 1", "P acf/_custom_autopilot 0")
    text = swap(text, "P acf/_autopilot_logic 3", "P acf/_autopilot_logic 0")
    text = swap(text, "P acf/_name Cessna Skyhawk", f"P acf/_name {NAME}")
    text = swap(text, "P acf/_ICAO C172", f"P acf/_ICAO {ICAO}")
    text = swap(text, "P acf/_callsign Skyhawk", f"P acf/_callsign {CALLSIGN}")
    text = swap(text, "P acf/_tailnum N172SP", f"P acf/_tailnum {tail}")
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


def moved_unit(text, folder):
    """An instrument of this aircraft in its new place, with the textures it already has."""
    lines = text.rstrip().split("\n")
    first = 1 + max(i for i, x in enumerate(lines) if x.startswith("IDX"))
    head = [re.sub(r"^(TEXTURE\w*\s+)", rf"\g<1>../{folder.split('/')[0]}/", x) for x in lines[:first]]
    return "\n".join([*head, *moved(lines[first:], MOVED[folder]), ""])


def move_clicks(text):
    """Take the click areas of the moved instruments to their new places."""
    lines = text.split("\n")
    for pattern, (offset, expected) in MOVED_CLICKS.items():
        found = [i for i, x in enumerate(lines) if x.startswith("ATTR_manip") and re.search(pattern, x)]
        if len(found) != expected or not all(lines[i + 1].startswith("TRIS") for i in found):
            sys.exit(f"unexpected stock file: {len(found)} click areas for {pattern} instead of {expected}")
        for i in reversed(found):
            lines[i: i + 2] = moved(lines[i: i + 2], offset)
    return "\n".join(lines)


def beside(text):
    """Draw or click the bobblehead beside the bulge while it is on the glareshield."""
    at = "{} {} {}".format(*BOBBLEHEAD)
    return swap(text, SHOWN, f"{SHOWN}\nANIM_trans {at} {at} 0 0 none")


def glass(text):
    """The glass of the instruments with the panes in their new places; those of removed units shrink to nothing."""
    lines, found = text.split("\n"), dict.fromkeys(GLASS, 0)
    for i, line in enumerate(lines):
        if line.startswith("VT"):
            _, x, y, z, *rest = line.split()
            x, y, z = float(x), float(y), float(z)
            for pane, offset in GLASS.items():
                if pane[0] < x < pane[2] and pane[1] < y < pane[3] and 0.33 < z < 0.40:
                    found[pane] += 1
                    place = (pane[0], pane[1], 0.3) if offset is None else np.add((x, y, z), offset)
                    lines[i] = " ".join(["VT", *(f"{v:.6f}" for v in place), *rest])
                    break
    if min(found.values()) < 4:
        sys.exit("unexpected stock file: a glass pane is not where it was")
    return "\n".join(lines)


def lamps(lines):
    """Take the lamps over the moved gauges along with them."""
    found = 0
    for i, line in enumerate(lines):
        words = line.split()
        if words[:2] != ["LIGHT_PARAM", "airplane_inst_sp"]:
            continue
        x, y = float(words[2]), float(words[3])
        if any(abs(x - gx) < 0.01 and 0 < y - gy < 0.05 for gx, gy in OLD_GAUGES):
            words[2:4] = f"{x + GAUGES[0]:.6f}", f"{y + GAUGES[1]:.6f}"
            lines[i], found = " ".join(words), found + 1
    if found != len(OLD_GAUGES):
        sys.exit("unexpected stock file: the lamps of the moved gauges are not where they were")


def panel(objects):
    """The stock panel with pieces of the sheet moved or repeated and the places left behind covered."""
    text = (objects / "cockpit_panel.obj").read_text(encoding="utf-8")
    sheet = Sheet(text)
    sheet.move(GAUGE_PIECE, *GAUGES[:2])
    sheet.move(BREAKER_PIECE, *BREAKERS, blend=False)
    sheet.move(WARNING_PIECE, *WARNING)
    for (x, y), paint in OLD_GAUGES.items():
        sheet.cover(x, y, GAUGE_HOLE, paint)
    sheet.move(PLAIN_PIECE, *OLD_HOBBS)
    sheet.added += list(bulge(Sheet.read((objects / "cockpit_2.obj").read_text(encoding="utf-8"))))
    x0, y0, x1, y1 = BREAKER_PIECE
    black = BREAKER_PIECE, (x0 + BREAKERS[0], y0 + BREAKERS[1], x1 + BREAKERS[0], y1 + BREAKERS[1])
    for stock, blend in (("cockpit.dds", True), ("cockpit_LIT.dds", False), ("cockpit_NRM.png", False)):
        image = np.asarray(Image.open(objects / stock).convert("RGBA"))
        if image.shape[:2] != (TEXTURE, TEXTURE):
            sys.exit(f"unexpected stock file: {stock} is not {TEXTURE} pixels wide")
        kind = Path(stock).stem.removeprefix("cockpit")
        name = f"cockpit_panel_analog{kind}.png"
        image = paint_plate(cream(sheet.paint(image, blend), kind, sheet, black), kind)
        Image.fromarray(image).save(objects / name, compress_level=3)
        text = f"{Path(stock).stem}.png"
        at = [i for i, x in enumerate(sheet.lines) if x.startswith("TEXTURE") and x.split()[1] == text]
        if len(at) != 1:
            sys.exit(f"unexpected stock file: the panel does not use {text}")
        sheet.lines[at[0]] = f"{sheet.lines[at[0]].split()[0]} {name}"
    lamps(sheet.lines)
    (objects / "cockpit_panel_analog.obj").write_text(sheet.text(), encoding="utf-8")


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


def prefs(text, tail):
    """The saved settings of the stock aircraft, which X-Plane reads over the .acf, with the new identity."""
    text = re.sub(r"^atc/_acf_model_ .*$", f"atc/_acf_model_ {ICAO[1:]}", text, flags=re.M)
    return re.sub(r"^atc/_acf_tailnumber_ .*$", f"atc/_acf_tailnumber_ {tail}", text, flags=re.M)


def main(folder, piper, tail):
    for needed in (folder / f"{STOCK}.acf", piper / "PA-18-150_cockpit.obj"):
        if not needed.exists():
            sys.exit(f"not found, install the stock aircraft: {needed}")
    acf = aircraft((folder / f"{STOCK}.acf").read_text(encoding="utf-8"), tail)
    clicks, dropped = cockpit((folder / f"{STOCK}_cockpit.obj").read_text(encoding="utf-8"))
    clicks = beside(move_clicks(clicks))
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
    for path in MOVED:
        text = (folder / "objects" / "instruments" / f"{path}.obj").read_text(encoding="utf-8")
        if path.startswith("horizon/"):
            text, found = SLEIGH.subn("", text)
            if found != 1:
                sys.exit("unexpected stock file: the sleigh on the horizon is not where it was")
        (parts / f"{path.split('/')[1]}.obj").write_text(moved_unit(text, path), encoding="utf-8")
    panel(folder / "objects")
    text = (folder / "objects" / "glass_inn.obj").read_text(encoding="utf-8")
    (folder / "objects" / "glass_inn_analog.obj").write_text(glass(text), encoding="utf-8")
    text = (folder / "objects" / "bobblehead" / "austin_bobblehead.obj").read_text(encoding="utf-8")
    text = re.sub(r"^(TEXTURE\w*\s+)", r"\g<1>../../bobblehead/", beside(text), flags=re.M)
    (parts / "austin_bobblehead.obj").write_text(text, encoding="utf-8")
    for source, part, expected, places in (
            ("com_nav_bking", "com_nav_radios", "com1_frequency", radio_places),
            ("transponder_bking", "transponder_knobs", "transponder_code", [(TRANSPONDER,)])):
        stock = piper / "objects" / "instruments" / source
        text = (stock / f"{source}.obj").read_text(encoding="utf-8")
        (parts / f"{part}.obj").write_text(unit(text, expected, places), encoding="utf-8")
        for texture_file in stock.glob(f"{source}*"):
            if texture_file.suffix in (".dds", ".png"):
                shutil.copyfile(texture_file, parts / texture_file.name)

    (folder / f"{OUT}_cockpit.obj").write_text(clicks, encoding="utf-8")
    for suffix in ("_vrconfig.txt", "_prop_disc_2.png", "_icon11.png", "_icon11_thumb.png"):
        shutil.copyfile(folder / f"{STOCK}{suffix}", folder / f"{OUT}{suffix}")
    shutil.copyfile(folder / "fmod" / f"{STOCK}.snd", folder / "fmod" / f"{OUT}.snd")
    saved = folder / f"{STOCK}_prefs.txt"           # written by X-Plane, so it may not be there
    if saved.exists():
        (folder / f"{OUT}_prefs.txt").write_text(prefs(saved.read_text(encoding="utf-8"), tail), encoding="utf-8")
    (folder / f"{OUT}.acf").write_text(acf, encoding="utf-8")        # last, so a failed build adds no aircraft
    print(f"wrote {OUT}.acf ({NAME}), {dropped} click areas removed, 2 radios and a transponder added")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
