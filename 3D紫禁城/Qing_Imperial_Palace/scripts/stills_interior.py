"""Fifth batch static inspection views. No temporary settings saved to either blend."""

import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import material

ROOT = Path(__file__).resolve().parents[1]
views = {}


def view(number, title, eye, target, lens, scope="内景", gray=False, assist=True):
    views[number] = (title, eye, target, lens, scope, gray, assist)


view(78, "南门望内", (-0.68, -90.65, 10.95), (0, -74.5, 12.18), 27, "全场")
for first, title, eye, target, lens in [
    (79, "原机位", (0, -87, 11.2), (0, -75, 12.4), 22),
    (81, "偏轴", (-4.44, -84.24, 11.63), (0, -74.4, 12.59), 32),
]:
    for j in range(2):
        view(first + j, title + ("辅光" if j else "窗光"), eye, target, lens, assist=bool(j))
view(83, "柱网俯视", (0, -75.001, 58), (0, -75, 0), -68, "平面")
view(84, "中轴纵剖", (56, -75, 20.4), (0, -75, 20.4), -51, "纵剖")
view(85, "御座横剖", (0, -124, 14.99), (0, -74.28, 14.99), -68, "横剖")
view(86, "门槛剖面", (7, -89.31, 8.74), (0, -89.31, 8.74), -8.7, "门槛")
view(87, "地平接地", (4.974, -82.175, 9.165), (0, -78.1, 9.796), 31)
for n, title, eye, aim, lens, scope in [
    (88, "宝座正面", (0, -77.384, 11.967), (0, -74.28, 11.36), 28, "御座"),
    (90, "宝座侧面", (2.82, -76.24, 12.217), (0, -74.43, 11.35), 29, "御座"),
    (92, "宝座背面", (-1.96, -71.238, 12.03), (0, -74.23, 11.47), 34, "御座"),
    (94, "七扇围屏", (1.062, -81.125, 12.941), (0, -73.08, 12.53), 39, "围屏"),
    (96, "盘龙金柱", (1.58, -81.535, 17.95), (4.226, -80.37, 17.771), 35, "内景"),
    (98, "蟠龙藻井", (0, -75.001, 13.837), (0, -75, 22), 20, "内景"),
    (100, "礼器与御座", (-2.21, -80.616, 12.464), (0, -74.65, 11.913), 32, "内景"),
]:
    for j in range(2):
        view(n + j, title + ("灰模" if j else "实材"), eye, aim, lens, scope, bool(j))
view(102, "殿顶与月台", (26, -133, 22), (0, -75, 16.6), 26, "全场")
view(103, "门内仰视", (0, -84, 10.67), (0, -74, 15.72), 18)
view(104, "围屏背面", (1.177, -66.227, 12.661), (0, -73, 12.49), 32, "围屏")
view(105, "右侧柱列", (5.555, -83.6, 11.04), (0.02, -74.33, 12.311), 29)

s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE_NEXT"
s.eevee.taa_render_samples = 3
s.eevee.shadow_resolution_scale = 0.34
s.render.resolution_x = 1088
s.render.resolution_y = 704
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.view_settings.exposure = -0.53
bg = s.world.node_tree.nodes["Background"]
for l in list(bg.inputs[0].links):
    s.world.node_tree.links.remove(l)
bg.inputs[0].default_value = (0.56, 0.697, 0.895, 1)
bg.inputs[1].default_value = 0.37
sun = s.objects["MorningSun"]
sun.data.energy = 7
sun.data.angle = 0.026
sun.data.color = (1, 0.887, 0.708)
direction = (-0.32, 0.98, -0.526)
sun.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
lights = [o for o in s.objects if o.type == "LIGHT"]
for light in lights:
    if light.name.startswith("V10_Light_THD"):
        light.data.use_shadow = False
