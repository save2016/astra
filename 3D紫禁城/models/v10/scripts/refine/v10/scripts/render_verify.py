import bpy, bmesh, os, math, json
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree

os.makedirs("refine/v10/renders/before", exist_ok=True)
os.makedirs("refine/v10/renders/after", exist_ok=True)
os.makedirs("refine/v10/renders/topdown", exist_ok=True)
os.makedirs("refine/v10/renders/side", exist_ok=True)
os.makedirs("refine/v10/renders/nolabel", exist_ok=True)

def render_cam(cam_obj, out_path, res_x=1248, res_y=702):
    sc = bpy.context.scene
    sc.camera = cam_obj
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)

def make_temp_cam(name, loc, target, ortho=False, ortho_scale=200.0, lens=35.0, clip_start=1.0, clip_end=15000.0):
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = clip_end
    co = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat('-Z', 'Y')
    co.rotation_euler = rot_quat.to_euler()
    return co

def hide_fonts(hide=True):
    for o in bpy.data.objects:
        if o.type == 'FONT':
            o.hide_render = hide
            o.hide_viewport = hide

# Key existing cameras to render before & after
BEFORE_AFTER = {
    "beihai_xiyuan": ["Cam_BH_03_NorthShore"],
    "changchunyuan": ["Cam_CC_02_Danningju"],
    "chengde_bishushanzhuang": ["Cam_CD_03_Lakes"],
    "nanyuan": ["Cam_NY_02_NanHongmen", "Cam_NY_04_Lakes"],
    "qingyiyuan": ["Cam_QY_02_FrontHill", "Cam_QY_03_17ArchBridge"],
    "yuanmingyuan": ["Cam_YM_02_Jiuzhou", "Cam_YM_03_Fuhai"],
    "jingshan_huangcheng_beijing": ["Cam_BJ_01_Aerial"],
}

# Bridge top-down & low side views (scene -> list of (tag, top_loc, top_scale, side_loc, side_target))
BRIDGE_VIEWS = {
    "beihai_xiyuan": [
        ("beihai_wulongting", (-240, 545, 250), 260, (-120, 470, 14), (-240, 550, 3)),
    ],
    "changchunyuan": [
        ("changchunyuan_nw_bridge", (-180, 55, 200), 160, (-135, 35, 10), (-180, 45, 1)),
    ],
    "chengde_bishushanzhuang": [
        ("chengde_b1_b2", (510, -580, 400), 520, (370, -765, 12), (430, -730, 1)),
        ("chengde_b2_side", (605, -390, 220), 180, (550, -370, 12), (610, -385, 1)),
    ],
    "nanyuan": [
        ("nanyuan_lake_bridge_pier", (-100, 145, 300), 360, (-140, 145, 10), (-200, 175, 1)),
        ("nanyuan_pier_side", (0, 150, 180), 120, (35, 130, 9), (0, 150, 1)),
        ("nanyuan_east_gate", (2400, 200, 180), 120, (2455, 170, 15), (2400, 200, 4)),
        ("nanyuan_west_gate", (-2400, 0, 180), 120, (-2455, -30, 15), (-2400, 0, 4)),
    ],
    "yuanmingyuan": [
        ("ym_jiuzhou_bridge", (-420, -515, 220), 200, (-370, -545, 12), (-420, -560, 1)),
        ("ym_fuhai_east_bridge", (720, -75, 320), 360, (660, -165, 14), (720, -180, 1)),
    ],
}

# Orthographic label-free top views for all 9 scenes: (center_x, center_y, ortho_scale)
NOLABEL_TOP = {
    "beihai_xiyuan": (0, -100, 1900),
    "changchunyuan": (0, 0, 1400),
    "chengde_bishushanzhuang": (0, -300, 3200),
    "jingmingyuan_yuquanshan": (0, 0, 1700),
    "jingshan_huangcheng_beijing": (0, 100, 1400),  # Palace + Jingshan closeup ortho!
    "jingyiyuan_xiangshan": (100, 0, 1700),
    "nanyuan": (0, 0, 5200),
    "qingyiyuan": (0, -100, 2100),
    "yuanmingyuan": (100, 0, 2700),
}

# 1. Render BEFORE images (only for cameras in BEFORE_AFTER)
for sname, cams in BEFORE_AFTER.items():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f"refine/v10/before/{sname}_refined.blend"))
    all_cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
    for cname in cams:
        # fallback substring match if exact name differs
        co = all_cams.get(cname)
        if co is None:
            for k, v in all_cams.items():
                if cname.split("_")[2].lower() in k.lower():
                    co = v; break
        if co:
            render_cam(co, f"refine/v10/renders/before/{sname}_{co.name}.png")

# 2. Render AFTER, TOPDOWN, SIDE, and NOLABEL images from work/*_v10.blend
for sname in NOLABEL_TOP.keys():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f"refine/v10/work/{sname}_v10.blend"))
    bpy.context.view_layer.update()
    all_cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
    for cname in BEFORE_AFTER.get(sname, []):
        co = all_cams.get(cname)
        if co is None:
            for k, v in all_cams.items():
                if cname.split("_")[2].lower() in k.lower():
                    co = v; break
        if co:
            render_cam(co, f"refine/v10/renders/after/{sname}_{co.name}.png")

    # Bridge topdown + side views
    for tag, tloc, tscale, sloc, stgt in BRIDGE_VIEWS.get(sname, []):
        tc = make_temp_cam("_tmp_top", tloc, (tloc[0], tloc[1], 0), ortho=True, ortho_scale=tscale)
        render_cam(tc, f"refine/v10/renders/topdown/{tag}_top.png")
        bpy.data.objects.remove(tc, do_unlink=True)
        sc = make_temp_cam("_tmp_side", sloc, stgt, ortho=False, lens=35.0, clip_start=1.0)
        render_cam(sc, f"refine/v10/renders/side/{tag}_side.png")
        bpy.data.objects.remove(sc, do_unlink=True)

    # Label-free ortho top view
    hide_fonts(True)
    cx, cy, oscale = NOLABEL_TOP[sname]
    nc = make_temp_cam("_tmp_nl", (cx, cy, 2000), (cx, cy, 0), ortho=True, ortho_scale=oscale)
    render_cam(nc, f"refine/v10/renders/nolabel/{sname}_nolabel_top.png")
    bpy.data.objects.remove(nc, do_unlink=True)
    hide_fonts(False)

# 3. Also render pkg_v9 palace ortho top view at exact same camera as jingshan_huangcheng_beijing nolabel (0, 100, scale=1400) for overlay check!
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("delivery_refined/pkg_v9/scene/forbidden_city_with_gardens_refined.blend"))
hide_fonts(True)
nc = make_temp_cam("_tmp_fc", (0, 100, 2000), (0, 100, 0), ortho=True, ortho_scale=1400)
render_cam(nc, "refine/v10/renders/nolabel/pkg_v9_palace_top.png")
print("ALL VERIFY RENDERS COMPLETE")
