import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type!='MESH': continue
    names=[s.material.name if s.material else '' for s in o.material_slots]
    if not (any('water' in n.lower() for n in names) or 'water' in o.name.lower() or 'lake' in o.name.lower()): continue
    me=o.data
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    xs=[v.x for v in bb]; ys=[v.y for v in bb]; zs=[v.z for v in bb]
    print('W', o.name, 'mesh', me.name, 'users', me.users, 'mats', names, 'verts', len(me.vertices), 'polys', len(me.polygons), 'hide', o.hide_render, o.hide_viewport,
      'bbox x', round(min(xs),1), round(max(xs),1), 'y', round(min(ys),1), round(max(ys),1), 'z', round(min(zs),3), round(max(zs),3), 'coll', [c.name for c in o.users_collection], 'mods', [m.type for m in o.modifiers])
    # z histogram of faces by normal
    from collections import Counter
    c=Counter()
    for p in me.polygons:
        nz=(o.matrix_world.to_3x3()@p.normal).z
        z=sum((o.matrix_world@me.vertices[i].co).z for i in p.vertices)/len(p.vertices)
        kind='up' if nz>0.7 else ('down' if nz<-0.7 else 'side')
        c[(kind, round(z,2), p.material_index)]+=1
    print('   faces', sorted(c.items(), key=lambda t:-t[1])[:15])
    print('   smooth', sum(p.use_smooth for p in me.polygons), 'customnormals', me.has_custom_normals)
print('--- objects overlapping lake bbox (not hutong) ---')
