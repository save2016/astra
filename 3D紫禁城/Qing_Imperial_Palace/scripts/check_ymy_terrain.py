"""Batch Y6 Verification: Compare 1780 terrain & water against INDEPENDENT published historical targets (~350 ha total, ~140 ha water, ~34.4 ha Fuhai) & zero subterranean hills."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAND_Z, LOG_DIR, MOD_DIR, WATER_Z


def top_area(obj):
    if obj.type != "MESH":
        return 0.0
    return sum(p.area for p in obj.data.polygons if p.normal.z > 0.5)


def z_bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    zs = [p.z for p in pts]
    return min(zs), max(zs)


def main():
    blend_path = MOD_DIR / "地形与水系.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False, use_scripts=False)

    rows = []
    def check(item, actual, target, tol_desc, passed):
        rows.append((item, actual, target, tol_desc, "PASS" if passed else "FAIL"))

    # 1. Historical 1780 Three-Garden Total Area vs [文献值] ~350 ha (5,200 余亩)
    base = bpy.data.objects.get("YMY_Park_Footprint_Base")
    pa_ha = top_area(base) / 1e4 if base else 0.0
    pa_err = abs(pa_ha - 350.0) / 350.0 * 100.0
    check("1780三园总占地(ha)[文献值]", f"{pa_ha:.2f}", "350.00", f"err={pa_err:.2f}% (<5%)", pa_err < 5.0)

    # 2. Historical 1780 Water Area vs [文献值] ~140 ha (约占全园40%)
    w_obj = bpy.data.objects.get("YMY_Water_1780_Network")
    wa_ha = top_area(w_obj) / 1e4 if w_obj else 0.0
    wa_err = abs(wa_ha - 140.0) / 140.0 * 100.0
    check("1780园内总水面(ha)[文献值]", f"{wa_ha:.2f}", "140.00", f"err={wa_err:.2f}% (<12%)", wa_err < 12.0)

    # 3. Historical 福海+港湾 vs [文献值] 34.4 ha (517 亩)
    fh_obj = bpy.data.objects.get("YMY_WaterRef_Fuhai_1780")
    fh_ha = top_area(fh_obj) / 1e4 if fh_obj else 0.0
    fh_err = abs(fh_ha - 34.4) / 34.4 * 100.0
    check("1780福海含港湾(ha)[文献值]", f"{fh_ha:.2f}", "34.40", f"err={fh_err:.2f}% (<10%)", fh_err < 10.0)

    # 4. Land + Water topological conservation (land_area + water_area == total_area)
    land_obj = bpy.data.objects.get("YMY_Park_Land")
    la_ha = top_area(land_obj) / 1e4 if land_obj else 0.0
    cons_err = abs((la_ha + wa_ha) - pa_ha) / pa_ha * 100.0
    check("水陆面积守恒(ha)", f"{la_ha:.2f}+{wa_ha:.2f}={la_ha+wa_ha:.2f}", f"{pa_ha:.2f}", f"err={cons_err:.3f}% (<0.5%)", cons_err < 0.5)

    # 5. Water surface Z alignment
    wz_err = abs(z_bounds(w_obj)[1] - WATER_Z) if w_obj else 999.0
    check("水面顶标高(m)", f"{z_bounds(w_obj)[1]:.4f}", f"{WATER_Z:.2f}", "err<0.01m", wz_err < 0.01)

    # 6. Land surface Z alignment
    lz_err = abs(z_bounds(land_obj)[1] - LAND_Z) if land_obj else 999.0
    check("陆地顶标高(m)", f"{z_bounds(land_obj)[1]:.4f}", f"{LAND_Z:.2f}", "err<0.01m", lz_err < 0.01)

    # 7. Grounded hills (zero subterranean protrusion)
    hills = [o for o in bpy.data.objects if o.name.startswith("YMY_Hill_")]
    min_hz = min(z_bounds(o)[0] for o in hills) if hills else -999.0
    max_hz = max(z_bounds(o)[1] for o in hills) if hills else 0.0
    check("堆山数量", str(len(hills)), ">=14", ">=14", len(hills) >= 14)
    check("堆山最低标高(m)", f"{min_hz:.3f}", f">={LAND_Z-0.02:.2f}", "零穿底", min_hz >= LAND_Z - 0.02)
    check("堆山最高标高(m)", f"{max_hz:.2f}", "4.0..12.0", "合理高程", 4.0 <= max_hz <= 12.0)

    # 8. Outer & partition walls seated at LAND_Z
    for wname in ("YMY_Outer_Wall", "YMY_Partition_Walls"):
        wo = bpy.data.objects.get(wname)
        z0, z1 = z_bounds(wo) if wo else (-999.0, 0.0)
        check(f"{wname}落座(m)", f"{z0:.3f}..{z1:.2f}", f"bot={LAND_Z:.2f}", "gap<0.01m", abs(z0 - LAND_Z) < 0.01)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_Y1地形水系复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["检查项", "实测值", "文献/规范基准", "容差说明", "状态"])
        w.writerows(rows)

    fails = [r for r in rows if r[4] != "PASS"]
    print(f"Y6 TERRAIN CHECK (1780 HISTORICAL): {len(rows)-len(fails)}/{len(rows)} PASS")
    for r in rows:
        print(f"  [{r[4]}] {r[0]}: actual={r[1]} target={r[2]} ({r[3]})")
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
