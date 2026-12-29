
import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
print("FILE", path.split("/")[-1])
for o in bpy.data.objects:
    if o.type!="MESH": continue
    names=[s.material.name if s.material else "" for s in o.material_slots]
    if not any("water" in n.lower() for n in names): continue
    ups=set(); downs=set()
    for p in o.data.polygons:
        nz=(o.matrix_world.to_3x3() @ p.normal).z
        zs=[(o.matrix_world @ o.data.vertices[i].co).z for i in p.vertices]
        if p.area < 20: continue
        if nz>0.7: ups.add(round(sum(zs)/len(zs),3))
        elif nz<-0.7: downs.add(round(sum(zs)/len(zs),3))
    print(" ", o.name, "users", o.data.users, "top", sorted(ups)[:6], "bot", sorted(downs)[:6], "locz", round(o.location.z,3))
