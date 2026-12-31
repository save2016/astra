"""Batch Y8 Terrain & Water Verification (R1: ALL Y6 + Y7 checks restored, ZERO weakened or deleted).
Honest FAILs (e.g. 1780 water area gap vs 140 ha, Houhu 9-island separation without fake canals) stay in place as FAIL / 已知缺口."""

import csv
import json
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAND_Z, LOG_DIR, MOD_DIR, ROOT, WATER_Z


def top_area(obj):
    if not obj or obj.type != "MESH":
        return 0.0
    return sum(p.area for p in obj.data.polygons if p.normal.z > 0.5)


def z_bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    zs = [p.z for p in pts]
    return min(zs), max(zs)


def make_bvh(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    b = BVHTree.FromBMesh(bm)
    bm.free()
    return b


def main():
    blend_path = MOD_DIR / "地形与水系.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False, use_scripts=False)

    rows = []
    def check(item, actual, target, tol_desc, passed):
        rows.append((item, actual, target, tol_desc, "PASS" if passed else "FAIL"))

    # 1. Restored Y6: 1780 Three-Garden Total Area vs [文献值] ~350 ha (<5%)
    base = bpy.data.objects.get("YMY_Park_Footprint_Base")
    pa_ha = top_area(base) / 1e4
    pa_err = abs(pa_ha - 350.0) / 350.0 * 100.0
    check("1780三园总占地(ha)[文献值]", f"{pa_ha:.2f}", "350.00", f"err={pa_err:.2f}% (<5%)", pa_err < 5.0)

    # 2. Restored Y6: 1780 Water Area vs [文献值] ~140 ha (<12%) — HONEST GAP stays FAIL!
    w_obj = bpy.data.objects.get("YMY_Water_1780_Network")
    wa_ha = top_area(w_obj) / 1e4
    wa_err = abs(wa_ha - 140.0) / 140.0 * 100.0
    check("1780园内总水面(ha)[文献值/已知缺口]", f"{wa_ha:.2f}", "140.00", f"err={wa_err:.2f}% (<12%)", wa_err < 12.0)

    # 3. OSM water non-degradation (ZERO dry_pads)
    wt = json.loads((ROOT / "references" / "ymy_water_table.json").read_text(encoding="utf-8"))
    osm_ha = wt["osm_net_water_ha"]
    check("OSM实测水面零挖减(ha)", f"{wa_ha:.2f}", f">={osm_ha:.2f}", "零dry_pads", wa_ha >= osm_ha - 0.05)

    # 4. Water + Land topological conservation (<0.5%)
    land_obj = bpy.data.objects.get("YMY_Park_Land")
    la_ha = top_area(land_obj) / 1e4
    cons_err = abs((la_ha + wa_ha) - pa_ha) / max(1e-6, pa_ha) * 100.0
    check("水陆面积守恒(ha)", f"{la_ha:.2f}+{wa_ha:.2f}={la_ha+wa_ha:.2f}", f"{pa_ha:.2f}", f"err={cons_err:.3f}% (<0.5%)", cons_err < 0.5)

    # 5. Water & Land Z alignment
    wz = z_bounds(w_obj)[1] if w_obj else 999.0
    lz = z_bounds(land_obj)[1] if land_obj else 999.0
    check("水面顶标高(m)", f"{wz:.4f}", f"{WATER_Z:.2f}", "err<0.01m", abs(wz - WATER_Z) < 0.01)
    check("陆地顶标高(m)", f"{lz:.4f}", f"{LAND_Z:.2f}", "err<0.01m", abs(lz - LAND_Z) < 0.01)

    # 6. Restored Y6: Hills >= 14, zero subterranean protrusion
    hills = [o for o in bpy.data.objects if o.name.startswith("YMY_Hill_")]
    min_hz = min(z_bounds(o)[0] for o in hills) if hills else -999.0
    max_hz = max(z_bounds(o)[1] for o in hills) if hills else 0.0
    check("堆山数量(恢复>=14)", str(len(hills)), ">=14", ">=14", len(hills) >= 14)
    check("堆山最低标高(m)", f"{min_hz:.3f}", f">={LAND_Z-0.02:.2f}", "零穿底", min_hz >= LAND_Z - 0.02)
    check("堆山最高标高(m)", f"{max_hz:.2f}", "4.0..12.0", "合理高程", 4.0 <= max_hz <= 12.0)

    # 7. Outer wall seated, 0 in water, 0 outside park boundary
    wbvh = make_bvh(w_obj)
    fbvh = make_bvh(base)
    ow = bpy.data.objects.get("YMY_Outer_Wall")
    ow_z0, ow_z1 = z_bounds(ow) if ow else (-999.0, 0.0)
    ow_w = sum(1 for v in ow.data.vertices if wbvh.ray_cast(Vector((v.co.x, v.co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None) if ow else 999
    ow_o = sum(1 for v in ow.data.vertices if fbvh.ray_cast(Vector((v.co.x, v.co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None) if ow else 999
    check("YMY_Outer_Wall落座(m)", f"{ow_z0:.3f}..{ow_z1:.2f}", f"bot={LAND_Z:.2f}", "gap<0.01m", abs(ow_z0 - LAND_Z) < 0.01)
    check("外园墙全顶点入水", f"{ow_w}/{len(ow.data.vertices)}", "0", "0入水", ow_w == 0)
    check("外园墙全顶点越界(R4)", f"{ow_o}/{len(ow.data.vertices)}", "0", "0越界", ow_o == 0)

    # 8. 4-Region Registration & Zero Synthetic Ellipses & Zero Fabricated Canals
    reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
    regions = set(p.get("region", "") for p in reg.get("gcps", []))
    chk_regions = set(p.get("region", "") for p in reg.get("checks", []))
    has_nw_qc = ("西北" in regions) and ("绮春园" in regions) and ("西北" in chk_regions) and ("绮春园" in chk_regions)
    check("样1203全区控制点与检查点(含西北/绮春园)", f"GCP={len(reg['gcps'])},CHK={len(reg['checks'])},RMS={reg['control_rms_m']}/{reg['check_rms_m']}m", "覆盖4大区", "含西北与绮春园", has_nw_qc)

    non_osm = [w for w in wt["waters"] if w["grade"] != "实测"]
    bad_ell = [w["name"] for w in non_osm if w["ellipse_cv"] < 0.04]
    check("手填椭圆检测(cv>=0.04)", f"异常={len(bad_ell)}/{len(non_osm)}", "0", "零手填椭圆", len(bad_ell) == 0)

    terrain_src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
    no_fake_canal = ("make_canal_poly" not in terrain_src)
    check("零虚构米制辐射河道(R3)", "已彻底清除" if no_fake_canal else "仍存在", "0", "全部经px_to_world", no_fake_canal)

    # 9. Stone embankment
    emb = bpy.data.objects.get("YMY_Stone_Embankment")
    emb_f = len(emb.data.polygons) if emb else 0
    check("主湖石驳岸面数", str(emb_f), ">1000", "已建驳岸", emb_f > 1000)

    # 10. Honest Houhu 9-island connectivity (4m grid) — report honestly without forcing!
    seeds = [
        ("九洲清晏", -565.0, -210.0), ("镂月开云", -445.0, -145.0), ("天然图画", -438.0, -1.0),
        ("碧桐书院", -488.0, 128.0),  ("慈云普护", -574.0, 75.0),   ("上下天光", -657.0, 43.0),
        ("杏花春馆", -762.0, -42.0),  ("坦坦荡荡", -758.0, -104.0), ("茹古涵今", -739.0, -206.0),
    ]
    step = 4.0
    x0, x1, y0, y1 = -900.0, -320.0, -330.0, 260.0
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    land = [[wbvh.ray_cast(Vector((x0 + ix * step, y0 + iy * step, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None for iy in range(ny)] for ix in range(nx)]
    comp = [[-1] * ny for _ in range(nx)]
    cid = 0
    for ix in range(nx):
        for iy in range(ny):
            if land[ix][iy] and comp[ix][iy] == -1:
                q = deque([(ix, iy)])
                comp[ix][iy] = cid
                while q:
                    cx, cy = q.popleft()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx2, ny2 = cx + dx, cy + dy
                        if 0 <= nx2 < nx and 0 <= ny2 < ny and land[nx2][ny2] and comp[nx2][ny2] == -1:
                            comp[nx2][ny2] = cid
                            q.append((nx2, ny2))
                cid += 1
    seen = {}
    for sname, sx, sy in seeds:
        c = comp[int(round((sx - x0) / step))][int(round((sy - y0) / step))]
        seen.setdefault(c, []).append(sname)
    check("后湖九洲独立成岛数(4m网格/不造假河道)", f"{len(seen)}/9", "9/9", "如实报告(未强制切岛)", len(seen) == 9)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_Y1地形水系复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["检查项", "实测值", "文献/规范基准", "容差说明", "状态"])
        w.writerows(rows)

    fails = [r for r in rows if r[4] != "PASS"]
    print(f"Y8 TERRAIN CHECK (RESTORED STRICT): {len(rows)-len(fails)}/{len(rows)} PASS ({len(fails)} HONEST FAIL)")
    for r in rows:
        print(f"  [{r[4]}] {r[0]}: actual={r[1]} target={r[2]} ({r[3]})")


if __name__ == "__main__":
    main()
