
import bpy
from mathutils import Vector

def comps(obj, pred):
    me = obj.data
    # union find on vertices connected by edges, only verts matching pred
    parent = {}
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    def union(a,b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    keep = set()
    for v in me.vertices:
        if pred(v.co):
            keep.add(v.index)
            parent[v.index] = v.index
    for e in me.edges:
        a,b = e.vertices
        if a in keep and b in keep:
            union(a,b)
    groups = {}
    for i in keep:
        groups.setdefault(find(i), []).append(me.vertices[i].co)
    out = []
    for g in groups.values():
        xs=[p.x for p in g]; ys=[p.y for p in g]; zs=[p.z for p in g]
        out.append((len(g), round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), round(min(zs),1), round(max(zs),1)))
    out.sort(key=lambda t: (t[3], t[1]))
    return out

wall = bpy.data.objects['InnerCourt_red_wall']
print('WEST WALL COMPONENTS')
for c in comps(wall, lambda p: p.x < -200):
    if c[0] >= 8:
        print(c)
print('EAST WALL COMPONENTS')
for c in comps(wall, lambda p: p.x > 200):
    if c[0] >= 8:
        print(c)
print('OUTER north wall sample')
ow = bpy.data.objects['OuterDefenses_red_wall']
zs = [v.co for v in ow.data.vertices]
print('outer wall y range', min(p.y for p in zs), max(p.y for p in zs), 'x', min(p.x for p in zs), max(p.x for p in zs))
