import sys, random
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *

rng=random.Random(1780)
hs=sorted([o for o in bpy.data.objects if o.type=='MESH' and o.data and o.data.name in ['Hutong_'+c for c in 'ABCDEF']],key=lambda o:o.name)
before_meshes=len(bpy.data.meshes)
street=bpy.data.objects['Beijing_street']
streets=[]
for c in components(street):
 ws=[street.matrix_world@street.data.vertices[i].co for i in c]
 streets.append((min(p.x for p in ws),max(p.x for p in ws),min(p.y for p in ws),max(p.y for p in ws)))

def inside_rect(x,y,r,m):
 return r[0]-m<x<r[1]+m and r[2]-m<y<r[3]+m

def allowed(x,y,m=23):
 if y < -1940:
  if not (-3560+65+m<x<3300-65-m and -5100+65+m<y):return False
 else:
  if not (-3500+65+m<x<3200-65-m and y<3500-65-m):return False
 if abs(y+1940)<65+m:return False
 if inside_rect(x,y,(-1700,1500,-1030,1870),55+m):return False
 if inside_rect(x,y,(-470,470,-1500,-1030),35+m):return False
 if y>1870 and abs(x)<45+m:return False
 if y<-1500 and abs(x)<50+m:return False
 for r in streets:
  if inside_rect(x,y,r,m+3):return False
 return True

# Irregular neighborhoods, each with its own orientation and curved lanes.
CELL=540.0
districts={}
angles=[-58,-36,-17,14,33,52,76,-76]
for i in range(-8,8):
 for j in range(-11,8):
  cx=(i+.5+rng.uniform(-.28,.28))*CELL
  cy=(j+.5+rng.uniform(-.28,.28))*CELL
  districts[i,j]=dict(c=(cx,cy),angle=math.radians(rng.choice(angles)),
    curve=rng.choice([-1,1])*rng.uniform(.00025,.00065),
    lane=rng.uniform(6,14),
    plaza=rng.random()<.38,
    px=rng.uniform(-90,90),py=rng.uniform(-90,90))

# Ensure adjacent neighborhoods have clearly different orientations.
for (i,j),d in districts.items():
 prev=[]
 for k in [(i-1,j),(i,j-1),(i-1,j-1),(i-1,j+1)]:
  if k in districts:prev.append(districts[k]['angle'])
 def sep(a,b):
  v=abs((a-b)%math.pi)
  return min(v,math.pi-v)
 choices=[math.radians(a) for a in angles]
 good=[a for a in choices if all(sep(a,b)>math.radians(24) for b in prev)]
 d['angle']=rng.choice(good or choices)

def boundary_distance(key,x,y):
 cx,cy=districts[key]['c']
 best=1e9
 i,j=key
 for di in range(-2,3):
  for dj in range(-2,3):
   if di==0 and dj==0:continue
   other=districts.get((i+di,j+dj))
   if not other:continue
   ox,oy=other['c']
   dx,dy=ox-cx,oy-cy
   dist=math.hypot(dx,dy)
   # Signed distance to the perpendicular bisector.
   sd=((ox+cx)/2-x)*(dx/dist)+((oy+cy)/2-y)*(dy/dist)
   best=min(best,sd)
 return best

