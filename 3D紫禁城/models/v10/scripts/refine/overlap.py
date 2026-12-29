
import bpy, bmesh
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/beihai_xiyuan/beihai_xiyuan.blend")
w = bpy.data.objects["Beihai_water"]
print("water users", w.data.users, "hide", w.hide_render)
print("water mats", [s.material.name if s.material else None for s in w.material_slots])
# bbox
pts=[w.matrix_world @ Vector(c) for c in w.bound_box]
print("water bbox", tuple(round(min(p[i] for p in pts),2) for i in range(3)), tuple(round(max(p[i] for p in pts),2) for i in range(3)))
for p in w.data.polygons:
    nz=(w.matrix_world.to_3x3() @ p.normal).z
    zs=[(w.matrix_world @ w.data.vertices[i].co).z for i in p.vertices]
    print(f"wface nz {nz:.2f} area {p.area:.0f} z {min(zs):.3f}..{max(zs):.3f} mat {p.material_index}")
print("--- objects with faces z between -0.05 and 0.30 ---")
for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    hits=0
    zset=set()
    for p in ob.data.polygons:
        pts=[ob.matrix_world @ ob.data.vertices[i].co for i in p.vertices]
        zs=[v.z for v in pts]
        nz=(ob.matrix_world.to_3x3() @ p.normal).z
        if abs(nz)<0.7: continue
        if min(zs) > 0.30 or max(zs) < -0.05: continue
        if p.area < 50: continue
        hits += 1
        zset.add(round(sum(zs)/len(zs),3))
    if hits:
        mats=[s.material.name if s.material else '' for s in ob.material_slots]
        print(ob.name, "hide", ob.hide_render, mats, "faces", hits, "z", sorted(zset)[:8])
