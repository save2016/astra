import bpy
from mathutils import Vector
for tag,path in [('x','')]:
    pass
o=bpy.data.objects['Huangcheng_dark_stone']
me=o.data
print('verts', len(me.vertices), 'polys', len(me.polygons))
for p in me.polygons:
    if p.area<5000: continue
    vs=[o.matrix_world@me.vertices[i].co for i in p.vertices]
    nz=(o.matrix_world.to_3x3()@p.normal).z
    print('F', p.index, 'nv', len(p.vertices), 'nz', round(nz,2), 'area', round(p.area), 'z', round(min(v.z for v in vs),3), round(max(v.z for v in vs),3), 'x', round(min(v.x for v in vs)), round(max(v.x for v in vs)), 'y', round(min(v.y for v in vs)), round(max(v.y for v in vs)))
# check if big faces have holes: compare area to bbox
