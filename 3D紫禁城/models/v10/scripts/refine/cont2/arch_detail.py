import bpy
o=bpy.data.objects['Qingyiyuan_bridge_arches']
me=o.data
# print vertices of first polygon groups: dump unique x centers of components by clustering x
xs=sorted(v.co.x for v in me.vertices)
# cluster component centers
parent=list(range(len(me.vertices)))
def find(a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]]
        a=parent[a]
    return a
for e in me.edges:
    ra,rb=find(e.vertices[0]), find(e.vertices[1])
    if ra!=rb: parent[rb]=ra
comps={}
for i,v in enumerate(me.vertices):
    comps.setdefault(find(i), []).append(v.co.copy())
centers=[]
for vs in comps.values():
    cx=sum(v.x for v in vs)/len(vs)
    cy=sum(v.y for v in vs)/len(vs)
    centers.append((cx,cy,min(v.z for v in vs), max(v.z for v in vs)))
centers.sort()
# group segments into arches by gaps
arches=[]
cur=[centers[0]]
for c in centers[1:]:
    if c[0]-cur[-1][0] > 2.2:
        arches.append(cur); cur=[c]
    else:
        cur.append(c)
arches.append(cur)
print('arches', len(arches), 'segments per arch', sorted(set(len(a) for a in arches)))
for i,a in enumerate(arches):
    cx=sum(c[0] for c in a)/len(a)
    cy=sum(c[1] for c in a)/len(a)
    print(i, 'cx %.2f cy %.2f z %.2f %.2f segs %d' % (cx, cy, min(c[2] for c in a), max(c[3] for c in a), len(a)))
# one component vertex coords
vs=list(comps.values())[0]
print('sample comp')
for v in vs:
    print(' ', tuple(round(c,2) for c in v))
# materials
print('mats', [s.material.name if s.material else None for s in o.material_slots])
