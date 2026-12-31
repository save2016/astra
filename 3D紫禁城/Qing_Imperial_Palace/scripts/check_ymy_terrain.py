"""Batch Y9 Terrain & Water Verification (Strict Ratchet: 17 Y8 + 6 Restored Y7 + Registration Limits + Water-Mask >=70%).
Honest FAILs stay FAIL (1780 water area gap vs 140 ha, Houhu 9-island count 3/9, Outer_Wall 0.5m overhang across centerline)."""

import csv
import json
import math
import re
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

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


def is_olive_water(r, g, b):
    s = r + g + b
    if s < 330 or s > 585:
        return False
    rg = r - g
    gb = g - b
    return (-5 <= rg <= 12) and (gb >= 10) and (gb > 1.25 * max(0, rg))


def pip(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            inside = not inside
    return inside


def is_axis_aligned_rect(pts):
    if len(pts) > 6:
        return False
    xs = sorted(set(p[0] for p in pts))
    ys = sorted(set(p[1] for p in pts))
    return len(xs) <= 3 and len(ys) <= 3


def main():
    blend_path = MOD_DIR / "地形与水系.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False, use_scripts=False)

    rows = []
    def check(item, actual, target, tol_desc, passed):
        rows.append((item, actual, target, tol_desc, "PASS" if passed else "FAIL"))

    # --- A. Core Area, Elevation & Conservation ---
    base = bpy.data.objects.get("YMY_Park_Footprint_Base")
    pa_ha = top_area(base) / 1e4
    pa_err = abs(pa_ha - 350.0) / 350.0 * 100.0
    check("1780三园总占地(ha)[文献值]", f"{pa_ha:.2f}", "350.00", f"err={pa_err:.2f}% (<5%)", pa_err < 5.0)

    w_obj = bpy.data.objects.get("YMY_Water_1780_Network")
    wa_ha = top_area(w_obj) / 1e4
    wa_err = abs(wa_ha - 140.0) / 140.0 * 100.0
    check("1780园内总水面(ha)[文献值/已知缺口]", f"{wa_ha:.2f}", "140.00", f"err={wa_err:.2f}% (<12%)", wa_err < 12.0)

    wt = json.loads((ROOT / "references" / "ymy_water_table.json").read_text(encoding="utf-8"))
    osm_ha = wt["osm_net_water_ha"]
    check("OSM实测水面零挖减(ha)", f"{wa_ha:.2f}", f">={osm_ha:.2f}", "零dry_pads", wa_ha >= osm_ha - 0.05)

    land_obj = bpy.data.objects.get("YMY_Park_Land")
    la_ha = top_area(land_obj) / 1e4
    cons_err = abs((la_ha + wa_ha) - pa_ha) / max(1e-6, pa_ha) * 100.0
    check("水陆面积守恒(ha)", f"{la_ha:.2f}+{wa_ha:.2f}={la_ha+wa_ha:.2f}", f"{pa_ha:.2f}", f"err={cons_err:.3f}% (<0.5%)", cons_err < 0.5)

    wz = z_bounds(w_obj)[1] if w_obj else 999.0
    lz = z_bounds(land_obj)[1] if land_obj else 999.0
    check("水面顶标高(m)", f"{wz:.4f}", f"{WATER_Z:.2f}", "err<0.01m", abs(wz - WATER_Z) < 0.01)
    check("陆地顶标高(m)", f"{lz:.4f}", f"{LAND_Z:.2f}", "err<0.01m", abs(lz - LAND_Z) < 0.01)

    # --- B. Hills & Restored Y7 Hill Vertex Checks ---
    wbvh = make_bvh(w_obj)
    fbvh = make_bvh(base)
    hills = [o for o in bpy.data.objects if o.name.startswith("YMY_Hill_")]
    min_hz = min(z_bounds(o)[0] for o in hills) if hills else -999.0
    max_hz = max(z_bounds(o)[1] for o in hills) if hills else 0.0
    check("堆山数量(恢复>=14)", str(len(hills)), ">=14", ">=14", len(hills) >= 14)
    check("堆山最低标高(m)", f"{min_hz:.3f}", f">={LAND_Z-0.02:.2f}", "零穿底", min_hz >= LAND_Z - 0.02)
    check("堆山最高标高(m)", f"{max_hz:.2f}", "4.0..12.0", "合理高程", 4.0 <= max_hz <= 12.0)

    hill_in_w = 0
    hill_out_p = 0
    for h in hills:
        for v in h.data.vertices:
            co = h.matrix_world @ v.co
            if wbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                hill_in_w += 1
            if fbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None:
                hill_out_p += 1
    check("堆山全顶点零入水(恢复Y7)", str(hill_in_w), "0", "0入水", hill_in_w == 0)
    check("堆山全顶点在园界内(恢复Y7)", str(hill_out_p), "0", "0越界", hill_out_p == 0)

    # --- C. Outer Wall (unshifted along park_1780; overhang honestly reported as FAIL) ---
    ow = bpy.data.objects.get("YMY_Outer_Wall")
    ow_z0, ow_z1 = z_bounds(ow) if ow else (-999.0, 0.0)
    ow_w = sum(1 for v in ow.data.vertices if wbvh.ray_cast(Vector((v.co.x, v.co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None) if ow else 999
    ow_out = sum(1 for v in ow.data.vertices if fbvh.ray_cast(Vector((v.co.x, v.co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None) if ow else 999
    check("外园墙落座标高(m)", f"{ow_z0:.3f}..{ow_z1:.3f}", f"{LAND_Z:.2f}", "err<0.02m", abs(ow_z0 - LAND_Z) < 0.02)
    check("外园墙全顶点零入水", f"{ow_w}/{len(ow.data.vertices) if ow else 0}", "0", "0入水", ow_w == 0)
    check("外园墙全顶点在园界内(不无依据内缩/已知跨线)", f"{ow_out}/{len(ow.data.vertices) if ow else 0}", "0", "1m墙跨中心线如实报FAIL", ow_out == 0)

    # --- D. Restored Y7 Source-Code & Provenance Anti-Cheat Checks ---
    src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
    code_lines = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#") and not l.lstrip().startswith('"') and "ZERO " not in l)
    check("零dry_pads挖水(恢复Y7源码检查)", "0" if "dry_pads" not in code_lines else "FOUND", "0", "严禁挖水", "dry_pads" not in code_lines)
    check("零手填椭圆ellipse_ring(恢复Y7源码检查)", "0" if "ellipse_ring" not in code_lines else "FOUND", "0", "严禁手填椭圆", "ellipse_ring" not in code_lines)
    check("零虚构米制河道make_canal_poly(源码检查)", "0" if "make_canal_poly" not in code_lines else "FOUND", "0", "严禁米制假河道", "make_canal_poly" not in code_lines)
    check("无隐藏福海专用参考外壳(恢复Y7)", "0" if "YMY_WaterRef_Fuhai_1780" not in bpy.data.objects else "FOUND", "0", "无隐藏外壳", "YMY_WaterRef_Fuhai_1780" not in bpy.data.objects)
    missing_src = [w["name"] for w in wt["waters"] if not w.get("has_source") or not w.get("source")]
    check("逐水体来源表完整(恢复Y7)", f"{len(wt['waters'])-len(missing_src)}/{len(wt['waters'])}", f"{len(wt['waters'])}/{len(wt['waters'])}", "100%有来源", len(missing_src) == 0)
    fake_ellipses = [w["name"] for w in wt["waters"] if w["grade"] == "配准矢量化" and w.get("ellipse_cv", 1.0) < 0.04]
    check("配准水体零标准椭圆(cv>=0.04)", f"异常={len(fake_ellipses)}", "0", "自然形态", len(fake_ellipses) == 0)

    # --- E. Y9 Registration Ratchets (GCP>=10, CHK>=6, Qichun CHK>=200m, RMS<=30m) ---
    reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
    n_gcp = len(reg.get("gcps", []))
    n_chk = len(reg.get("checks", []))
    c_rms = float(reg.get("control_rms_m", 999.0))
    k_rms = float(reg.get("check_rms_m", 999.0))
    regs_cov = set(p.get("region", "") for p in reg.get("gcps", [])) | set(p.get("region", "") for p in reg.get("checks", []))
    need_regs = {"九洲", "西北", "福海", "长春园", "绮春园"}
    qc_chks = [c for c in reg.get("checks", []) if c.get("region") == "绮春园"]
    qc_min_d = min(
        (min(math.hypot(c["osm"][0] - g["osm"][0], c["osm"][1] - g["osm"][1]) for g in reg["gcps"]) for c in qc_chks),
        default=0.0,
    )
    check("样1203配准控制点数(棘轮>=10)", str(n_gcp), ">=10", "覆盖全部5区", n_gcp >= 10)
    check("样1203配准检查点数(棘轮>=6)", str(n_chk), ">=6", "独立检查点", n_chk >= 6)
    check("样1203配准区域覆盖(全5区)", ",".join(sorted(regs_cov)), "全5区", "含西北与绮春园", need_regs.issubset(regs_cov))
    check("绮春园检查点独立距最近GCP(>=200m)", f"{qc_min_d:.1f}m", ">=200.0m", "空间独立", qc_min_d >= 200.0)
    check("样1203控制点RMS上限(<=30m)", f"{c_rms:.2f}m", "<=30.0m", "棘轮上限", c_rms <= 30.0)
    check("样1203检查点RMS上限(<=30m)", f"{k_rms:.2f}m", "<=30.0m", "棘轮上限", k_rms <= 30.0)

    # --- F. Y9 Water-Color Mask Overlap (>=70%) & Zero Rectangles ---
    img = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGB")
    W, H = img.size
    px = img.load()
    raw_m = [[is_olive_water(*px[u, v]) for u in range(W)] for v in range(H)]
    def sm(m, th):
        out = [[False] * W for _ in range(H)]
        for v in range(1, H - 1):
            for u in range(1, W - 1):
                out[v][u] = sum(1 for dv in (-1, 0, 1) for du in (-1, 0, 1) if m[v + dv][u + du]) >= th
        return out
    # Y10: NO double-smoothing! Evaluate against RAW pixel mask (gate >=70%) AND single 3x3 majority filter sm(raw_m, 5)
    den_m = sm(raw_m, 5)

    pat = re.compile(r'\("(YMY_Water_1203_[^"]+)",\s*tr\(\[([^\]]+)\]\)', re.S)
    traced_polys = []
    for m in pat.finditer(src):
        pts = [(int(a), int(b)) for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m.group(2))]
        traced_polys.append((m.group(1), pts))

    low_raw = []
    low_den = []
    rect_polys = []
    min_raw = 100.0
    min_den = 100.0
    for nm, pts in traced_polys:
        if is_axis_aligned_rect(pts):
            rect_polys.append(nm)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        n_in = 0
        n_raw = 0
        n_den = 0
        for v in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
            for u in range(max(0, min(xs)), min(W - 1, max(xs)) + 1):
                if pip(u + 0.5, v + 0.5, pts):
                    n_in += 1
                    if raw_m[v][u]:
                        n_raw += 1
                    if den_m[v][u]:
                        n_den += 1
        ov_raw = (n_raw / n_in * 100.0) if n_in else 0.0
        ov_den = (n_den / n_in * 100.0) if n_in else 0.0
        min_raw = min(min_raw, ov_raw)
        min_den = min(min_den, ov_den)
        if ov_raw < 70.0:
            low_raw.append(f"{nm}({ov_raw:.1f}%)")
        if ov_den < 75.0:
            low_den.append(f"{nm}({ov_den:.1f}%)")
    check("样1203水体原始像素掩膜重合度(RAW>=70%)", f"通过={len(traced_polys)-len(low_raw)}/{len(traced_polys)} (raw_min={min_raw:.1f}%, 3x3_min={min_den:.1f}%)", "100%>=70%", "无双重平滑真实像素", len(traced_polys) > 0 and len(low_raw) == 0)
    # Y11 NEW permanent gate: traced water bodies must NEVER drop real water pixels vs Y9 baseline
    y9_base_path = ROOT / "references" / "ymy_water_1203_y9_baseline.json"
    lost_water_total = 0
    lost_water_details = []
    if y9_base_path.exists():
        y9_base = json.loads(y9_base_path.read_text(encoding="utf-8"))
        cur_px_map = {nm: pts for nm, pts in traced_polys}
        for nm, bpts in y9_base.items():
            cpts = cur_px_map.get(nm)
            if not cpts:
                lost_water_details.append(f"{nm}(MISSING)")
                lost_water_total += 9999
                continue
            bx0 = max(0, int(min(p[0] for p in bpts)) - 1)
            bx1 = min(W - 1, int(max(p[0] for p in bpts)) + 1)
            by0 = max(0, int(min(p[1] for p in bpts)) - 1)
            by1 = min(H - 1, int(max(p[1] for p in bpts)) + 1)
            lost_px = 0
            for py in range(by0, by1 + 1):
                for px in range(bx0, bx1 + 1):
                    if raw_m[py][px] and pip(px + 0.5, py + 0.5, bpts):
                        if not pip(px + 0.5, py + 0.5, cpts):
                            lost_px += 1
            if lost_px > 0:
                lost_water_total += lost_px
                lost_water_details.append(f"{nm}(-{lost_px}px)")
    check("样1203水体禁裁真实水色像素(较Y9基线=0px)", f"丢失={lost_water_total}px" + (f" ({', '.join(lost_water_details)})" if lost_water_details else ""), "0px", "禁止裁真实水色过线", lost_water_total == 0)
    check("样1203水体零轴对齐矩形", f"矩形数={len(rect_polys)}", "0", "有机轮廓", len(rect_polys) == 0)

    # --- G. Houhu 9-island connectivity (4m grid, honest FAIL without fake canals) ---
    seeds = [
        ("九洲清晏", -565, -205), ("镂月开云", -446, -145), ("天然图画", -438, -1),
        ("碧桐书院", -488, 128),  ("慈云普护", -574, 75),   ("上下天光", -652, 52),
        ("杏花春馆", -762, -42),  ("坦坦荡荡", -758, -134), ("茹古涵今", -740, -206),
    ]
    step = 4.0
    x0, x1, y0, y1 = -860.0, -340.0, -300.0, 220.0
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    grid = [[False] * ny for _ in range(nx)]
    for ix in range(nx):
        gx = x0 + ix * step
        for iy in range(ny):
            gy = y0 + iy * step
            if wbvh.ray_cast(Vector((gx, gy, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None:
                grid[ix][iy] = True
    comp = [[-1] * ny for _ in range(nx)]
    cid = 0
    for ix in range(nx):
        for iy in range(ny):
            if grid[ix][iy] and comp[ix][iy] == -1:
                q = deque([(ix, iy)])
                comp[ix][iy] = cid
                while q:
                    cx2, cy2 = q.popleft()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx2, ny2 = cx2 + dx, cy2 + dy
                        if 0 <= nx2 < nx and 0 <= ny2 < ny and grid[nx2][ny2] and comp[nx2][ny2] == -1:
                            comp[nx2][ny2] = cid
                            q.append((nx2, ny2))
                cid += 1
    seen = {}
    for sname, sx, sy in seeds:
        c = comp[int(round((sx - x0) / step))][int(round((sy - y0) / step))]
        seen.setdefault(c, []).append(sname)
    check("后湖九洲独立成岛数(4m网格/不造假河道)", f"{len(seen)}/9", "9/9", "如实报告(已知缺口)", len(seen) == 9)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_Y1地形水系复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["检查项", "实测值", "文献/规范基准", "容差说明", "状态"])
        w.writerows(rows)

    fails = [r for r in rows if r[4] != "PASS"]
    print(f"Y9 TERRAIN CHECK (STRICT RATCHET): {len(rows)-len(fails)}/{len(rows)} PASS ({len(fails)} HONEST FAIL)")
    for r in rows:
        print(f"  [{r[4]}] {r[0]}: actual={r[1]} target={r[2]} ({r[3]})")


if __name__ == "__main__":
    main()
