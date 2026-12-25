"""Flight model of the Cessna 152, applied by `install.sh` to the .acf it built from the stock Cessna 172 SP.

Usage: python3 flight_model.py "<Cessna_152.acf>"

The numbers go into the .acf as text edits, and the fuel and airspeed scripts of `scripts/` replace those of the 172
in the `plugins` folder beside it. Running it again gives the same files. Every value to tune after test flights is a
constant below: change it and build again (a build starts from a fresh copy of the stock aircraft).

Frame. The visible wheels of the 3D model stay where they are. A real 152 has its main wheels at fuselage station
47 in, the model at z = 4.6 ft (55.2 in), so every longitudinal position of the 152 documents is shifted aft by
FRAME_SHIFT_IN (8.2 in). Wing, CG, fuel, seats and tail keep their true distances from the main wheels and from each
other. CG values in the file, and those X-Plane shows, are therefore 8.2 in larger than in the POH.

`part_z` of a wing panel is its 25 % chord point at the root: with that reading the stock 172 wing has its mean
aerodynamic chord leading edge at 25 in with a 58 in chord (real 172: 25.9 in and 58.8 in); read as the leading edge
it would be 15 in further aft. Sweep and length of a panel are those of the 25 % chord line.

Sources: POH = Cessna 152 POH / Information Manual (D1170-13); TCDS = FAA 3A19; 3V = scaled from the POH three-view;
EST = estimate to check in flight. The model was never checked against X-Plane while it was written.
"""

import math
import shutil
import sys
from pathlib import Path

# ---------------------------------------------------------------------------------------------------- frame
MAIN_WHEEL_STATION_IN = 47.0            # POH equipment list
MODEL_MAIN_WHEEL_Z_FT = 4.6             # stock 172 gear, unchanged
FRAME_SHIFT_IN = MODEL_MAIN_WHEEL_Z_FT * 12 - MAIN_WHEEL_STATION_IN


def z_ft(station_in):
    """A POH fuselage station (inches aft of the firewall) as a z position of this model (ft)."""
    return (station_in + FRAME_SHIFT_IN) / 12


# ---------------------------------------------------------------------------------------------------- weights
EMPTY_LB, EMPTY_CG_IN = 1136, 29.9      # POH sample airplane
MAX_LB = 1670                           # TCDS
CG_FORWARD_IN, CG_AFT_IN = 31.0, 36.5   # TCDS; the real forward limit moves to 32.65 in at 1670 lb
LOAD_LIMIT_POS_G, LOAD_LIMIT_NEG_G = 4.4, 1.76      # TCDS, flaps up
FUEL_USABLE_LB, FUEL_STATION_IN = 147, 42           # POH, 24.5 US gal in two equal tanks
# name, maximum (lb), station (in), height (ft, as in the 172), lateral (ft), role (0 person, 1 baggage)
STATIONS = [("Pilot", 250, 39, 0.3, -0.853018, 0),
            ("Passenger", 250, 39, 0.3, 0.853018, 0),
            ("Baggage 1", 120, 64, -0.2, 0.0, 1),           # POH areas 1 and 2: 120 lb together at most
            ("Baggage 2", 40, 84, -0.229659, 0.0, 1)]
# X-Plane fills its default loading in proportion to these maxima.

# ---------------------------------------------------------------------------------------------------- engine
ENGINE_TYPE = "RCP_CRB"                 # Lycoming O-235-L2C, carburetted
POWER_HP = 110                          # TCDS
MAX_POWER_RPM = 2550                    # TCDS
REDLINE_RPM = 2550                      # TCDS
TACH_GREEN_RPM = (1900, 2550)           # POH 1978, one arc
IDLE_RPM = 650                          # EST
CRUISE_POWER_RATIO, CRUISE_GPH, FUEL_LB_PER_GAL = 0.75, 6.1, 6.0       # POH cruise table
SFC_BEST_POWER = CRUISE_GPH * FUEL_LB_PER_GAL / (CRUISE_POWER_RATIO * POWER_HP)     # lb/hp/h, 0.444
SFC_BEST_ECONOMY_RATIO = 0.854          # economy over power, as in the stock 172

