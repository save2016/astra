
import bpy
from collections import Counter
rows=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    nm=o.name
    if not (nm.startswith(('V4_T','V5_T','V6_QY_T')) or 'Blossom' in nm):
        continue
    p=o.matrix_world.translation
    if -280 <= p.x <= 40 and 115 <= p.y <= 190:
        rows.append((nm, round(p.x,1), round(p.y,1), round(p.z,1), round(o.dimensions.z,1), round(o.dimensions.x,1), o.hide_render, o.data.name))
print('near', len(rows))
print(Counter(r[0].split('_')[0]+'_'+r[0].split('_')[1] for r in rows))
for r in sorted(rows, key=lambda r: (r[2], r[1]))[:80]:
    print(r)
