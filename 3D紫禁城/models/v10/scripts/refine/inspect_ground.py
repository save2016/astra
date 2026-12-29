
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend")
for m in bpy.data.materials:
    if any(k in m.name for k in ["Ground","Street","Hutong","Grey","City"]):
        cols=[]
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=="BSDF_PRINCIPLED":
                    cols.append((tuple(round(c,3) for c in n.inputs["Base Color"].default_value), round(n.inputs["Roughness"].default_value,2), "linked" if n.inputs["Base Color"].is_linked else "const"))
        print("MAT", m.name, cols)
hs=[o for o in bpy.data.objects if o.name.startswith("Hutong_")]
print("hutongs", len(hs), "mesh", hs[0].data.name, "users", hs[0].data.users)
rots=set(round(o.rotation_euler.z,3) for o in hs)
scales=set(tuple(round(v,3) for v in o.scale) for o in hs)
print("rots", rots, "scales", scales)
from collections import Counter
print("meshes", Counter(o.data.name for o in hs))
# prototype bounds
me=hs[0].data
xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
print("proto", min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), "polys", len(me.polygons))
