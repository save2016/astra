import bpy
from mathutils import Vector
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type!='MESH':
        continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    xs=[v.x for v in bb]; ys=[v.y for v in bb]; zs=[v.z for v in bb]
    print(f"{o.name}\tverts={len(o.data.vertices)}\tx={min(xs):.0f}:{max(xs):.0f}\ty={min(ys):.0f}:{max(ys):.0f}\tz={min(zs):.2f}:{max(zs):.2f}\thide={o.hide_render}\tmats={[s.material.name if s.material else '' for s in o.material_slots]}")
