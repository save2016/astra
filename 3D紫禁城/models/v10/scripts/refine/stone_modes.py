
import bpy, sys
mode = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/gardens/beihai_xiyuan/beihai_xiyuan.blend")
ob = bpy.data.objects["Beihai_dark_stone"]
print("mods", [m.type for m in ob.modifiers], "shadow", getattr(ob, "visible_shadow", None))
sc=bpy.context.scene
if mode=="noshadowcast":
    ob.visible_shadow = False
elif mode=="nort":
    sc.eevee.use_raytracing = False
elif mode=="hidegrass":
    bpy.data.objects["Beihai_grass"].hide_render = True
elif mode=="solid":
    # replace water with simple darker diffuse, no coat
    m=bpy.data.materials["ImperialWater"]
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value=1.0
            n.inputs["Coat Weight"].default_value=0
            n.inputs["Metallic"].default_value=0
            if "Specular IOR Level" in n.inputs:
                n.inputs["Specular IOR Level"].default_value=0
elif mode=="wire":
    ob.display_type='SOLID'
sc.render.resolution_percentage=50
sc.eevee.taa_render_samples=8
sc.camera=bpy.data.objects["Cam_BH_01_Aerial"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/sm_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode, "rt", sc.eevee.use_raytracing)
