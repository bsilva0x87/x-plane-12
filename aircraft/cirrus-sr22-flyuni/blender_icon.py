"""Render the aircraft-picker icons in the same style as the stock X-Plane icons.

Run headless after painting:
  blender -b --factory-startup --python blender_icon.py -- "<aircraft folder>" [--livery "<name>"] [--materials]

Front-right three-quarter view from slightly above, transparent background and a faded mirror
reflection under the aircraft, written to <acf>_icon11.png (800 x 450) and <acf>_icon11_thumb.png
(174 x 107), both RGBA like the stock icons. With --livery, the livery's textures are used and the
icons go into the livery folder, where X-Plane looks for them.

With --materials, the exterior takes metalness and gloss per texel from ext_NML.png (the livery's copy,
else the aircraft's) instead of one constant for the whole surface: blue is metalness and alpha is gloss
(roughness = 1 - alpha, at least 0.2). The normal map itself is not applied.
"""

import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obj8  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
aircraft = Path(argv[0])
acf = next(aircraft.glob("*.acf"))
LIVERY = argv[argv.index("--livery") + 1] if "--livery" in argv else None
MATERIALS = "--materials" in argv


def texture(obj_path, tex_name):
    """The livery's copy of a texture when --livery is given and has one, else the aircraft's own."""
    if not tex_name:
        return None
    if LIVERY:
        p = obj_path.parent.parent / "liveries" / LIVERY / "objects" / tex_name
        if p.exists():
            return p
    p = obj_path.parent / tex_name
    return p if p.exists() else None


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material_map(nt, bsdf, path):
    """Drive Metallic and Roughness from an X-Plane NORMAL_METALNESS map (blue metalness, alpha gloss)."""
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path))
    node.image.colorspace_settings.name = "Non-Color"
    node.image.alpha_mode = "CHANNEL_PACKED"  # alpha is data: keep it from premultiplying blue
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(node.outputs["Color"], split.inputs["Color"])
    nt.links.new(split.outputs["Blue"], bsdf.inputs["Metallic"])
    rough = nt.nodes.new("ShaderNodeMath")
    rough.operation = "SUBTRACT"
    rough.inputs[0].default_value = 1.0
    nt.links.new(node.outputs["Alpha"], rough.inputs[1])
    floor = nt.nodes.new("ShaderNodeMath")
    floor.operation = "MAXIMUM"
    floor.inputs[1].default_value = 0.2
    nt.links.new(rough.outputs["Value"], floor.inputs[0])
    nt.links.new(floor.outputs["Value"], bsdf.inputs["Roughness"])


def load(obj_path, metallic, roughness, materials=False):
    tex_name = None
    with open(obj_path, encoding="latin-1") as fh:
        for line in fh:
            if line.split(None, 1)[0:1] == ["TEXTURE"]:
                tex_name = line.split(None, 1)[1].strip()
                break
            if line.startswith("POINT_COUNTS"):
                break
    pos, _, uv = obj8.read_obj8(obj_path)
    verts = np.stack([pos[..., 0], -pos[..., 2], pos[..., 1]], -1).reshape(-1, 3)
    mesh = bpy.data.meshes.new(obj_path.stem)
    mesh.from_pydata(verts.tolist(), [], np.arange(len(verts)).reshape(-1, 3).tolist())
    mesh.update()
    mesh.uv_layers.new(name="UV").data.foreach_set("uv", uv.reshape(-1, 2).ravel())
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    ob = bpy.data.objects.new(obj_path.stem, mesh)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(obj_path.stem)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    tex_path = texture(obj_path, tex_name)
    if tex_path:
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(tex_path))
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if materials:
        nml = texture(obj_path, "ext_NML.png")
        if not nml:
            sys.exit(f"--materials: ext_NML.png not found for {obj_path.name}")
        material_map(mat.node_tree, bsdf, nml)
    ob.data.materials.append(mat)
    return ob


parts = [load(aircraft / "objects" / "SR22_exterior.obj", 0.55, 0.38, MATERIALS)]
for name in ("SR22_int1.obj", "SR22_int2.obj"):
    if (aircraft / "objects" / name).exists():
        parts.append(load(aircraft / "objects" / name, 0.0, 0.6))
ground = min(v.co.z for v in parts[0].data.vertices)

world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.45, 0.5, 0.58, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.30
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 4.5
sun.data.angle = math.radians(3)  # soft-edged shadows
sun.rotation_euler = (math.radians(45), 0, math.radians(150))  # high, from the camera side
scene.collection.objects.link(sun)

# Cycles gives the contact shadows and ambient occlusion the stock icons have.
scene.render.engine = "CYCLES"
scene.cycles.samples = 96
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
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 50
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, -0.6, 1.1))
az, el, dist = math.radians(26), math.radians(17), 17.0  # azimuth measured from the nose, to the right
cam.location = target + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * dist
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

tmp = Path(tempfile.mkdtemp())


def render(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


render(tmp / "plane.png")
for ob in parts:  # mirror about the ground for the reflection pass
    ob.scale.z = -1
    ob.location.z = 2 * ground
render(tmp / "mirror.png")


def load_rgba(path):
    img = bpy.data.images.load(str(path))
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    return a


plane, mirror = load_rgba(tmp / "plane.png"), load_rgba(tmp / "mirror.png")
h, w = plane.shape[:2]
rows = np.where(plane[..., 3].max(1) > 0.01)[0]
top, bottom = rows[0], rows[-1]
fade = np.clip(1 - (np.arange(h) - bottom * 0.92) / (h * 0.30), 0, 1)[:, None] * 0.45
mirror[..., 3] *= fade
out = mirror.copy()  # premultiplied-free "over": plane over faded mirror
a_p = plane[..., 3:4]
a_m = mirror[..., 3:4]
a_o = a_p + a_m * (1 - a_p)
out[..., :3] = (plane[..., :3] * a_p + mirror[..., :3] * a_m * (1 - a_p)) / np.maximum(a_o, 1e-6)
out[..., 3:4] = a_o

# crop to content, fit like the stock icons (about 680 px wide, top margin 75 px on 800 x 450)
ys, xs = np.where(out[..., 3] > 0.01)
out = out[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1]


def write(size, box_w, top_margin, name):
    W, H = size
    ch, cw = out.shape[:2]
    s = min(box_w / cw, (H - top_margin) / ch)
    img = bpy.data.images.new("tmp", cw, ch, alpha=True)
    img.pixels = out[::-1].ravel().tolist()
    img.scale(max(1, int(cw * s)), max(1, int(ch * s)))
    sw, sh = img.size
    small = np.array(img.pixels[:], dtype=np.float32).reshape(sh, sw, 4)[::-1]
    canvas = np.zeros((H, W, 4), np.float32)
    x0 = (W - sw) // 2
    y0 = top_margin
    canvas[y0: y0 + sh, x0: x0 + sw] = small[: H - y0]
    res = bpy.data.images.new(name, W, H, alpha=True)
    res.pixels = canvas[::-1].ravel().tolist()
    folder = aircraft / "liveries" / LIVERY if LIVERY else aircraft  # stock liveries carry their own icons
    res.filepath_raw = str(folder / (acf.stem + name))
    res.file_format = "PNG"
    res.save()
    print("wrote", res.filepath_raw)


write((800, 450), 680, 75, "_icon11.png")
write((174, 107), 150, 16, "_icon11_thumb.png")
