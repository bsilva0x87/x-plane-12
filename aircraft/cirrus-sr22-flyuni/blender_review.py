"""Render the painted SR22 in Blender to review the livery on the 3D model.

Run headless:
  blender -b --factory-startup --python blender_review.py -- "<aircraft folder>" <output folder> [--livery "<name>"]
      [--materials] [--only name1,name2] [--exterior-only]

It imports `objects/SR22_exterior.obj` through `obj8.py` (parked pose), applies `objects/ext.png` with a
satin metallic material and renders a set of views with a sun and a sky: both sides, both front
three-quarters, the rear three-quarter, the top (orthographic) and close-ups of both sides of the cowling,
the cabin, the aft fuselage and the fin. --only renders just the named views.

With --materials, the exterior takes metalness and gloss per texel from ext_NML.png (the livery's copy,
else the aircraft's) instead of one constant for the whole surface: blue is metalness and alpha is gloss
(roughness = 1 - alpha, at least 0.2). The normal map itself is not applied.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obj8  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
aircraft, out = Path(argv[0]), Path(argv[1])
out.mkdir(parents=True, exist_ok=True)
LIVERY = argv[argv.index("--livery") + 1] if "--livery" in argv else None
MATERIALS = "--materials" in argv
ONLY = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None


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

# ---- meshes: X-Plane (x right, y up, z aft) -> Blender (X right, Y forward, Z up)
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
            if line.startswith("TEXTURE\t") or line.startswith("TEXTURE "):
                tex_name = line.split(None, 1)[1].strip()
                break
            if line.startswith("POINT_COUNTS"):
                break
    pos, nrm, uv = obj8.read_obj8(obj_path)
    if not len(pos):
        return
    verts = np.stack([pos[..., 0], -pos[..., 2], pos[..., 1]], -1).reshape(-1, 3)
    faces = np.arange(len(verts)).reshape(-1, 3)
    mesh = bpy.data.meshes.new(obj_path.stem)
    mesh.from_pydata(verts.tolist(), [], faces.tolist())
    mesh.update()
    uvl = mesh.uv_layers.new(name="UV")
    uvl.data.foreach_set("uv", uv.reshape(-1, 2).ravel())
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    ob = bpy.data.objects.new(obj_path.stem, mesh)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(obj_path.stem)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex_path = texture(obj_path, tex_name)
    if tex_path:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(tex_path))
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if materials:
        nml = texture(obj_path, "ext_NML.png")
        if not nml:
            sys.exit(f"--materials: ext_NML.png not found for {obj_path.name}")
        material_map(nt, bsdf, nml)
    ob.data.materials.append(mat)


load(aircraft / "objects" / "SR22_exterior.obj", 0.55, 0.38, MATERIALS)
if "--exterior-only" not in argv:
    # interior objects hide the inner faces of the doors, as in the simulator
    for name in ("SR22_int1.obj", "SR22_int2.obj"):
        if (aircraft / "objects" / name).exists():
            load(aircraft / "objects" / name, 0.0, 0.6)

# ---- light and world
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.68, 0.85, 1)
bg.inputs["Strength"].default_value = 0.9
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(30))
scene.collection.objects.link(sun)

scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in {e.identifier for e in
                                                             bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} \
    else "BLENDER_EEVEE_NEXT"
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.view_settings.view_transform = "Standard"

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam


def shoot(name, eye, target, lens=50, ortho=None):
    if ONLY is not None and name not in ONLY:
        return
    cam.location = Vector(eye)
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)


# Blender coordinates: nose toward +Y; cowling Y = 0.8 to 2.6, Z = 0.6 to 1.7;
# cabin around Y = 0, Z = 1.7; fin around Y = -4.2.
C = (0, 0.3, 1.3)
shoot("left", (-20, -1.0, 1.4), (0, -1.0, 1.3), ortho=10.5)
shoot("right", (20, -1.0, 1.4), (0, -1.0, 1.3), ortho=10.5)
shoot("front_left_34", (-7, 6.5, 2.6), C, lens=40)
shoot("front_right_34", (7, 6.5, 2.6), C, lens=40)
shoot("rear_right_34", (7, -8, 2.4), (0, -1, 1.3), lens=40)
shoot("cabin_left", (-5, 0.3, 1.6), (0, 0.3, 1.5), lens=55)
shoot("cabin_right", (5, 0.3, 1.6), (0, 0.3, 1.5), lens=55)
shoot("aft_left", (-4.5, -3.2, 1.6), (0, -3.4, 1.4), lens=55)
shoot("aft_right", (4.5, -3.2, 1.6), (0, -3.4, 1.4), lens=55)
shoot("fin_left", (-4.0, -4.3, 1.9), (0, -4.3, 1.8), lens=55)
shoot("fin_right", (4.0, -4.3, 1.9), (0, -4.3, 1.8), lens=55)
shoot("nose_left", (-4.0, 1.7, 1.45), (0, 1.7, 1.15), lens=70)
shoot("nose_right", (4.0, 1.7, 1.45), (0, 1.7, 1.15), lens=70)

# top view, nose up: framed on the exterior's bounding box so the whole aircraft fits
ext = np.array([v.co for v in bpy.data.objects["SR22_exterior"].data.vertices])
lo, hi = ext.min(0), ext.max(0)
mid = (lo + hi) / 2
aspect = scene.render.resolution_x / scene.render.resolution_y
shoot("top", (mid[0], mid[1], hi[2] + 10), (mid[0], mid[1], 0),
      ortho=1.05 * max(hi[0] - lo[0], (hi[1] - lo[1]) * aspect))
