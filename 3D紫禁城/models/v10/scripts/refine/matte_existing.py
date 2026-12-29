
import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
for m in bpy.data.materials:
    if "water" not in m.name.lower() or not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value = 0.62
            if "Coat Weight" in n.inputs:
                n.inputs["Coat Weight"].default_value = 0.0
            if "Specular IOR Level" in n.inputs:
                n.inputs["Specular IOR Level"].default_value = 0.08
            n.inputs["Metallic"].default_value = 0.0
        if n.type=="VALTORGB":
            for el in n.color_ramp.elements:
                c=el.color
                el.color=(c[0]*0.7, min(1,c[1]*0.85), min(1,c[2]*0.95), 1)
    print("MATTE", m.name)
bpy.ops.wm.save_mainfile()
print("SAVED", path)
