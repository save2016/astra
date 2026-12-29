
import bpy
from collections import Counter
c=Counter()
for o in bpy.data.objects:
    if o.type!='MESH' or not o.name.startswith(('V4_','V5_','V6_','V7')) or o.name.startswith('V4_Arch'):
        continue
    p=o.matrix_world.translation
    if 128<=p.y<=205 and ((-230<=p.x<=-94) or (14<=p.x<=250)):
        pref=o.name.split('_')[0]+'_'+o.name.split('_')[1] if '_' in o.name else o.name
        c[o.name.rsplit('_',1)[0]] += 1
print(c)
# big dims
big=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith(('V4_','V5_','V6_','V7')):
        p=o.matrix_world.translation
        if 128<=p.y<=205 and -230<=p.x<=250:
            d=max(o.dimensions.x,o.dimensions.y)
            if d>20:
                big.append((o.name, round(p.x), round(p.y), round(d,1)))
print('big', len(big), big[:15])
