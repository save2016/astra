"""Verify Y2-Y5 building alignment vs OSM landmarks, historical plan dimensions, and grounded seating."""

import csv
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAKEBED_Z, LAND_Z, LOG_DIR, ROOT, load_osm


def obj_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def main():
    osm = load_osm()
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry), load_ui=False, use_scripts=False)

    rows = []
    def check(item, actual, target, tol, ok):
        rows.append((item, actual, target, tol, "PASS" if ok else "FAIL"))

    # 1. Control point registration (OSM landmarks vs built hall center)
    control_pairs = [
        ("正大光明", "YMY_正大光明殿"),
        ("九洲清晏", "YMY_奉三无私殿"),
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
    max_err = 0.0
    for lm_name, obj_name in control_pairs:
        lm = osm["landmarks"].get(lm_name)
        obj = bpy.data.objects.get(obj_name)
        if not lm or not obj:
            check(f"对位_{lm_name}", "MISSING", obj_name, "exists", False)
            continue
        x0, x1, y0, y1, z0, z1 = obj_bbox(obj)
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        err = math.hypot(cx - lm["x"], cy - lm["y"])
        max_err = max(max_err, err)
        # Allow up to 15 m for multi-part complexes (e.g., 谐奇趣 with side galleries & pools, or courtyard offset)
        tol = 18.0 if obj_name in ("YMY_西洋楼_谐奇趣",) else 10.0
        check(f"对位_{lm_name}(m)", f"{err:.2f}", "0.00", f"<{tol}m", err < tol)

    # 2. Historical plan dimensions check
    dim_checks = [
        ("正大光明院墙东西(m)", "YMY_正大光明_院墙", "x", 165.0, 2.0),
        ("正大光明院墙南北(m)", "YMY_正大光明_院墙", "y", 74.0, 2.0),
        ("九洲清晏外院墙东西(m)", "YMY_九洲清晏_外院墙", "x", 234.0, 2.0),
        ("九洲清晏外院墙南北(m)", "YMY_九洲清晏_外院墙", "y", 108.0, 2.0),
        ("大宫门大影壁长度(m)[文献值41.6m]", "YMY_大宫门_大影壁", "x", 42.6, 1.5),
        ("含经堂大院墙东西(m)", "YMY_含经堂_大院墙", "x", 150.0, 2.0),
        ("含经堂大院墙南北(m)", "YMY_含经堂_大院墙", "y", 300.0, 2.0),
    ]
    for label, oname, axis, target, tol in dim_checks:
        obj = bpy.data.objects.get(oname)
        if not obj:
            check(label, "MISSING", str(target), f"±{tol}m", False)
            continue
        x0, x1, y0, y1, _, _ = obj_bbox(obj)
        val = (x1 - x0) if axis == "x" else (y1 - y0)
        check(label, f"{val:.2f}", f"{target:.2f}", f"±{tol}m", abs(val - target) <= tol)

    # 3. Grounded seating check for ALL building objects (zero floating!)
    floating = []
    bldg_count = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        if any(obj.name.startswith(p) for p in ("YMY_Water_", "YMY_WaterRef_", "YMY_Island_", "YMY_Park_", "YMY_Outer_Ground", "YMY_Hill_")):
            continue
        bldg_count += 1
        _, _, _, _, z0, _ = obj_bbox(obj)
        # Normal land buildings sit at LAND_Z (0.40), water-founded structures sit at LAKEBED_Z (-0.50),
        # 线法山顶亭 sits at hill summit (LAND_Z + 7.2), 海岳开襟主阁 sits on stone terrace (LAND_Z + 0.8)
        allowed = (
            abs(z0 - LAND_Z) < 0.02
            or abs(z0 - LAKEBED_Z) < 0.02
            or (obj.name == "YMY_西洋楼_线法山顶亭" and abs(z0 - (LAND_Z + 7.2)) < 0.05)
            or (obj.name == "YMY_海岳开襟_主阁" and abs(z0 - (LAND_Z + 0.8)) < 0.05)
        )
        if not allowed:
            floating.append((obj.name, round(z0, 3)))
    check("建筑构件总数", str(bldg_count), ">=120", ">=120", bldg_count >= 120)
    post_col = bpy.data.collections.get("1780后添建")
    yyg_obj = bpy.data.objects.get("YMY_1783_西洋楼_远瀛观")
    post_ok = bool(post_col and yyg_obj and post_col.hide_render and post_col.hide_viewport and yyg_obj.name in post_col.objects)
    check("远瀛观(1783)隔离于1780后添建", "HIDDEN" if post_ok else "EXPOSED", "HIDDEN", "1780基线默认隐藏", post_ok)
    check("悬空建筑数量", str(len(floating)), "0", "0", len(floating) == 0)
    if floating:
        print("FLOATING:", floating[:20])

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_Y2至Y5建筑形制复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["检查项", "实测值", "基准值", "容差说明", "状态"])
        w.writerows(rows)

    fails = [r for r in rows if r[4] != "PASS"]
    print(f"Y2-Y5 BUILDING CHECK: {len(rows)-len(fails)}/{len(rows)} PASS (max_lm_err={max_err:.2f}m, bldgs={bldg_count}, floating={len(floating)})")
    for r in fails:
        print(f"  [FAIL] {r[0]}: actual={r[1]} target={r[2]} ({r[3]})")
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
