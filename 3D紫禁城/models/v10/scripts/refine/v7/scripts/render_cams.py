
import bpy, sys, os
args = sys.argv[sys.argv.index("--")+1:]
out_dir = args[0]; cams = args[1:]
sc = bpy.context.scene
sc.render.resolution_x = 1920; sc.render.resolution_y = 1080; sc.render.resolution_percentage = 65
sc.render.image_settings.file_format = "PNG"
os.makedirs(out_dir, exist_ok=True)
if not cams:
    cams = sorted(o.name for o in bpy.data.objects if o.type == "CAMERA")
for c in cams:
    co = bpy.data.objects.get(c)
    if co is None: print("missing", c); continue
    sc.camera = co
    sc.render.filepath = os.path.join(out_dir, c + ".png")
    bpy.ops.render.render(write_still=True)
    print("rendered", c, "clip", co.data.clip_start, "engine", sc.render.engine)
