
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend")
me=bpy.data.meshes["HutongCourtyard"]
print("verts", len(me.vertices), "polys", len(me.polygons), "mats", [m.name for m in me.materials])
xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
print("bounds", round(min(xs),2), round(max(xs),2), round(min(ys),2), round(max(ys),2), round(min(zs),2), round(max(zs),2))
# material per face z
from collections import Counter
c=Counter()
for p in me.polygons:
    c[p.material_index]+=1
print("faces by mat", c)
# sample objects rotation
rots=Counter(); scales=Counter()
n=0
for o in bpy.data.objects:
    if o.type=="MESH" and o.data==me:
        rots[tuple(round(a,3) for a in o.rotation_euler)] += 1
        scales[tuple(round(a,3) for a in o.scale)] += 1
        n+=1
print("n", n, "rots", rots, "scales", scales)
# bridges
for o in bpy.data.objects:
    if "bridge" in o.name.lower() or "桥" in o.name:
        print("BRIDGE", o.name)
print("marble objs", [o.name for o in bpy.data.objects if o.type=="MESH" and any(s.material and "Marble" in s.material.name for s in o.material_slots)][:30])
