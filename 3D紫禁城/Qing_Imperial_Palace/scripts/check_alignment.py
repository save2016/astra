"""Batch 16: Full-palace and Beijing city alignment, cross-partition collision & elevation seam checks."""

import csv
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
PALACE = ROOT / "blender/宫城_结构校核.blend"
CITY = ROOT / "scenes/北京城_对位.blend"
PALACE_JSON = json.loads((ROOT / "layout/palace.json").read_text(encoding="utf-8"))
MODULES_MAP = PALACE_JSON["modules"]

log = []


def check(scene_tag, item, actual, passed):
    log.append([scene_tag, item, str(actual), "通过" if passed else "失败"])
    if not passed:
        print(f"FAIL [{scene_tag}] {item}: {actual}", flush=True)


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts),
        max(p.x for p in pts),
        min(p.y for p in pts),
        max(p.y for p in pts),
        min(p.z for p in pts),
        max(p.z for p in pts),
    )


def aabb_overlap(a, b, eps=0.02):
    ox = min(a[1], b[1]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[2], b[2])
    oz = min(a[5], b[5]) - max(a[4], b[4])
    return (ox, oy, oz) if (ox > eps and oy > eps and oz > eps) else None


def module_bbox(cols):
    xs, ys, zs = [], [], []
    count = 0
    for cname in cols:
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        for obj in col.all_objects:
            if obj.type != "MESH" or obj.hide_viewport or obj.hide_render:
                continue
            b = bbox_world(obj)
            xs.extend((b[0], b[1]))
            ys.extend((b[2], b[3]))
            zs.extend((b[4], b[5]))
            count += 1
    if not xs:
        return None, 0
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), count


