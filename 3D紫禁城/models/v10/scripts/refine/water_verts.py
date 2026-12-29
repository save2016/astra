
import bpy, sys
mode = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/beihai_xiyuan/beihai_xiyuan.blend")
w=bpy.data.objects["Beihai_water"]
me=w.data
if me.users>1:
    me=me.copy(); w.data=me
top=bot=0
for v in me.vertices:
    z=(w.matrix_world @ v.co).z
    if mode=="top" and z>0.16:
        v.co.z += 0.25; top+=1
    elif mode=="bot" and z<0.16:
        v.co.z -= 0.40; bot+=1
    elif mode=="thin":
        # collapse thickness: move bottom up to just under top? 
        pass
print("moved", mode, top, bot)
me.update()
sc=bpy.context.scene
sc.render.resolution_percentage=45
sc.eevee.taa_render_samples=8
sc.camera=bpy.data.objects["Cam_BH_01_Aerial"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/wv_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode)
