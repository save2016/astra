"""Render Batch Y10 verification stills Y032-Y035 (960x612, Cycles/Workbench fast preview matching Y027-Y031)."""

import math
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y032_圆明三园Y10鸟瞰总览.png", (50.0, -1450.0, 1180.0), (120.0, 80.0, 0.0), 32.0),
    ("Y033_长春园如园与玉玲珑馆精修近景.png", (1160.0, -75.0, 115.0), (1185.0, 145.0, 3.0), 36.0),
    ("Y034_长春园思永斋与茜园精修近景.png", (540.0, -120.0, 130.0), (625.0, 125.0, 3.0), 35.0),
    ("Y035_长春园映清斋鉴园与远瀛观近景.png", (1260.0, 20.0, 135.0), (1165.0, 235.0, 3.0), 34.0),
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

    cam_data = bpy.data.cameras.new("Y10Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y10Cam", cam_data)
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