# ---------------------------------------------------------------------------------------------------- propeller
PROP_DIAMETER_IN = 69                   # McCauley 1A103/TCM6958, TCDS
PROP_CATALOG_PITCH_IN = 58              # from the model code, only for the report
PROP_DESIGN_KTS = 105                   # EST, the pitch knob: static rpm should be 2280-2380 (TCDS).
#   Higher gives more blade angle: less static rpm, more cruise speed. 105 kt keeps about the advance ratio of the
#   stock 172 propeller, corrected for the larger blade chord over diameter of the smaller one.
PROP_DESIGN_RPM = 2550
PROP_AOA_ROOT_DEG, PROP_AOA_TIP_DEG = 4.0, 3.5      # as in the stock 172
PROP_MAX_BLADE_DEG = 58.0

# ---------------------------------------------------------------------------------------------------- wing
WING_HALF_SPAN_FT = 200 / 12            # POH, 33 ft 4 in
WING_INNER_ROOT_X_FT = 1.6              # fuselage side of the 3D model
WING_TAPER_X_FT = 85 / 12               # 3V
WING_ROOT_CHORD_FT, WING_TIP_CHORD_FT = 64 / 12, 44 / 12        # 3V
WING_DIHEDRAL_DEG = 1.0                 # POH three-view
WING_OUTER_SWEEP_DEG = 2.5              # of the 25 % chord line, as in the stock 172
WING_HEIGHT_FT = 2.24                   # stock 172
WING_LEMAC_IN = 19                      # 3V: leading edge of the mean aerodynamic chord, POH station
# 152 rigging is +1 deg at the root and 0 at the tip; Laminar's 172 carries 1.5 deg more than the real one.
WING_INCIDENCE_ROOT_DEG, WING_INCIDENCE_TIP_DEG = 2.5, 1.5
AIRFOIL_ROOT = "NACA 2412 (popular).afl"
AIRFOIL_TIP = "NACA 0012 (symmetrical).afl"

# ---------------------------------------------------------------------------------------------------- tail
HTAIL_HALF_SPAN_FT = 5.0                # POH, 10 ft
HTAIL_ROOT_X_FT = 0.3
HTAIL_ROOT_CHORD_FT, HTAIL_TIP_CHORD_FT = 43 / 12, 30 / 12      # 3V
HTAIL_SWEEP_DEG = 5.0                   # stock 172
HTAIL_QUARTER_CHORD_IN = 186            # 3V, of its mean chord
FIN_AREA_FT2 = 14.5                     # EST
FIN_QUARTER_CHORD_IN = 190              # EST, of its mean chord
FIN_STOCK = {"length": 5.95, "root": 5.0, "tip": 2.35, "sweep": 39.0, "height": 0.3}    # its shape is kept

# ---------------------------------------------------------------------------------------------------- controls
AILERON_UP_DEG, AILERON_DOWN_DEG = 20, 15               # TCDS
ELEVATOR_UP_DEG, ELEVATOR_DOWN_DEG = 25, 18             # TCDS
RUDDER_DEG = 23                                         # TCDS, each side
FLAP_DETENTS_DEG = (0, 10, 20, 30)                      # TCDS
FLAP_TIME_S = 7                                         # EST
FLAP_CHORD_RATIO = 0.26                                 # stock 172; area then near the 18.5 ft2 of the 152
AILERON_CHORD_ROOT, AILERON_CHORD_TIP = 0.22, 0.20      # stock 172
# Trim authority as a fraction of elevator travel. Stock 172: 0.5 each way, for a tab of 22 deg up and 19 down.
# The 152 tab moves 10 up (nose down) and 20 down (nose up), TCDS. The scaling by tab angle is EST.
TRIM_NOSE_UP_RATIO = 0.5 * 20 / 19
TRIM_NOSE_DOWN_RATIO = 0.5 * 10 / 22

