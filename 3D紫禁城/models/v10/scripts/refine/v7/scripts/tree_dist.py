
import bpy, math
pts=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    nm=o.name
    if nm.startswith(('V4_T','V5_T','V6_QY_T','V6_CD_T')) or 'Blossom' in nm:
        p=o.matrix_world.translation
        pts.append((p.x,p.y,nm))
print('trees', len(pts))
xs=list(range(-400,401,40)); ys=list(range(116,241,12))
print('y x', ' '.join(f'{x:4d}' for x in xs))
for y in ys:
    row=[]
    for x in xs:
        d=min(math.hypot(p[0]-x,p[1]-y) for p in pts)
        row.append(f'{d:4.0f}')
    print(f'{y:4d}', ' '.join(row))
