from pathlib import Path
p=Path('/workspace/Qing_Imperial_Palace/refine/v3/bridges.py')
s=p.read_text()
a=s.index('if isq:\n # Open water channels')
b=s.index("out=ROOT+'/refine/v3/'")
new=r'''if isq:
 # Open water channels through the West Dyke directly beneath its bridges.
 lawn=bpy.data.objects['Qingyiyuan_lawn']
 bm=bmesh.new();bm.from_mesh(lawn.data)
 for br in west():
  bld=Builder(br); L=bld.L
  seen=set(); aset=set()
  for v in bm.verts:
   if v in seen:continue
   stack=[v];seen.add(v);comp=[]
   while stack:
    cur=stack.pop();comp.append(cur)
    for e in cur.link_edges:
     other=e.other_vert(cur)
     if other not in seen:
      seen.add(other);stack.append(other)
   ctr=sum((v.co for v in comp),Vector())/len(comp)
   if -450 < ctr.x < -300 and max(v.co.z for v in comp)<.8:
    ts=[(v.co-bld.a).dot(bld.u) for v in comp]
    if max(ts)>L*.12 and min(ts)<L*.88:
     aset.update(comp)

  def geom():
   fs={f for v in aset if v.is_valid for f in v.link_faces}
   es={e for f in fs for e in f.edges}
   vs={v for f in fs for v in f.verts}
   return list(vs)+list(es)+list(fs)

  for cut in [L*.12,L*.88]:
   res=bmesh.ops.bisect_plane(bm,geom=geom(),dist=.0001,plane_co=bld.a+bld.u*cut,plane_no=bld.u,clear_inner=False,clear_outer=False)
   for el in res['geom']:
    if isinstance(el,bmesh.types.BMVert):aset.add(el)
    elif isinstance(el,(bmesh.types.BMEdge,bmesh.types.BMFace)):aset.update(el.verts)

  fs={f for v in aset if v.is_valid for f in v.link_faces}
  delete=[f for f in fs if L*.12 < (f.calc_center_median()-bld.a).dot(bld.u) < L*.88]
  bmesh.ops.delete(bm,geom=delete,context='FACES')
  loose=[v for v in bm.verts if not v.link_faces]
  if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
  boundary=[e for e in bm.edges if e.is_boundary]
  if boundary:
   res=bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
   for f in res['faces']:f.material_index=0

bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bm.to_mesh(lawn.data);bm.free();lawn.data.update()
print('LAWN',len(lawn.data.vertices),[m.name for m in lawn.data.materials])

'''
s=s[:a]+new+s[b:]
s=s.replace("rise=24.0","rise=20.0")
s=s.replace("count=1 if i==3 else 3,start=.06,end=.94","count=1,start=.10,end=.90")
p.write_text(s)
