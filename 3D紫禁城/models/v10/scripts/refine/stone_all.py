
import bpy, bmesh
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/beihai_xiyuan/beihai_xiyuan.blend")
ob = bpy.data.objects["Beihai_dark_stone"]
print("mesh users", ob.data.users, "polys", len(ob.data.polygons))
for i,p in enumerate(ob.data.polygons):
    pts=[ob.matrix_world @ ob.data.vertices[vi].co for vi in p.vertices]
    zs=[v.z for v in pts]
    nz=(ob.matrix_world.to_3x3() @ p.normal).z
    if p.area < 20: continue
    if max(zs) < -0.2 or min(zs) > 0.5: continue
    xs=[v.x for v in pts]; ys=[v.y for v in pts]
    print(f"i {i} nz {nz:.2f} area {p.area:.0f} z {min(zs):.3f}..{max(zs):.3f} x {min(xs):.0f}..{max(xs):.0f} y {min(ys):.0f}..{max(ys):.0f} nv {len(p.vertices)}")
print("--- other meshes named ---")
for o in bpy.data.objects:
    if o.type=='MESH':
        print(o.name, len(o.data.polygons), [s.material.name if s.material else '' for s in o.material_slots])
