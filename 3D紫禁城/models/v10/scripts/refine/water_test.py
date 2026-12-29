
import bpy, sys
args = sys.argv[sys.argv.index("--")+1:]
src, out, mode = args
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
sc.render.resolution_percentage = 40
sc.eevee.taa_render_samples = 8
if mode == "noshadow":
    sc.eevee.use_shadows = False
elif mode == "rough":
    for m in bpy.data.materials:
        if "water" in m.name.lower() and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = 0.55
                    if "Coat Weight" in n.inputs:
                        n.inputs["Coat Weight"].default_value = 0.0
                    if "Specular IOR Level" in n.inputs:
                        n.inputs["Specular IOR Level"].default_value = 0.15
elif mode == "nocoat":
    for m in bpy.data.materials:
        if "water" in m.name.lower() and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Coat Weight"].default_value = 0.0
elif mode == "dark":
    for m in bpy.data.materials:
        if "water" in m.name.lower() and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = 0.45
                    n.inputs["Coat Weight"].default_value = 0.05
                    n.inputs["Metallic"].default_value = 0.0
                    # disconnect base color and set deeper blue-green
                    for l in list(m.node_tree.links):
                        if l.to_socket == n.inputs["Base Color"]:
                            m.node_tree.links.remove(l)
                    n.inputs["Base Color"].default_value = (0.015, 0.09, 0.13, 1)
cam = bpy.data.objects.get("Cam_BH_01_Aerial") or sc.camera
sc.camera = cam
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out, mode)
