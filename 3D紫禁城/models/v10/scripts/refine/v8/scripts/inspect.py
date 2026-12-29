import bpy
from collections import Counter
c=Counter()
for o in bpy.data.objects:
    if o.type=='MESH':
        c[o.name.rsplit('_',1)[0]] += 1
print(sorted(c.items()))
for o in bpy.data.objects:
    if o.type in ('CAMERA','FONT'):
        print(o.type, o.name, tuple(round(v,1) for v in o.location), 'clip', getattr(o.data,'clip_start',None), repr(getattr(o.data,'body','')))
for col in bpy.data.collections: print('COL', col.name, len(col.objects))
# dims of flower beds
import statistics
for pref in ('V5_FL','V6_','V7_FL','V7D_FL','V7_SH','V7D_SH'):
    ds=[max(o.dimensions.x,o.dimensions.y) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(pref)]
    if ds: print(pref, len(ds), round(min(ds),1), round(statistics.median(ds),1), round(max(ds),1))
sc=bpy.context.scene
print('engine', sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage)
