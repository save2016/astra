import bpy
from mathutils import Vector
deps=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
def top(x,y):
    hit,loc,n,idx,obj,m=sc.ray_cast(deps, Vector((x,y,600)), Vector((0,0,-1)))
    return obj.name if hit else None
def code(n):
    if n is None: return "."
    if n.startswith(("V4_","V5_","V6_","V7","V8")) and not n.startswith("V4_Arch"):
        if "_T" in n[:6] or "Blossom" in n: return "T"
        if "_SH" in n: return "s"
        return "f"
    m=n.replace("Qingyiyuan_","")
    return {"water":"W","lawn":"L","grass":"g","dark_stone":"D","yellow_tile":"Y","marble":"M","hill":"h","caihua":"C"}.get(m, m[:1])
xs=list(range(-220,160,4))
for y in range(150, 70, -3):
    print(f"{y:4d} "+"".join(code(top(x,y)) for x in xs))
print("     "+"".join(str(abs(x)//100%10) for x in xs))
print("     "+"".join(str(abs(x)//10%10) for x in xs))
print("     "+"".join(str(abs(x)%10) for x in xs))
