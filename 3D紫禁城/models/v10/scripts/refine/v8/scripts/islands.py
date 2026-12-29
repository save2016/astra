import bpy, bmesh
from mathutils import Vector
for name in ['Qingyiyuan_marble','Qingyiyuan_dark_stone','Qingyiyuan_lawn','Qingyiyuan_yellow_tile','Qingyiyuan_red_wood','Qingyiyuan_red_wall']:
    o=bpy.data.objects.get(name)
    if not o: continue
    # connected components via vertices
    me=o.data
    parent=list(range(len(me.vertices)))
    def f(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for e in me.edges:
        a,b=f(e.vertices[0]),f(e.vertices[1])
        if a!=b: parent[a]=b
    groups={}
    for i,v in enumerate(me.vertices):
        groups.setdefault(f(i),[]).append(o.matrix_world @ v.co)
    for g in groups.values():
        xs=[p.x for p in g]; ys=[p.y for p in g]; zs=[p.z for p in g]
        if max(xs)>-140 and min(xs)<60 and max(ys)>60 and min(ys)<280:
            print(name, f"x=[{min(xs):.0f},{max(xs):.0f}] y=[{min(ys):.0f},{max(ys):.0f}] z=[{min(zs):.1f},{max(zs):.1f}] n={len(g)}")
