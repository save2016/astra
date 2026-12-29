import bpy, bmesh, sys
args=sys.argv[sys.argv.index('--')+1:]
x0,x1,y0,y1=[float(a) for a in args[:4]]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('Hutong'): continue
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
    out=[]
    for ci,comp in enumerate(comps):
        vs=set(v for f in comp for v in f.verts)
        ws=[o.matrix_world@v.co for v in vs]
        cx=sum(v.x for v in ws)/len(ws); cy=sum(v.y for v in ws)/len(ws)
        if not (x0<=cx<=x1 and y0<=cy<=y1): continue
        xs=[v.x for v in ws]; ys=[v.y for v in ws]; zs=[v.z for v in ws]
        mats=set(f.material_index for f in comp)
        out.append((round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), round(min(zs),2), round(max(zs),2), len(vs), len(comp), tuple(mats)))
    if out:
        print('OBJ', o.name, [s.material.name if s.material else '' for s in o.material_slots], 'n', len(out))
        for r in sorted(out, key=lambda t:(t[2],t[0]))[:80]:
            print('   x', r[0], r[1], 'y', r[2], r[3], 'z', r[4], r[5], 'v', r[6], 'f', r[7], 'm', r[8])
    bm.free()