# ---------------------------------------------------------------------------------------------------- gear, drag
GEAR_SCALE = MAX_LB / 2558              # strut forces and damping in proportion to the weight
STOCK_GEAR = {0: {"_strut_max_wgt_frc": 828.792907715, "_strut_preload_frc": 400.679046631, "_damp": 459.0},
              1: {"_strut_max_wgt_frc": 864.604003906, "_strut_preload_frc": 439.160675049, "_damp": 591.0},
              2: {"_strut_max_wgt_frc": 864.604003906, "_strut_preload_frc": 439.160675049, "_damp": 591.0}}
NOSEWHEEL_PEDAL_DEG = 8.5               # POH
NOSEWHEEL_BRAKE_DEG = 30                # POH, pushed round with differential braking
FUSELAGE_CD = 0.2                       # stock 172; the drag knob for cruise speed and climb

# ---------------------------------------------------------------------------------------------------- speeds
V_SPEEDS_KIAS = {"Vso": 35, "Vs": 40, "Vfe1": 85, "Vfem": 85, "Vno": 111, "Vne": 149,     # POH
                 "Vx": 55, "Vy": 67, "Vbg": 60}
OIL_PSI = {"red_lo": 25, "green_lo": 60, "green_hi": 90, "red_hi": 100}             # POH 1978
VACUUM_INHG = (4.5, 5.4)                # POH
BATTERY_WH = 24 * 14                    # 24 V, 14 Ah
ALTERNATOR_A = 60

# The mean aerodynamic chord Plane Maker stored for the stock 172; scaled by the ratio of the computed ones.
STOCK_MAC_FIELD_FT = 4.628217
SCRIPTS = ("c172_fuel_selector", "c172_IAS")        # same names as the 172 scripts they replace


class Acf:
    """The `P key value` lines of an .acf, edited in place. A key that is not there stops the build."""

    def __init__(self, path):
        self.path = path
        self.lines = path.read_bytes().decode("utf-8").split("\n")
        self.index = {line.split(" ", 2)[1]: n for n, line in enumerate(self.lines) if line.startswith("P ")}

    def get(self, key):
        if key not in self.index:
            sys.exit(f"unexpected .acf, no key {key}")
        parts = self.lines[self.index[key]].split(" ", 2)
        return parts[2] if len(parts) > 2 else ""

    def num(self, key):
        return float(self.get(key))

    def set(self, key, value):
        old = self.get(key)
        if isinstance(value, str):
            text = value
        elif abs(float(old) - value) <= 1e-6 * max(1.0, abs(value)):
            return                                      # already there: keep the stock spelling
        elif "." not in old and "E" not in old and float(value).is_integer():
            text = str(int(value))
        else:
            text = f"{value:.9f}"
        self.lines[self.index[key]] = f"P {key} {text}"

    def drop(self, key):
        """Remove a line. Empty stations have no name line in the stock file."""
        if key in self.index:
            del self.lines[self.index[key]]
            self.index = {line.split(" ", 2)[1]: n for n, line in enumerate(self.lines) if line.startswith("P ")}

    def save(self):
        self.path.write_bytes("\n".join(self.lines).encode("utf-8"))


def sind(a):
    return math.sin(math.radians(a))


def cosd(a):
    return math.cos(math.radians(a))


def mean_quarter_offset(length, root, tip, sweep):
    """How far aft of the root the 25 % chord of a tapered panel's mean chord lies (ft)."""
    return length * (root + 2 * tip) / (3 * (root + tip)) * sind(sweep)


