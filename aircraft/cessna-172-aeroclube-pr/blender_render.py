"""Render the Cessna 172 liveries in Blender: review views or the aircraft-picker icons.

Run headless after painting:
  blender -b --factory-startup --python blender_render.py -- "<aircraft folder>" "<livery>" --review <output folder>
  blender -b --factory-startup --python blender_render.py -- "<aircraft folder>" "<livery>" --icons

`--review` renders both sides, the three-quarter views and close-ups on a neutral sky. `--icons` writes
<acf>_icon11.png (800 x 450) and <acf>_icon11_thumb.png (174 x 107) into the livery folder for every variant of the
aircraft in the folder (steam gauges, G1000, seaplane or the Cessna 152), in the stock style: transparent background and a faded reflection.
"""

import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cirrus-sr22-flyuni"))
sys.dont_write_bytecode = True      # Blender ignores PYTHONDONTWRITEBYTECODE
import obj8  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
aircraft, livery = Path(argv[0]), Path(argv[0]) / "liveries" / argv[1]
REVIEW = Path(argv[argv.index("--review") + 1]) if "--review" in argv else None

COMMON = ["fuselage", "fuselage_prop", "wings", "glass_out", "cockpit_1", "cockpit_2", "cockpit_panel",
          "cockpit_seats_front", "cockpit_seats_rear"]
VARIANTS = {"Cessna_172SP": "fuselage_gear", "Cessna_152": "fuselage_gear",
            "Cessna_172SP_G1000": "fuselage_gear", "Cessna_172SP_seaplane": "fuselage_floats"}


def texture(name):
    """The livery's texture, else the aircraft's own; X-Plane takes a .dds or .png for the same name."""
    for folder in (livery / "objects", aircraft / "objects"):
        for ext in (".png", ".dds"):
            p = folder / (Path(name).stem + ext)
            if p.exists():
                return p
    return None


def image(nodes, path, data=False):
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path), check_existing=True)
    tex.image.alpha_mode = "CHANNEL_PACKED"
    if data:
        tex.image.colorspace_settings.name = "Non-Color"
    return tex


def roughness(mat, tex_name):
    """Roughness from the gloss in the alpha of the normal map."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    gloss = image(nodes, texture(Path(tex_name).stem + "_NRM"), data=True)
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 0.75, 0.03
    links.new(gloss.outputs["Alpha"], ramp.inputs["Value"])
    return ramp.outputs["Result"]


def window_glass(mat, tex_name):
    """X-Plane's BLEND_GLASS: alpha fades only the diffuse color; the reflection on top keeps its full strength."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    mat.surface_render_method = "BLENDED"
    color = image(nodes, texture(tex_name))
    clear, tint, shine = (nodes.new(f"ShaderNodeBsdf{k}") for k in ("Transparent", "Diffuse", "Glossy"))
    links.new(color.outputs["Color"], tint.inputs["Color"])
    links.new(roughness(mat, tex_name), shine.inputs["Roughness"])
    pane, both, fresnel = nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeFresnel")
    fresnel.inputs["IOR"].default_value = 1.9     # about 0.10 head-on, as the texture asks for
    links.new(color.outputs["Alpha"], pane.inputs[0])
    links.new(clear.outputs[0], pane.inputs[1])
    links.new(tint.outputs[0], pane.inputs[2])
    links.new(fresnel.outputs[0], both.inputs[0])
    links.new(pane.outputs[0], both.inputs[1])
    links.new(shine.outputs[0], both.inputs[2])
    links.new(both.outputs[0], nodes["Material Output"].inputs["Surface"])


