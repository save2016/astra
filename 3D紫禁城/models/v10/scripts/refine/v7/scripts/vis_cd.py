
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
cam = bpy.data.objects["Cam_CD_03_Lakes"]
objs = [o for o in bpy.data.objects if o.type=="MESH" and o.data]
trees = [(o.name, BVHTree.FromObject(o, deps)) for o in objs]
def top(x, y):
    best = None
    for name, t in trees:
        hit = t.ray_cast(Vector((x, y, 500.0)), Vector((0,0,-1)), 800)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best = (hit[0].z, name)
    return best
def code(name):
    if name is None: return "."
    if name.startswith(("V4_","V5_","V6_")): return "t"
    n = name.replace("Chengde_", "")
    return {"water":"W","lawn":"L","grass":"g","dark_stone":"D","red_wood":"R","yellow_tile":"Y","marble":"M","red_wall":"#","hill":"h","grey_stone":"G"}.get(n, n[:1])
xs = list(range(-200, 1401, 25))
for y in range(-200, -1701, -30):
    row=[]
    for x in xs:
        c = world_to_camera_view(sc, cam, Vector((x,y,1.0)))
        if not (0.0 <= c.x <= 1.0 and 0.15 <= (1-c.y) <= 1.0):
            row.append(" "); continue
        t = top(x,y)
        row.append(code(t[1] if t else None))
    print(f"y={y:5d} " + "".join(row))
print("        " + "".join(str(abs(x)//100 % 10) for x in xs))
print("        " + "".join(str(abs(x)//10 % 10) for x in xs))
veg=[]
for o in bpy.data.objects:
    if o.name.startswith(("V4_T","V5_T","V6_","V4_SH","V5_SH","V4_FL","V5_FL")):
        p=o.matrix_world.translation
        veg.append((p.x,p.y))
import json
json.dump(veg, open("/workspace/Qing_Imperial_Palace/refine/v7/scripts/cd_veg.json","w"))
print("veg", len(veg))
