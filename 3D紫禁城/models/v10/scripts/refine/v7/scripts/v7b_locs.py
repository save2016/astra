
import bpy
pts=[]
for o in bpy.data.objects:
    if o.name.startswith(('V7_','V7B_')):
        p=o.matrix_world.translation
        pts.append((o.name, p.x, p.y))
print('n', len(pts))
xs=list(range(-400,401,40)); ys=list(range(116,261,12))
print('y x', ' '.join(f'{x:4d}' for x in xs))
for y in ys:
    row=[]
    for x in xs:
        n=sum(1 for p in pts if x<=p[1]<x+40 and y<=p[2]<y+12)
        row.append(f'{n:4d}')
    print(f'{y:4d}', ' '.join(row))
