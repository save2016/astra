"""Render Batch Y13 verification stills Y044-Y047 (960x612, EEVEE_NEXT matching Y040-Y043)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y044_圆明三园Y13如园深宁堂19.4x16.6m考古进深校正近景.png", (1162.0, 20.0, 42.0), (1222.0, 76.0, 3.0), 36.0),
    ("Y045_圆明三园Y13九洲清晏三路寝宫与清晖阁精修近景.png", (-565.0, -328.0, 68.0), (-565.0, -202.0, 4.0), 32.0),
    ("Y046_圆明三园Y13西洋楼大水法观水法与1783远瀛观立面近景.png", (810.0, 695.0, 36.0), (809.0, 785.0, 4.5), 35.0),
    ("Y047_圆明三园Y13西洋楼谐奇趣与海晏堂巴洛克立面近景.png", (520.0, 642.0, 56.0), (565.0, 745.0, 4.0), 30.0),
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

    cam_data = bpy.data.cameras.new("Y13Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y13Cam", cam_data)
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
