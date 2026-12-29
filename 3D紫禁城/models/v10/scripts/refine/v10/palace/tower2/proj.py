
import bpy, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
s = bpy.context.scene
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
bpy.context.view_layer.update()
W,H = s.render.resolution_x, s.render.resolution_y
def proj(p):
    co = world_to_camera_view(s, c1, Vector(p))
    return (round(co.x*W,1), round((1-co.y)*H,1), round(co.z,2))
for z in (12.62, 13.32, 14.0, 15.6, 11.0, 10.0, 9.0):
    print("center local z", z, "world", proj((-376.5, -476.5, 11.0+z)))
# gold object bounds after replace
o = bpy.data.objects["V10_CornerTower_SW_gold"]
zs=[v.co.z for v in o.data.vertices]
print("gold local z", min(zs), max(zs), "polys", len(o.data.polygons), "mesh", o.data.name)
