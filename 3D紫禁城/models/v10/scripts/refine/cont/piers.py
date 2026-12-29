import bpy, bmesh
o=bpy.data.objects['Qingyiyuan_dark_stone']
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
piers=[]
for comp in comps:
    vs=set(v for f in comp for v in f.verts)
    ws=[o.matrix_world@v.co for v in vs]
    cx=sum(v.x for v in ws)/len(ws); cy=sum(v.y for v in ws)/len(ws)
    if not (120<cx<460 and -580<cy<-500): continue
    xs=[v.x for v in ws]; ys=[v.y for v in ws]; zs=[v.z for v in ws]
    piers.append((round(cx,2), round(cy,2), round(min(xs),2), round(max(xs),2), round(min(ys),2), round(max(ys),2), round(min(zs),2), round(max(zs),2), len(vs)))
piers.sort()
print('piers', len(piers))
for p in piers: print(p)
# deck underside near piers: marble deck pieces y span 9.4
m=bpy.data.objects['Qingyiyuan_marble']
bm=bmesh.new(); bm.from_mesh(m.data)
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
    ws=[m.matrix_world@v.co for v in vs]
    cx=sum(v.x for v in ws)/len(ws); cy=sum(v.y for v in ws)/len(ws)
    if not (90<cx<500 and -580<cy<-500): continue
    ys=[v.y for v in ws]
    if max(ys)-min(ys) < 5: continue
    xs=[v.x for v in ws]; zs=[v.z for v in ws]
    decks.append((round(cx,2), round(cy,2), round(min(xs),2), round(max(xs),2), round(min(ys),2), round(max(ys),2), round(min(zs),2), round(max(zs),2)))
decks.sort()
print('deck slabs', len(decks))
for d in decks: print(d)
