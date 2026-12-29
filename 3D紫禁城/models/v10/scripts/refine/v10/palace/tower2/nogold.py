
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
for o in bpy.data.collections["V10_CornerTowers"].objects:
    if o.name.endswith("_gold"):
        o.hide_render = True
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
tower2.render_cam(c1, tower2.OUT + "/close_diag_nogold.png")
