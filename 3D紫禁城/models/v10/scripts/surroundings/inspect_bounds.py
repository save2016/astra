
import bpy
# palace wall inner extents: look at outer defenses red wall vertices near north and west
ow = bpy.data.objects['OuterDefenses_red_wall']
# north wall: vertices with y > 450
north = [v.co for v in ow.data.vertices if v.co.y > 450]
print('north wall y', round(min(p.y for p in north),1), round(max(p.y for p in north),1), 'x', round(min(p.x for p in north),1), round(max(p.x for p in north),1))
west = [v.co for v in ow.data.vertices if v.co.x < -350]
print('west wall x', round(min(p.x for p in west),1), round(max(p.x for p in west),1))
east = [v.co for v in ow.data.vertices if v.co.x > 350]
print('east wall x', round(min(p.x for p in east),1), round(max(p.x for p in east),1))

# anything in NW quadrant
print('--- objects with verts in NW x -370..-210 y 330..470 ---')
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    n = 0
    xs=[]; ys=[]
    for v in o.data.vertices:
        if -370 < v.co.x < -208 and 328 < v.co.y < 475:
            n += 1; xs.append(v.co.x); ys.append(v.co.y)
    if n:
        print(o.name, n, round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1))

print('--- NE x 210..370 y 406..475 ---')
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    n=0; xs=[]; ys=[]
    for v in o.data.vertices:
        if 208 < v.co.x < 375 and 406 < v.co.y < 478:
            n += 1; xs.append(v.co.x); ys.append(v.co.y)
    if n:
        print(o.name, n, round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1))

print('--- cining garden strip x -370..-208 y -6..39 ---')
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    n=0; xs=[]; ys=[]; zs=[]
    for v in o.data.vertices:
        if -370 < v.co.x < -208 and -6 < v.co.y < 39:
            n += 1; xs.append(v.co.x); ys.append(v.co.y); zs.append(v.co.z)
    if n:
        print(o.name, n, round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), round(min(zs),1), round(max(zs),1))
