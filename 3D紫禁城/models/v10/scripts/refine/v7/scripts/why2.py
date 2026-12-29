
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
deps = bpy.context.evaluated_depsgraph_get()
bvhs = [(o, BVHTree.FromObject(o, deps)) for o in bpy.data.objects if o.type == 'MESH' and o.data and not o.hide_render]
def top(x,y):
    best=None
    for o,t in bvhs:
        hit=t.ray_cast(Vector((x,y,600)), Vector((0,0,-1)), 1000)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best=(hit[0].z, o.name)
    return best
from collections import Counter
c=Counter()
for y in range(130, 206, 6):
    row=[]
    for x in list(range(-220,-90,10))+list(range(16,241,10)):
        h=top(x,y)
        n=h[1] if h else 'none'
        c[n]+=1
        row.append(n[:8])
    print(y, ' '.join(row))
print(c)
