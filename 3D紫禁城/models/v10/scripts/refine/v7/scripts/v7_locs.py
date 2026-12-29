
import bpy
pts=[]
for o in bpy.data.objects:
  if o.name.startswith('V7_'):
    p=o.matrix_world.translation
    pts.append((o.name, p.x, p.y, o.dimensions.z, o.dimensions.x))
for kind in ('T','SH','FL'):
  sub=[p for p in pts if p[0].startswith('V7_'+kind)]
  xs=list(range(-360,361,40)); ys=list(range(110,251,15))
  print('KIND', kind, len(sub))
  print('y x', ' '.join(f'{x:4d}' for x in xs))
  for y in ys:
    row=[]
    for x in xs:
      n=sum(1 for p in sub if x<=p[1]<x+40 and y<=p[2]<y+15)
      row.append(f'{n:4d}')
    print(f'{y:4d}', ' '.join(row))
  if sub:
    print(' dim z median', sorted(p[3] for p in sub)[len(sub)//2], 'x median', sorted(p[4] for p in sub)[len(sub)//2])
