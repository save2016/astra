
import bpy, sys
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
for ob in bpy.data.objects:
    if ob.type!='MESH':
        continue
    me=ob.data
    hits=[]
    for i,p in enumerate(me.polygons):
        nz=(ob.matrix_world.to_3x3() @ p.normal).normalized().z
        pts=[ob.matrix_world @ me.vertices[vi].co for vi in p.vertices]
        zs=[v.z for v in pts]
        if max(zs) < 0.02 or min(zs) > 0.35:
            continue
        if abs(nz) < 0.7:
            continue
        xs=[v.x for v in pts]; ys=[v.y for v in pts]
        hits.append((round(sum(zs)/len(zs),3), round(nz,2), len(p.vertices), round(p.area,1), round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), i))
    if hits:
        mats=[s.material.name if s.material else '' for s in ob.material_slots]
        print("OBJ", ob.name, mats, "near-water horizontal faces", len(hits))
        for h in sorted(hits, key=lambda t: -t[3])[:12]:
            print("  z,nz,nv,area,x0,x1,y0,y1,i", h)
