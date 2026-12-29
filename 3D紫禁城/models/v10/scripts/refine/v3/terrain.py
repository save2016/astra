import sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *
sc=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
prefix='Qingyiyuan' if 'qingyiyuan' in bpy.data.filepath else 'Beihai'
brs=[Q17]+west() if prefix=='Qingyiyuan' else [BEIHAI]
for br in brs:
 row=[]
 for t in [0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1]:
  p=Vector((br['a'][0]+(br['b'][0]-br['a'][0])*t,br['a'][1]+(br['b'][1]-br['a'][1])*t,100))
  hits=[]
  for o in bpy.data.objects:
   if o.type!='MESH': continue
   if not any(k in o.name for k in ['lawn','grass','water','Ground','hill','dark_stone']): continue
   inv=o.matrix_world.inverted()
   ok,loc,nor,idx=o.ray_cast(inv@p,inv.to_3x3()@Vector((0,0,-1)))
   if ok:
    w=o.matrix_world@loc
    hits.append((round(w.z,2),o.name.replace(prefix+'_','')))
  row.append((t,sorted(hits,reverse=True)[:2]))
 print(br['name'],row)
lawn=bpy.data.objects.get(prefix+'_lawn')
if lawn:
 print('lawn components')
 for c in components(lawn):
  ws=[lawn.matrix_world@lawn.data.vertices[i].co for i in c]
  ctr=sum(ws,Vector())/len(ws)
  if prefix=='Qingyiyuan' and ctr.x< -300:
   print(len(c),tuple(round(v,2) for v in ctr),round(min(p.z for p in ws),2),round(max(p.z for p in ws),2))
print('render',sc.render.filepath,sc.render.image_settings.file_format,sc.eevee.taa_render_samples,sc.view_settings.exposure)
