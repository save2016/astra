"""Diagnostic stills only, never save the camera changes to the working model."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
views = {
    "01_午门": ((0, -545, 6), (0, -472, 9), 24),
    "02_午门侧接": ((57, -532, 3.5), (57, -470, 4), 37),
    "03_金水五桥": ((-46, -438, 17.5), (0, -359, 12), 26),
    "04_桥下": ((10, -387, 0.61), (0, -384, 0.38), 32),
    "05_后寝基座": ((-119, 222, 0.6), (-103, 225, 1), 40),
    "06_三台": ((12, -46, 11), (0, -45, 7.9), 32),
    "07_太和门": ((0, -291, 7), (0, -332, 7), 29),
    "08_门扇": ((-0.92, -487, 1.7), (-1.87, -481, 1.9), 34),
    "09_御道": ((0, -403, 2.2), (0, -339, 5), 33),
    "10_养心门": ((-98, 152, 2), (-98, 170, 2.45), 28),
    "11_乾清门": ((0, 121, 4), (0, 145, 4), 26),
    "12_坤宁门": ((0, 349, 2), (0, 331, 2.5), 26),
    "13_神武门": ((0, 542, 6), (0, 476, 11), 32),
    "14_西华门": ((-432, -220, 5), (-376, -220, 9), 32),
    "15_东华门": ((432, -220, 5), (376, -220, 9), 32),
}
scene = bpy.context.scene
camera = scene.camera
scene.render.resolution_x, scene.render.resolution_y = 960, 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.eevee.taa_render_samples = 4
camera.data.clip_start = 0.06
selected = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
for name, (eye, target, lens) in views.items():
    if selected and name[:2] not in selected:
        continue
    camera.location = eye
    camera.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = lens
    scene.render.filepath = str(root / "preview" / f"{name}.png")
    bpy.ops.render.render(write_still=True)
