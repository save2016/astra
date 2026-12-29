import sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *
for name in ['Qingyiyuan_lawn']:
 o=bpy.data.objects[name]
 print('lawn',len(o.data.vertices),len(o.data.polygons),o.matrix_world)
 for c in components(o):
  ws=[o.matrix_world@o.data.vertices[i].co for i in c]
  print(len(c),tuple(round(f(p[k] for p in ws),1) for f in (min,max) for k in range(3)))
 bm=bmesh.new();bm.from_mesh(o.data)
 print('nonmanifold',sum(not e.is_manifold for e in bm.edges),'edges',len(bm.edges))
