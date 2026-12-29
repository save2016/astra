
import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
print("FILE", path.split("/")[-1])
for o in bpy.data.objects:
    n=o.name.lower()
    if o.type=="MESH" and ("bridge" in n or "桥" in o.name or "qiao" in n):
        zs=[(o.matrix_world @ v.co).z for v in o.data.vertices]
        print("B", o.name, "verts", len(o.data.vertices), "z", round(min(zs),2), round(max(zs),2), "loc", tuple(round(v,1) for v in o.location))
# marble long thin
