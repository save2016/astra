"""Static inspection plates. Selection and lighting are temporary, never saved to a blend."""

import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import material

ROOT = Path(__file__).resolve().parents[1]
# Lens in mm for perspective views, negative orthographic width in metres otherwise.
VIEWS = {
    "39_保和北仰视": ((-5, 92, 2.1), (0, 70, 5.35), 31),
    "40_保和北正投影": ((0, 74.37, 41), (0, 74.36, 0), -29.6),
    "41_九龙石斜光": ((1.41, 82.24, 5.23), (0, 81, 1.1), 39),
    "42_九龙石灰模": ((1.41, 82.24, 5.23), (0, 81, 1.1), 39),
    "43_保和北侧剖": ((21, 74, 4), (0, 74, 4), -30),
    "44_太和殿南御路": ((-8, -127, 13), (0, -107.7, 4), 35),
    "45_太和南上层": ((1.8, -105.3, 9.1), (0, -102.25, 6.76), 31),
    "46_中和殿南御路": ((-1.13, -29.69, 9.69), (0, -27.85, 8.23), 37),
    "47_中和殿北御路": ((1.16, -0.29, 9.82), (0, -2.06, 8.19), 37),
    "48_中和东接阶": ((38, -9, 18), (20, -20, 6), 32),
    "49_石栏外立面": ((21.56, -112.96, 3.73), (20.55, -109.78, 3.03), 26),
    "50_石栏内立面": ((19.7, -106.89, 3.85), (20.55, -109.78, 3.16), 31),
    "51_螭首出水口": ((20.79, -112.11, 2.86), (20, -110.52, 2.52), 39),
    "52_螭首纵剖": ((23, -110.1, 2.735), (20, -110.1, 2.735), -2.48),
    "53_三台转角": ((50, -115, 13), (38.7, -105.1, 5.34), 43),
    "66_太和月台陈设": ((28, -125, 25), (0, -97.2, 7.3), 21),
    "67_三台全景": ((145, -83, 120), (0, -14, 5), 25),
}
VIEWS.update(
    {
        "68_太和南正投影": ((0, -108.91, 45), (0, -108.9, 0), -32),
        "69_太和南灰模": VIEWS["45_太和南上层"],
        "70_中和南正投影": ((0, -27.92, 14), (0, -27.91, 8), -2.36),
        "71_中和南灰模": VIEWS["46_中和殿南御路"],
        "72_中和北灰模": VIEWS["47_中和殿北御路"],
        "73_石栏灰模": VIEWS["49_石栏外立面"],
        "74_太和南仰视": ((-1.35, -121, 1.2), (0, -107, 5), 29),
        "75_中和南低视": ((0, -30, 8.28), (0, -27.7, 8.36), 34),
        "76_中和北正投影": ((0, -2.08, 14), (0, -2.09, 8), -2.36),
        "77_中和北低视": ((0, 0, 8.28), (0, -2.3, 8.36), 34),
    }
)
DETAILS = {
    "鼎式香炉·东上2": ((2.63, -4.35, 2.1), (0, 0, 1.33), 34),
    "铜龟·东": ((2.71, -3.64, 2.64), (0, -0.1, 1.08), 38),
    "铜鹤·东": ((3.72, -4.55, 2.6), (0, -0.17, 1.71), 32),
    "铜缸·东1": ((2.84, -3.19, 2.84), (0, 0, 0.89), 33),
    "日晷·东": ((3.55, -4.15, 2.81), (0, 0, 1.24), 36),
    "嘉量·西": ((3.17, -5.18, 2.59), (0, 0, 1.47), 32),
}
for idx, (obj, spec) in enumerate(DETAILS.items()):
    for gray in range(2):
        VIEWS[
            str(54 + 2 * idx + gray) + "_" + obj.split("·")[0] + ("灰模" if gray else "实材")
        ] = spec


def cut(obj, origin):
    # Cut a private mesh at world X. Keep the negative half and color new sections.
    original = obj.data
    obj.data = original.copy()
    obj.data.materials.append(section_stone if obj.name.endswith("御路石") else cut_mat)
    mat_id = len(obj.data.materials) - 1
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    inv = obj.matrix_world.inverted()
    res = bmesh.ops.bisect_plane(
        bm,
        geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
        plane_co=inv @ Vector((origin, 0, 0)),
        plane_no=obj.matrix_world.to_3x3().transposed() @ Vector((1, 0, 0)),
        clear_outer=True,
        dist=0.00001,
    )
    rim = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
    for f in bmesh.ops.holes_fill(bm, edges=rim, sides=0)["faces"]:
        f.material_index = mat_id
        f.smooth = False
    if origin == 0:
        # Limit the side view to a 15 cm strip. Opposite stair parapets would
        # otherwise appear behind the section and conceal the surface profile.
        bmesh.ops.bisect_plane(
            bm,
            geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
            plane_co=inv @ Vector((-0.15, 0, 0)),
            plane_no=obj.matrix_world.to_3x3().transposed() @ Vector((1, 0, 0)),
            clear_inner=True,
            dist=0.00001,
        )
    bm.to_mesh(obj.data)
    bm.free()
    return original


