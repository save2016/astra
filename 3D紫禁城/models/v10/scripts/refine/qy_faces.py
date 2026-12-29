
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/qingyiyuan/qingyiyuan_refined.blend")
w=bpy.data.objects["Qingyiyuan_water"]
print("water polys", len(w.data.polygons), "users", w.data.users)
for p in w.data.polygons:
    if p.area<50: continue
    nz=(w.matrix_world.to_3x3() @ p.normal).z
    pts=[w.matrix_world @ w.data.vertices[i].co for i in p.vertices]
    zs=[v.z for v in pts]
    xs=[v.x for v in pts]; ys=[v.y for v in pts]
    print(f"W area {p.area:.0f} nz {nz:.2f} z {min(zs):.3f}..{max(zs):.3f} x {min(xs):.0f}..{max(xs):.0f} y {min(ys):.0f}..{max(ys):.0f}")
print("--- dark stone large ---")
ob=bpy.data.objects["Qingyiyuan_dark_stone"]
for p in ob.data.polygons:
    if p.area<300: continue
    nz=(ob.matrix_world.to_3x3() @ p.normal).z
    pts=[ob.matrix_world @ ob.data.vertices[i].co for i in p.vertices]
    zs=[v.z for v in pts]
    xs=[v.x for v in pts]; ys=[v.y for v in pts]
    print(f"D area {p.area:.0f} nz {nz:.2f} z {min(zs):.3f}..{max(zs):.3f} x {min(xs):.0f}..{max(xs):.0f} y {min(ys):.0f}..{max(ys):.0f}")
print("--- lawn large ---")
ob=bpy.data.objects["Qingyiyuan_lawn"]
for p in ob.data.polygons:
    if p.area<300: continue
    nz=(ob.matrix_world.to_3x3() @ p.normal).z
    pts=[ob.matrix_world @ ob.data.vertices[i].co for i in p.vertices]
    zs=[v.z for v in pts]
    xs=[v.x for v in pts]; ys=[v.y for v in pts]
    if max(zs) < -1: continue
    print(f"L area {p.area:.0f} nz {nz:.2f} z {min(zs):.3f}..{max(zs):.3f} x {min(xs):.0f}..{max(xs):.0f} y {min(ys):.0f}..{max(ys):.0f}")
