
import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
print("FILE", path)
print("RES", bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y, "pct", bpy.context.scene.render.resolution_percentage)
for o in bpy.data.objects:
    if o.type=="CAMERA":
        print("CAM", o.name)
