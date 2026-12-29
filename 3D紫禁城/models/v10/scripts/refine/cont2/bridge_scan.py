import bpy
from mathutils import Vector
from collections import defaultdict
for o in bpy.data.objects:
    if o.type!='MESH':
        continue
    if o.name not in ('Beihai_marble','Qingyiyuan_marble','Qingyiyuan_dark_stone','Beihai_dark_stone'):
        continue
    me=o.data
    mw=o.matrix_world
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
    print('OBJ', o.name, 'comps', len(comps))
    rows=[]
    for vs in comps.values():
        xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
        dx=max(xs)-min(xs); dy=max(ys)-min(ys); dz=max(zs)-min(zs)
        # long thin elevated pieces
        if max(dx,dy)>25 and min(dx,dy)<18 and min(zs)>0.4 and max(zs)<16:
            rows.append((round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), round(min(zs),2), round(max(zs),2), len(vs), round(dx,1), round(dy,1)))
    rows.sort()
    print(' long thin', len(rows))
    for r in rows[:40]:
        print('  x %.1f:%.1f y %.1f:%.1f z %.2f:%.2f n %d dx %.1f dy %.1f' % r)
