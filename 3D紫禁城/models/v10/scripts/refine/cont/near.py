import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
w=bpy.data.objects['Huangcheng_water']
print('water matrix', [tuple(round(x,3) for x in r) for r in w.matrix_world])
# list water top faces
for p in w.data.polygons:
    nz=(w.matrix_world.to_3x3()@p.normal).z
    if nz>0.7:
        vs=[w.matrix_world@w.data.vertices[i].co for i in p.vertices]
        print('TOPFACE', p.index, 'nverts', len(p.vertices), 'z', round(vs[0].z,3), 'x', round(min(v.x for v in vs),1), round(max(v.x for v in vs),1), 'y', round(min(v.y for v in vs),1), round(max(v.y for v in vs),1), 'area', round(p.area))
wb=[w.matrix_world@Vector(c) for c in w.bound_box]
x0,x1=min(v.x for v in wb)-5, max(v.x for v in wb)+5
y0,y1=min(v.y for v in wb)-5, max(v.y for v in wb)+5
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('Hutong') or o==w: continue
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    ox0,ox1=min(v.x for v in bb), max(v.x for v in bb)
    oy0,oy1=min(v.y for v in bb), max(v.y for v in bb)
    if ox1<x0 or ox0>x1 or oy1<y0 or oy0>y1: continue
    mats=[s.material.name if s.material else '' for s in o.material_slots]
    # faces whose centroid is inside xy range and z between -0.5 and 1.0
    hits=[]
    for p in o.data.polygons:
        c=o.matrix_world@p.center
        if x0<=c.x<=x1 and y0<=c.y<=y1 and -1.5<=c.z<=1.2:
            nz=(o.matrix_world.to_3x3()@p.normal).z
            hits.append((round(c.z,3), round(nz,2), round(p.area), p.material_index))
    print('O', o.name, mats, 'z', round(min(v.z for v in bb),2), round(max(v.z for v in bb),2), 'xy', round(ox0), round(ox1), round(oy0), round(oy1), 'hits', len(hits), sorted(hits, key=lambda t:-t[2])[:8], 'hide', o.hide_render)
# hutongs overlapping
n=0
for o in bpy.data.objects:
    if not o.name.startswith('Hutong'): continue
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    cx=sum(v.x for v in bb)/8; cy=sum(v.y for v in bb)/8
    if x0<=cx<=x1 and y0<=cy<=y1: n+=1
print('hutongs in lake bbox', n)
