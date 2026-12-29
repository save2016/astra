
import bpy, sys
mode=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
if mode!="none":
    o=bpy.data.objects.get(mode)
    if o: o.hide_render=True
    print("hide", mode, bool(o))
sc=bpy.context.scene
sc.render.resolution_percentage=40
sc.camera=bpy.data.objects["Cam_SB_05_North_Dianmen"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/north_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE")
