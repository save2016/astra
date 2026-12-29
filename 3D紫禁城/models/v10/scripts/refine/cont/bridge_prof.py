import bpy, bmesh
from mathutils import Vector
# deck pieces: marble comps whose center is within bridge corridor and z > 3
o=bpy.data.objects['Qingyiyuan_marble']
bm=bmesh.new(); bm.from_mesh(o.data)
seen=set(); comps=[]
bm.faces.ensure_lookup_table()
for f in bm.faces:
    if f.index in seen: continue
    stack=[f]; seen.add(f.index); comp=[]
    while stack:
        cur=stack.pop(); comp.append(cur)
        for e in cur.edges:
            for lf in e.link_faces:
                if lf.index not in seen:
                    seen.add(lf.index); stack.append(lf)
    comps.append(comp)
decks=[]
for comp in comps:
    vs=set(v for f in comp for v in f.verts)
    ws=[o.matrix_world@v.co for v in vs]
    cx=sum(v.x for v in ws)/len(ws); cy=sum(v.y for v in ws)/len(ws)
    if not (90<cx<500 and -580<cy<-500): continue
    xs=[v.x for v in ws]; ys=[v.y for v in ws]; zs=[v.z for v in ws]
    decks.append((cx, cy, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), len(vs)))
print('marble comps', len(decks))
# group by approximate x
decks.sort()
for d in decks[::6]:
    print('  cx %.1f cy %.1f x %.1f..%.1f y %.1f..%.1f z %.2f..%.2f v %d' % d)
# width stats
import collections
print('y span', collections.Counter(round(d[5]-d[4],1) for d in decks).most_common(8))
print('z thickness', collections.Counter(round(d[7]-d[6],2) for d in decks).most_common(8))
# water height
for w in bpy.data.objects:
    if w.type=='MESH' and 'water' in w.name.lower():
        zs=[(w.matrix_world@v.co).z for v in w.data.vertices]
        print('water', w.name, round(min(zs),2), round(max(zs),2))
