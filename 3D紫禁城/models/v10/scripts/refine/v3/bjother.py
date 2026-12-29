import sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *
for o in bpy.data.objects:
 if o.type=='MESH' and o.data.name.startswith('Hutong_'):continue
 if o.type in {'MESH','CURVE','FONT'}:
  cs=[o.matrix_world@Vector(c) for c in o.bound_box]
  print(o.name,o.type,tuple(round(f(p[k] for p in cs)) for f in (min,max) for k in range(3)),o.hide_render)
