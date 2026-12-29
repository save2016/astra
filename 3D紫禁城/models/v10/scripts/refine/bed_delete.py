
import bpy, bmesh, sys
mode = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/beihai_xiyuan/beihai_xiyuan.blend")
ob = bpy.data.objects["Beihai_dark_stone"]
bm = bmesh.new(); bm.from_mesh(ob.data)
targets=[]
for f in list(bm.faces):
    nz=(ob.matrix_world.to_3x3() @ f.normal).normalized().z
    zs=[(ob.matrix_world @ v.co).z for v in f.verts]
    if abs(sum(zs)/len(zs)-0.21)<0.03 and f.calc_area()>500 and nz>0.5:
        targets.append(f)
print("targets", len(targets), [round(f.calc_area()) for f in targets])
if mode=="delete":
    bmesh.ops.delete(bm, geom=targets, context='FACES')
elif mode=="lower":
    verts=set(v for f in targets for v in f.verts)
    # are these verts shared with faces at other heights?
    shared=0
    for v in verts:
        zs=set(round((ob.matrix_world @ lf.calc_center_median()).z,2) for lf in v.link_faces)
        if len(zs)>1:
            shared += 1
    print("bed verts", len(verts), "shared with other heights", shared)
    for v in verts:
        v.co.z -= 0.8
bm.to_mesh(ob.data); bm.free(); ob.data.update()
sc=bpy.context.scene
sc.render.resolution_percentage=50
sc.eevee.taa_render_samples=8
sc.camera=bpy.data.objects["Cam_BH_01_Aerial"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/bed_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode)
