"""Render fixed inspection views in memory; never save inspection overrides."""

import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
VIEWS = {
    "16_保和殿东山面": ((75, 40, 23), (0, 40, 19), 43),
    "17_保和殿重檐": ((51, -18, 37), (0, 40, 16), 37),
    "18_钦安殿盝顶": ((22, 373, 26), (0, 396, 9), 40),
    "19_钦安殿正面": ((0, 373.4, 5.8), (0, 396, 7.45), 20),
    "20_文华殿院落": ((284, -291, 167), (255, -210, 3), 26),
    "21_文华主敬穿廊": ((294, -209, 26), (255, -213, 8), 31),
    "22_文渊阁与方池": ((272, -193, 12), (258, -169, 5.9), 23),
    "23_养心殿前檐": ((-98, 172.5, 5.8), (-98, 205, 6.9), 20),
    "24_养心殿抱厦": ((-64, 177, 22), (-98, 203, 5.1), 32),
    "25_养心殿柱网": ((-98, 202.98, 58), (-98, 203, 0), 48),
    "26_传心殿院落": ((346, -333, 85), (330, -270, 1), 27),
    "27_保和殿檐角": ((45, 19, 22), (21, 30, 22), 54),
    "28_太和殿重檐庑殿": ((-48, -152, 29), (0, -75, 18), 34),
    "29_太和殿东正吻": ((21, -88.5, 34.6), (14.55, -75, 33.25), 72),
    "30_太和殿上檐十兽": ((36.65, -83.2, 25.57), (28.98, -90.43, 24.95), 75),
    "31_太和殿檐下": ((-14, -104, 13), (-10.9, -91.7, 17.5), 55),
    "32_和玺枋心": ((-6.15, -98.75, 17.1), (-5.45, -91.65, 17.13), 42),
    "33_中和殿南面": ((0, -47, 12.9), (0, -15, 16.5), 19),
    "34_中和殿东面": ((37, -15, 12.5), (0, -15, 15.9), 25),
    "35_中和殿北与西": ((-30, 17, 22), (0, -15, 14.9), 32),
    "36_中和殿槅扇": ((-3.14, -31.6, 11.4), (0, -24.25, 11.52), 26),
    "37_保和殿上檐九兽": ((30.6, 36.25, 24.14), (22.82, 28.18, 22.72), 79),
    "38_外朝三殿": ((155, -66, 97), (0, -18, 12), 29),
}
scene = bpy.context.scene
cam = scene.camera
scene.render.resolution_x = 1152
scene.render.resolution_y = 648
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.eevee.taa_render_samples = 5
cam.data.clip_start = 0.1
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
for name, (eye, aim, lens) in VIEWS.items():
    if args and name[:2] not in args:
        continue
    cam.location = eye
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.type = "PERSP"
    hidden = []
    originals = []
    if name.startswith("25"):
        # Diagram only. Isolate real load-bearing geometry and podium in plan.
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 45
        # Cut through real shafts rather than letting the column caps conceal the section.
        for key in ("养心殿·前殿主圆柱", "养心殿·前檐六方柱", "养心殿·偏西两间抱厦"):
            obj = scene.objects[key]
            originals.append((obj, obj.data))
            obj.data = obj.data.copy()
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            cut = bmesh.ops.bisect_plane(
                bm,
                geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                plane_co=(0, 0, 3.5),
                plane_no=(0, 0, 1),
                clear_outer=True,
            )
            rim = [
                e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary
            ]
            faces = bmesh.ops.holes_fill(bm, edges=rim, sides=0)["faces"]
            for f in faces:
                f.material_index = obj.data.materials.find(
                    "彩画·石青" if len(f.verts) == 4 else "朱漆·柱"
                )
            bm.to_mesh(obj.data)
            bm.free()
        for o in scene.objects:
            if (
                o.type in ("MESH", "FONT")
                and not o.hide_render
                and o.name
                not in {
                    "养心殿·前殿主圆柱",
                    "养心殿·前檐六方柱",
                    "养心殿·偏西两间抱厦",
                    "InnerCourt_marble",
                    "宫城地坪与金水河岸",
                }
            ):
                o.hide_render = True
                hidden.append(o)
    scene.render.filepath = str(ROOT / "preview" / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    for obj, data in originals:
        obj.data = data
    for o in hidden:
        o.hide_render = False
