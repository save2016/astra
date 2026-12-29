
import bpy, bmesh, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
waters=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    names=[s.material.name if s.material else "" for s in o.material_slots]
    if not any("water" in n.lower() for n in names): continue
    for p in o.data.polygons:
        nz=(o.matrix_world.to_3x3() @ p.normal).z
        if nz<0.7 or p.area<200: continue
        pts=[o.matrix_world @ o.data.vertices[i].co for i in p.vertices]
        xs=[v.x for v in pts]; ys=[v.y for v in pts]
        waters.append((min(xs), max(xs), min(ys), max(ys)))
print("water boxes", len(waters))

def inside(cx, cy):
    for x0,x1,y0,y1 in waters:
        if x0-2 <= cx <= x1+2 and y0-2 <= cy <= y1+2:
            return True
    return False

for ob in bpy.data.objects:
    if ob.type!="MESH": continue
    mats=[s.material.name if s.material else "" for s in ob.material_slots]
    if not any("DarkStone" in m or "dark" in m.lower() for m in mats):
        continue
    if ob.data.users>1:
        ob.data=ob.data.copy()
    bm=bmesh.new(); bm.from_mesh(ob.data)
    targets=[]
    for f in bm.faces:
        nz=(ob.matrix_world.to_3x3() @ f.normal).z
        if nz<0.8 or f.calc_area()<800: continue
        pts=[ob.matrix_world @ v.co for v in f.verts]
        zs=[v.z for v in pts]
        z=sum(zs)/len(zs)
        if abs(z-0.21)>0.04: continue
        cx=sum(v.x for v in pts)/len(pts); cy=sum(v.y for v in pts)/len(pts)
        if inside(cx, cy):
            targets.append(f)
    if targets:
        print("DEL", ob.name, len(targets), [round(f.calc_area()) for f in targets])
        bmesh.ops.delete(bm, geom=targets, context='FACES')
        bm.to_mesh(ob.data)
    bm.free()
bpy.ops.wm.save_mainfile()
print("SAVED", path)