# ---------------------------------------------------------------------------------------------------- geometry
def panel(acf, n):
    """The design parameters of wing panel n that shape its mesh."""
    p = {k: acf.num(f"_wing/{n}/_{k}") for k in
         ("part_x", "part_y", "part_z", "semilen_SEG", "dihed_design", "sweep_design", "Croot", "Ctip",
          "is_right_mult", "els")}
    p["inc"] = [acf.num(f"_wing/{n}/_incidence/{j}") for j in range(int(p["els"]))]
    return p


def station_frame(p, s):
    """Of station s (0 root .. els tip): 25 % chord point, chord, chordwise, up and spanwise unit vectors."""
    els, side = int(p["els"]), p["is_right_mult"]
    g, sweep = p["dihed_design"], p["sweep_design"]
    span = (side * cosd(g) * cosd(sweep), sind(g) * cosd(sweep), sind(sweep))
    along = p["semilen_SEG"] * s / els
    point = [p[f"part_{a}"] + along * span[k] for k, a in enumerate("xyz")]
    chord = p["Croot"] + (p["Ctip"] - p["Croot"]) * s / els
    inc = (p["inc"][max(s - 1, 0)] + p["inc"][min(s, els - 1)]) / 2
    normal = (-side * sind(g), cosd(g), 0.0)
    back = [cosd(inc) * (k == 2) - sind(inc) * normal[k] for k in range(3)]
    up = [cosd(inc) * normal[k] + sind(inc) * (k == 2) for k in range(3)]
    return point, chord, back, up, span


