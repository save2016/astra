"""Batch Y1 Verification: Check OSM outline registration, lake areas, islands, walls, and zero subterranean hills."""

import csv
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAND_Z, LOG_DIR, MOD_DIR, WATER_Z, load_osm


def top_area(obj):
    if obj.type != "MESH":
        return 0.0
    return sum(p.area for p in obj.data.polygons if p.normal.z > 0.5)


def z_bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    zs = [p.z for p in pts]
    return min(zs), max(zs)


def xy_bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def main():
    osm = load_osm()
    blend_path = MOD_DIR / "地形与水系.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False, use_scripts=False)

    rows = []
    def check(item, actual, target, tol_desc, passed):
        rows.append((item, actual, target, tol_desc, "PASS" if passed else "FAIL"))

    # 1. Park outline footprint area & bbox vs OSM way:24827108
    base = bpy.data.objects.get("YMY_Park_Footprint_Base")
    osm_area = osm["park_outline"]["area_m2"]
    osm_bb = osm["park_outline"]["bbox"]
    if base:
        mod_area = top_area(base)
        err_pct = abs(mod_area - osm_area) / osm_area * 100.0
        check("外廓总面积(m2)", f"{mod_area:.1f}", f"{osm_area:.1f}", f"err={err_pct:.3f}% (<1%)", err_pct < 1.0)
        x0, x1, y0, y1 = xy_bounds(base)
        bb_err = max(abs(x0 - osm_bb[0]), abs(y0 - osm_bb[1]), abs(x1 - osm_bb[2]), abs(y1 - osm_bb[3]))
        check("外廓包络误差(m)", f"{bb_err:.3f}", "0.000", "<0.5m", bb_err < 0.5)
    else:
        check("外廓对象存在", "MISSING", "YMY_Park_Footprint_Base", "exists", False)

    # 2. Total water net area vs OSM (29 bodies)
    water_objs = [o for o in bpy.data.objects if o.name.startswith("YMY_Water_")]
    mod_water = sum(top_area(o) for o in water_objs)
    osm_water = osm["total_water_area_m2"]
    w_err_pct = abs(mod_water - osm_water) / osm_water * 100.0
    check("园内总水面面积(m2)", f"{mod_water:.1f}", f"{osm_water:.1f}", f"err={w_err_pct:.3f}% (<2%)", w_err_pct < 2.0)

    # 3. Key individual lakes: 福海, 后湖, 绮春园水系, 方河
    key_lakes = [
        ("福海", "rel:18108375"),
        ("绮春园水系", "rel:2826167"),
        ("后湖", "way:40724042"),
        ("方河", "way:210646474"),
    ]
    osm_by_id = {w["id"]: w for w in osm["waters"]}
    for label, oid in key_lakes:
        target_a = osm_by_id[oid]["net_area_m2"]
        matched = [o for o in water_objs if label in o.name]
        act_a = sum(top_area(o) for o in matched)
        ep = abs(act_a - target_a) / target_a * 100.0
        check(f"{label}净水面(m2)", f"{act_a:.1f}", f"{target_a:.1f}", f"err={ep:.3f}% (<2%)", ep < 2.0)

    # 3b. Park land net area check (ensures water basins were cleanly recessed without inverting land)
    land_obj = bpy.data.objects.get("YMY_Park_Land")
    land_a = top_area(land_obj) if land_obj else 0.0
    isl_a = sum(top_area(o) for o in bpy.data.objects if o.name.startswith("YMY_Island_"))
    exp_land = osm_area - osm_water
    land_err = abs((land_a + isl_a) - exp_land) / exp_land * 100.0
    check("陆地与岛屿总净面积(m2)", f"{land_a + isl_a:.1f}", f"{exp_land:.1f}", f"err={land_err:.2f}% (<5%)", land_err < 5.0)

    # 4. Water surface Z alignment
    w_z_err = max(abs(z_bounds(o)[1] - WATER_Z) for o in water_objs) if water_objs else 999.0
    check("水面顶标高误差(m)", f"{w_z_err:.4f}", f"{WATER_Z:.2f}", "<0.01m", w_z_err < 0.01)

    # 5. Islands count & top Z
    isl_objs = [o for o in bpy.data.objects if o.name.startswith("YMY_Island_")]
    check("水系岛屿数量", str(len(isl_objs)), ">=15", ">=15", len(isl_objs) >= 15)
    isl_z_err = max(abs(z_bounds(o)[1] - LAND_Z) for o in isl_objs) if isl_objs else 999.0
    check("岛屿顶标高误差(m)", f"{isl_z_err:.4f}", f"{LAND_Z:.2f}", "<0.01m", isl_z_err < 0.01)

    # 6. Hills grounded strictly at LAND_Z (fixing old model's -21.5 m subterranean bug!)
    hill_objs = [o for o in bpy.data.objects if o.name.startswith("YMY_Hill_")]
    min_hill_z = min(z_bounds(o)[0] for o in hill_objs) if hill_objs else -999.0
    max_hill_z = max(z_bounds(o)[1] for o in hill_objs) if hill_objs else 0.0
    check("堆山数量", str(len(hill_objs)), ">=12", ">=12", len(hill_objs) >= 12)
    check("堆山最低标高(m)", f"{min_hill_z:.3f}", f">={LAND_Z-0.02:.2f}", "零穿底", min_hill_z >= LAND_Z - 0.02)
    check("堆山最高标高(m)", f"{max_hill_z:.2f}", "4.0..12.0", "合理高程", 4.0 <= max_hill_z <= 12.0)

    # 7. Outer & partition walls seated at LAND_Z
    for wname in ("YMY_Outer_Wall", "YMY_Partition_Walls"):
        wo = bpy.data.objects.get(wname)
        if wo:
            z0, z1 = z_bounds(wo)
            check(f"{wname}落座标高(m)", f"{z0:.3f}..{z1:.2f}", f"bot={LAND_Z:.2f}", "gap<0.01m", abs(z0 - LAND_Z) < 0.01)
        else:
            check(f"{wname}存在", "MISSING", wname, "exists", False)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_Y1地形水系复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["检查项", "实测值", "基准值", "容差说明", "状态"])
        w.writerows(rows)

    fails = [r for r in rows if r[4] != "PASS"]
    print(f"Y1 TERRAIN CHECK: {len(rows)-len(fails)}/{len(rows)} PASS")
    for r in rows:
        print(f"  [{r[4]}] {r[0]}: actual={r[1]} target={r[2]} ({r[3]})")
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
