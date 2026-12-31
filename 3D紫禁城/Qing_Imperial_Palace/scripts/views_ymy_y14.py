"""Render Batch Y14 Stage A verification stills Y048-Y051 (960x612, EEVEE_NEXT)."""

from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
OUT_DIR = ROOT / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWS = [
    ("Y048_圆明三园Y14海晏堂西向八字大石阶与十二生肖喷泉池近景.png", (610.0, 712.0, 34.0), (656.0, 750.0, 4.5), 34.0),
    ("Y049_圆明三园Y14谐奇趣三层主楼弧形游廊与海棠喷泉池近景.png", (445.0, 668.0, 36.0), (445.0, 720.0, 5.0), 32.0),
    ("Y050_圆明三园Y14远瀛观高台单层五开间大殿与大水法观水法近景.png", (808.0, 706.0, 36.0), (807.0, 796.0, 5.5), 35.0),
    ("Y051_圆明三园Y14黄花阵三环迷宫养雀笼与方外观近景.png", (526.0, 682.0, 54.0), (534.0, 748.0, 3.0), 30.0),
    ("Y052_圆明三园Y14福海方壶胜境临水月台与山字三阁近景.png", (279.0, 650.0, 42.0), (279.0, 740.0, 4.5), 34.0),
    ("Y053_圆明三园Y14正觉寺三圣殿重檐丹陛与文殊亭最上楼近景.png", (462.0, -688.0, 48.0), (524.0, -622.0, 4.5), 32.0),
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

    cam_data = bpy.data.cameras.new("Y14Cam")
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_obj = bpy.data.objects.new("Y14Cam", cam_data)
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
