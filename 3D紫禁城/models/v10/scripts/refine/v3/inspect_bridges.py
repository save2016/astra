import sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *
from bpy_extras.object_utils import world_to_camera_view

sc=bpy.context.scene
print('SCENE',sc.name,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)
print('LIBS',[(l.filepath) for l in bpy.data.libraries])
print('TEXTS',[t.name for t in bpy.data.texts])
for o in bpy.data.objects:
 if o.type=='CAMERA':
  print('CAM',o.name,tuple(round(v,2) for v in o.location),'clip',o.data.clip_start,o.data.clip_end,o.data.lens)

if 'qingyiyuan' in bpy.data.filepath:
 prefix='Qingyiyuan'; brs=[Q17]+west()
else:
 prefix='Beihai'; brs=[BEIHAI]

for o in bpy.data.objects:
 if o.type=='MESH':
  print('OBJ',o.name,len(o.data.vertices),'users',o.data.users,'loc',tuple(o.location),'scale',tuple(o.scale),'mats',[m.name if m else None for m in o.data.materials],'mods',[(m.name,m.type) for m in o.modifiers])

for br in brs:
 print('===== BRIDGE',br)
 for o in bpy.data.objects:
  if o.type!='MESH': continue
  if not any(k in o.name for k in ['marble','stone','arch','bridge']): continue
  sel=select(o,br)
  if not sel: continue
  print(' ',o.name,'components',len(sel),'verts',sum(len(c) for c,w in sel))
  sel.sort(key=lambda cw: local(br,sum(cw[1],Vector())/len(cw[1]))[0])
  if o.name.endswith('arches'):
   ws=[p for c,w in sel for p in w]
   print('   arch bounds', [tuple(round(f(p[k] for p in ws),2) for k in range(3)) for f in (min,max)])
   continue
  bins=defaultdict(list)
  for c,ws in sel:
   ctr=sum(ws,Vector())/len(ws)
   t,s,L=local(br,ctr)
   bins[min(9,max(0,int(t*10)))].append((t,s,min(p.z for p in ws),max(p.z for p in ws),len(c)))
  for k in sorted(bins):
   arr=bins[k]
   print('   bin',k,'n',len(arr),'samples',[tuple(round(v,2) for v in x) for x in arr[:3]])
 for c in bpy.data.objects:
  if c.type=='CAMERA':
   pts=[]
   for t in [0,.25,.5,.75,1]:
    p=Vector((br['a'][0]+(br['b'][0]-br['a'][0])*t,br['a'][1]+(br['b'][1]-br['a'][1])*t,1))
    q=world_to_camera_view(sc,c,p)
    pts.append((round(q.x,3),round(1-q.y,3),round(q.z,1)))
   print(' PROJ',c.name,pts)
