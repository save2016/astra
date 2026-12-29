
from pathlib import Path
import bpy, sys, os, time, json
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
import v4_lakes
import v4_buildings
import v4_trees_and_gardens

args = sys.argv[sys.argv.index("--") + 1:]
scene_key = args[0]
out_blend = args[1]
render_dir = args[2]
cam_names = args[3:] if len(args) > 3 else []

t0 = time.time()
seed_map = {
    "yuanmingyuan": 401,
    "beihai_xiyuan": 402,
    "qingyiyuan": 403,
    "changchunyuan": 404,
    "jingmingyuan_yuquanshan": 405,
    "jingyiyuan_xiangshan": 406,
    "chengde_bishushanzhuang": 407,
    "nanyuan": 408,
    "jingshan_huangcheng_beijing": 409,
    "forbidden_city_with_gardens": 410,
}
seed = seed_map.get(scene_key, 450)

# Fix any relative font path broken by loading from refine/v4/before/
for fnt in bpy.data.fonts:
    if "NotoSerifCJK" in fnt.filepath:
        fnt.filepath = str(Path(__file__).resolve().parents[4] / "fonts" / "NotoSerifCJK-Bold.ttc")

# 1. Lakes (reshape circular/elliptical lakes, preserve bridges/islands/buildings/matte water)
water_polys, n_lakes = v4_lakes.reshape_scene_lakes(scene_key, seed_base=seed)
t1 = time.time()

# 2. Standalone buildings (roof ridges, finials, tile ribs, dougong, plaques, lattice, marble stairs)
n_bldgs = 0 if scene_key == "forbidden_city_with_gardens" else v4_buildings.enhance_standalone_buildings(scene_key)
t2 = time.time()

# 3. Trees (varied-height detailed species), empty-lawn groves & shrubs, and garden flowers
n_rep, n_add_t, n_add_sh, n_add_fl = v4_trees_and_gardens.upgrade_trees_and_fill_gardens(scene_key, water_polys, seed_base=seed + 100)
t3 = time.time()

# Ensure aerial cameras don't suffer depth-precision water stripes
for o in bpy.data.objects:
    if o.type == "CAMERA" and "aerial" in o.name.lower() and o.data.clip_start < 10.0:
        if scene_key != "forbidden_city_with_gardens":
            o.data.clip_start = 10.0

# Save refined blend
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
t4 = time.time()

# Render inspection cameras
sc = bpy.context.scene
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.resolution_percentage = 65
sc.render.image_settings.file_format = "PNG"
os.makedirs(render_dir, exist_ok=True)

if not cam_names:
    cam_names = sorted(o.name for o in bpy.data.objects if o.type == "CAMERA")

rendered = []
for cname in cam_names:
    co = bpy.data.objects.get(cname)
    if co is None:
        continue
    ct = time.time()
    sc.camera = co
    sc.render.filepath = os.path.join(render_dir, cname + ".png")
    bpy.ops.render.render(write_still=True)
    rendered.append((cname, round(time.time() - ct, 2)))

summary = {
    "scene": scene_key,
    "lakes_reshaped": n_lakes,
    "buildings_enhanced": n_bldgs,
    "trees_replaced": n_rep,
    "trees_added": n_add_t,
    "shrubs_added": n_add_sh,
    "flowers_added": n_add_fl,
    "timing_s": {
        "lakes": round(t1 - t0, 2),
        "buildings": round(t2 - t1, 2),
        "veg": round(t3 - t2, 2),
        "save": round(t4 - t3, 2),
        "total": round(time.time() - t0, 2),
    },
    "rendered": rendered,
}
print("V4_SUMMARY:" + json.dumps(summary, ensure_ascii=False), flush=True)
