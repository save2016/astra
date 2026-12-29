
import bpy
from collections import defaultdict
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('ImperialGarden_cypress') or o.name.startswith('ImperialGarden_bark')):
        pts = [(round(v.co.x,1), round(v.co.y,1)) for v in o.data.vertices if abs(v.co.x) > 200]
        # cluster by rounding to 8m
        cl = defaultdict(list)
        for x,y in pts:
            cl[(round(x/15), round(y/15))].append((x,y))
        print(o.name, len(pts))
        for k,v in sorted(cl.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            cx = sum(p[0] for p in v)/len(v); cy = sum(p[1] for p in v)/len(v)
            print('  tree', round(cx,1), round(cy,1), len(v))

# west side south of cining, finer
cells = defaultdict(int)
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith('InnerCourt'):
        for v in o.data.vertices:
            x,y,z = v.co
            if -330 < x < -200 and -60 < y < 60:
                cells[(int(x//10)*10, int(y//10)*10, o.name)] += 1
for k in sorted(cells, key=lambda k:(k[1],k[0],k[2])):
    print(k, cells[k])
print('--- east north ---')
cells = defaultdict(int)
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith('InnerCourt'):
        for v in o.data.vertices:
            x,y,z = v.co
            if 200 < x < 340 and 300 < y < 480:
                cells[(int(x//10)*10, int(y//10)*10)] += 1
for k in sorted(cells, key=lambda k:(k[1],k[0])):
    print(k, cells[k])
print('--- west north ---')
cells = defaultdict(int)
for o in bpy.data.objects:
    if o.type=='MESH':
        for v in o.data.vertices:
            x,y,z = v.co
            if -380 < x < -180 and 320 < y < 490:
                cells[(o.name, int(x//20)*20, int(y//20)*20)] += 1
for k in sorted(cells, key=lambda k:(k[2],k[1],k[0])):
    print(k, cells[k])
