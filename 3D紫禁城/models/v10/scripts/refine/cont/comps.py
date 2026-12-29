import bpy, bmesh, sys
name=sys.argv[sys.argv.index('--')+1]
o=bpy.data.objects[name]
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
print(name, 'components', len(comps))
rows=[]
for comp in comps:
    vs=set(v for f in comp for v in f.verts)
    xs=[(o.matrix_world@v.co).x for v in vs]; ys=[(o.matrix_world@v.co).y for v in vs]; zs=[(o.matrix_world@v.co).z for v in vs]
    dx=max(xs)-min(xs); dy=max(ys)-min(ys)
    rows.append((max(dx,dy), len(vs), round(min(xs)), round(max(xs)), round(min(ys)), round(max(ys)), round(min(zs),2), round(max(zs),2), len(comp)))
rows.sort(reverse=True)
for r in rows[:45]:
    print('  span', round(r[0],1), 'verts', r[1], 'x', r[2], r[3], 'y', r[4], r[5], 'z', r[6], r[7], 'faces', r[8])
