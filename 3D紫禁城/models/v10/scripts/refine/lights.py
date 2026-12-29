
import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
print("FILE", path.split("/")[-1], "exp", round(bpy.context.scene.view_settings.exposure,2), "look", bpy.context.scene.view_settings.look)
for o in bpy.data.objects:
    if o.type=="LIGHT" and o.data.type=="SUN":
        print(" ", o.name, "E", round(o.data.energy,2), "hide", o.hide_render)
