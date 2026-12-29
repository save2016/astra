
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
# ray grid over east side to find surfaces
deps = bpy.context.evaluated_depsgraph_get()
objs = [o for o in bpy.data.objects if o.type=="MESH" and o.data and not o.name.startswith(("V4_","V5_","V6_"))]
trees = []
for o in objs:
    trees.append((o.name, BVHTree.FromObject(o, deps)))
def hits(x, y):
    res = []
    for name, t in trees:
        z = 300.0
        for _ in range(6):
            hit = t.ray_cast(Vector((x, y, z)), Vector((0,0,-1)), 400)
            if hit[0] is None: break
            res.append((round(hit[0].z, 2), name.replace("Qingyiyuan_", "")))
            z = hit[0].z - 0.01
    res.sort(reverse=True)
    return res
# scan x 560..960, y -560..120 step 20, print top surface
for y in range(120, -581, -20):
    row = []
    for x in range(560, 961, 20):
        h = hits(x, y)
        top = h[0] if h else None
        if top is None: s = "."
        else:
            n = top[1]
            s = {"water":"W","lawn":"L","grass":"g","dark_stone":"D","red_wood":"R","yellow_tile":"Y","marble":"M","red_wall":"#","hill":"H","grey_stone":"G"}.get(n, n[:2])
            if top[0] > 1.5: s = s.lower() if s.isupper() else s
        row.append(s)
    print(f"y={y:5d} " + " ".join(f"{s:>2}" for s in row))
print("x cols:", " ".join(f"{x%100:2d}" for x in range(560, 961, 20)))
