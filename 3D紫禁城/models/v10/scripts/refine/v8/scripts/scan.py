import bpy
from mathutils import Vector
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
def top(x, y):
    z = 600.0; origin = Vector((x, y, z)); names=[]
    for i in range(12):
        hit, loc, nrm, idx, obj, mat = sc.ray_cast(deps, origin, Vector((0,0,-1)), distance=1200)
        if not hit: break
        names.append(obj.name)
        origin = loc + Vector((0,0,-0.05))
    return names
def code(names):
    if not names: return "."
    n = names[0]
    if n.startswith(("V4_","V5_","V6_","V7")):
        if "_T" in n[:7] or "Blossom" in n: return "T"
        if "_SH" in n: return "s"
        if "_FL" in n: return "f"
        return "v"
    n = n.replace("Qingyiyuan_", "")
    return {"water":"W","lawn":"L","grass":"g","dark_stone":"D","red_wood":"R","yellow_tile":"Y","marble":"M","red_wall":"#","hill":"h","grey_stone":"G","caihua":"C"}.get(n, n[:1])
xs = list(range(-240, 161, 5))
for y in range(270, 85, -5):
    row=[]
    for x in xs:
        row.append(code(top(x,y)))
    print(f"y={y:4d} " + "".join(row))
print("       " + "".join(str(abs(x)//100 % 10) for x in xs))
print("       " + "".join(str(abs(x)//10 % 10) for x in xs))
print("       " + "".join(str(abs(x) % 10) for x in xs))
