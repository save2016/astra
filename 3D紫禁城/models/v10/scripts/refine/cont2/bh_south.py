import bpy
from mathutils import Vector
from collections import defaultdict
o=bpy.data.objects['Beihai_marble']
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
    cx=sum(xs)/len(xs); cy=sum(ys)/len(ys)
    if cy < -120 and cy > -520 and abs(cx)<180:
        rows.append((cy, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), len(vs)))
rows.sort()
print('south marble comps', len(rows))
for r in rows:
    dx=r[2]-r[1]; dy=r[4]-r[3]
    print('cy %.1f x %.1f:%.1f y %.1f:%.1f z %.2f:%.2f n %d dx %.1f dy %.1f' % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], dx, dy))