placements=[]
for key,d in districts.items():
 cx,cy=d['c']
 if not (-3700<cx<3500 and -5300<cy<3700):continue
 ang=d['angle'];ca=math.cos(ang);sa=math.sin(ang)
 R=CELL*.95
 v=-R+rng.uniform(0,20)
 row=0
 while v<R:
  rowscale=rng.choice([.72,.82,.92,1.0,1.08,1.16])
  u=-R+rng.uniform(0,35)
  col=0
  nextgap=rng.randint(3,7)
  while u<R:
   sx=rng.uniform(.68,1.18)
   sy=max(.65,min(1.2,rowscale*rng.uniform(.9,1.08)))
   width=38.5*sx
   uc=u+width/2
   vc=v+16*rowscale
   bend=d['curve']*(uc*uc)
   vv=vc+bend
   x=cx+ca*uc-sa*vv
   y=cy+sa*uc+ca*vv
   theta=ang+math.atan(2*d['curve']*uc)+rng.uniform(-.045,.045)
   if rng.random()<.18:theta+=math.pi
   skip=False
   if boundary_distance(key,x,y)<d['lane']+15:skip=True
   if not skip and not allowed(x,y,23*max(sx,sy,.85)):skip=True
   if d['plaza'] and ((uc-d['px'])/65)**2+((vc-d['py'])/48)**2<1:skip=True
   if rng.random()<.025:skip=True
   if not skip:
    placements.append((x,y,theta,sx,sy,rng.uniform(.85,1.18)))
   u+=width+rng.uniform(4,9)
   col+=1
   if col==nextgap:
    u+=rng.uniform(22,38)
    nextgap=col+rng.randint(3,7)
  v+=32*rowscale+rng.uniform(5,10)
  row+=1
  if rng.random()<.22:
   v+=rng.uniform(18,32)

print('placements',len(placements),'original',len(hs))

# Remove accidental overlaps between neighboring rotated rows.
spatial={}
kept=[]
def corners(p):
 x,y,t,sx,sy,sz=p
 ca,sa=math.cos(t),math.sin(t)
 hw,hd=19.3*sx,16.5*sy
 return [(x+ca*a-sa*b,y+sa*a+ca*b) for a,b in [(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)]]

def overlap(p,q):
 a=corners(p);b=corners(q)
 for t in [p[2],p[2]+math.pi/2,q[2],q[2]+math.pi/2]:
  ax,ay=math.cos(t),math.sin(t)
  pa=[x*ax+y*ay for x,y in a];qa=[x*ax+y*ay for x,y in b]
  if max(pa)<=min(qa)+.5 or max(qa)<=min(pa)+.5:return False
 return True

removed_overlap=0
for p in placements:
 gx,gy=math.floor(p[0]/60),math.floor(p[1]/60)
 hit=False
 for dx in [-1,0,1]:
  for dy in [-1,0,1]:
   for q in spatial.get((gx+dx,gy+dy),[]):
    if (p[0]-q[0])**2+(p[1]-q[1])**2<60**2 and overlap(p,q):
     hit=True;break
   if hit:break
  if hit:break
 if hit:
  removed_overlap+=1
 else:
  kept.append(p);spatial.setdefault((gx,gy),[]).append(p)
placements=kept
print('overlap removed',removed_overlap,'kept',len(placements))

# Reuse linked objects; shuffle to retain the existing distribution of variants.
rng.shuffle(hs)
if len(placements)>len(hs):
 # Avoid increasing object count: omit a small random subset if necessary.
 rng.shuffle(placements)
 placements=placements[:len(hs)]

for idx,o in enumerate(hs):
 if idx>=len(placements):
  bpy.data.objects.remove(o,do_unlink=True)
  continue
 x,y,t,sx,sy,sz=placements[idx]
 o.location.x=x;o.location.y=y
 o.rotation_euler.z=t
 o.scale=(sx,sy,sz)

remaining=[o for o in bpy.data.objects if o.type=='MESH' and o.data and o.data.name in ['Hutong_'+c for c in 'ABCDEF']]
print('remaining',len(remaining),'meshes',before_meshes,len(bpy.data.meshes))
print(Counter(o.data.name for o in remaining))
assert len(bpy.data.meshes)==before_meshes
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/refine/v3/beijing_candidate.blend',copy=True)

if 'apply' in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []):
 target=bpy.data.filepath
 assert target.endswith('_refined.blend'),target
 assert target in (QY,BH,BJ),target
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_mainfile(filepath=target)
 print('APPLIED',target)
