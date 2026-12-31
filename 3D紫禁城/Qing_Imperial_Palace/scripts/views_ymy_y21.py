"""Render Batch Y21 Stage A verification stills Y081-Y082 (960x612, EEVEE_NEXT)."""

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

    cam_data = bpy.data.cameras.new("Y21Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y21Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    rc = obj_center("YMY_舍卫城_仁慈殿")
    sg = obj_center("YMY_舍卫城_寿国寿民殿")
    sw_mid = (rc + sg) * 0.5
    sw_tgt = Vector((sw_mid.x, sw_mid.y, 4.0))
    sw_loc = Vector((sw_mid.x + 30.0, sw_mid.y - 24.0, 22.0))

    VIEWS = [
        ("Y081_圆明三园Y21_StageA_舍卫城仁慈殿与寿国寿民殿净距近景.png", sw_loc, sw_tgt, 34.0),
        ("Y082_圆明三园Y21_StageA_正觉寺天王殿五踩斗栱出檐近景.png", Vector((496.0, -690.0, 20.0)), Vector((527.68, -666.18, 4.5)), 34.0),
    ]

    for fname, loc, tgt, lens in VIEWS:
        cam_obj.location = loc
        direction = tgt - loc
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fname} loc={tuple(round(x,1) for x in loc)} tgt={tuple(round(x,1) for x in tgt)}")


if __name__ == "__main__":
    render_all()
