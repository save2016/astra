
import bpy, sys
args=sys.argv[sys.argv.index("--")+1:]
src, out, dz, cam = args[0], args[1], float(args[2]), args[3]
bpy.ops.wm.open_mainfile(filepath=src)
for o in bpy.data.objects:
    if o.type!="MESH": continue
    names=[s.material.name if s.material else "" for s in o.material_slots]
    if not any("water" in n.lower() for n in names): continue
    me=o.data
    if me.users>1:
        me=me.copy(); o.data=me
    tops=[]
    for p in me.polygons:
        nz=(o.matrix_world.to_3x3() @ p.normal).z
        if nz>0.7 and p.area>20:
            zs=[(o.matrix_world @ me.vertices[i].co).z for i in p.vertices]
            tops.append(sum(zs)/len(zs))
    if not tops: continue
    top=max(tops)
    # only raise the upper surface vertices of this water, if top near 0.24 or generally the highest
    n=0
    for v in me.vertices:
        z=(o.matrix_world @ v.co).z
        if z > top - 0.04:
            v.co.z += dz
            n+=1
    print("RAISE", o.name, "top", round(top,3), "verts", n, "dz", dz)
    me.update()
sc=bpy.context.scene
sc.render.resolution_percentage=55
sc.eevee.taa_render_samples=12
sc.camera=bpy.data.objects[cam]
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
print("WROTE", out)
