"""Render Batch Y8 verification stills Y021, Y023–Y026 (960x612) using BLENDER_EEVEE_NEXT."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
PREV = ROOT / "preview"
PREV.mkdir(parents=True, exist_ok=True)


def main():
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

    cam_data = bpy.data.cameras.new("Y8_Cam")
    cam_data.clip_start = 5.0
    cam_data.clip_end = 8000.0
    cam_obj = bpy.data.objects.new("Y8_Cam", cam_data)
    s.collection.objects.link(cam_obj)
    s.camera = cam_obj

    shots = [
        ("Y021_圆明三园Y8鸟瞰总览.png",             (-150.0, -1750.0, 1320.0), (-60.0, 100.0, 0.0),   26.0),
        ("Y023_九洲清晏234x108与后湖九洲近景.png",  (-565.0, -510.0,  260.0),  (-540.0, -120.0, 2.0), 28.0),
        ("Y024_澹泊宁静田字房与汇芳书院眉月形.png", (-780.0,  110.0,  230.0),  (-780.0,  430.0, 2.0), 24.0),
        ("Y025_西洋楼远瀛观可见与含经堂近景.png",   ( 780.0,  460.0,  220.0),  ( 790.0,  770.0, 4.0), 28.0),
        ("Y026_蓬岛瑶台与绮春园残桥近景.png",       ( 510.0, -680.0,  210.0),  ( 540.0, -450.0, 2.0), 28.0),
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
