
import bpy, sys
args = sys.argv[sys.argv.index("--")+1:]
src, out, mode = args[:3]
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
sc.render.resolution_percentage = 40
sc.eevee.taa_render_samples = 8
waters = [o for o in bpy.data.objects if o.type=='MESH' and any(s.material and 'water' in s.material.name.lower() for s in o.material_slots)]
if mode == "emit":
    m = bpy.data.materials.new("EmitWater")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.02, 0.12, 0.18, 1)
    em.inputs["Strength"].default_value = 1
    nt.links.new(em.outputs[0], outn.inputs["Surface"])
    for o in waters:
        o.data.materials.clear()
        o.data.materials.append(m)
elif mode == "hidewater":
    for o in waters:
        o.hide_render = True
elif mode == "cycles":
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 8
    sc.cycles.device = "CPU"
elif mode == "lift":
    for o in waters:
        o.location.z += 0.4
elif mode == "tri":
    import bmesh
    for o in waters:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
camname = args[3] if len(args)>3 else None
if camname:
    sc.camera = bpy.data.objects[camname]
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out, mode)
