
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
deps = bpy.context.evaluated_depsgraph_get()
objs = [o for o in bpy.data.objects if o.type=="MESH" and o.data and not o.name.startswith(("V4_","V5_","V6_"))]
trees = [(o.name, BVHTree.FromObject(o, deps)) for o in objs]
def top(x, y):
    best = None
    for name, t in trees:
        hit = t.ray_cast(Vector((x, y, 300.0)), Vector((0,0,-1)), 400)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best = (hit[0].z, name)
    return best
M = {"water":"W","lawn":"L","grass":"g","dark_stone":"D","red_wood":"R","yellow_tile":"Y","marble":"M","red_wall":"#","hill":"H","grey_stone":"G","OuterGround":"o"}
xs = list(range(-460, 681, 20))
for y in range(200, -261, -10):
    row=[]
    for x in xs:
        t = top(x, y)
        if t is None: s="."
        else:
            n = t[1].replace("Qingyiyuan_","")
            s = M.get(n, n[:2])
            if t[0] > 1.6: s = s.lower()
        row.append(s)
    print(f"y={y:5d} " + "".join(f"{s:>1}" for s in row))
print("       " + "".join(str(abs(x)//100 % 10) for x in xs))
print("       " + "".join(str(abs(x)//10 % 10) for x in xs))