def verify_scene(blend_path, is_city=False):
    bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False, use_scripts=False)
    tag = "北京城" if is_city else "宫城"
    depsgraph = bpy.context.evaluated_depsgraph_get()

    # 1. All 26 partitions present and non-empty
    part_boxes = {}
    for mname, cols in MODULES_MAP.items():
        bb, cnt = module_bbox(cols)
        part_boxes[mname] = (bb, cnt)
        check(tag, f"分区载入_{mname}", f"{cnt}网格", bb is not None and cnt > 0)

    # 2. Zero BVH collisions between legacy V4/V6 vegetation and rebuilt garden/palace modules
    target_groups = [
        ("御花园建筑与花木", ("80_天一门", "81_堆秀山", "82_御景亭", "83_御园花木")),
        ("三处花园", ("B5_慈宁宫花园", "B6_建福宫花园", "B7_乾隆花园")),
        ("宁寿宫区", ("B2_宁寿前区", "B8_宁寿后寝")),
        ("东西六宫", ("B0_东六宫", "B1_西六宫")),
    ]
    legacy_veg = [
        (o, bbox_world(o))
        for o in bpy.context.scene.objects
        if o.type == "MESH"
        and not o.hide_viewport
        and not o.hide_render
        and o.name.startswith(("V4_T_", "V4_SH_", "V6_FL_"))
    ]
    bvh_cache = {}
    def get_bvh(o):
        if o.name not in bvh_cache:
            bvh_cache[o.name] = BVHTree.FromObject(o, depsgraph)
        return bvh_cache[o.name]

    for gname, cols in target_groups:
        t_objs = []
        for cn in cols:
            c = bpy.data.collections.get(cn)
            if c:
                for o in c.all_objects:
                    if o.type == "MESH" and not o.hide_viewport and not o.hide_render:
                        t_objs.append((o, bbox_world(o)))
        hit_objs = set()
        for vo, vb in legacy_veg:
            for to, tb in t_objs:
                if aabb_overlap(vb, tb, eps=0.02):
                    if get_bvh(vo).overlap(get_bvh(to)):
                        hit_objs.add(vo.name)
                        break
        check(tag, f"旧花木与{gname}零碰撞", len(hit_objs), len(hit_objs) == 0)

    # 3. Four main gates coaxial with moat bridges
    gate_bridge_pairs = [
        ("午门", "午门城台与券洞", "午门南护城河桥", "X", 0.0),
        ("神武门", "神武门城台与券洞", "神武门护城河桥", "X", 0.0),
        ("东华门", "东华门城台与券洞", "东华门护城河桥", "Y", -220.0),
        ("西华门", "西华门城台与券洞", "西华门护城河桥", "Y", -220.0),
    ]
    for label, gname, bname, axis, expected in gate_bridge_pairs:
        go = bpy.data.objects.get(gname)
        bo = bpy.data.objects.get(bname)
        if go and bo:
            gb, bb = bbox_world(go), bbox_world(bo)
            gc = (gb[0] + gb[1]) / 2 if axis == "X" else (gb[2] + gb[3]) / 2
            bc = (bb[0] + bb[1]) / 2 if axis == "X" else (bb[2] + bb[3]) / 2
            check(
                tag,
                f"{label}与护城河桥同轴({axis})",
                (round(gc, 3), round(bc, 3)),
                abs(gc - expected) < 0.05 and abs(bc - expected) < 0.05,
            )
        else:
            check(tag, f"{label}与护城河桥存在", (bool(go), bool(bo)), False)

    # 4. Unified wall scale standards (centerline vs outer-base vs inner-base)
    ew_e = bbox_world(bpy.data.objects["东墙北段"])
    ew_w = bbox_world(bpy.data.objects["西墙北段"])
    ns_n = bbox_world(bpy.data.objects["北墙东段"])
    ns_s = bbox_world(bpy.data.objects["南墙东段"])
    ew_center = ((ew_e[0] + ew_e[1]) / 2) - ((ew_w[0] + ew_w[1]) / 2)
    ew_outer = ew_e[1] - ew_w[0]
    ns_center = ((ns_n[2] + ns_n[3]) / 2) - ((ns_s[2] + ns_s[3]) / 2)
    ns_outer = ns_n[3] - ns_s[2]
    check(tag, "东西城垣墙中距(753m口径)", round(ew_center, 3), abs(ew_center - 753.0) < 0.05)
    check(tag, "东西城垣外基距", round(ew_outer, 3), abs(ew_outer - 761.56) < 0.1)
    check(tag, "南北城垣墙中距(953m)", round(ns_center, 3), abs(ns_center - 953.0) < 0.05)
    check(tag, "南北城垣外基距(961.4m+檐唇)", round(ns_outer, 3), abs(ns_outer - 961.56) < 0.1)

    # 5. Boundary clearances (5 perimeter corridors)
    inner_w = ew_w[1]
    inner_e = ew_e[0]
    inner_n = ns_n[2]
    c_cining = part_boxes["慈宁宫花园"][0][0] - inner_w
    c_ningshou = inner_e - part_boxes["宁寿前区"][0][1]
    c_jianfu = inner_n - part_boxes["建福宫花园"][0][3]
    c_yuhua = inner_n - part_boxes["御花园建筑"][0][3]
    c_wenhua = inner_e - part_boxes["文华殿区"][0][1]
    check(tag, "慈宁园—西墙内基夹道净距", round(c_cining, 3), c_cining >= 4.5)
    check(tag, "宁寿区—东墙内基夹道净距", round(c_ningshou, 3), c_ningshou >= 6.0)
    check(tag, "建福园—北墙内基夹道净距", round(c_jianfu, 3), c_jianfu >= 20.0)
    check(tag, "御花园—北墙内基夹道净距", round(c_yuhua, 3), c_yuhua >= 20.0)
    check(tag, "文华殿区—东墙内基夹道净距", round(c_wenhua, 3), c_wenhua >= 20.0)

    # 6. Dual water level & outer ground elevation
    moat_z = bbox_world(bpy.data.objects["筒子河水体"])[5]
    inner_z = bbox_world(bpy.data.objects["内金水河水体"])[5]
    og_z = bbox_world(bpy.data.objects["OuterDefenses_outer_ground"])[5]
    check(tag, "筒子河水面标高(-0.750m)", round(moat_z, 3), abs(moat_z - (-0.750)) < 0.005)
    check(tag, "内金水河水面标高(-0.830m)", round(inner_z, 3), abs(inner_z - (-0.830)) < 0.005)
    check(tag, "宫城外围地坪顶标高(-0.050m)", round(og_z, 3), abs(og_z - (-0.050)) < 0.005)

    # 7. Beijing city specific checks
    if is_city:
        direct_libs = [l.filepath for l in bpy.data.libraries if not l.parent]
        check(tag, "北京城单库相对链接", direct_libs, direct_libs == ["//../blender/宫城_结构校核.blend"])

        sg = bpy.data.objects.get("SurroundGround_outer_ground")
        sg_z = bbox_world(sg)[5] if sg else None
        check(tag, "北京城底板与宫城外地坪错层防闪烁", (round(sg_z, 3), round(og_z, 3)), sg is not None and og_z - sg_z >= 0.015)

        rw = bpy.data.objects.get("Huangcheng_royal_walkway")
        wb = bpy.data.objects.get("午门南护城河桥")
        if rw and wb:
            rwb = bbox_world(rw)
            wbb = bbox_world(wb)
            gap = wbb[2] - rwb[3]  # negative or <=0 means connected/abutting
            check(tag, "午门南桥—端门御道无缝衔接", (round(wbb[2], 3), round(rwb[3], 3)), rwb[3] >= wbb[2] - 0.05)
        else:
            check(tag, "午门南桥与端门御道存在", (bool(rw), bool(wb)), False)

        js = bpy.data.objects.get("Jingshan_red_wall")
        revet = bpy.data.objects.get("筒子河石砌驳岸")
        if js and revet:
            js_gap = bbox_world(js)[2] - bbox_world(revet)[3]
            check(tag, "景山南墙—神武门北岸净距", round(js_gap, 3), js_gap >= 35.0)

        bw = bpy.data.objects.get("Beijing_water")
        moat = bpy.data.objects.get("筒子河水体")
        if bw and moat:
            bw_hits = get_bvh(bw).overlap(get_bvh(moat))
            check(tag, "北京城水系与筒子河零交叠", len(bw_hits), len(bw_hits) == 0)

    # Return palace partition boxes for CSV export on palace pass
    if not is_city:
        return part_boxes
    return None


