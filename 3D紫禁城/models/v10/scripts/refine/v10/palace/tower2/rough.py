
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
src = bpy.data.materials["YellowGlazedTile"]
dup = src.copy()
dup.name = "YellowGlazedTile_TowerTest"
bsdf = next(n for n in dup.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bsdf.inputs["Roughness"].default_value = 0.85
bsdf.inputs["Coat Weight"].default_value = 0.0
for o in bpy.data.collections["V10_CornerTowers"].objects:
    if o.name.endswith("yellow_tile") or o.name.endswith("yellow_ridge"):
        o.data = o.data  # shared
        # assign on object slot
        if o.material_slots:
            o.material_slots[0].link = 'OBJECT'
            o.material_slots[0].material = dup
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
tower2.render_cam(c1, tower2.OUT + "/close_diag_rough.png")
