import bpy
from mathutils import Vector
o=bpy.data.objects['Qingyiyuan_bridge_arches']
me=o.data
# connected components via vertices
parent=list(range(len(me.vertices)))
def find(a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]]
        a=parent[a]
    return a
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[rb]=ra
for e in me.edges:
    union(e.vertices[0], e.vertices[1])
comps={}
for i,v in enumerate(me.vertices):
    comps.setdefault(find(i), []).append(v.co)
print('components', len(comps), 'verts', len(me.vertices), 'polys', len(me.polygons))
rows=[]
for k,vs in comps.items():
    xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
    rows.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), len(vs)))
rows.sort()
for r in rows:
    print('COMP x %.1f:%.1f y %.1f:%.1f z %.2f:%.2f n %d' % r)
# marble deck near bridge
m=bpy.data.objects.get('Qingyiyuan_marble')
print('marble', m.name if m else None)
