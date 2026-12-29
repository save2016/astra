
import bpy, sys
mode=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
if mode=="hidehc":
    bpy.data.objects["Huangcheng_water"].hide_render=True
elif mode=="hidedark":
    bpy.data.objects["Huangcheng_dark_stone"].hide_render=True
elif mode=="noshadow":
    bpy.context.scene.eevee.use_shadows=False
elif mode=="emit":
    m=bpy.data.materials.new("EmitW")
    m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial")
    em=nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value=(0.02,0.12,0.18,1)
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    for name in ["Huangcheng_water","ImperialGarden_water"]:
        o=bpy.data.objects[name]
        o.data.materials.clear(); o.data.materials.append(m)
sc=bpy.context.scene
sc.render.resolution_percentage=40
sc.camera=bpy.data.objects["Cam_SB_05_North_Dianmen"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/bj_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode)