s = bpy.context.scene
cam = s.camera
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.eevee.taa_render_samples = 5
s.view_settings.exposure = -0.80
world = s.world.node_tree
b = world.nodes["Background"]
for link in list(b.inputs[0].links):
    world.links.remove(link)
b.inputs[0].default_value = (0.55, 0.63, 0.74, 1)
b.inputs[1].default_value = 0.56
sun = s.objects["MorningSun"]
for obj in s.objects:
    if obj.type == "LIGHT":
        obj.hide_render = obj != sun
sun.data.energy = 6.5
sun.data.color = (1, 0.927, 0.825)
sun.data.angle = 0.061
cut_mat = material("剖切面·临时", (0.62, 0.21, 0.067), 0.64)
section_stone = material("陛石剖面·临时", (0.22, 0.59, 0.55), 0.66)
neutral = material("检查灰·临时", (0.43, 0.43, 0.43), 0.74)
# Identification by source collection. Wide views use the complete saved model.
objects = [
    (o, o.users_collection[0].name[:2])
    for o in s.objects
    if o.type in ("FONT", "MESH") and not o.hide_render
]
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
manifest = ROOT / "logs" / "第四批机位.json"
records = {}
if manifest.exists():
    for record in json.loads(manifest.read_text(encoding="utf-8")):
        if record["image"] in VIEWS:
            records[record["image"]] = record
for name, (eye, aim, lens) in sorted(VIEWS.items()):
    number = int(name[:2])
    if args and str(number) not in args:
        continue
    detail = 54 <= number <= 65
    gray = number in (42, 69, 71, 72, 73) or (detail and number % 2 == 1)
    modified = []
    obj_name = ""
    mode = "完整场景"
    if detail:
        obj_name = list(DETAILS)[(number - 54) // 2]
        matrix = s.objects[obj_name].matrix_world
        eye, aim = [tuple(matrix @ Vector(p)) for p in [eye, aim]]
        mode = "器物与原座单件"
    elif number == 52:
        mode = "穿过望柱中心的 X=20 m 纵剖"
    elif number == 43:
        mode = "X=0 中轴剖面，仅北御路与承台"
    elif number not in (39, 44, 48, 66, 67):
        mode = "石作局部，另区构件不参与照明"
    visible = []
    for o, collection in objects:
        if detail:
            show = o.name == obj_name
        elif number == 52:
            show = o.name in ("三台连座与转角栏板", "螭首_1_00_4_03", "望柱_1_00_4_03")
        elif number == 43:
            show = (
                o.name.startswith("保和殿北·")
                and "侧阶" not in o.name
                or o.name == "三台连座与转角栏板"
            )
        elif number in (39, 44, 48, 66, 67):
            show = True
        elif number in (40, 41, 42, 45, 46, 47, 68, 69, 70, 71, 72, 74, 75, 76, 77):
            section = "保和殿北"
            if number in (45, 68, 69, 74):
                section = "太和殿南"
            elif number in (46, 70, 71, 75):
                section = "中和殿南"
            elif number in (47, 72, 76, 77):
                section = "中和殿北"
            show = o.name.startswith(section) or o.name == "三台连座与转角栏板"
            if number == 40 and collection == "41" and o.location.y > 59:
                show = True
        else:
            show = o.name == "三台连座与转角栏板" or (
                collection == "41" and (o.location - Vector(aim)).length < 16
            )
        o.hide_render = not show
        if show:
            visible.append(o)
    if number in (52, 43):
        for obj in visible:
            modified.append((obj, cut(obj, 20 if number == 52 else 0)))
    mats = {}
    if gray:
        for obj in visible:
            if obj.data not in mats:
                mats[obj.data] = list(obj.data.materials)
                for i in range(len(obj.data.materials)):
                    obj.data.materials[i] = neutral
    cam.location = eye
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if lens < 0 else "PERSP"
    if lens < 0:
        cam.data.ortho_scale = -lens
    else:
        cam.data.lens = lens
    cam.data.clip_start = 0.012
    s.render.resolution_x, s.render.resolution_y = (688, 1232) if number == 40 else (1088, 704)
    direction = (
        (-0.77, -0.08, -0.42)
        if number in (40, 41, 42, 45, 46, 47, 68, 69, 70, 71, 72, 74, 75, 76, 77)
        else (-0.62, 0.64, -0.75)
    )
    if number in (39, 43, 50):
        direction = (-0.72, -0.55, -0.56)
    sun.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(ROOT / "preview" / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    records[name] = {
        "image": name,
        "scope": mode,
        "target": obj_name,
        "eye": eye,
        "aim": aim,
        "mm": lens if lens > 0 else None,
        "ortho_m": -lens if lens < 0 else None,
        "sun": direction,
        "neutral": gray,
    }
    for data, original in mats.items():
        for i, mat in enumerate(original):
            data.materials[i] = mat
    for obj, original in modified:
        obj.data = original
    manifest.write_text(
        json.dumps([records[key] for key in sorted(records)], ensure_ascii=False, indent=2)
        + "\n",
        encoding="utf-8",
    )
