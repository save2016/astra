"""Render Batch Y6 verification stills (Y009-Y014, 960x612) for 1780 historical baseline 圆明三园_结构校核.blend."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
PREVIEW = ROOT / "preview"

SHOTS = [
    ("Y009", "Y6_1780圆明三园全景鸟瞰",        (0.0, -1980.0, 1420.0),    (0.0, 80.0, 0.0),      28.0),
    ("Y010", "Y6_大宫门扇面御河与正大光明",    (-566.0, -960.0, 260.0),   (-566.0, -440.0, 5.0), 32.0),
    ("Y011", "Y6_九洲清晏与后湖九洲干地落座",  (-580.0, -560.0, 290.0),   (-585.0, -55.0, 5.0),  30.0),
    ("Y012", "Y6_坦坦荡荡金鱼池与上下天光水廊",(-710.0, -240.0, 130.0),   (-695.0, -20.0, 4.0),  34.0),
    ("Y013", "Y6_福海蓬岛瑶台与方壶胜境月台",  (120.0, -40.0, 250.0),     (160.0, 480.0, 5.0),   32.0),
    ("Y014", "Y6_西洋楼1780基线_远瀛观已隐藏", (730.0, 620.0, 85.0),      (755.0, 770.0, 6.0),   34.0),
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

    cam_data = bpy.data.cameras.new("YMY_Cam_Y6")
    cam_data.clip_start = 10.0
    cam_data.clip_end = 12000.0
    cam_obj = bpy.data.objects.new("YMY_Cam_Y6", cam_data)
    s.collection.objects.link(cam_obj)
    s.camera = cam_obj

    for code, title, eye, aim, lens in SHOTS:
        cam_data.lens = lens
        cam_obj.location = Vector(eye)
        cam_obj.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        out_file = PREVIEW / f"{code}_{title}.png"
        s.render.filepath = str(out_file)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {out_file.name} ({out_file.stat().st_size/1024:.1f} KiB)")


if __name__ == "__main__":
    main()
