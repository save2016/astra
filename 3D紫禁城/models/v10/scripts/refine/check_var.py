
import bpy
from collections import Counter
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
c=Counter()
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith("Hutong_"):
        c[o.data.name]+=1
print(c)
for me in bpy.data.meshes:
    if me.name.startswith("Hutong"):
        print(me.name, "users", me.users, "mats", [m.name if m else None for m in me.materials], "polys", len(me.polygons))
        mc=Counter(p.material_index for p in me.polygons)
        print("  idx", dict(mc))
for name in ["HutongRoof_Dark","HutongGreyRoof","HutongWall_Warm","OuterGround"]:
    m=bpy.data.materials.get(name)
    if not m:
        print("missing", name); continue
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            print(name, tuple(round(x,3) for x in n.inputs["Base Color"].default_value), "linked", n.inputs["Base Color"].is_linked)