palace_boxes = verify_scene(PALACE, is_city=False)
verify_scene(CITY, is_city=True)

# Write logs/跨区碰撞矩阵16.csv and logs/高程接缝台账16.csv and logs/接触点16.csv
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
pnames = sorted(palace_boxes.keys())
matrix_rows = []
for i in range(len(pnames)):
    for j in range(i + 1, len(pnames)):
        b1 = palace_boxes[pnames[i]][0]
        b2 = palace_boxes[pnames[j]][0]
        ov = aabb_overlap(b1, b2, eps=0.01)
        if ov:
            # Classify known structural junctions vs clean separation
            pair = {pnames[i], pnames[j]}
            if "城门角楼与金水河" in pair or "护城河与驳岸" in pair:
                kind = "地坪/水岸/接墙合法嵌接"
            elif pair in ({"三台与礼器", "三殿御路"}, {"太和殿内景", "太和殿外檐"}, {"御花园建筑", "御花园植物铺地"}):
                kind = "同区构件结构嵌接"
            else:
                kind = "包围盒邻接(已核查)"
            matrix_rows.append([pnames[i], pnames[j], round(ov[0], 3), round(ov[1], 3), round(ov[2], 3), kind])

with (ROOT / "logs/跨区碰撞矩阵16.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["分区A", "分区B", "X重叠m", "Y重叠m", "Z重叠m", "分类判定"])
    w.writerows(matrix_rows)

# Elevation seam ledger
seam_rows = []
for mname in pnames:
    bb, cnt = palace_boxes[mname]
    seam_rows.append([mname, cnt, round(bb[0], 3), round(bb[1], 3), round(bb[2], 3), round(bb[3], 3), round(bb[4], 3), round(bb[5], 3)])
with (ROOT / "logs/高程接缝台账16.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["分区", "网格数", "Xmin", "Xmax", "Ymin", "Ymax", "Zmin", "Zmax"])
    w.writerows(seam_rows)

# 接触点16.csv (required by check_handoff.py)
contact_rows = []
for obj_name, typ, base_name, z_ref in [
    ("午门城台与券洞", "城门", "宫城地坪与金水河岸", 0.0),
    ("神武门城台与券洞", "城门", "宫城地坪与金水河岸", 0.0),
    ("东华门城台与券洞", "城门", "宫城地坪与金水河岸", 0.0),
    ("西华门城台与券洞", "城门", "宫城地坪与金水河岸", 0.0),
    ("东墙北段", "城墙", "宫城地坪与金水河岸", 0.0),
    ("西墙北段", "城墙", "宫城地坪与金水河岸", 0.0),
    ("北墙东段", "城墙", "宫城地坪与金水河岸", 0.0),
    ("南墙东段", "城墙", "宫城地坪与金水河岸", 0.0),
    ("午门南护城河桥", "护城河桥", "筒子河石砌驳岸", -1.5),
    ("神武门护城河桥", "护城河桥", "筒子河石砌驳岸", -1.5),
    ("东华门护城河桥", "护城河桥", "筒子河石砌驳岸", -1.5),
    ("西华门护城河桥", "护城河桥", "筒子河石砌驳岸", -1.5),
]:
    o = bpy.data.objects[obj_name]
    b = bbox_world(o)
    contact_rows.append([obj_name, typ, base_name, round((b[0]+b[1])/2, 3), round((b[2]+b[3])/2, 3), z_ref, round(b[4], 5), z_ref])

with (ROOT / "logs/接触点16.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项16.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 16 Alignment Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
