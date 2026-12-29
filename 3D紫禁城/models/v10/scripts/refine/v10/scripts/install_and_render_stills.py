import bpy, os, shutil
from mathutils import Vector

TARGETS = [
    ("beihai_xiyuan", "gardens/beihai_xiyuan/beihai_xiyuan_refined.blend", "gardens/beihai_xiyuan/stills_refined"),
    ("changchunyuan", "gardens/changchunyuan/changchunyuan_refined.blend", "gardens/changchunyuan/stills_refined"),
    ("chengde_bishushanzhuang", "surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang_refined.blend", "surroundings/chengde_bishushanzhuang/stills_refined"),
    ("jingmingyuan_yuquanshan", "gardens/jingmingyuan_yuquanshan/jingmingyuan_yuquanshan_refined.blend", "gardens/jingmingyuan_yuquanshan/stills_refined"),
    ("jingshan_huangcheng_beijing", "surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend", "surroundings/jingshan_huangcheng_beijing/stills_refined"),
    ("jingyiyuan_xiangshan", "gardens/jingyiyuan_xiangshan/jingyiyuan_xiangshan_refined.blend", "gardens/jingyiyuan_xiangshan/stills_refined"),
    ("nanyuan", "surroundings/nanyuan/nanyuan_refined.blend", "surroundings/nanyuan/stills_refined"),
    ("qingyiyuan", "gardens/qingyiyuan/qingyiyuan_refined.blend", "gardens/qingyiyuan/stills_refined"),
    ("yuanmingyuan", "gardens/yuanmingyuan/yuanmingyuan_refined.blend", "gardens/yuanmingyuan/stills_refined"),
]

# 1. Nudge Label_澹宁居 onto open green south shore lawn
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/work/changchunyuan_v10.blend"))
lbl = bpy.data.objects.get("Label_澹宁居")
if lbl:
    lbl.location = Vector((50.0, -370.0, 0.5))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("refine/v10/work/changchunyuan_v10.blend"))

# 2. Check exact final v8/v9 count in qingyiyuan
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/work/qingyiyuan_v10.blend"))
col = bpy.data.collections.get("V7_Vegetation")
v89_rem = len([o for o in col.objects if o.name.startswith(("V8", "V9"))]) if col else 0
print(f"QINGYIYUAN_FINAL_V89: remaining={v89_rem} (removed={924 - v89_rem} / 924 = {100.0*(924-v89_rem)/924:.1f}%)")

# 3. Install into live *_refined.blend and render all stills_refined/
total_rendered = 0
for sname, live_blend, stills_dir in TARGETS:
    src = os.path.abspath(f"refine/v10/work/{sname}_v10.blend")
    dst = os.path.abspath(live_blend)
    shutil.copy2(src, dst)
    os.makedirs(stills_dir, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=dst)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 1248
    sc.render.resolution_y = 702
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    cams = sorted([o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.startswith("Cam_")], key=lambda o: o.name)
    for cam in cams:
        sc.camera = cam
        out_p = os.path.abspath(os.path.join(stills_dir, f"{cam.name}.png"))
        sc.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        total_rendered += 1
    print(f"INSTALLED & RENDERED {sname}: {len(cams)} stills")

# Sync final changchunyuan after render
shutil.copy2(
    os.path.abspath("gardens/changchunyuan/stills_refined/Cam_CC_02_Danningju.png"),
    os.path.abspath("refine/v10/renders/after/changchunyuan_Cam_CC_02_Danningju.png"),
)
print(f"ALL_DONE total_stills={total_rendered}")
