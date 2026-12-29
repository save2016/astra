
import bpy, sys
mode=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
for m in bpy.data.materials:
    if "water" not in m.name.lower(): continue
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            if mode=="fullrough":
                n.inputs["Roughness"].default_value=1
                n.inputs["Specular IOR Level"].default_value=0
            elif mode=="flat":
                pass
if mode=="flat":
    o=bpy.data.objects["Huangcheng_water"]
    for p in o.data.polygons:
        p.use_smooth=False
    print("smooth", sum(p.use_smooth for p in o.data.polygons), "polys", len(o.data.polygons))
if mode=="normals":
    o=bpy.data.objects["Huangcheng_water"]
    print("smooth", sum(p.use_smooth for p in o.data.polygons), "polys", len(o.data.polygons))
    print("custom", o.data.has_custom_normals)
sc=bpy.context.scene
sc.render.resolution_percentage=40
sc.camera=bpy.data.objects["Cam_SB_05_North_Dianmen"]
sc.render.filepath=f"/workspace/Qing_Imperial_Palace/refine/tests/bjr_{mode}.png"
bpy.ops.render.render(write_still=True)
print("WROTE", mode)
