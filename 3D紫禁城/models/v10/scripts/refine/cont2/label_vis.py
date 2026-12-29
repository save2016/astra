import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sc=bpy.context.scene
W=sc.render.resolution_x*sc.render.resolution_percentage/100
H=sc.render.resolution_y*sc.render.resolution_percentage/100
# stills are 1248x702, percentage may differ; use 1248/702
W,H=1248,702
dg=bpy.context.evaluated_depsgraph_get()
for cam in sorted([o for o in bpy.data.objects if o.type=='CAMERA'], key=lambda o:o.name):
    for o in bpy.data.objects:
        if o.type!='FONT' or not o.name.startswith('Label_'):
            continue
        c=o.matrix_world.translation
        co=world_to_camera_view(sc, cam, c)
        if not (0<=co.x<=1 and 0<=co.y<=1 and co.z>0):
            continue
        bb=[o.matrix_world @ Vector(v) for v in o.bound_box]
        zmin=min(v.z for v in bb)
        # water below?
        hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, (c.x, c.y, zmin-0.02), (0,0,-1), distance=5)
        # if label bottom is inside water, downward ray from just below bottom may start inside? start from above label
        hit2, loc2, nor2, idx2, obj2, mat2 = sc.ray_cast(dg, (c.x, c.y, max(zmin, c.z)+8), (0,0,-1), distance=40)
        # skip self
        under=obj2.name if hit2 else '-'
        uz=loc2.z if hit2 else None
        if hit2 and obj2==o:
            o2=c.copy(); o2.z=zmin-0.01
            hit3, loc3, nor3, idx3, obj3, mat3 = sc.ray_cast(dg, (c.x,c.y,zmin-0.005),(0,0,-1), distance=8)
            under=obj3.name if hit3 else '-'
            uz=loc3.z if hit3 else None
        xs=[]; ys=[]
        for v in bb:
            p=world_to_camera_view(sc, cam, v)
            if p.z>0:
                xs.append(p.x*W); ys.append(H-p.y*H)
        sx=(max(xs)-min(xs)) if xs else 0
        sy=(max(ys)-min(ys)) if ys else 0
        print(f"VIS {cam.name} {o.name} px {co.x*W:.0f} {H-co.y*H:.0f} size {sx:.1f}x{sy:.1f} z {zmin:.2f} under {under} uz {None if uz is None else round(uz,2)}")