def sky(ground, horizon, zenith):
    """A plain ground and sky for the glass to reflect."""
    nodes, links = world.node_tree.nodes, world.node_tree.links
    where, split, ramp = (nodes.new(f"ShaderNode{k}") for k in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    half = nodes.new("ShaderNodeMapRange")
    half.inputs["From Min"].default_value = -1
    links.new(where.outputs["Generated"], split.inputs[0])
    links.new(split.outputs["Z"], half.inputs["Value"])
    links.new(half.outputs["Result"], ramp.inputs[0])
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0.49, (*ground, 1)
    stops[1].position, stops[1].color = 0.51, (*horizon, 1)
    stops.new(0.80).color = (*zenith, 1)
    links.new(ramp.outputs[0], background.inputs["Color"])


def load(name):
    path = aircraft / "objects" / f"{name}.obj"
    tex_name = None
    with open(path, encoding="latin-1") as fh:
        for line in fh:
            if line.split(None, 1)[0:1] == ["TEXTURE"]:
                tex_name = line.split(None, 1)[1].strip()
                break
            if line.startswith("POINT_COUNTS"):
                break
    pos, nrm, uv = obj8.read_obj8(path)
    flat = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1) < 1e-10
    pos, nrm, uv = pos[~flat], nrm[~flat], uv[~flat]
    # X-Plane (x right, y up, z aft) -> Blender (X right, Y forward, Z up); X-Plane winds triangles clockwise
    to_blender = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1)[:, ::-1].reshape(-1, 3)  # noqa: E731
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(to_blender(pos).tolist(), [], np.arange(len(pos) * 3).reshape(-1, 3).tolist())
    mesh.uv_layers.new(name="UV").data.foreach_set("uv", uv[:, ::-1].reshape(-1, 2).ravel())
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.normals_split_custom_set(to_blender(nrm).tolist())
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    if name == "glass_out":
        window_glass(mat, tex_name)
    else:
        found = texture(tex_name) if tex_name else None
        if found:
            tex = nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(str(found))
            links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.7
        if not name.startswith("cockpit"):
            links.new(roughness(mat, tex_name), bsdf.inputs["Roughness"])
    ob.data.materials.append(mat)
    return ob


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
objects = {n: load(n) for n in COMMON}

world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
background = world.node_tree.nodes["Background"]
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.angle = math.radians(3)
scene.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = True
    scene.cycles.device = "GPU"
except Exception:  # no GPU backend: CPU still works, only slower
    scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.view_settings.view_transform = "Standard"


def aim(eye, target, lens=50, ortho=None):
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens


