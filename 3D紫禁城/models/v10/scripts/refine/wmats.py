
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
for m in bpy.data.materials:
    if "water" not in m.name.lower(): continue
    print("MAT", m.name, "users", m.users)
    for n in m.node_tree.nodes:
        print(" ", n.type, n.name)
        if n.type=="BSDF_PRINCIPLED":
            for inp in n.inputs:
                if inp.is_linked or inp.name in ("Roughness","Coat Weight","Metallic","Specular IOR Level","Alpha","Transmission Weight"):
                    print("   ", inp.name, "linked", inp.is_linked, getattr(inp, "default_value", None) if not hasattr(inp.default_value, "__len__") else tuple(round(c,3) for c in inp.default_value) if hasattr(inp.default_value,"__len__") else inp.default_value)
        if n.type=="VALTORGB":
            print("   ramp", [tuple(round(c,3) for c in el.color) for el in n.color_ramp.elements])
        if n.type=="TEX_WAVE":
            print("   wave", n.wave_type, "scale", n.inputs["Scale"].default_value, "dist", n.inputs["Distortion"].default_value)
        if n.type=="BUMP":
            print("   bump", n.inputs["Strength"].default_value)
    for l in m.node_tree.links:
        print("  LINK", l.from_node.type, l.from_socket.name, "->", l.to_node.type, l.to_socket.name)
