CAM='Cam_QY_02_FrontHill'
YS=range(40, 200, 20)
XS=range(-500, 501, 100)
OUT='/workspace/Qing_Imperial_Palace/refine/v7/scripts/qy_veg.json'

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sc = bpy.context.scene
cam = bpy.data.objects[CAM]
def proj(x,y,z=0.3):
    c = world_to_camera_view(sc, cam, Vector((x,y,z)))
    return c.x, 1-c.y, c.z
for y in YS:
    row=[]
    for x in XS:
        u,v,d = proj(x,y)
        row.append(f"({x},{y})={u:.2f},{v:.2f}")
    print(" ".join(row))
# existing vegetation positions
pts=[]
for o in bpy.data.objects:
    if o.name.startswith(("V4_T","V5_T","V6_","V4_SH","V5_SH","V4_FL","V5_FL")):
        p=o.matrix_world.translation
        pts.append((o.name, p.x, p.y, p.z, o.scale.z))
print("veg count", len(pts))
import json
json.dump(pts, open(OUT,"w"))
