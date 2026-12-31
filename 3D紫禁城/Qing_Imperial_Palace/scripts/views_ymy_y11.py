"""Render Batch Y11 verification stills Y036-Y039 (960x612, EEVEE_NEXT matching Y032-Y035)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y036_圆明三园Y11鸟瞰总览.png", (50.0, -1450.0, 1180.0), (120.0, 80.0, 0.0), 32.0),
    ("Y037_长春园如园1780乾隆盛期近景.png", (1215.0, -15.0, 58.0), (1223.0, 77.8, 3.0), 38.0),
    ("Y038_西北诸景日天琳宇与汇芳书院近景.png", (-980.0, 210.0, 145.0), (-985.0, 475.0, 3.0), 34.0),
    ("Y039_绮春园正觉寺文殊亭与敷春堂近景.png", (505.0, -765.0, 125.0), (505.0, -540.0, 3.0), 35.0),
]


def render_all():
    bpy.ops.wm.open_mainfile(filepath=str(ENTRY))
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 612
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 16

    cam_data = bpy.data.cameras.new("Y11Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y11Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    for fname, loc, tgt, lens in VIEWS:
        cam_obj.location = Vector(loc)
        direction = Vector(tgt) - Vector(loc)
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fname}")


if __name__ == "__main__":
    render_all()
