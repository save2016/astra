import bpy
from mathutils import Vector
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
def hits(x, y):
    origin = Vector((x, y, 600.0)); names=[]
    for i in range(12):
        hit, loc, nrm, idx, obj, mat = sc.ray_cast(deps, origin, Vector((0,0,-1)), distance=1200)
        if not hit: break
        names.append((obj.name, loc.z))
        origin = loc + Vector((0,0,-0.05))
    return names
def code(names):
    # first non-vegetation
    for n,z in names:
        if n.startswith(("V4_","V5_","V6_","V7")): continue
        m = n.replace("Qingyiyuan_", "")
        return {"water":"W","lawn":"L","grass":"g","dark_stone":"D","red_wood":"R","yellow_tile":"Y","marble":"M","red_wall":"#","hill":"h","grey_stone":"G","caihua":"C"}.get(m, m[:1])
    return "."
xs = list(range(-200, 121, 4))
for y in range(236, 60, -4):
    row=[]
    for x in xs:
        row.append(code(hits(x,y)))
    print(f"y={y:4d} " + "".join(row))
print("       " + "".join(str(abs(x)//100 % 10) for x in xs))
print("       " + "".join(str(abs(x)//10 % 10) for x in xs))
print("       " + "".join(str(abs(x) % 10) for x in xs))
# heights along axis
for y in range(236, 60, -8):
    hs = hits(-40, y)
    print("axis", y, [(n[:18], round(z,1)) for n,z in hs[:3]])
