
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
m = bpy.data.materials["GildedGold"]
bsdf = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bsdf.inputs["Metallic"].default_value = 0.0
bsdf.inputs["Roughness"].default_value = 0.8
bsdf.inputs["Base Color"].default_value = (0.8, 0.05, 0.05, 1.0)
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
tower2.render_cam(c1, tower2.OUT + "/close_diag_flatgold.png")
