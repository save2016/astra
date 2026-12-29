import sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *
from mathutils import Matrix

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
isq='qingyiyuan' in bpy.data.filepath
prefix='Qingyiyuan' if isq else 'Beihai'
marble=bpy.data.objects[prefix+'_marble']
dark=bpy.data.objects[prefix+'_dark_stone']
WATER=0.46

class Builder:
 def __init__(self,br):
  self.a=Vector((*br['a'],0)); b=Vector((*br['b'],0))
  self.L=(b-self.a).length
  self.u=(b-self.a)/self.L
  self.n=Vector((-self.u.y,self.u.x,0))
  self.v=[]; self.f=[]
 def p(self,x,s,z):
  return self.a+self.u*x+self.n*s+Vector((0,0,z))
 def strip(self,cols,s0,s1):
  # cols: (x, bottom, top), increasing x
  if len(cols)<2:return
  start=len(self.v)
  for x,lo,hi in cols:
   assert hi>lo,(x,lo,hi)
   for s,z in [(s0,lo),(s1,lo),(s1,hi),(s0,hi)]:
    self.v.append(tuple(self.p(x,s,z)))
  for i in range(len(cols)-1):
   a=start+4*i; b=a+4
   for k in range(4):
    self.f.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
  self.f.append(tuple(start+k for k in [3,2,1,0]))
  e=start+4*(len(cols)-1)
  self.f.append(tuple(e+k for k in range(4)))
 def finish(self,name,mat,existing=None):
  me=bpy.data.meshes.new(name)
  me.from_pydata(self.v,[],self.f); me.update()
  bm=bmesh.new(); bm.from_mesh(me)
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
  bm.to_mesh(me); bm.free()
  me.materials.append(mat)
  if existing:
   old=existing.data
   existing.data=me
   existing.matrix_world=Matrix.Identity(4)
   if old.users==0: bpy.data.meshes.remove(old)
   return existing
  ob=bpy.data.objects.new(name,me)
  marble.users_collection[0].objects.link(ob)
  return ob

def remove(o,indices):
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 vs=[bm.verts[i] for i in indices]
 bmesh.ops.delete(bm,geom=vs,context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()

if isq:
 specs=[dict(Q17,rise=20.0,base=.80,count=17,start=.055,end=.945)]
 for i,br in enumerate(west()):
  specs.append(dict(br,rise=9.0 if i==3 else 6.0,base=.85,count=1,start=.10,end=.90))
else:
 specs=[dict(BEIHAI,rise=14.0,base=.85,count=7,start=.065,end=.95)]

for br in specs:
 for o in [marble,dark]:
  sel=select(o,br)
  idx=[i for c,ws in sel for i in c]
  print('REMOVE',br['name'],o.name,len(sel),len(idx))
  remove(o,idx)

 deck=Builder(br); body=Builder(br); trim=Builder(br)
 L=deck.L; w=br['w']; rise=br['rise']; base=br['base']
 def top(x):
  t=max(0,min(1,x/L))
  return base+rise*math.sin(math.pi*t)
 thick=.65
 N=max(80,int(L/2))
 xs=[L*i/N for i in range(N+1)]
 deck.strip([(x,top(x)-thick,top(x)) for x in xs],-w/2,w/2)
 railw=.45 if L<100 else .4
 for side in [-1,1]:
  s0,s1=sorted([side*(w/2-railw),side*w/2])
  deck.strip([(x,top(x)-.03,top(x)+1.0) for x in xs],s0,s1)

 count=br['count']
 xstart=br['start']*L; xend=br['end']*L
 bay=(xend-xstart)/count
 bottom=.25

 def solid(x0,x1):
  if x1-x0<.001:return
  n=max(1,int((x1-x0)/3))
  cols=[]
  for j in range(n+1):
   x=x0+(x1-x0)*j/n
   hi=top(x)-thick+.08
   cols.append((x,min(bottom,hi-.1),hi))
  body.strip(cols,-w*.46,w*.46)

 solid(0,xstart);solid(xend,L)
 for k in range(count):
  x0=xstart+k*bay; x1=x0+bay
  pier=max(1.6,bay*(.16 if count>1 else .12))
  left=x0+pier/2; right=x1-pier/2
  cx=(left+right)/2; radius=(right-left)/2
  spring=WATER-.04
  # Crown follows the deck, leaving a solid marble band above every opening.
  band=1.15 if L>100 else .85
  crown=top(cx)-thick-band
  # Limit extreme width-to-height? Keep elliptical arches.
  # Reduce the crown if the sloping deck leaves insufficient clearance.
  for j in range(1,100):
   q=-1+2*j/100
   shape=math.sqrt(max(0,1-q*q))
   x=cx+q*radius
   available=top(x)-thick-band-spring
   crown=min(crown,spring+available/shape)
  print('ARCH',br['name'],k+1,'crown',round(crown,2))
  def opening(x):
   q=(x-cx)/radius
   return spring+(crown-spring)*math.sqrt(max(0,1-q*q))
  solid(x0,left);solid(right,x1)
  seg=20
  ax=[left+(right-left)*j/seg for j in range(seg+1)]
  cols=[]
  for x in ax:
   hi=top(x)-thick+.08
   lo=opening(x)
   if lo>hi-.25:
    raise RuntimeError(f'arch intersects deck {br["name"]} {k} {x} {lo} {hi}')
   cols.append((x,lo,hi))
  body.strip(cols,-w*.46,w*.46)

  # Dark stone arch lining, slightly proud of both faces.
  lining=.65 if L>100 else .55
  cols=[]
  for j,x in enumerate(ax):
   lo=opening(x)
   # taper lining near spring to keep it clean
   hi=min(top(x)-thick+.02,lo+lining)
   if hi-lo<.12: hi=lo+.12
   cols.append((x,lo,hi))
  trim.strip(cols,-w*.475,w*.475)

 name=prefix+'_'+br['name']
 deck.finish(name+'_deck',marble.data.materials[0])
 existing=bpy.data.objects.get('Qingyiyuan_bridge_arches') if br['name']=='SeventeenArch' else None
 ob=body.finish('Qingyiyuan_bridge_arches' if existing else name+'_arches',marble.data.materials[0],existing)
 ob['arch_count']=count
 trim.finish(name+'_arch_lining',dark.data.materials[0])
 print('BUILT',br['name'],'arches',count,'length',round(L,2),'rise',rise)

if isq:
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

out=ROOT+'/refine/v3/'+prefix.lower()+'_candidate.blend'
bpy.ops.wm.save_as_mainfile(filepath=out,copy=True)
print('SAVED',out)

if 'apply' in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []):
 target=bpy.data.filepath
 assert target.endswith('_refined.blend'),target
 assert target in (QY,BH,BJ),target
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_mainfile(filepath=target)
 print('APPLIED',target)
