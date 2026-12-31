"""Render 960x612 verification stills (Y001-Y008) for 圆明三园_结构校核.blend."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
PREVIEW = ROOT / "preview"

SHOTS = [
    ("Y001", "圆明三园全景鸟瞰",        (0.0, -1850.0, 1350.0),    (0.0, 120.0, 0.0),     28.0),
    ("Y002", "正大光明与九洲清晏鸟瞰",  (-565.0, -680.0, 280.0),   (-575.0, -160.0, 5.0), 32.0),
    ("Y003", "福海蓬岛瑶台与方壶胜境",  (95.0, -80.0, 240.0),      (140.0, 460.0, 5.0),   32.0),
    ("Y004", "万方安和卍字殿与西北景",  (-980.0, -120.0, 140.0),   (-860.0, 120.0, 4.0),  35.0),
    ("Y005", "西洋楼东西轴线全景",      (680.0, 470.0, 185.0),     (690.0, 770.0, 6.0),   28.0),
    ("Y006", "海晏堂蓄水楼与大水法近景",(720.0, 640.0, 75.0),      (745.0, 775.0, 6.0),   35.0),
    ("Y007", "长春园含经堂与海岳开襟",  (730.0, -80.0, 250.0),     (790.0, 360.0, 5.0),   32.0),
    ("Y008", "绮春园水系与正觉寺",      (560.0, -960.0, 230.0),    (550.0, -480.0, 5.0),  32.0),
]


def main():
    PREVIEW.mkdir(parents=True, exist_ok=True)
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

    cam_data = bpy.data.cameras.new("YMY_Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 12000.0
    cam_obj = bpy.data.objects.new("YMY_Cam", cam_data)
    s.collection.objects.link(cam_obj)
    s.camera = cam_obj

    for code, title, eye, aim, lens in SHOTS:
        cam_data.lens = lens
        cam_obj.location = Vector(eye)
        direction = Vector(aim) - Vector(eye)
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        out_file = PREVIEW / f"{code}_{title}.png"
        s.render.filepath = str(out_file)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {out_file.name} ({out_file.stat().st_size/1024:.1f} KiB)")


if __name__ == "__main__":
    main()
