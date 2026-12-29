import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t
lib = v4t.create_vegetation_library(); lib.update(v5t._create_v5_flower_beds())
for k, m in lib.items():
    xs=[v.co.x for v in m.vertices]; ys=[v.co.y for v in m.vertices]; zs=[v.co.z for v in m.vertices]
    print(k, m.name, "x", round(min(xs),2), round(max(xs),2), "y", round(min(ys),2), round(max(ys),2), "z", round(min(zs),2), round(max(zs),2))
deps = bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
from mathutils import Vector
for (x,y) in [(-60,50),(-60,30),(-80,40),(-40,20),(-60,12),(-100,60),(-30,60),(-60,70)]:
    o=Vector((x,y,600)); res=[]
    for i in range(8):
        hit, loc, n, idx, obj, m = sc.ray_cast(deps, o, Vector((0,0,-1)))
        if not hit: break
        res.append((obj.name, round(loc.z,2))); o = loc+Vector((0,0,-0.05))
    print(x,y,res)
