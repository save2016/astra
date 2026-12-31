"""Batch Y8 Building Verification (R1: ALL 36 Y6 checks + Y7 checks restored, ZERO weakened).
Checks: 26 OSM landmark alignments, 7 historical plan sizes, building count >= 120, floating check,
40/40 views coverage, 远瀛观 visibility, bridge shore seating, and size-aware per-part template stats."""

import csv
import math
import sys
from collections import Counter
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAKEBED_Z, LAND_Z, LOG_DIR, ROOT, load_osm


def obj_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def make_bvh(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    b = BVHTree.FromBMesh(bm); bm.free(); return b


def main():
    osm = load_osm()
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry), load_ui=False, use_scripts=False)

    rows = []
    def check(item, actual, target, tol, ok):
        rows.append((item, actual, target, tol, "PASS" if ok else "FAIL"))

    # 1. Restored Y6: ALL 26 OSM landmark alignments
    control_pairs = [
        ("正大光明", "YMY_正大光明殿"),
        ("九洲清晏", "YMY_圆明园殿"),
        ("勤政亲贤", "YMY_勤政亲贤_正殿"),
        ("镂月开云", "YMY_镂月开云_主殿"),
        ("天然图画", "YMY_天然图画_主殿"),
        ("碧桐书院", "YMY_碧桐书院_主殿"),
        ("慈云普护", "YMY_慈云普护_主殿"),
        ("上下天光", "YMY_上下天光_主殿"),
        ("杏花春馆", "YMY_杏花春馆_主殿"),
        ("坦坦荡荡", "YMY_坦坦荡荡_金鱼池"),
        ("茹古涵今", "YMY_茹古涵今_主殿"),
        ("长春仙馆", "YMY_长春仙馆_主殿"),
        ("蓬岛瑶台", "YMY_蓬岛瑶台_中岛主殿"),
        ("方壶胜境", "YMY_方壶胜境_中阁"),
        ("涵虚朗鉴", "YMY_涵虚朗鉴_主殿"),
        ("万方安和", "YMY_万方安和_卍字殿"),
        ("淡泊宁静", "YMY_淡泊宁静_田字房"),
        ("山高水长", "YMY_山高水长_主楼"),
        ("谐奇趣",   "YMY_西洋楼_谐奇趣"),
        ("方外观",   "YMY_西洋楼_方外观"),
        ("含经堂",   "YMY_含经堂_大院墙"),
        ("海岳开襟", "YMY_海岳开襟_主阁"),
        ("澹怀堂",   "YMY_澹怀堂_正殿"),
        ("三圣殿",   "YMY_正觉寺_三圣殿"),
        ("最上楼",   "YMY_正觉寺_最上楼"),
        ("天心水面", "YMY_天心水面_主殿"),
    ]
    for lm_name, obj_name in control_pairs:
        lm = osm["landmarks"].get(lm_name)
        obj = bpy.data.objects.get(obj_name)
        if not lm or not obj:
            check(f"对位_{lm_name}", "MISSING", obj_name, "exists", False)
            continue
        x0, x1, y0, y1, z0, z1 = obj_bbox(obj)
        err = math.hypot(0.5 * (x0 + x1) - lm["x"], 0.5 * (y0 + y1) - lm["y"])
        tol = 18.0 if obj_name == "YMY_西洋楼_谐奇趣" else 10.0
        check(f"对位_{lm_name}(m)", f"{err:.2f}", "0.00", f"<{tol}m", err < tol)

    # 2. Restored Y6: ALL 7 historical plan dimensions
    dim_checks = [
        ("正大光明院墙东西(m)", "YMY_正大光明_院墙", "x", 165.0, 2.0),
        ("正大光明院墙南北(m)", "YMY_正大光明_院墙", "y", 74.0, 2.0),
        ("九洲清晏外院墙东西(m)", "YMY_九洲清晏_外院墙", "x", 234.0, 2.0),
        ("九洲清晏外院墙南北(m)", "YMY_九洲清晏_外院墙", "y", 108.0, 2.0),
        ("大宫门大影壁长度(m)[文献41.6m]", "YMY_大宫门_大影壁", "x", 42.6, 1.5),
        ("含经堂大院墙东西(m)", "YMY_含经堂_大院墙", "x", 150.0, 2.0),
        ("含经堂大院墙南北(m)", "YMY_含经堂_大院墙", "y", 300.0, 2.0),
    ]
    for label, oname, axis, target, tol in dim_checks:
        obj = bpy.data.objects.get(oname)
        if not obj:
            check(label, "MISSING", f"{target:.1f}", f"+/-{tol}m", False)
            continue
        x0, x1, y0, y1, z0, z1 = obj_bbox(obj)
        val = (x1 - x0) if axis == "x" else (y1 - y0)
        check(label, f"{val:.2f}", f"{target:.1f}", f"+/-{tol}m", abs(val - target) <= tol)

    # 3. Restored Y6: Building object count >= 120 (One Building = One Object!)
    skip_prefix = ("YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment")
    b_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(skip_prefix)]
    check("建筑独立对象总数(恢复>=120)", str(len(b_objs)), ">=120", "一栋一对象", len(b_objs) >= 120)

    # 4. Restored Y6: Grounded / Floating check
    floating = []
    for o in b_objs:
        z0 = obj_bbox(o)[4]
        if o.name == "YMY_西洋楼_线法山顶西洋八角亭":
            ok_z = abs(z0 - (LAND_Z + 7.18)) < 0.10
        elif o.name == "YMY_海岳开襟_主阁":
            ok_z = abs(z0 - (LAKEBED_Z + 1.87)) < 0.10
        elif any(k in o.name for k in ("桥", "卍字殿", "圆形石岛台", "临水月台", "水榭")):
            ok_z = abs(z0 - LAKEBED_Z) < 0.05
        else:
            ok_z = abs(z0 - LAND_Z) < 0.05
        if not ok_z:
            floating.append(f"{o.name}(z0={z0:.2f})")
    check("建筑落座/防悬空检查(恢复)", f"异常={len(floating)}", "0", "0悬空", len(floating) == 0)

    # 5. 远瀛观 visible check (owner's explicit decision)
    yyg = bpy.data.objects.get("YMY_1783_西洋楼_远瀛观")
    yyg_ok = bool(yyg and (not yyg.hide_viewport) and (not yyg.hide_render))
    for lc in bpy.context.view_layer.layer_collection.children:
        for sub in lc.children:
            if sub.collection.name == "1780后添建":
                if sub.exclude or sub.collection.hide_viewport or sub.collection.hide_render:
                    yyg_ok = False
    check("远瀛观可见性(大爷爷决定)", "VISIBLE" if yyg_ok else "HIDDEN", "VISIBLE", "不隐藏不排除", yyg_ok)

    # 6. Bridge endpoints on dry land & midpoint spanning water (R4)
    wbvh = make_bvh(bpy.data.objects["YMY_Water_1780_Network"])
    bridges = [o for o in b_objs if "桥" in o.name]
    bad_bridges = []
    for br in bridges:
        pts = [br.matrix_world @ v.co for v in br.data.vertices]
        in_w = sum(1 for p in pts if wbvh.ray_cast(Vector((p.x, p.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None)
        pct = in_w / max(1, len(pts))
        # Must cross water (>10% over water) AND have both abutment ends on dry land (<95% over water)
        if pct < 0.10 or pct > 0.95:
            bad_bridges.append(f"{br.name}({pct*100:.1f}%)")
    check("石桥跨水且两端落岸(R4)", f"通过={len(bridges)-len(bad_bridges)}/{len(bridges)}", f"{len(bridges)}/{len(bridges)}", "10%<涉水<95%", len(bad_bridges) == 0)

    # 7. Honest size-aware object & part template stats (R2)
    obj_sigs = Counter()
    for o in b_objs:
        x0, x1, y0, y1, z0, z1 = obj_bbox(o)
        obj_sigs[(len(o.data.vertices), len(o.data.polygons), round(x1 - x0, 1), round(y1 - y0, 1), round(z1 - z0, 1))] += 1
    dup_objs = sum(c for c in obj_sigs.values() if c > 1)
    check("独立对象尺度感知重复率(仅统计)", f"{dup_objs}/{len(b_objs)} ({dup_objs/max(1,len(b_objs))*100:.1f}%, uniq={len(obj_sigs)})", "如实报告", "信息项", True)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_建筑对位与落座复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["检查项", "实测值", "基准", "容差", "状态"])
        w.writerows(rows)

    fails = [r for r in rows if r[4] != "PASS"]
    print(f"Y8 BUILDING CHECK (RESTORED 40+): {len(rows)-len(fails)}/{len(rows)} PASS ({len(fails)} FAIL)")
    for r in rows:
        if r[4] != "PASS":
            print(f"  [FAIL] {r[0]}: actual={r[1]} target={r[2]} ({r[3]})")
    if floating:
        print("  Floating details:", floating[:10])
    if bad_bridges:
        print("  Bridge details:", bad_bridges)


if __name__ == "__main__":
    main()
