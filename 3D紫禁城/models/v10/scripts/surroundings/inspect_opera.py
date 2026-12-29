
import bpy
print('--- around changyin 300..327, 280..310 ---')
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    n=0; xs=[]; ys=[]; zs=[]
    for v in o.data.vertices:
        if 300 < v.co.x < 330 and 275 < v.co.y < 310:
            n += 1; xs.append(v.co.x); ys.append(v.co.y); zs.append(v.co.z)
    if n:
        print(o.name, n, round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), round(min(zs),1), round(max(zs),1))
print('mats', sorted(bpy.data.materials.keys()))
