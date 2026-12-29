
import bpy, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
s = bpy.context.scene
s.render.resolution_x = 1248
s.render.resolution_y = 702
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
bpy.context.view_layer.update()
def proj(p):
    co = world_to_camera_view(s, c1, Vector(p))
    return (round(co.x*1248,1), round((1-co.y)*702,1))
print("hit", proj((-377.15, -477.14, 23.62)))
print("finial bottom center", proj((-376.5, -476.5, 11+12.62)))
print("finial top", proj((-376.5, -476.5, 11+15.6)))
# gold bottom cap vertices projection
g = bpy.data.objects["V10_CornerTower_SW_gold"]
pts=[]
for v in g.data.vertices:
    if abs(v.co.z-12.62)<0.02 and abs(v.co.x)<1.2 and abs(v.co.y)<1.2:
        w = g.matrix_world @ v.co
        pts.append(proj(w))
print("bottom cap proj", pts)
