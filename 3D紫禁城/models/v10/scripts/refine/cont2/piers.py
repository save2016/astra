import bpy
from mathutils import Vector
from collections import defaultdict
m=bpy.data.objects['Qingyiyuan_marble']
me=m.data
mw=m.matrix_world
# connected components
parent=list(range(len(me.vertices)))
def find(a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]]
        a=parent[a]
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
    if max(xs)<150 or min(xs)>430: continue
    if max(ys)<-575 or min(ys)>-505: continue
    rows.append((min(xs),max(xs),min(ys),max(ys),min(zs),max(zs),len(vs)))
rows.sort()
print('marble comps near bridge', len(rows))
for r in rows:
    dx=r[1]-r[0]; dy=r[3]-r[2]
    if dx>80:
        print('BIG x %.1f:%.1f y %.1f:%.1f z %.2f:%.2f n %d' % (r[0],r[1],r[2],r[3],r[4],r[5],r[6]))
    else:
        print('small x %.1f:%.1f y %.1f:%.1f z %.2f:%.2f n %d dx %.1f' % (r[0],r[1],r[2],r[3],r[4],r[5],r[6],dx))
