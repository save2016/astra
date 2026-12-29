
from pathlib import Path
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
out_dir = argv[0]
cams = argv[1:]
os.makedirs(out_dir, exist_ok=True)
font_path = str(Path(__file__).resolve().parents[4] / "fonts" / "NotoSerifCJK-Bold.ttc")
if os.path.exists(font_path):
    fnt = bpy.data.fonts.load(font_path, check_existing=True)
    for o in bpy.data.objects:
        if o.type == "FONT" and o.data:
            o.data.font = fnt
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = 16
s.cycles.use_denoising = False
s.render.resolution_x = 960
s.render.resolution_y = 540
s.render.resolution_percentage = 100
for cn in cams:
    c = bpy.data.objects.get(cn)
    if c:
        s.camera = c
        s.render.filepath = os.path.join(out_dir, cn + ".png")
        bpy.ops.render.render(write_still=True)
