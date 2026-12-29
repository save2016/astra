
import bpy
pts=[]
for o in bpy.data.objects:
    if o.name.startswith('V7C_'):
        p=o.matrix_world.translation
        pts.append((p.x,p.y,o.dimensions.z, o.hide_render))
print('n', len(pts), 'hidden', sum(1 for p in pts if p[3]))
if pts:
    print('zdim', min(p[2] for p in pts), max(p[2] for p in pts))
    print('x', min(p[0] for p in pts), max(p[0] for p in pts), 'y', min(p[1] for p in pts), max(p[1] for p in pts))
xs=list(range(-480,481,40)); ys=list(range(116,261,12))
print('y x', ' '.join(f'{x:4d}' for x in xs))
for y in ys:
    row=[]
    for x in xs:
        n=sum(1 for p in pts if x<=p[0]<x+40 and y<=p[1]<y+12)
        row.append(f'{n:4d}')
    print(f'{y:4d}', ' '.join(row))
print('collections', [c.name for c in bpy.data.collections])