cam = s.camera
original = s.objects["Cam_08_Interior_Taihedian"]
original_matrix = original.matrix_world.copy()
old_lens = original.data.lens
graymat = material("檢查灰", (0.415, 0.415, 0.415), 0.713)
amber = material("截面赭", (0.81, 0.231, 0.056), 0.65)
section_mats = {
    "太和南门槛": material("门槛截面", (0.66, 0.045, 0.009), 0.62),
    "金砖地坪": material("地砖截面", (0.027, 0.24, 0.31), 0.62),
    "太和南门外接阶": material("接阶截面", (0.81, 0.619, 0.382), 0.68),
    "OuterCourt_marble": material("台明截面", (0.406, 0.276, 0.127), 0.68),
}
objects = [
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
    obj.data.materials.append(section_mats.get(obj.name, amber) if n == 86 else amber)
    for f in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
        f.material_index = len(obj.data.materials) - 1
    bm.to_mesh(obj.data)
    bm.free()
    return old


args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
path = ROOT / "logs/第五批机位.json"
records = json.loads(path.read_text()) if path.exists() else {}
for n, (title, eye, aim, lens, scope, gray, assist) in views.items():
    if args and str(n) not in args:
        continue
    snap = n in (79, 80)
    if snap:
        cam.matrix_world = original_matrix
        lens = old_lens
    else:
        cam.location = eye
        cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "PERSP" if lens > 0 else "ORTHO"
    if lens > 0:
        cam.data.lens = lens
    else:
        cam.data.ortho_scale = -lens
    cam.data.clip_start = 0.024
    cam.data.clip_end = 1800
    for o in lights:
        o.hide_render = not (o == sun or (assist and o.name.startswith("V10_Light_THD")))
    mats = {}
    originals = {}
    clipping = {83: (2, 14.82, 1), 84: (0, 0, 1), 85: (1, -74.28, -1), 86: (0, 0, 1)}.get(n)
    for o, c in objects:
        name = o.name
        hall = c in ("50", "51", "52", "53", "54")
        shell = c == "30" or name == "OuterCourt_marble" or name == "三台连座与转角栏板"
        if scope == "内景":
            shell = name in ("太和殿·下檐瓦面", "太和殿·檐间围护与侧柱", "OuterCourt_marble")
        show = hall or shell
        if scope == "全场":
            show = True
        if scope == "御座":
            show = name.startswith("御座") or name == "地平·须弥台"
        if scope == "围屏":
            show = c == "52" or name == "地平·须弥台"
        if scope == "平面":
            show = (
                hall and c != "54" and not name.startswith(("太和殿·", "门窗下枋"))
            ) or name in ("OuterCourt_marble", "太和殿·檐间围护与侧柱")
        if scope == "门槛":
            show = name in (
                "OuterCourt_marble",
                "三台连座与转角栏板",
                "金砖地坪",
                "太和南门槛",
                "太和南门外接阶",
            )
        if clipping and show:
            axis, at, sign = clipping
            vals = [((o.matrix_world @ Vector(v))[axis] - at) * sign for v in o.bound_box]
            if min(vals) > 0.0001:
                show = False
            elif max(vals) > 0.0001 and o.type == "MESH":
                originals[o] = section(o, axis, at, sign)
        o.hide_render = not show
        if show and gray and o.data not in mats:
            mats[o.data] = list(o.data.materials)
            for k in range(len(o.data.materials)):
                o.data.materials[k] = graymat
    image = f"{n:02}_{title}"
    s.render.filepath = str(ROOT / "preview" / (image + ".png"))
    bpy.ops.render.render(write_still=True)
    records[str(n)] = {
        "image": image,
        "scope": scope,
        "cut": clipping,
        "eye": list(cam.location),
        "aim": aim,
        "rotation": list(cam.rotation_euler),
        "lens_mm": lens if lens > 0 else None,
        "ortho_m": -lens if lens < 0 else None,
        "gray": gray,
        "sun": direction,
        "exposure": s.view_settings.exposure,
        "lights": {o.name: o.data.energy for o in lights if not o.hide_render},
    }
    for data, old in mats.items():
        for i, mat in enumerate(old):
            data.materials[i] = mat
    for o, old in originals.items():
        temp = o.data
        o.data = old
        bpy.data.meshes.remove(temp)
    if path.exists():
        previous = json.loads(path.read_text())
        previous[str(n)] = records[str(n)]
        records = previous
    path.write_text(
        json.dumps(
            dict(sorted(records.items(), key=lambda item: int(item[0]))),
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )
