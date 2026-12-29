import bpy
from mathutils import Vector
# Find marble faces whose center is over the seventeen arch bridge span
m=bpy.data.objects['Qingyiyuan_marble']
me=m.data
mw=m.matrix_world
hits=[]
for p in me.polygons:
    c=mw @ p.center
    if 150 < c.x < 430 and -575 < c.y < -505 and c.z > 1.0:
        hits.append((round(c.x,1), round(c.y,1), round(c.z,2), p.index, len(p.vertices), tuple(round(v,2) for v in (mw.to_3x3() @ p.normal))))
print('deck-like faces', len(hits))
zs={}
for h in hits:
    zs[h[2]]=zs.get(h[2],0)+1
print('z counts', sorted(zs.items())[:40], 'nz', len(zs))
xs=sorted(set(h[0] for h in hits))
print('x range', xs[0] if xs else None, xs[-1] if xs else None, 'unique x', len(xs))
# sample by x bins
from collections import defaultdict
bins=defaultdict(list)
for h in hits:
    bins[int(h[0]//10)*10].append(h[2])
for k in sorted(bins):
    print('bin', k, 'n', len(bins[k]), 'z', round(min(bins[k]),2), round(max(bins[k]),2))
