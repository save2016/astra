import bpy
from mathutils import Vector
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type!='FONT':
        continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    zmin=min(v.z for v in bb); zmax=max(v.z for v in bb)
    cx=sum(v.x for v in bb)/8; cy=sum(v.y for v in bb)/8
    hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, (cx, cy, zmax+30), (0,0,-1))
    under = obj.name if hit else '-'
    uz = loc.z if hit else None
    # also sample corners
    unders=[]
    for v in bb:
        h,l,n,i,ob,m = sc.ray_cast(dg, (v.x, v.y, zmax+30), (0,0,-1))
        if h:
            unders.append((ob.name, round(l.z,3)))
    print(f"FONT {o.name} body={o.data.body} z={zmin:.3f}:{zmax:.3f} locz={o.location.z:.3f} hide={o.hide_render} under={under} uz={None if uz is None else round(uz,3)} corners={unders[:4]}")
