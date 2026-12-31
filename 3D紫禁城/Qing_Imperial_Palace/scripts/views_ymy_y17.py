"""Render Batch Y17 verification stills Y058-Y061 (960x612, EEVEE_NEXT)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y062_圆明三园Y17碧桐书院东西书斋退回正负16m与主殿山墙散水.png", (-488.4, 82.0, 26.0), (-488.4, 126.0, 3.0), 34.0),
    ("Y063_圆明三园Y17西峰秀色含韵斋与退回原位的花港亭.png", (-404.0, 600.0, 26.0), (-406.0, 634.0, 3.0), 34.0),
    ("Y064_圆明三园Y17天心水面主殿与退回原位的临水亭.png", (612.0, -480.0, 28.0), (584.0, -434.7, 3.5), 34.0),
    ("Y065_圆明三园Y17三园总体俯瞰.png", (0.0, -1500.0, 1500.0), (0.0, 0.0, 0.0), 32.0),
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

    cam_data = bpy.data.cameras.new("Y17Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y17Cam", cam_data)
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
