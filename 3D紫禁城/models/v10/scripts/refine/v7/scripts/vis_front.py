
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
cam = bpy.data.objects["Cam_QY_02_FrontHill"]
objs = [o for o in bpy.data.objects if o.type=="MESH" and o.data]
trees = [(o.name, BVHTree.FromObject(o, deps)) for o in objs]
def top(x, y):
    best = None
    for name, t in trees:
        z = 400.0
        hit = t.ray_cast(Vector((x, y, z)), Vector((0,0,-1)), 600)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best = (hit[0].z, name)
    return best
def code(name):
    if name is None: return "."
    n = name
    if n.startswith(("V4_","V5_","V6_")):
        if "_T" in n[:6] or "Blossom" in n: return "T"
        if "_SH" in n: return "s"
        if "_FL" in n: return "f"
        return "v"
    n = n.replace("Qingyiyuan_", "")
    return {"water":"W","lawn":"L","grass":"g","dark_stone":"D","red_wood":"R","yellow_tile":"Y","marble":"M","red_wall":"#","hill":"h","grey_stone":"G","caihua":"C"}.get(n, n[:1])
xs = list(range(-520, 521, 12))
for y in range(300, 60, -8):
    row=[]
    for x in xs:
        c = world_to_camera_view(sc, cam, Vector((x,y,1.0)))
        if not (0.0 <= c.x <= 1.0 and 0.0 <= c.y <= 1.0):
            row.append(" "); continue
        t = top(x,y)
        row.append(code(t[1] if t else None))
    print(f"y={y:4d} " + "".join(row))
print("       " + "".join(str(abs(x)//100 % 10) for x in xs))
print("       " + "".join(str(abs(x)//10 % 10) for x in xs))
