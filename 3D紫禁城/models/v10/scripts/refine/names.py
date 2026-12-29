import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
print("FILE", path.split("/")[-1])
keys=("bridge","桥","qiao","marble","causeway","dyke","堤")
for o in bpy.data.objects:
    n=o.name.lower()
    if any(k in n or k in o.name for k in keys):
        zs=[]
        if o.type=="MESH" and o.data.vertices:
            zs=[(o.matrix_world @ v.co).z for v in o.data.vertices]
        print(" ", o.name, o.type, "verts", len(o.data.vertices) if o.type=="MESH" else 0, "z", (round(min(zs),2), round(max(zs),2)) if zs else None)
