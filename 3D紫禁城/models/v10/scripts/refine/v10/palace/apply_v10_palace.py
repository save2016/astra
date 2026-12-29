import bpy, sys, os
from mathutils import Vector

sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace")
import stage1_corner_towers as st1
import stage2_taihedian as st2
import stage3_interiors as st3

def total_scene_polys():
    return sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.data)

def render_cam(cam_obj, out_path, res_x=1248, res_y=702):
    s = bpy.context.scene
    s.camera = cam_obj
    s.render.resolution_x = res_x
    s.render.resolution_y = res_y
    s.render.resolution_percentage = 100
    s.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

def make_temp_cam(name, loc, target, lens=35.0, clip_start=1.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = clip_start
    cam_data.clip_end = 3500.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return cam_obj

before_polys = total_scene_polys()
print(f"[Master] Before total polys: {before_polys}")

p1 = st1.apply_stage1()
p2 = st2.apply_stage2()
p3_thd, p3_qqg, p3_yxd = st3.apply_stage3()

# Stage 4: Set clip_start on all 15 cameras
clip_map = {
    "Cam_01_Aerial_Overview":    10.0,
    "Cam_02_Central_Axis":       10.0,
    "Cam_03_Taihedian_Detail":    5.0,
    "Cam_04_Meridian_Bridges":   10.0,
    "Cam_05_Inner_Court":        10.0,
    "Cam_06_Imperial_Garden":    10.0,
    "Cam_07_CornerTower_Moat":   10.0,
    "Cam_08_Interior_Taihedian":  1.0,
    "Cam_09_Interior_Qianqing":   1.0,
    "Cam_10_Interior_Yangxin":    0.5,
    "Cam_IG_01_Palace_Aerial":   10.0,
    "Cam_IG_02_Cining_Garden":   10.0,
    "Cam_IG_03_Jianfu_Garden":   10.0,
    "Cam_IG_04_Qianlong_Garden": 10.0,
    "Cam_IG_05_North_Gardens":   10.0,
}
for cname, cs in clip_map.items():
    cam = bpy.data.objects.get(cname)
    if cam and cam.type == 'CAMERA':
        cam.data.clip_start = cs
        print(f"[Stage4] {cname}.clip_start = {cs}")

# Save into the live file (BEFORE creating temp cameras!)
live_path = "/workspace/Qing_Imperial_Palace/scene/forbidden_city_with_gardens_refined.blend"
bpy.ops.wm.save_as_mainfile(filepath=live_path)
after_polys = total_scene_polys()
print(f"[Master] Saved live file: {live_path}")
print(f"[Master] After total polys: {after_polys} (net delta: {after_polys - before_polys:+d})")
print(f"[Master] Component unique polys: CornerTower={p1} (x4 instanced), Taihedian={p2}, Interiors=(THD={p3_thd}, QQG={p3_qqg}, YXD={p3_yxd})")

# Re-render ALL 15 stills in scene/stills_refined/
stills_dir = "/workspace/Qing_Imperial_Palace/scene/stills_refined"
for cname in sorted(clip_map.keys()):
    cam = bpy.data.objects.get(cname)
    if cam:
        out_p = f"{stills_dir}/{cname}.png"
        render_cam(cam, out_p, 1248, 702)
print("[Master] All 15 live stills rendered.")

# Also re-render the updated extra verification views (side views + corner views) into refine/v10/palace/renders/
extra_dir = "/workspace/Qing_Imperial_Palace/refine/v10/palace/renders"
c_thd_s = make_temp_cam("Tmp_THD_Side", (-8.6, -83.5, 12.2), (0.5, -73.8, 12.8), lens=24.0, clip_start=0.8)
c_qqg_s = make_temp_cam("Tmp_QQG_Side", (-7.2, 197.2, 5.6),  (0.6, 205.8, 5.7),  lens=24.0, clip_start=0.5)
c_yxd_s = make_temp_cam("Tmp_YXD_Side", (-101.8, 201.4, 3.85), (-97.6, 205.2, 3.15), lens=26.0, clip_start=0.4)
render_cam(c_thd_s, f"{extra_dir}/interior_taihedian_side.png", 1248, 702)
render_cam(c_qqg_s, f"{extra_dir}/interior_qianqing_side.png", 1248, 702)
render_cam(c_yxd_s, f"{extra_dir}/interior_yangxin_side.png", 1248, 702)
# Copy main after views to renders/ as well for clean before/after pairing
import shutil
for src_name, dst_name in [
    ("Cam_02_Central_Axis.png", "taihedian_cam02_after.png"),
    ("Cam_03_Taihedian_Detail.png", "taihedian_cam03_after.png"),
    ("Cam_07_CornerTower_Moat.png", "corner_cam07_after.png"),
    ("Cam_08_Interior_Taihedian.png", "interior_taihedian_front.png"),
    ("Cam_09_Interior_Qianqing.png", "interior_qianqing_front.png"),
    ("Cam_10_Interior_Yangxin.png", "interior_yangxin_front.png"),
]:
    shutil.copy2(f"{stills_dir}/{src_name}", f"{extra_dir}/{dst_name}")
print("[Master] All extra verification views complete.")
