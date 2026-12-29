import bpy
from mathutils import Vector
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
def hits(x, y):
    origin = Vector((x, y, 600.0)); names=[]
    for i in range(14):
        hit, loc, nrm, idx, obj, mat = sc.ray_cast(deps, origin, Vector((0,0,-1)), distance=1200)
        if not hit: break
        names.append((obj.name, loc.z))
        origin = loc + Vector((0,0,-0.05))
    return names
def isveg(n):
    return n.startswith(("V4_","V5_","V6_","V7","V8","V9")) and not n.startswith("V4_Arch")
def vcode(n):
    if "_T" in n[:8] or "Blossom" in n or "Tree" in n: return "T"
    if "_SH" in n: return "s"
    if "_FL" in n: return "f"
    return "v"
def gcode(n):
    m = n.replace("Qingyiyuan_", "")
    return {"water":"W","lawn":"L","grass":"g","dark_stone":"D","red_wood":"R","yellow_tile":"Y","marble":"M","red_wall":"#","hill":"h","grey_stone":"G","caihua":"C"}.get(m, m[:1])
xs = list(range(-170, 61, 3))
for mode in ("top", "ground"):
    print("MODE", mode)
    for y in range(112, 8, -3):
        row=[]
        for x in xs:
            hs = hits(x, y)
            if not hs: row.append("."); continue
            if mode == "top":
                n = hs[0][0]
                row.append(vcode(n) if isveg(n) else gcode(n))
            else:
                c = "."
                for n, z in hs:
                    if isveg(n): continue
                    c = gcode(n); break
                row.append(c)
        print(f"y={y:4d} " + "".join(row))
    print("       " + "".join(str(abs(x)//100 % 10) for x in xs))
    print("       " + "".join(str(abs(x)//10 % 10) for x in xs))
    print("       " + "".join(str(abs(x) % 10) for x in xs))
from collections import Counter
c = Counter()
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith(("V8","V9")):
        c[o.name.rsplit('_',1)[0]] += 1
print(sorted(c.items()))
import statistics
for pref in ('V8A_FL','V8B_FL','V8C_FL','V8D_FL','V8E_FL','V8'):
    ds=[max(o.dimensions.x,o.dimensions.y) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(pref) and '_FL' in o.name]
    if ds: print(pref, len(ds), round(min(ds),1), round(statistics.median(ds),1), round(max(ds),1))
