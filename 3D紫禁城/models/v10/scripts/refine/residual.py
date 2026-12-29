
import bpy, bmesh, sys
mode = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/beihai_xiyuan/beihai_xiyuan.blend")
ob = bpy.data.objects["Beihai_dark_stone"]
bm = bmesh.new(); bm.from_mesh(ob.data)
targets=[]
for f in bm.faces:
    nz=(ob.matrix_world.to_3x3() @ f.normal).normalized().z
    zs=[(ob.matrix_world @ v.co).z for v in f.verts]
    if nz>0.9 and abs(sum(zs)/len(zs)-0.21)<0.03 and f.calc_area()>500:
        targets.append(f)
bmesh.ops.inset_region(bm, faces=targets, thickness=2.6, depth=0.0, use_boundary=True, use_even_offset=True)
inner=[f for f in targets if f.is_valid]
for v in set(v for f in inner for v in f.verts):
    v.co.z -= 0.7
bm.to_mesh(ob.data); bm.free()
if mode == "hidestone":
    ob.hide_render = True
elif mode == "emit":
    m = bpy.data.materials.new("EmitWater")
    m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial")
    em=nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value=(0.02,0.10,0.16,1)
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    w=bpy.data.objects["Beihai_water"]
    w.data.materials.clear(); w.data.materials.append(m)
elif mode == "noshadow":
    bpy.context.scene.eevee.use_shadows=False
sc=bpy.context.scene
sc.render.resolution_percentage=50
sc.eevee.taa_render_samples=8
sc.camera=bpy.data.objects["Cam_BH_01_Aerial"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/resid_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode)
