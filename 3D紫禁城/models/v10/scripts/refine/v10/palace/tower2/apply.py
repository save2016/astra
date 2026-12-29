
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
s = bpy.context.scene
orig_cam = s.camera
orig_res = (s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage)
print("orig cam", orig_cam.name if orig_cam else None, "res", orig_res, "engine", s.render.engine)
meshes, total = tower2.build()
print("polys", total, {k: len(m.polygons) for k, m in meshes.items()})
tower2.replace_towers(meshes)
# report objects
col = bpy.data.collections["V10_CornerTowers"]
for o in sorted(col.objects, key=lambda o: o.name):
    if "_SW_" in o.name:
        print("obj", o.name, "mesh", o.data.name, "users", o.data.users, "polys", len(o.data.polygons))
print("count objects", len(col.objects))
s.camera = orig_cam
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = orig_res
bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
# renders
for cn in ("Cam_07_CornerTower_Moat", "Cam_01_Aerial_Overview"):
    tower2.render_cam(bpy.data.objects[cn], f"/workspace/Qing_Imperial_Palace/scene/stills_refined/{cn}.png")
c_front = tower2.make_temp_cam("Tmp_Corner_Front", (-376.5, -526.0, 20.5), (-376.5, -476.5, 19.5), lens=35.0)
c_obliq = tower2.make_temp_cam("Tmp_Corner_Oblique", (-418.0, -518.0, 25.0), (-376.5, -476.5, 19.0), lens=35.0)
c_top   = tower2.make_temp_cam("Tmp_Corner_Top", (-376.5, -488.0, 66.0), (-376.5, -476.5, 18.0), lens=42.0)
tower2.render_cam(c_front, tower2.OUT + "/final_front.png")
tower2.render_cam(c_obliq, tower2.OUT + "/final_oblique.png")
tower2.render_cam(c_top, tower2.OUT + "/final_top.png")
print("renders done")
