"""Render Batch Y16 verification stills Y058-Y061 (960x612, EEVEE_NEXT)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y058_圆明三园Y16碧桐书院东西书斋外移17.5m零微穿庭院近景.png", (-488.4, 82.0, 26.0), (-488.4, 126.0, 3.0), 34.0),
    ("Y059_圆明三园Y16鸿慈永祜安佑宫七楼琉璃牌坊与大宫门精修.png", (-1102.0, 502.0, 28.0), (-1135.0, 560.0, 4.0), 32.0),
    ("Y060_圆明三园Y16山高水长阅武月台与西峰秀色精修近景.png", (-882.0, -248.0, 30.0), (-918.4, -196.4, 4.5), 32.0),
    ("Y061_圆明三园Y16绮春园天心水面真歇山主殿与临水亭精修.png", (612.0, -480.0, 28.0), (584.0, -434.7, 3.5), 34.0),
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

    cam_data = bpy.data.cameras.new("Y16Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y16Cam", cam_data)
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
