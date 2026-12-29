
import bpy, bmesh, sys
src, out = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.open_mainfile(filepath=src)
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    mats = [s.material.name if s.material else '' for s in ob.material_slots]
    if not any('DarkStone' in m for m in mats):
        continue
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    targets = []
    for f in bm.faces:
        nz = (ob.matrix_world.to_3x3() @ f.normal).normalized().z
        zs = [(ob.matrix_world @ v.co).z for v in f.verts]
        if nz > 0.9 and abs(sum(zs)/len(zs) - 0.21) < 0.03 and f.calc_area() > 500:
            targets.append(f)
    print(ob.name, "targets", len(targets))
    if not targets:
        bm.free()
        continue
    ret = bmesh.ops.inset_region(bm, faces=targets, thickness=2.6, depth=0.0, use_boundary=True, use_even_offset=True)
    # inner faces are the original faces after inset? Inset keeps original faces as inner.
    inner = [f for f in targets if f.is_valid]
    print(" inner", len(inner), "new faces", len(ret.get("faces", [])))
    verts = set()
    for f in inner:
        for v in f.verts:
            verts.add(v)
    for v in verts:
        v.co.z -= 0.28
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
sc = bpy.context.scene
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 8
sc.camera = bpy.data.objects["Cam_BH_01_Aerial"]
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out)
