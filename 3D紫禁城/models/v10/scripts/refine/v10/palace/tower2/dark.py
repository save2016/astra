
import bpy
from mathutils import Vector
o = bpy.data.objects["V10_CornerTower_SW_dark_wood"]
print("dark polys", len(o.data.polygons), "hide", o.hide_render)
for v in o.data.vertices:
    pass
xs=[v.co.x for v in o.data.vertices]; ys=[v.co.y for v in o.data.vertices]; zs=[v.co.z for v in o.data.vertices]
print("local bounds", round(min(xs),2), round(max(xs),2), round(min(ys),2), round(max(ys),2), round(min(zs),2), round(max(zs),2))
# face centers
for p in o.data.polygons:
    c=p.center
    print(" face", tuple(round(x,2) for x in c))
