import bpy
from mathutils import Vector
for name in ['OuterDefenses_water','Beijing_water']:
    o=bpy.data.objects[name]; me=o.data
    print('==',name,'verts',len(me.vertices),'polys',len(me.polygons))
    for p in me.polygons:
        vs=[o.matrix_world@me.vertices[i].co for i in p.vertices]
        nz=(o.matrix_world.to_3x3()@p.normal).z
        if p.area<2000: continue
        print('  F',p.index,'nv',len(p.vertices),'nz',round(nz,2),'area',round(p.area),'z',round(min(v.z for v in vs),2),round(max(v.z for v in vs),2),'x',round(min(v.x for v in vs)),round(max(v.x for v in vs)),'y',round(min(v.y for v in vs)),round(max(v.y for v in vs)))
# ground faces
for name in ['OuterDefenses_outer_ground','SurroundGround_outer_ground']:
    o=bpy.data.objects[name]; me=o.data
    print('==',name,'verts',len(me.vertices),'polys',len(me.polygons), [s.material.name for s in o.material_slots])
    for p in me.polygons:
        vs=[o.matrix_world@me.vertices[i].co for i in p.vertices]
        nz=(o.matrix_world.to_3x3()@p.normal).z
        print('  F',p.index,'nv',len(p.vertices),'nz',round(nz,2),'area',round(p.area),'z',round(min(v.z for v in vs),2),round(max(v.z for v in vs),2),'x',round(min(v.x for v in vs)),round(max(v.x for v in vs)),'y',round(min(v.y for v in vs)),round(max(v.y for v in vs)))
