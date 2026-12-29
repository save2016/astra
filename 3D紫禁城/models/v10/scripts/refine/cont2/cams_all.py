import bpy
sc=bpy.context.scene
print('ENGINE', sc.render.engine, 'res', sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage)
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type=='CAMERA':
        c=o.data
        print('CAM', o.name, 'loc', tuple(round(v,1) for v in o.matrix_world.translation), 'lens', c.lens, 'clip', c.clip_start, c.clip_end, 'type', c.type, 'ortho', c.ortho_scale)
for o in bpy.data.objects:
    if o.type=='MESH' and ('water' in o.name.lower() or 'lake' in o.name.lower() or 'moat' in o.name.lower() or 'river' in o.name.lower()):
        bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
        print('WATER', o.name, 'z', round(min(v.z for v in bb),3), round(max(v.z for v in bb),3), 'verts', len(o.data.vertices), 'mats', [s.material.name if s.material else '' for s in o.material_slots], 'hide', o.hide_render)
