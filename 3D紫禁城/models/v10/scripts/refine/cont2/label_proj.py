import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sc=bpy.context.scene
sw,sh=1248,702
cams=sorted([o for o in bpy.data.objects if o.type=='CAMERA'], key=lambda o:o.name)
labels=[o for o in bpy.data.objects if o.name.startswith('Label_') and not o.hide_render]
for cam in cams:
    for o in labels:
        c=o.matrix_world.translation
        co=world_to_camera_view(sc, cam, c)
        if not (0<=co.x<=1 and 0<=co.y<=1 and co.z>0):
            continue
        px=co.x*sw; py=(1-co.y)*sh
        # size in pixels: project bbox corners
        pts=[]
        for bb in o.bound_box:
            w=o.matrix_world@Vector(bb)
            p=world_to_camera_view(sc, cam, w)
            pts.append((p.x*sw,(1-p.y)*sh))
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        print('VIS', cam.name, o.name, 'px', round(px), round(py), 'size', round(max(xs)-min(xs),1), round(max(ys)-min(ys),1), 'z', round(min((o.matrix_world@Vector(b)).z for b in o.bound_box),2), round(max((o.matrix_world@Vector(b)).z for b in o.bound_box),2), 'dist', round(co.z,1))
