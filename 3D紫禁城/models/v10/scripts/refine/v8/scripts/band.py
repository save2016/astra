import bpy
from mathutils import Vector
deps=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
def hits(x,y):
    origin=Vector((x,y,600)); out=[]
    for i in range(10):
        hit,loc,n,idx,obj,m=sc.ray_cast(deps, origin, Vector((0,0,-1)))
        if not hit: break
        out.append((obj.name, round(loc.z,2)))
        origin=loc+Vector((0,0,-0.05))
    return out
for y in [i*0.5+100 for i in range(0,40)]:
    row=[]
    for x in (-80,-60,-40,-20,0,20):
        h=hits(x,y)
        row.append(f"{x}:{h[0][0].replace('Qingyiyuan_','')[:10]}@{h[0][1]}" if h else f"{x}:none")
    print(round(y,1), ' | '.join(row))
