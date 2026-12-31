"""Render Batch Y23 verification stills Y091-Y093 (960x612, EEVEE_NEXT).
Note: Y090 (濂溪乐处北湖精绘前) was rendered prior to Stage B terrain rebuild.
"""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def obj_center(name):
    o = bpy.data.objects[name]
    pts = [o.matrix_world @ Vector(b) for b in o.bound_box]
    return sum(pts, Vector((0, 0, 0))) / len(pts)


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

    cam_data = bpy.data.cameras.new("Y23Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y23Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ds = obj_center("YMY_如园_敦素堂")
    sn = obj_center("YMY_如园_深宁堂")

    VIEWS = [
        ("Y091_圆明三园Y23_StageB_濂溪乐处北湖精绘后.png",
         Vector((-805.0, 395.0, 215.0)), Vector((-805.0, 565.0, 0.0)), 35.0),
        ("Y092_圆明三园Y23_StageA_如园敦素堂深宁堂撤除御路石后.png",
         Vector(((ds.x + sn.x) * 0.5, ds.y - 42.0, 24.0)), Vector(((ds.x + sn.x) * 0.5, ds.y, 4.0)), 34.0),
        ("Y093_圆明三园Y23_StageB_后湖九洲与待补水道石桥现状俯瞰.png",
         Vector((-590.0, -390.0, 420.0)), Vector((-590.0, -40.0, 0.0)), 32.0),
    ]

    for fname, loc, tgt, lens in VIEWS:
        cam_obj.location = loc
        cam_obj.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fname}")


if __name__ == "__main__":
    render_all()
