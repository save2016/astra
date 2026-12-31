"""Render Batch Y19 Stage A verification stills Y072-Y074 (960x612, EEVEE_NEXT)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y072_圆明三园Y19_StageA_淡泊宁静田字房正向回水.png", (-540.0, 255.0, 32.0), (-583.2, 300.4, 3.0), 34.0),
    ("Y073_圆明三园Y19_StageA_上下天光水榭曲廊重接双亭.png", (-657.2, -2.0, 22.0), (-657.2, 33.4, 3.0), 34.0),
    ("Y074_圆明三园Y19_StageA_如园西院曲廊重接敦素堂.png", (1168.0, 32.0, 26.0), (1198.0, 72.0, 3.0), 34.0),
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

    cam_data = bpy.data.cameras.new("Y19Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y19Cam", cam_data)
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
