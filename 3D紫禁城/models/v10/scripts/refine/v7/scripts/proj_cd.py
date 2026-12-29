
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc=bpy.context.scene
cam=bpy.data.objects["Cam_CD_03_Lakes"]
for y in range(-400, -1801, -100):
    row=[]
    for x in range(-400, 1801, 200):
        c=world_to_camera_view(sc, cam, Vector((x,y,0.5)))
        row.append(f"{c.x:.2f},{1-c.y:.2f},{c.z:.0f}")
    print(y, " ".join(row))