def reshape_mesh(acf, n, old, new):
    """Move the points of the panel mesh from the old parameters to the new: same airfoil outline in the new place."""
    if all(abs(a - b) <= 1e-6 for k in old for a, b in zip(*[v if isinstance(v, list) else [v]
                                                             for v in (old[k], new[k])])):
        return
    els = int(old["els"])
    for i in range(int(acf.num(f"_wing/{n}/_geo_xyz/i_count"))):
        station = min((i + 1) // 2, els)                # two mesh sections per element, inner and outer edge
        point0, chord0, back0, up0, _ = station_frame(old, station)
        point1, chord1, back1, up1, _ = station_frame(new, station)
        for j in range(int(acf.num(f"_wing/{n}/_geo_xyz/j_count"))):
            keys = [f"_wing/{n}/_geo_xyz/{i},{j},{k}" for k in range(3)]
            if keys[0] not in acf.index:
                continue
            xyz = [acf.num(k) for k in keys]
            if not any(xyz):                            # unused point
                continue
            rel = [xyz[k] - point0[k] for k in range(3)]
            a = sum(rel[k] * back0[k] for k in range(3))
            b = sum(rel[k] * up0[k] for k in range(3))
            rest = [rel[k] - a * back0[k] - b * up0[k] for k in range(3)]
            for k in range(3):
                acf.set(keys[k], point1[k] + (a * back1[k] + b * up1[k]) * chord1 / chord0 + rest[k])


def set_panel(acf, n, **values):
    """Write the design parameters of a panel and everything that depends on them."""
    old = panel(acf, n)
    els = int(old["els"])
    inc = values.pop("incidence", None)
    for key, value in values.items():
        acf.set(f"_wing/{n}/_{key}", value)
    if inc:
        for j in range(els):
            acf.set(f"_wing/{n}/_incidence/{j}", inc[j])
    new = panel(acf, n)
    for s in range(els + 1):
        acf.set(f"_wing/{n}/_chord_for_RIB/{s}", new["Croot"] + (new["Ctip"] - new["Croot"]) * s / els)
    reshape_mesh(acf, n, old, new)


def wing_planform():
    """(x, chord, 25 % chord z relative to the root) at the ends of the three straight parts of a half wing."""
    inner = (WING_TAPER_X_FT - WING_INNER_ROOT_X_FT) / cosd(WING_DIHEDRAL_DEG)
    outer = (WING_HALF_SPAN_FT - WING_TAPER_X_FT) / (cosd(WING_DIHEDRAL_DEG) * cosd(WING_OUTER_SWEEP_DEG))
    aft = outer * sind(WING_OUTER_SWEEP_DEG)
    ends = [(0.0, WING_ROOT_CHORD_FT, 0.0), (WING_INNER_ROOT_X_FT, WING_ROOT_CHORD_FT, 0.0),
            (WING_TAPER_X_FT, WING_ROOT_CHORD_FT, 0.0), (WING_HALF_SPAN_FT, WING_TIP_CHORD_FT, aft)]
    return inner, outer, ends


def mean_chord(ends, steps=2000):
    """Area of the whole wing, its mean aerodynamic chord and the z of that chord's leading edge (same origin)."""
    area = square = leading = 0.0
    for (x0, c0, q0), (x1, c1, q1) in zip(ends, ends[1:]):
        for i in range(steps):
            t = (i + 0.5) / steps
            c, strip = c0 + (c1 - c0) * t, (x1 - x0) / steps
            area += c * strip
            square += c * c * strip
            leading += c * (q0 + (q1 - q0) * t - c / 4) * strip
    return 2 * area, square / area, leading / area


STOCK_WING = [(0.0, 5.2, 0.0), (1.6, 5.2, 0.0), (8.6, 5.2, 0.0), (18.088, 3.6, 0.414)]


def wing(acf):
    inner, outer, ends = wing_planform()
    root_z = z_ft(WING_LEMAC_IN) - mean_chord(ends)[2]
    taper = [WING_INCIDENCE_ROOT_DEG + (WING_INCIDENCE_TIP_DEG - WING_INCIDENCE_ROOT_DEG) * j / 9 for j in range(10)]
    y_outer = WING_HEIGHT_FT + inner * sind(WING_DIHEDRAL_DEG)
    for n, side in ((0, -1), (1, 1)):
        set_panel(acf, n, part_x=side * WING_INNER_ROOT_X_FT, part_y=WING_HEIGHT_FT, part_z=root_z, semilen_SEG=inner,
                  dihed_design=WING_DIHEDRAL_DEG, Croot=WING_ROOT_CHORD_FT, Ctip=WING_ROOT_CHORD_FT,
                  incidence=[WING_INCIDENCE_ROOT_DEG] * 10)
        for f in (1, 2, 3):
            acf.set(f"_wing/{n}/_afl_file_{f}", AIRFOIL_ROOT)
        for j in range(10):
            acf.set(f"_wing/{n}/_flap1/{j}", 1)
    for n, side in ((2, -1), (3, 1)):
        set_panel(acf, n, part_x=side * WING_TAPER_X_FT, part_y=y_outer, part_z=root_z, semilen_SEG=outer,
                  dihed_design=WING_DIHEDRAL_DEG, sweep_design=WING_OUTER_SWEEP_DEG, Croot=WING_ROOT_CHORD_FT,
                  Ctip=WING_TIP_CHORD_FT, incidence=taper)
        for f, airfoil in ((1, AIRFOIL_ROOT), (2, AIRFOIL_ROOT), (3, AIRFOIL_TIP)):     # root, middle, tip
            acf.set(f"_wing/{n}/_afl_file_{f}", airfoil)
        for j in range(10):
            acf.set(f"_wing/{n}/_flap1/{j}", int(j == 0))
            acf.set(f"_wing/{n}/_ailn1/{j}", int(1 <= j <= 8))
    acf.set("acf/_average_mac_acf", STOCK_MAC_FIELD_FT * mean_chord(ends)[1] / mean_chord(STOCK_WING)[1])


def htail_shape():
    length = (HTAIL_HALF_SPAN_FT - HTAIL_ROOT_X_FT) / cosd(HTAIL_SWEEP_DEG)
    root_z = z_ft(HTAIL_QUARTER_CHORD_IN) - mean_quarter_offset(length, HTAIL_ROOT_CHORD_FT, HTAIL_TIP_CHORD_FT,
                                                                HTAIL_SWEEP_DEG)
    return length, root_z


def fin_shape():
    f = FIN_STOCK
    scale = math.sqrt(FIN_AREA_FT2 / (f["length"] * (f["root"] + f["tip"]) / 2))
    length, root, tip = f["length"] * scale, f["root"] * scale, f["tip"] * scale
    return length, root, tip, z_ft(FIN_QUARTER_CHORD_IN) - mean_quarter_offset(length, root, tip, f["sweep"])


def tail(acf):
    length, root_z = htail_shape()
    for n, side in ((8, -1), (9, 1)):
        set_panel(acf, n, part_x=side * HTAIL_ROOT_X_FT, part_z=root_z, semilen_SEG=length,
                  sweep_design=HTAIL_SWEEP_DEG, Croot=HTAIL_ROOT_CHORD_FT, Ctip=HTAIL_TIP_CHORD_FT)
    length, root, tip, root_z = fin_shape()
    set_panel(acf, 10, part_z=root_z, semilen_SEG=length, Croot=root, Ctip=tip)


def blade_angles():
    """The blade angle of each of the ten elements: helix angle at the design point plus the design angle of attack."""
    radius = PROP_DIAMETER_IN / 2 / 12
    speed, omega = PROP_DESIGN_KTS * 1.68781, PROP_DESIGN_RPM * math.pi / 30
    return [min(PROP_MAX_BLADE_DEG, math.degrees(math.atan(speed / (omega * (i + 0.5) * radius / 10)))
                + PROP_AOA_ROOT_DEG + (PROP_AOA_TIP_DEG - PROP_AOA_ROOT_DEG) * i / 9) for i in range(10)]


def propeller(acf):
    radius, old = PROP_DIAMETER_IN / 2 / 12, acf.num("_blad/0/_semilen_SEG")
    if abs(radius - old) > 1e-6:            # the mesh is only stretched along the blade
        for key in [k for k in acf.index if k.startswith("_blad/0/_geo_xyz/") and k.endswith(",0")]:
            acf.set(key, acf.num(key) * radius / old)
    acf.set("_blad/0/_semilen_SEG", radius)
    for i, angle in enumerate(blade_angles()):
        acf.set(f"_blad/0/_incidence/{i}", angle)
    acf.set("_prop/0/_des_kts_acf", PROP_DESIGN_KTS)
    acf.set("_prop/0/_des_rpm_prp", PROP_DESIGN_RPM)
    acf.set("_prop/0/_des_AOA_root", PROP_AOA_ROOT_DEG)
    acf.set("_prop/0/_des_AOA_tip", PROP_AOA_TIP_DEG)


# ---------------------------------------------------------------------------------------------------- the rest
def weights(acf):
    acf.set("acf/_m_empty", EMPTY_LB)
    acf.set("acf/_m_max", MAX_LB)
    acf.set("acf/_cgZ", z_ft(EMPTY_CG_IN))
    acf.set("acf/_cgZ_fwd", z_ft(CG_FORWARD_IN))
    acf.set("acf/_cgZ_aft", z_ft(CG_AFT_IN))
    acf.set("acf/_Gpos", LOAD_LIMIT_POS_G)
    acf.set("acf/_Gneg", LOAD_LIMIT_NEG_G)
    # The radii of gyration stay 0 (computed by X-Plane): the unit and axes of acf/_J??_unitmass are not established.
    acf.set("acf/_m_fuel_max_tot", FUEL_USABLE_LB)
    for tank in (0, 1):
        for key in ("_tank_xyz", "_tank_xyz_full"):
            acf.set(f"acf/{key}/{tank},2", z_ft(FUEL_STATION_IN))
    for n in range(6):                              # the stock file has six stations
        name, most, station, height, lateral, role = STATIONS[n] if n < len(STATIONS) else (None, 0, None, 0, 0, 0)
        if name:
            acf.set(f"acf/_fixed_name/{n}", name)
        else:
            acf.drop(f"acf/_fixed_name/{n}")
        acf.set(f"acf/_fixed_max/{n}", most)
        acf.set(f"acf/_fixed_role/{n}", role)
        for axis, value in enumerate((lateral, height, z_ft(station) if name else 0)):
            acf.set(f"acf/_fixed_ref/{n},{axis}", value)


def engine(acf):
    acf.set("_engn/0/_type", ENGINE_TYPE)
    acf.set("_engn/0/_power_max_limit", POWER_HP)
    acf.set("acf/_power_max_limit", POWER_HP)
    acf.set("_engn/0/_RSC_max_pwr_ENGN", MAX_POWER_RPM)
    acf.set("_engn/0/_RSC_redline_ENGN", REDLINE_RPM)
    acf.set("acf/_RSC_redline_ENGN", REDLINE_RPM)
    acf.set("acf/_RSC_mingreen_ENGN", TACH_GREEN_RPM[0])
    acf.set("acf/_RSC_maxgreen_ENGN", TACH_GREEN_RPM[1])
    acf.set("acf/_RSC_idlespeed_ENGN", IDLE_RPM)
    for altitude in ("lo", "hi"):                   # "full" is best power, "half" best economy
        acf.set(f"acf/_SFC_full_{altitude}_PRP", SFC_BEST_POWER)
        acf.set(f"acf/_SFC_half_{altitude}_PRP", SFC_BEST_POWER * SFC_BEST_ECONOMY_RATIO)
    # No electric fuel pump; the shutoff valve has two positions, off (0) and all tanks (4).
    acf.set("acf/_elec_fuelP", 0)
    acf.set("acf/_esys_amperage/rel_ele_fp0", 0)
    for side in ("lft", "rgt"):
        for n, position in enumerate((0, 4, -1, -1, -1, -1)):
            acf.set(f"acf/_fuel_sel_cmnd_valid_pos_{side}/{n}", position)


def controls(acf):
    for key, value in (("ailn1_up", AILERON_UP_DEG), ("ailn1_dn", AILERON_DOWN_DEG),
                       ("ailn1_cratR", AILERON_CHORD_ROOT), ("ailn1_cratT", AILERON_CHORD_TIP),
                       ("elev1_up", ELEVATOR_UP_DEG), ("elev1_dn", ELEVATOR_DOWN_DEG),
                       ("rudd1_lf", RUDDER_DEG), ("rudd1_rt", RUDDER_DEG),
                       ("flap1_cratR", FLAP_CHORD_RATIO), ("flap1_cratT", FLAP_CHORD_RATIO),
                       ("flap_ext_time", FLAP_TIME_S), ("flap_ret_time", FLAP_TIME_S),
                       ("ptch_acft_up_trim_rat", TRIM_NOSE_UP_RATIO),
                       ("ptch_acft_dn_trim_rat", TRIM_NOSE_DOWN_RATIO),
                       ("trim_elev_elec_EQ", 0), ("esys_amperage/rel_elv_trim", 0)):
        acf.set(f"acf/_{key}", value)
    for n, angle in enumerate(FLAP_DETENTS_DEG):
        acf.set(f"acf/_flap1_dn/{n}", angle)


def gear_drag_limits(acf):
    for n, stock in STOCK_GEAR.items():
        for key, value in stock.items():
            acf.set(f"_gear/{n}/{key}", value * GEAR_SCALE)
    acf.set("_gear/0/_steerdeg_lospeed", NOSEWHEEL_PEDAL_DEG)
    acf.set("_gear/0/_steerdeg_hispeed", NOSEWHEEL_PEDAL_DEG)
    acf.set("acf/_steerdeg_castor", NOSEWHEEL_BRAKE_DEG)        # Plane Maker's "caster limit"
    acf.set("_body/0/_part_cd", FUSELAGE_CD)
    for name, speed in V_SPEEDS_KIAS.items():
        acf.set(f"acf/_{name}_kts", speed)
    for mark, psi in OIL_PSI.items():
        acf.set(f"acf/_{mark}_oilP", psi)
    acf.set("acf/_green_lo_vac", VACUUM_INHG[0])
    acf.set("acf/_green_hi_vac", VACUUM_INHG[1])
    acf.set("acf/_battery_watt_hr_max", BATTERY_WH)
    acf.set("acf/_max_bat_amp", ALTERNATOR_A)
    acf.set("acf/_max_gen_amp0", ALTERNATOR_A)
    acf.set("acf/_max_gen_amp_per_gen/0", ALTERNATOR_A)


def report():
    inner, outer, ends = wing_planform()
    area, mac, lead = mean_chord(ends)
    lemac = WING_LEMAC_IN
    htail, _ = htail_shape()
    fin, root, tip, _ = fin_shape()
    angles = blade_angles()
    radius = PROP_DIAMETER_IN / 2
    pitch = 2 * math.pi * 0.75 * radius * math.tan(math.radians(angles[7]))     # element 7 is at 75 % radius
    rows = [("frame shift aft of the POH stations", f"{FRAME_SHIFT_IN:.1f} in", ""),
            ("wing span", f"{2 * WING_HALF_SPAN_FT:.2f} ft", "33.33 ft"),
            ("wing area, fuselage included", f"{area:.1f} ft2", "159.5 ft2"),
            ("mean aerodynamic chord", f"{mac * 12:.1f} in", "59 in"),
            ("its leading edge, POH station", f"{lemac:.1f} in", "19 in"),
            ("CG limits in % of that chord",
             " to ".join(f"{(x - lemac) / (mac * 12) * 100:.1f}" for x in (CG_FORWARD_IN, CG_AFT_IN)), "20 to 30"),
            ("horizontal tail span", f"{2 * HTAIL_HALF_SPAN_FT:.1f} ft", "10 ft"),
            ("horizontal tail area, fuselage included",
             f"{(htail + HTAIL_ROOT_X_FT) * (HTAIL_ROOT_CHORD_FT + HTAIL_TIP_CHORD_FT):.1f} ft2",
             "about 29 ft2"),
            ("fin area", f"{fin * (root + tip) / 2:.1f} ft2", "13 to 14.5 ft2"),
            ("propeller diameter", f"{PROP_DIAMETER_IN} in", "69 in"),
            ("propeller angle at 75 % radius", f"{angles[7]:.2f} deg", ""),
            ("propeller pitch, with design angle of attack", f"{pitch:.1f} in", f"{PROP_CATALOG_PITCH_IN} in catalog"),
            ("specific fuel consumption, best power", f"{SFC_BEST_POWER:.3f} lb/hp/h", "0.44 (6.1 gal/h at 75 %)")]
    for name, value, reference in rows:
        print(f"  {name:45s} {value:18s} {reference}")


def apply_flight_model(acf_path):
    """Turn the 172 SP flight model of the .acf into that of the Cessna 152, and install its two scripts."""
    acf = Acf(acf_path)
    for step in (weights, engine, propeller, wing, tail, controls, gear_drag_limits):
        step(acf)
    acf.save()
    scripts = acf_path.parent / "plugins" / "xlua" / "scripts"
    if not scripts.is_dir():
        sys.exit(f"no xlua scripts beside the aircraft: {scripts}")
    for name in SCRIPTS:
        source = Path(__file__).resolve().parent / "scripts" / name / f"{name}.lua"
        target = scripts / name / f"{name}.lua"
        if not target.is_file():
            sys.exit(f"unexpected stock file, no script {target}")
        target.unlink()         # a copy made with hard links or clones is replaced, never written through
        shutil.copyfile(source, target)
    print(f"flight model of the Cessna 152 written to {acf_path.name}")
    report()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    apply_flight_model(Path(sys.argv[1]))
