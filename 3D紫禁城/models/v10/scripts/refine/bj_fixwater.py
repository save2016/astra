
import bpy
path="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend"
bpy.ops.wm.open_mainfile(filepath=path)
for m in bpy.data.materials:
    if "water" not in m.name.lower(): continue
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value=1.0
            n.inputs["Specular IOR Level"].default_value=0.0
            n.inputs["Coat Weight"].default_value=0.0
    print("fixed", m.name)
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
print("SAVED")
