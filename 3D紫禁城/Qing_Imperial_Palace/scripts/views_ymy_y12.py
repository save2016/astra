"""Render Batch Y12 verification stills Y040-Y043 (960x612, EEVEE_NEXT matching Y036-Y039)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y040_圆明三园Y12如园1780西门与敦素堂主次近景.png", (1152.0, 22.0, 44.0), (1216.0, 74.0, 3.0), 36.0),
    ("Y041_圆明三园Y12汇芳书院眉月抱厦与翠照楼近景.png", (-982.0, 495.0, 48.0), (-983.0, 582.0, 3.5), 36.0),
    ("Y042_圆明三园Y12正觉寺须弥座与最上楼近景.png", (520.0, -748.0, 62.0), (525.0, -628.0, 4.0), 35.0),
    ("Y043_圆明三园Y12福海蓬岛瑶台与方壶胜境精修近景.png", (115.0, 175.0, 155.0), (155.0, 470.0, 4.0), 32.0),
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

    cam_data = bpy.data.cameras.new("Y12Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y12Cam", cam_data)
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
