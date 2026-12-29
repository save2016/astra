
import bpy, sys
mode=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
for m in bpy.data.materials:
    if "water" not in m.name.lower(): continue
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            if mode=="matte":
                n.inputs["Roughness"].default_value=0.7
                n.inputs["Coat Weight"].default_value=0.0
                if "Specular IOR Level" in n.inputs:
                    n.inputs["Specular IOR Level"].default_value=0.05
            elif mode=="emit":
                pass
sc=bpy.context.scene
sc.render.resolution_percentage=40
sc.camera=bpy.data.objects["Cam_SB_05_North_Dianmen"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/north_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode)
