"""Render Batch Y22 Stage B verification stills Y086-Y089 (960x612, EEVEE_NEXT)."""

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
    qz = obj_center("YMY_勤政亲贤_正殿")
    fh = obj_center("YMY_方壶胜境_中阁")
    yt = obj_center("YMY_方壶胜境_临水月台")
    hj = obj_center("YMY_含经堂_正殿")

    VIEWS = [
        ("Y086_圆明三园Y22_StageB_正大光明殿正脊正吻与背兽近景.png",
         Vector((zd.x + 20.0, zd.y - 26.0, 24.0)), Vector((zd.x + 9.0, zd.y, 15.0)), 40.0),
        ("Y087_圆明三园Y22_StageB_勤政亲贤正殿正吻与月台御路石近景.png",
         Vector((qz.x + 18.0, qz.y - 24.0, 16.0)), Vector((qz.x, qz.y - 4.0, 6.0)), 36.0),
        ("Y088_圆明三园Y22_StageB_方壶胜境中阁正吻与临水月台近景.png",
         Vector((fh.x + 30.0, yt.y - 34.0, 26.0)), Vector((fh.x, (fh.y + yt.y) * 0.5, 6.0)), 34.0),
        ("Y089_圆明三园Y22_StageB_含经堂正殿正吻背兽与月台御路石近景.png",
         Vector((hj.x + 30.0, hj.y - 40.0, 26.0)), Vector((hj.x, hj.y - 6.0, 7.0)), 34.0),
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
