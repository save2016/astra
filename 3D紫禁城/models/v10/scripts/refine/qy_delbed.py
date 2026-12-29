
import bpy, bmesh
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/qingyiyuan/qingyiyuan_refined.blend")
ob=bpy.data.objects["Qingyiyuan_dark_stone"]
bm=bmesh.new(); bm.from_mesh(ob.data)
targets=[]
for f in bm.faces:
    nz=(ob.matrix_world.to_3x3() @ f.normal).z
    zs=[(ob.matrix_world @ v.co).z for v in f.verts]
    if nz>0.8 and abs(sum(zs)/len(zs)-0.21)<0.03 and f.calc_area()>1000:
        targets.append(f)
print("delete", len(targets))
bmesh.ops.delete(bm, geom=targets, context='FACES')
bm.to_mesh(ob.data); bm.free()
sc=bpy.context.scene
sc.render.resolution_percentage=45
sc.camera=bpy.data.objects["Cam_QY_01_Aerial"]
sc.render.filepath="/workspace/Qing_Imperial_Palace/refine/tests/qy_delbed.png"
bpy.ops.render.render(write_still=True)
print("WROTE")
