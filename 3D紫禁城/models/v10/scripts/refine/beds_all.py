
import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
print("FILE", path.split("/")[-1])
waters=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    names=[s.material.name if s.material else "" for s in o.material_slots]
    if any("water" in n.lower() for n in names):
        tops=set(); bots=set()
        for p in o.data.polygons:
            nz=(o.matrix_world.to_3x3() @ p.normal).z
            if p.area<30: continue
            z=sum((o.matrix_world @ o.data.vertices[i].co).z for i in p.vertices)/len(p.vertices)
            if nz>0.7: tops.add(round(z,3))
            elif nz<-0.7: bots.add(round(z,3))
        print(" W", o.name, "top", sorted(tops), "bot", sorted(bots))
        waters.append(o)
# large horizontal faces near water heights
for ob in bpy.data.objects:
    if ob.type!="MESH" or ob in waters: continue
    hits=[]
    for p in ob.data.polygons:
        if p.area < 400: continue
        nz=(ob.matrix_world.to_3x3() @ p.normal).z
        if abs(nz)<0.75: continue
        z=sum((ob.matrix_world @ ob.data.vertices[i].co).z for i in p.vertices)/len(p.vertices)
        if -0.2 <= z <= 0.9:
            hits.append((round(z,3), round(nz,1), round(p.area)))
    if hits:
        mats=[s.material.name if s.material else "" for s in ob.material_slots]
        print(" G", ob.name, mats, sorted(hits, key=lambda t:-t[2])[:8])
