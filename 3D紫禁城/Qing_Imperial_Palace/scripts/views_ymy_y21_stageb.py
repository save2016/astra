"""Render Batch Y21 Stage B verification stills Y083-Y085 (960x612, EEVEE_NEXT)."""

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

    cam_data = bpy.data.cameras.new("Y21BCam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y21BCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    zd = obj_center("YMY_正大光明殿")
    fsws = obj_center("YMY_奉三无私殿")
    ymy = obj_center("YMY_圆明园殿")
    sgsc = obj_center("YMY_山高水长_主楼")

    VIEWS = [
        ("Y083_圆明三园Y21_StageB_正大光明殿丹陛御路日晷嘉量近景.png",
         Vector((zd.x + 26.0, zd.y - 34.0, 18.0)), Vector((zd.x, zd.y - 10.0, 3.5)), 34.0),
        ("Y084_圆明三园Y21_StageB_九洲清晏圆明园殿与奉三无私殿月台近景.png",
         Vector((fsws.x + 34.0, ymy.y - 24.0, 22.0)), Vector((fsws.x, (fsws.y + ymy.y) * 0.5, 4.0)), 32.0),
        ("Y085_圆明三园Y21_StageB_山高水长主楼阅武月台近景.png",
         Vector((sgsc.x + 28.0, sgsc.y - 32.0, 20.0)), Vector((sgsc.x, sgsc.y - 6.0, 4.0)), 34.0),
    ]

    for fname, loc, tgt, lens in VIEWS:
        cam_obj.location = loc
        direction = tgt - loc
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fname}")


if __name__ == "__main__":
    render_all()
