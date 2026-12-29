
import bpy, bmesh, sys
src = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=src)
ob = bpy.data.objects["Beihai_dark_stone"]
bm = bmesh.new(); bm.from_mesh(ob.data)
targets=[]
for f in bm.faces:
    nz = (ob.matrix_world.to_3x3() @ f.normal).normalized().z
    zs=[(ob.matrix_world @ v.co).z for v in f.verts]
    if nz>0.9 and abs(sum(zs)/len(zs)-0.21)<0.03 and f.calc_area()>500:
        targets.append(f)
bmesh.ops.inset_region(bm, faces=targets, thickness=2.6, depth=0.0, use_boundary=True, use_even_offset=True)
inner=[f for f in targets if f.is_valid]
verts=set(v for f in inner for v in f.verts)
for v in verts:
    v.co.z -= 0.7
bm.to_mesh(ob.data); bm.free()
# report horizontal faces
for f in ob.data.polygons:
    nz=(ob.matrix_world.to_3x3() @ f.normal).normalized().z
    if abs(nz)<0.8: continue
    pts=[ob.matrix_world @ ob.data.vertices[i].co for i in f.vertices]
    zs=[p.z for p in pts]
    if f.area < 200: continue
    if max(zs) > 1.0: continue
    print(f"face nz {nz:.2f} area {f.area:.0f} z {min(zs):.3f}..{max(zs):.3f}")
sc=bpy.context.scene
sc.render.resolution_percentage=50
sc.eevee.taa_render_samples=8
sc.camera=bpy.data.objects["Cam_BH_01_Aerial"]
sc.render.filepath="/workspace/Qing_Imperial_Palace/refine/tests/bed_deep.png"
bpy.ops.render.render(write_still=True)
print("WROTE")
