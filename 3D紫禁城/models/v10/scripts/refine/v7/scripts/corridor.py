
import bpy
o = bpy.data.objects["Qingyiyuan_dark_stone"]
mw = o.matrix_world
pts = [mw @ v.co for v in o.data.vertices]
# corridor candidates: low z structures near y 90-120
band = [p for p in pts if 85 < p.y < 125 and p.z < 8]
print("band", len(band))
# histogram by x of y range
import collections
cols = collections.defaultdict(list)
for p in band:
    cols[int(p.x // 20) * 20].append(p.y)
for k in sorted(cols):
    ys = cols[k]
    print(k, len(ys), round(min(ys),1), round(max(ys),1))
# also red wood corridor
o = bpy.data.objects["Qingyiyuan_red_wood"]
pts = [o.matrix_world @ v.co for v in o.data.vertices]
band = [p for p in pts if 85 < p.y < 125 and p.z < 10]
cols = collections.defaultdict(list)
for p in band:
    cols[int(p.x // 20) * 20].append((p.y, p.z))
print("red wood")
for k in sorted(cols):
    ys = [a for a,b in cols[k]]
    print(k, len(ys), round(min(ys),1), round(max(ys),1))
