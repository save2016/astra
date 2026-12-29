
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
deps = bpy.context.evaluated_depsgraph_get()
o = bpy.data.objects["Qingyiyuan_lawn"]
t = BVHTree.FromObject(o, deps)
xs = list(range(380, 681, 10))
for y in range(60, -541, -10):
    row=[]
    for x in xs:
        hit = t.ray_cast(Vector((x, y, 50.0)), Vector((0,0,-1)), 100)
        row.append("#" if hit[0] is not None else ".")
    print(f"y={y:5d} " + "".join(row))
print("       " + "".join(str(abs(x)//100 % 10) for x in xs))
print("       " + "".join(str(abs(x)//10 % 10) for x in xs))
# lawn z
zs=set()
for v in o.data.vertices: zs.add(round(v.co.z,2))
print("lawn z", sorted(zs))
