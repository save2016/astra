
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
w=bpy.data.objects["Huangcheng_water"]
# water xy bounds of upward faces
boxes=[]
for p in w.data.polygons:
    nz=(w.matrix_world.to_3x3() @ p.normal).z
    if nz<0.7 or p.area<100: continue
    pts=[w.matrix_world @ w.data.vertices[i].co for i in p.vertices]
    xs=[v.x for v in pts]; ys=[v.y for v in pts]; zs=[v.z for v in pts]
    boxes.append((round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), round(sum(zs)/len(zs),3), round(p.area)))
print("WATER FACES", len(boxes))
for b in sorted(boxes, key=lambda t:-t[5])[:20]:
    print(" ", b)

print("--- nearby horizontal faces ---")
for ob in bpy.data.objects:
    if ob.type!="MESH" or ob==w: continue
    hits=[]
    for p in ob.data.polygons:
        nz=(ob.matrix_world.to_3x3() @ p.normal).z
        if abs(nz)<0.7 or p.area<80: continue
        pts=[ob.matrix_world @ ob.data.vertices[i].co for i in p.vertices]
        zs=[v.z for v in pts]
        z=sum(zs)/len(zs)
        if z < -0.2 or z > 0.7: continue
        xs=[v.x for v in pts]; ys=[v.y for v in pts]
        # overlap any water box roughly
        for b in boxes:
            if max(xs) < b[0] or min(xs) > b[1] or max(ys) < b[2] or min(ys) > b[3]:
                continue
            hits.append((round(z,3), round(nz,2), round(p.area), round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1)))
            break
    if hits:
        mats=[s.material.name if s.material else "" for s in ob.material_slots]
        print(ob.name, mats, "hits", len(hits))
        for h in sorted(hits, key=lambda t:-t[2])[:8]:
            print("  ", h)
