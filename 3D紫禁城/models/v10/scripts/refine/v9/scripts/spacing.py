import bpy, statistics, math
from mathutils import Vector
pts=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith("V8"):
        p=o.matrix_world.translation
        if -120 < p.x < 30 and 60 < p.y < 108:
            pts.append((p.x,p.y,o.name, max(o.dimensions.x,o.dimensions.y)))
nn=[]
for i,(x,y,n,d) in enumerate(pts):
    best=min(math.hypot(x-a,y-b) for j,(a,b,_,_) in enumerate(pts) if j!=i)
    nn.append(best)
print("n", len(pts), "nn median", round(statistics.median(nn),2), "min", round(min(nn),2), "max", round(max(nn),2))
print("width median", round(statistics.median(d for *_,d in pts),2))
zs=set()
for o in bpy.data.objects:
    if o.name.startswith("V8") and o.type=='MESH':
        zs.add(round(o.location.z,2))
print("z", sorted(zs)[:10])
