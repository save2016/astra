import bpy
from mathutils import Vector
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
def hits(x, y):
    origin = Vector((x, y, 600.0)); names=[]
    for i in range(14):
        hit, loc, nrm, idx, obj, mat = sc.ray_cast(deps, origin, Vector((0,0,-1)), distance=1200)
        if not hit: break
        names.append(obj.name)
        origin = loc + Vector((0,0,-0.05))
    return names
def isveg(n):
    return n.startswith(("V4_","V5_","V6_","V7","V8","V9")) and not n.startswith("V4_Arch")
xs = [x*1.5 for x in range(-86, 0)]  # -129 .. -1.5
print("xs from", xs[0], "to", xs[-1], "step 1.5")
for yi in range(68, 4, -2):
    y = float(yi)
    row=[]
    for x in xs:
        hs = hits(x, y)
        if not hs:
            row.append("."); continue
        n = hs[0]
        if isveg(n):
            row.append("f" if "_FL" in n else ("s" if "_SH" in n else "v"))
        elif n.startswith("Label"):
            row.append("L")
        else:
            m = n.replace("Qingyiyuan_", "")
            row.append({"water":"W","lawn":"l","grass":"g","dark_stone":"D","hill":"h"}.get(m, m[:1]))
    print(f"y={y:5.1f} " + "".join(row))
