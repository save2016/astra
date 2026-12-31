"""Render Batch Y9 verification stills Y027–Y031 (960x612) using BLENDER_EEVEE_NEXT + PIL 1203 overlay."""

import json
import re
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
PREV = ROOT / "preview"
PREV.mkdir(parents=True, exist_ok=True)


def render_1203_overlay():
    img = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGB")
    reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
    src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
    pat = re.compile(r'\("(YMY_Water_1203_[^"]+)",\s*tr\(\[([^\]]+)\]\)', re.S)

    ov = img.copy()
    draw = ImageDraw.Draw(ov, "RGBA")
    for m in pat.finditer(src):
        pts = [(int(a), int(b)) for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m.group(2))]
        draw.polygon(pts, fill=(0, 195, 255, 115), outline=(255, 255, 0, 240))
    for p in reg["gcps"]:
        u, v = p["px"]
        draw.ellipse([u - 5, v - 5, u + 5, v + 5], fill=(0, 220, 0, 230), outline=(0, 0, 0, 255))
    for p in reg["checks"]:
        u, v = p["px"]
        draw.rectangle([u - 5, v - 5, u + 5, v + 5], fill=(255, 220, 0, 230), outline=(0, 0, 0, 255))

    # Fit cleanly on 960x612 canvas
    canvas = Image.new("RGB", (960, 612), (24, 26, 30))
    scale = min(960 / ov.width, 612 / ov.height)
    nw, nh = int(round(ov.width * scale)), int(round(ov.height * scale))
    resized = ov.resize((nw, nh), Image.LANCZOS)
    canvas.paste(resized, ((960 - nw) // 2, (612 - nh) // 2))
    out = PREV / "Y028_样1203号水色掩膜矢量化叠合图.png"
    canvas.save(out)
    print(f"RENDERED {out.name}")


def main():
    render_1203_overlay()

    bpy.ops.wm.open_mainfile(filepath=str(ENTRY), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE_NEXT"
    s.eevee.taa_render_samples = 4
    s.eevee.shadow_resolution_scale = 0.35
    s.render.resolution_x = 960
    s.render.resolution_y = 612
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.exposure = -0.20

    cam_data = bpy.data.cameras.new("Y9_Cam")
    cam_data.clip_start = 5.0
    cam_data.clip_end = 8000.0
    cam_obj = bpy.data.objects.new("Y9_Cam", cam_data)
    s.collection.objects.link(cam_obj)
    s.camera = cam_obj

    shots = [
        ("Y027_圆明三园Y9鸟瞰总览.png",             (-150.0, -1780.0, 1340.0), (-60.0, 100.0, 0.0),   26.0),
        ("Y029_大宫门牌坊与扇面御河石桥近景.png",   (-505.0,  -695.0,   42.0), (-567.0, -575.0, 3.0), 32.0),
        ("Y030_长春园7恢复景区与含经堂近景.png",    ( 960.0,  -220.0,  340.0), ( 950.0,  260.0, 2.0), 26.0),
        ("Y031_上下天光水榭与后湖九洲近景.png",     (-630.0,   -65.0,   65.0), (-657.0,   35.0, 2.0), 30.0),
    ]
    for fname, loc, tgt, lens in shots:
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam_obj.data.lens = lens
        s.render.filepath = str(PREV / fname)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fname}")


if __name__ == "__main__":
    main()
