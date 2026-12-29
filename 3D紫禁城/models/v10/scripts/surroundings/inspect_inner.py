
import bpy
from collections import defaultdict
# bin vertices of InnerCourt meshes by 10m cells, count
objs = [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('InnerCourt')]
cells = defaultdict(int)
for o in objs:
    for v in o.data.vertices:
        x, y, z = v.co
        if (x < -200 or x > 200) and y > -300:
            cells[(int(x//20)*20, int(y//20)*20)] += 1
xs = sorted(set(k[0] for k in cells))
ys = sorted(set(k[1] for k in cells))
print('X', xs)
print('Y', ys)
for y in reversed(ys):
    row = []
    for x in xs:
        c = cells.get((x,y),0)
        row.append(f"{c:5d}")
    print(f"{y:5d} " + " ".join(row))
