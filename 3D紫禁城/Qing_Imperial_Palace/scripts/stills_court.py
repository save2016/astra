"""Render selected batches in memory. Launch one Blender process per batch with -- N [ids]."""

import importlib
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from geometry import material

argv = sys.argv[sys.argv.index("--") + 1 :]
batch = int(argv[0])
v = importlib.import_module("views" + str(batch))
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE_NEXT"
s.eevee.taa_render_samples = 3
s.eevee.shadow_resolution_scale = 0.23
s.render.resolution_x = 960
s.render.resolution_y = 612
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.view_settings.exposure = -0.48
bg = s.world.node_tree.nodes["Background"]
for link in list(bg.inputs[0].links):
    s.world.node_tree.links.remove(link)
bg.inputs[0].default_value = (0.604, 0.725, 0.874, 1)
bg.inputs[1].default_value = 0.425
sun = s.objects["MorningSun"]
sun.data.energy = 6
sun.data.angle = 0.021
sun.data.color = (1, 0.875, 0.698)
direction = (-0.41, 1, -0.59)
sun.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
# Only survey lights, never written to the asset. Native sky/sun isolated in 窗光.
for j, (x, y, z, energy, width) in enumerate(getattr(v, "FILL", ())):
    key = f"V10_Light_{v.LIGHT}_检查{j}"
    lamp = bpy.data.lights.new(key, "AREA")
    lamp.energy = energy
    lamp.size = width
    lamp.color = (1, 0.843, 0.686)
    obj = bpy.data.objects.new(key, lamp)
    s.collection.objects.link(obj)
    obj.location = x, y, z
lights = [o for o in s.objects if o.type == "LIGHT"]
for light in lights:
    if light != sun:
        light.data.use_shadow = "检查" in light.name
cam = s.camera
orig = s.objects[v.CAM]
matrix, lens = orig.matrix_world.copy(), orig.data.lens
gray = material("临时灰", (0.41, 0.41, 0.41), 0.72)
amber = material("截面", (0.724, 0.194, 0.047), 0.64)
objs = [
    (o, o.users_collection[0].name[:2])
    for o in s.objects
    if o.type in ("MESH", "FONT") and not o.hide_render
]


def section(obj, axis, at, sgn):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    p = Vector((0, 0, 0))
    p[axis] = at
    normal = Vector((0, 0, 0))
    normal[axis] = sgn
    T = obj.matrix_world
    cut = bmesh.ops.bisect_plane(
        bm,
        geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
        plane_co=T.inverted() @ p,
        plane_no=T.to_3x3().transposed() @ normal,
        clear_outer=True,
        dist=0.00001,
    )
    edges = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
    old = obj.data
    obj.data = old.copy()
    obj.data.materials.append(amber)
    for f in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
        f.material_index = len(obj.data.materials) - 1
    bm.to_mesh(obj.data)
    bm.free()
    return old


def visible(name, c, scope):
    if scope == "区域":
        return name.startswith(
            ("InnerCourt_", "Plaque_乾", "Plaque_交", "Plaque_坤", "V10_Interior_Qianqing")
        ) or c in ("13", "60", "61")
    if scope == "门槛":
        return name in ("乾清·前后接阶与槛", "乾清·金砖", "InnerCourt_marble")
    if scope == "座具":
        return name in ("乾清·御座", "乾清·足踏", "乾清·地平")
    if batch == 6:
        if scope in ("纵剖", "横剖"):
            return c.startswith("6") or name.startswith(
                (
                    "InnerCourt_marble",
                    "InnerCourt_yellow",
                    "InnerCourt_red_wall",
                    "InnerCourt_caihua",
                    "InnerCourt_gold",
                )
            )
        if scope == "柱网":
            return c.startswith("6") or name == "InnerCourt_marble"
        return c.startswith("6") or name in v.FONT or name == "InnerCourt_marble"
    return v.visible(name, c, scope)


path = ROOT / "logs" / ("机位" + str(batch) + ".json")
for n, (title, eye, aim, opt, scope) in enumerate(v.VIEWS, v.FIRST):
    if len(argv) > 1 and str(n) not in argv[1:]:
        continue
    if eye is None:
        cam.matrix_world = matrix
        opt = lens
    else:
        cam.location = eye
        cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "PERSP" if opt > 0 else "ORTHO"
    if opt > 0:
        cam.data.lens = opt
    else:
        cam.data.ortho_scale = -opt
    cam.data.clip_start = 0.025
    cam.data.clip_end = 1500
    for light in lights:
        light.hide_render = not (
            light == sun
            or (
                "窗光" not in title
                and light.name.startswith("V10_Light_" + v.LIGHT + "_")
                and (not hasattr(v, "FILL_VIEWS") or n in v.FILL_VIEWS)
            )
        )
    x, y, z = v.CENTRE
    clipping = {"柱网": (2, z, 1), "纵剖": (0, x, 1), "横剖": (1, y, -1), "门槛": (0, x, 1)}.get(
        scope
    )
    mats = {}
    cuts = {}
    for o, c in objs:
        show = visible(o.name, c, scope)
        if clipping and show and o.type == "MESH":
            axis, at, sign = clipping
            vals = [((o.matrix_world @ Vector(p))[axis] - at) * sign for p in o.bound_box]
            if min(vals) > 0.0001:
                show = False
            elif max(vals) > 0.0001:
                cuts[o] = section(o, axis, at, sign)
        if o.hide_render == show:
            o.hide_render = not show
        if show and "灰模" in title and o.data not in mats:
            mats[o.data] = list(o.data.materials)
            for k in range(len(o.data.materials)):
                o.data.materials[k] = gray
    image = f"{n}_{title}"
    s.render.filepath = str(ROOT / "preview" / (image + ".png"))
    bpy.ops.render.render(write_still=True)
    shots = json.loads(path.read_text()) if path.exists() else {}
    shots[str(n)] = {
        "image": image,
        "scope": scope,
        "cut": clipping,
        "eye": list(cam.location),
        "angles": list(cam.rotation_euler),
        "optics": opt,
        "exposure": s.view_settings.exposure,
        "sun": direction,
        "lights": {l.name: l.data.energy for l in lights if not l.hide_render},
    }
    path.write_text(json.dumps(shots, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    for data, original in mats.items():
        for i, m in enumerate(original):
            data.materials[i] = m
    for obj, old in cuts.items():
        tmp = obj.data
        obj.data = old
        bpy.data.meshes.remove(tmp)
