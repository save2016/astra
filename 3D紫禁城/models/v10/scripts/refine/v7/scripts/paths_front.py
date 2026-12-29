
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
deps = bpy.context.evaluated_depsgraph_get()
names = ["Qingyiyuan_marble","Qingyiyuan_dark_stone","Qingyiyuan_grey_stone","Qingyiyuan_lawn"]
trees=[]
for n in names:
    o=bpy.data.objects.get(n)
    if o: trees.append((n, BVHTree.FromObject(o, deps), o))
xs=list(range(-300, 301, 10))
for y in range(280, 90, -6):
    row=[]
    for x in xs:
        s="."
        for n,t,o in trees:
            hit=t.ray_cast(Vector((x,y,200)), Vector((0,0,-1)), 300)
            if hit[0] is not None:
                s={"Qingyiyuan_marble":"M","Qingyiyuan_dark_stone":"D","Qingyiyuan_grey_stone":"G","Qingyiyuan_lawn":"L"}[n]
                break
        row.append(s)
    print(f"y={y:4d} "+"".join(row))
print("      "+"".join(str(abs(x)//100%10) for x in xs))
print("      "+"".join(str(abs(x)//10%10) for x in xs))
