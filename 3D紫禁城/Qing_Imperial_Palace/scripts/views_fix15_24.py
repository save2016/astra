"""Phase A (fix 15-24) weak-still re-shoots & verification stills (345-356, 960x612, EEVEE Next)."""

import csv
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PALACE = ROOT / "blender/宫城_结构校核.blend"
PREVIEW = ROOT / "preview"

bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE_NEXT"
s.eevee.taa_render_samples = 4
s.eevee.shadow_resolution_scale = 0.25
s.render.resolution_x = 960
s.render.resolution_y = 612
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.view_settings.exposure = -0.35

bg = s.world.node_tree.nodes["Background"]
for link in list(bg.inputs[0].links):
    s.world.node_tree.links.remove(link)
bg.inputs[0].default_value = (0.604, 0.725, 0.874, 1.0)
bg.inputs[1].default_value = 0.50

sun = s.objects.get("MorningSun")
if sun:
    sun.data.energy = 6.0
    sun.data.angle = 0.021
    sun.data.color = (1.0, 0.875, 0.698)
    sun.rotation_euler = Vector((-0.41, 1.0, -0.59)).to_track_quat("-Z", "Y").to_euler()

# Neutral gray override material for gray-model pairs
gray_mat = bpy.data.materials.new("PhaseA_Gray")
gray_mat.use_nodes = True
bsdf = gray_mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.58, 0.58, 0.58, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.75

cam_data = bpy.data.cameras.new("PhaseA_Cam")
cam_obj = bpy.data.objects.new("PhaseA_Cam", cam_data)
s.collection.objects.link(cam_obj)
s.camera = cam_obj
cam_data.clip_start = 0.1
cam_data.clip_end = 5000.0

# Fill lights for close-up inspection (survey only, never saved to asset)
fill_specs = [
    ("Fill_CornerSW", (-360.0, -496.0, 18.0), 12000, 10.0),
    ("Fill_CulvertE", (398.0, -8.0, 5.0), 6000, 6.0),
    ("Fill_Jiaotai", (0.0, 246.0, 6.5), 5000, 6.0),
    ("Fill_Changyin", (344.0, 306.0, 15.0), 6000, 8.0),
]
fill_objs = []
for name, loc, energy, size in fill_specs:
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = (1.0, 0.90, 0.78)
    lo = bpy.data.objects.new(name, ld)
    s.collection.objects.link(lo)
    lo.location = loc
    fill_objs.append(lo)

SHOTS = [
    (345, "西南角楼三重檐斗栱清晰近景", (-354.0, -502.0, 18.5), (-376.5, -480.0, 19.5), 38.0, False),
    (346, "西南角楼三重檐斗栱清晰灰模", (-354.0, -502.0, 18.5), (-376.5, -480.0, 19.5), 38.0, True),
    (347, "筒子河东涵洞闸口与栅条清晰近景", (404.0, -12.0, 4.8), (386.0, 0.0, 0.2), 45.0, False),
    (348, "筒子河东涵洞闸口与栅条清晰灰模", (404.0, -12.0, 4.8), (386.0, 0.0, 0.2), 45.0, True),
    (349, "太和殿正脊东正吻全环境近景", (22.0, -96.0, 34.5), (12.0, -75.0, 32.8), 42.0, False),
    (350, "交泰殿二十五宝盝正视图", (0.0, 244.5, 5.0), (0.0, 252.0, 4.3), 26.0, False),
    (351, "御花园千秋亭与万春亭无遮挡近景", (0.0, 362.0, 14.0), (0.0, 386.0, 5.5), 26.0, False),
    (352, "御花园千秋亭与万春亭无遮挡灰模", (0.0, 362.0, 14.0), (0.0, 386.0, 5.5), 26.0, True),
    (353, "畅音阁三层戏台顶层天井绞盘清晰近景", (326.0, 318.0, 13.5), (344.0, 291.5, 11.5), 24.0, False),
    (354, "畅音阁三层戏台顶层天井绞盘清晰灰模", (326.0, 318.0, 13.5), (344.0, 291.5, 11.5), 24.0, True),
    (355, "坤宁宫正脊细部整改后外露近景", (16.0, 278.0, 25.5), (0.0, 296.0, 21.9), 40.0, False),
    (356, "乾隆花园符望阁唯一外露宝顶总装近景", (226.0, 396.0, 18.5), (246.0, 417.0, 15.5), 34.0, False),
]

manifest = {}
bright_rows = []
for idx, title, eye, aim, lens, is_gray in SHOTS:
    cam_obj.location = Vector(eye)
    cam_obj.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens
    s.view_layers[0].material_override = gray_mat if is_gray else None
    fname = f"{idx}_{title}"
    out_path = PREVIEW / f"{fname}.png"
    s.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

    # Measure mean brightness via bpy.data.images
    img = bpy.data.images.load(str(out_path), check_existing=False)
    px = list(img.pixels)
    n = len(px) // 4
    luma = sum(0.2126 * px[i*4] + 0.7152 * px[i*4+1] + 0.0722 * px[i*4+2] for i in range(0, n, 16)) / max(1, (n + 15) // 16)
    bpy.data.images.remove(img)
    bright_rows.append([str(idx), fname, round(luma, 4)])
    manifest[str(idx)] = {
        "image": fname,
        "scope": "全环境总装",
        "eye": list(eye),
        "aim": list(aim),
        "optics": f"{lens}mm",
        "gray": is_gray,
        "exposure": -0.35,
    }
    print(f"Rendered {fname}.png (luma={luma:.4f})", flush=True)

(ROOT / "logs/机位_整改15至24.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
with (ROOT / "logs/亮度_整改15至24.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["图号", "文件名", "平均亮度"])
    w.writerows(bright_rows)
print("Phase A stills 345-356 complete.")
