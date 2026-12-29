
import bpy, sys
mode=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/qingyiyuan/qingyiyuan_refined.blend")
o=bpy.data.objects["Qingyiyuan_water"]
if mode.startswith("raise"):
    dz=float(mode[5:])
    n=0
    for v in o.data.vertices:
        z=(o.matrix_world @ v.co).z
        if z>0.40:
            v.co.z += dz; n+=1
    print("raised", n, dz)
elif mode=="noshadow":
    bpy.context.scene.eevee.use_shadows=False
elif mode=="hidelawn":
    bpy.data.objects["Qingyiyuan_lawn"].hide_render=True
elif mode=="hidebed":
    bpy.data.objects["Qingyiyuan_dark_stone"].hide_render=True
sc=bpy.context.scene
sc.render.resolution_percentage=45
sc.camera=bpy.data.objects["Cam_QY_01_Aerial"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/qy_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode)
