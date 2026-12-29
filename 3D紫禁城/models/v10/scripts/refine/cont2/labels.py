import bpy
from mathutils import Vector
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.name.startswith('Label') or o.type in {'FONT','CURVE'}:
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        print('LBL', o.name, o.type, 'hide_render', o.hide_render, 'hide_vp', o.hide_viewport, 'loc', tuple(round(v,1) for v in o.matrix_world.translation), 'z', round(min(v.z for v in bb),2), round(max(v.z for v in bb),2), 'xy', round(min(v.x for v in bb),1), round(max(v.x for v in bb),1), round(min(v.y for v in bb),1), round(max(v.y for v in bb),1), 'body', getattr(o.data,'body',None), 'parent', o.parent.name if o.parent else None)
