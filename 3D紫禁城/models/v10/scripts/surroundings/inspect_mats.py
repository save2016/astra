
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend")
for name in ["HutongGreyWall","HutongGreyRoof","CityGreyBrick","OuterGround","OuterGround.001","StreetEarth"]:
    m = bpy.data.materials.get(name)
    if not m:
        print("MISSING", name); continue
    cols=[]
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=="BSDF_PRINCIPLED":
                cols.append(("base", tuple(round(c,3) for c in n.inputs["Base Color"].default_value), "rough", round(n.inputs["Roughness"].default_value,2)))
            else:
                cols.append(n.type)
    print(name, cols)
# polygon material indices of prototype
me=bpy.data.meshes["HutongCourtyard"]
from collections import Counter
print("IDX", Counter(p.material_index for p in me.polygons))
