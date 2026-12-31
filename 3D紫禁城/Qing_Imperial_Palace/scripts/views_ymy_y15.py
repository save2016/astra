"""Render Batch Y15 verification stills Y054-Y057 (960x612, EEVEE_NEXT)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y054_圆明三园Y15黄花阵59x89m历史矩形外墙与中心八方亭俯瞰.png", (510.0, 650.0, 74.0), (510.0, 756.0, 2.5), 28.0),
    ("Y055_圆明三园Y15前朝大宫门大影壁朝房与正大光明配殿精修近景.png", (-505.0, -720.0, 62.0), (-566.7, -520.0, 4.0), 30.0),
    ("Y056_圆明三园Y15勤政亲贤正殿抱厦月台与长春仙馆精修近景.png", (-358.0, -338.0, 38.0), (-404.0, -280.0, 4.0), 32.0),
    ("Y057_圆明三园Y15上下天光二层主楼临水双亭与万方安和重檐卍字殿.png", (-657.0, -30.0, 42.0), (-657.0, 45.0, 4.5), 32.0),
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

    cam_data = bpy.data.cameras.new("Y15Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y15Cam", cam_data)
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
