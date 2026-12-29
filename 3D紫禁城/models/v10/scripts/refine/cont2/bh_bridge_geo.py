import bpy
from mathutils import Vector
from collections import defaultdict
# find long white bridge: search marble comps that are long
for name in ['Beihai_marble','Beihai_dark_stone','Beihai_grey_stone']:
    o=bpy.data.objects.get(name)
    if not o: continue
    me=o.data; mw=o.matrix_world
    parent=list(range(len(me.vertices)))
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for e in me.edges:
        ra,rb=find(e.vertices[0]), find(e.vertices[1])
        if ra!=rb: parent[rb]=ra
    comps=defaultdict(list)
    for i,v in enumerate(me.vertices):
        comps[find(i)].append(mw @ v.co)
    rows=[]
    for vs in comps.values():
        xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
        dx=max(xs)-min(xs); dy=max(ys)-min(ys)
        if max(dx,dy)>40 and min(zs)>0.3:
            rows.append((max(dx,dy), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), len(vs)))
    rows.sort(reverse=True)
    print('OBJ', name, 'long', len(rows))
    for r in rows[:15]:
        print('  span %.1f x %.1f:%.1f y %.1f:%.1f z %.2f:%.2f n %d' % r)
