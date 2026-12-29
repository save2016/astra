
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
for m in bpy.data.materials:
    if m.name in ("YellowGlazedTile","YellowRidge","GildedGold","PalaceRedWall","CaihuaBlueGreen"):
        print(m.name, "backface_culling", getattr(m, "use_backface_culling", None), "blend", m.surface_render_method if hasattr(m,"surface_render_method") else None)
meshes, total = tower2.build()
tower2.replace_towers(meshes)
# hide ridges and finial to see surfaces
for o in bpy.data.collections["V10_CornerTowers"].objects:
    if o.name.endswith("yellow_ridge") or o.name.endswith("_gold"):
        o.hide_render = True
OUT = tower2.OUT
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
tower2.render_cam(c1, f"{OUT}/close_diag_noridge.png")
c3 = tower2.make_temp_cam("Tmp_Close_High", (-376.5-14, -476.5-14, 40.0), (-376.5, -476.5, 20.0), lens=50.0)
tower2.render_cam(c3, f"{OUT}/close_high_noridge.png")
