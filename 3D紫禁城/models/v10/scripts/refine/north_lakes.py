
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
for o in bpy.data.objects:
    if o.type!="MESH": continue
    names=[s.material.name if s.material else "" for s in o.material_slots]
    if any("water" in n.lower() for n in names) or "water" in o.name.lower() or "lake" in o.name.lower():
        zs=[]
        for p in o.data.polygons:
            nz=(o.matrix_world.to_3x3() @ p.normal).z
            if nz>0.7 and p.area>5:
                zs.append(round(sum((o.matrix_world @ o.data.vertices[i].co).z for i in p.vertices)/len(p.vertices),3))
        print(o.name, names, "tops", sorted(set(zs))[:8], "loc", tuple(round(v,1) for v in o.location))
print("--- mats ---")
for m in bpy.data.materials:
    if "water" in m.name.lower() or "Water" in m.name:
        print("MAT", m.name)
        for n in m.node_tree.nodes:
            if n.type=="VALTORGB":
                print(" ramp", [tuple(round(c,3) for c in el.color) for el in n.color_ramp.elements])
            if n.type=="BSDF_PRINCIPLED":
                print(" bsdf rough", round(n.inputs["Roughness"].default_value,2), "coat", round(n.inputs["Coat Weight"].default_value,2), "base linked", n.inputs["Base Color"].is_linked, tuple(round(c,3) for c in n.inputs["Base Color"].default_value))
