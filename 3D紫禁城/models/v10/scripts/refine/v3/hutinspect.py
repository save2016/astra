import sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *
from bpy_extras.object_utils import world_to_camera_view
sc=bpy.context.scene
hs=[o for o in bpy.data.objects if o.type=='MESH' and o.data.name.startswith('Hutong_')]
print('hutongs',len(hs),'objects',len(bpy.data.objects),'meshes',len(bpy.data.meshes))
for m in bpy.data.meshes:
 if m.name.startswith('Hutong_'):
  vs=m.vertices
  print('MESH',m.name,m.users,len(vs),[(round(min(v.co[k] for v in vs),2),round(max(v.co[k] for v in vs),2)) for k in range(3)])
print('scales',Counter(tuple(round(v,2) for v in o.scale) for o in hs).most_common(12))
print('rots',Counter((o.rotation_mode,tuple(round(math.degrees(v),1) for v in o.rotation_euler)) for o in hs).most_common(12))
print('parents',Counter(o.parent.name if o.parent else None for o in hs))
print('z',Counter(round(o.location.z,2) for o in hs))
for axis in [0,1]:
 vals=sorted(set(round(o.location[axis],2) for o in hs))
 print('axis',axis,len(vals),vals[:20],vals[-5:])
 print('diffs',Counter(round(vals[i+1]-vals[i],2) for i in range(len(vals)-1)).most_common(10))
for o in hs[:5]:
 print(o.name,o.data.name,tuple(o.location),tuple(o.scale),o.hide_render,[c.name for c in o.users_collection],dict(o.items()))
for c in sorted([o for o in bpy.data.objects if o.type=='CAMERA'],key=lambda o:o.name):
 print('CAM',c.name,tuple(round(v,1) for v in c.location),'clip',c.data.clip_start)
 vis=[]
 for o in hs:
  q=world_to_camera_view(sc,c,o.location)
  if q.z>0 and 0<q.x<1 and 0<q.y<1:vis.append(o)
 if vis:
  print(' visible',len(vis),'x',min(o.location.x for o in vis),max(o.location.x for o in vis),'y',min(o.location.y for o in vis),max(o.location.y for o in vis))
print('other objects')
pref=Counter(o.name.split('_')[0] for o in bpy.data.objects if o not in hs)
print(pref.most_common(40))
