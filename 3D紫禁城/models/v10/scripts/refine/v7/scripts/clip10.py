
import bpy, sys
out = sys.argv[sys.argv.index("--")+1]
for o in bpy.data.objects:
    if o.type == "CAMERA" and o.data.clip_start < 10:
        print("raise", o.name, o.data.clip_start)
        o.data.clip_start = 10
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("saved", out)