def render(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def review(out):
    out.mkdir(parents=True, exist_ok=True)
    load("fuselage_gear")
    sky((0.30, 0.30, 0.29), (0.80, 0.86, 0.95), (0.28, 0.46, 0.80))
    background.inputs["Strength"].default_value = 0.75
    sun.data.energy = 2.6
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"  # fast previews
    mid = (0, -2.4, 0.1)
    views = {  # name: eye, target, lens, orthographic width, sun azimuth
        "left": ((-20, -2.6, 0.15), (0, -2.6, 0.15), 50, 8.9, -70),
        "right": ((20, -2.6, 0.15), (0, -2.6, 0.15), 50, 8.9, 70),
        "front_left": ((-8.0, 7.0, 1.2), (0, -1.6, 0.0), 45, None, -40),
        "front_right": ((8.0, 7.0, 1.2), (0, -1.6, 0.0), 45, None, 40),
        "rear_left": ((-7.5, -12.5, 2.0), mid, 45, None, -110),
        "nose": ((0.6, 6.5, 0.6), (0, 0, -0.2), 60, None, 20),
        "top": ((0, -2.4, 20), (0, -2.41, 0), 50, 12.5, 0),
        "belly": ((0, -2.4, -20), (0, -2.41, 0), 50, 12.5, 0),
        "cowl_left": ((-6, 0.0, 0.1), (0, 0.0, -0.05), 50, 2.9, -60),
        "cowl_right": ((6, 0.0, 0.1), (0, 0.0, -0.05), 50, 2.9, 60),
        "tail_left": ((-6, -5.2, 0.6), (0, -5.2, 0.6), 50, 3.8, -60),
        "tail_right": ((6, -5.2, 0.6), (0, -5.2, 0.6), 50, 3.8, 60),
        "windows": ((-4.6, 1.9, 1.0), (0, -1.0, 0.35), 50, None, -40),
        "lamp_left": ((-6.9, 0.1, 0.95), (-5.4, -0.95, 0.78), 60, None, -60),
        "lamp_right": ((6.9, 0.1, 0.95), (5.4, -0.95, 0.78), 60, None, 60),
        "landing_light": ((-2.9, 1.0, 0.75), (-2.7, -0.6, 0.70), 70, None, -20),
        "beacon": ((-1.1, -5.4, 1.75), (0, -6.2, 1.53), 90, None, -60),
        "tip_left": ((-9, -1.28, 0.79), (-5.4, -1.28, 0.79), 50, 1.3, -60),
        "tip_right": ((9, -1.28, 0.79), (5.4, -1.28, 0.79), 50, 1.3, 60),
        "wing_tip": ((7.6, -0.6, 1.0), (5.4, -1.3, 0.78), 50, None, 80),
    }
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else views
    for name in only:
        eye, target, lens, ortho, azimuth = views[name]
        sun.rotation_euler = (math.radians(50 if name != "belly" else 170), 0, math.radians(180 - azimuth))
        aim(eye, target, lens, ortho)
        render(out / f"{name}.png")


def read(path):
    img = bpy.data.images.load(str(path))
    w, h = img.size
    return np.array(img.pixels[:], np.float32).reshape(h, w, 4)[::-1]


def write_icon(picture, size, box_width, top, path):
    """Fit the picture on a transparent canvas, like the stock icons."""
    W, H = size
    h, w = picture.shape[:2]
    s = min(box_width / w, (H - top) / h)
    img = bpy.data.images.new("fit", w, h, alpha=True)
    img.pixels = picture[::-1].ravel().tolist()
    img.scale(max(1, int(w * s)), max(1, int(h * s)))
    sw, sh = img.size
    small = np.array(img.pixels[:], np.float32).reshape(sh, sw, 4)[::-1]
    canvas = np.zeros((H, W, 4), np.float32)
    x0 = (W - sw) // 2
    canvas[top: top + sh, x0: x0 + sw] = small[: H - top]
    icon = bpy.data.images.new("icon", W, H, alpha=True)
    icon.pixels = canvas[::-1].ravel().tolist()
    icon.filepath_raw, icon.file_format = str(path), "PNG"
    icon.save()
    print("wrote", path)


def icons():
    sky((0.36, 0.36, 0.36), (0.72, 0.78, 0.86), (0.36, 0.46, 0.64))
    background.inputs["Strength"].default_value = 0.45
    sun.data.energy = 3.6
    sun.rotation_euler = (math.radians(45), 0, math.radians(150))
    scene.cycles.samples = 40
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    tmp = Path(tempfile.mkdtemp())
    made = {}
    for acf, gear in VARIANTS.items():
        if not (aircraft / f"{acf}.acf").exists():
            continue
        if gear not in made:
            ob = load(gear)
            shown = [*objects.values(), ob]
            ground = min(v.co.z for v in ob.data.vertices)
            target = Vector((0, -2.0, -0.1))
            az, el, dist = math.radians(26), math.radians(17), 19.0  # azimuth from the nose, to the right
            aim(target + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * dist, target)
            render(tmp / "plane.png")
            for o in shown:  # mirrored about the ground for the reflection
                o.scale.z, o.location.z = -1, 2 * ground
            render(tmp / "mirror.png")
            for o in shown:
                o.scale.z, o.location.z = 1, 0
            bpy.data.objects.remove(ob)
            plane, mirror = read(tmp / "plane.png"), read(tmp / "mirror.png")
            bottom = np.where(plane[..., 3].max(1) > 0.01)[0][-1]
            h = plane.shape[0]
            mirror[..., 3] *= np.clip(1 - (np.arange(h) - bottom * 0.92) / (h * 0.30), 0, 1)[:, None] * 0.45
            a, b = plane[..., 3:], mirror[..., 3:]
            alpha = a + b * (1 - a)
            out = np.concatenate([(plane[..., :3] * a + mirror[..., :3] * b * (1 - a)) / np.maximum(alpha, 1e-6), alpha], -1)
            ys, xs = np.where(alpha[..., 0] > 0.01)
            made[gear] = out[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1]
            for img in list(bpy.data.images):
                if img.filepath and Path(img.filepath).parent == tmp:
                    bpy.data.images.remove(img)
        write_icon(made[gear], (800, 450), 680, 75, livery / f"{acf}_icon11.png")
        write_icon(made[gear], (174, 107), 150, 16, livery / f"{acf}_icon11_thumb.png")


if REVIEW:
    review(REVIEW)
else:
    icons()
