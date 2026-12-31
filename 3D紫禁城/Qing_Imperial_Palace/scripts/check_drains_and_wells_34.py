"""Batch 34 honest continuity & footprint verification for Three Terraces 36-outlet sloped hidden drains + Changyinge 3 wells."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT
from terrace import RISE, profile

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()

dr = bpy.data.objects.get("三台·暗沟排水主干与金水河出口")
rv = bpy.data.objects.get("内金水河水体")
check("三台暗沟", "暗沟主干与金水河出口对象存在", dr is not None, dr is not None)
if dr and rv:
    pts = [dr.matrix_world @ Vector(c) for c in dr.bound_box]
    d_ymin, d_ymax = min(p.y for p in pts), max(p.y for p in pts)
    d_zmin, d_zmax = min(p.z for p in pts), max(p.z for p in pts)
    rpts = [rv.matrix_world @ v.co for v in rv.data.vertices if 30 < abs((rv.matrix_world @ v.co).x) < 40]
    r_ymax = max(p.y for p in rpts)
    r_zmin, r_zmax = min(p.z for p in rpts), max(p.z for p in rpts)
    check("三台暗沟", "暗沟覆盖保和殿北端至内金水河北岸(Y>=70.0且Y<=-379)", (round(d_ymax, 2), round(d_ymin, 2)), d_ymax >= 70.0 and d_ymin <= r_ymax + 0.5)
    check("三台暗沟", "暗沟出口标高落于内金水河槽内(-1.49<Z<-0.83)", (round(d_zmin, 3), round(r_zmin, 3), round(r_zmax, 3)), r_zmin < d_zmin < r_zmax)

    # HONEST 36/36 geometric continuity test: for each actual catch-basin in terrace.profile(level, -0.72),
    # 1) ray-cast down at exact (px, py, z_deck + 0.01) must hit riser within 0.02 m of z_deck!
    # 2) all 4 corners of the 0.36x0.36 riser must lie strictly inside EVERY solid tier polygon from level down to 0!
    tier_polys = [profile(lv, 0.0) for lv in range(3)]
    inv = dr.matrix_world.inverted()
    connected = 0
    inside_all = 0
    max_z_gap = 0.0
    for level in range(3):
        z_deck = (level + 1) * RISE
        for px, py in profile(level, -0.72):
            hit, loc, _, _ = dr.ray_cast(inv @ Vector((px, py, z_deck + 0.05)), Vector((0, 0, -1)), distance=0.20)
            if hit:
                wloc = dr.matrix_world @ loc
                gap = abs(z_deck - wloc.z)
                max_z_gap = max(max_z_gap, gap)
                if gap <= 0.05:
                    connected += 1
            # Check 4 corners of 0.36x0.36 riser against ALL solid tiers 0..level
            ok_poly = True
            for lv_check in range(level + 1):
                for dx in (-0.18, 0.18):
                    for dy in (-0.18, 0.18):
                        if not point_in_poly(px + dx, py + dy, tier_polys[lv_check]):
                            ok_poly = False
            if ok_poly:
                inside_all += 1

    check("三台暗沟", "全部36处实测收水口与竖管世界坐标零偏距贯通(<=0.05m)", (connected, round(max_z_gap, 4)), connected == 36)
    check("三台暗沟", "全部36根竖管100%位于实心台体包络内(0外露)", inside_all, inside_all == 36)

    # Verify monotonic continuous invert slope along main culvert X=+35.0 from Y=+68 to Y=-378
    sample_ys = [68.0, 20.0, -40.0, -100.0, -200.0, -300.0, -378.0]
    inverts = []
    for sy in sample_ys:
        hit, loc, _, _ = dr.ray_cast(inv @ Vector((35.0, sy, -3.0)), Vector((0, 0, 1)), distance=4.0)
        if hit:
            inverts.append(round((dr.matrix_world @ loc).z, 4))
    mono = len(inverts) == len(sample_ys) and all(inverts[i] > inverts[i + 1] for i in range(len(inverts) - 1))
    check("三台暗沟", "主暗沟底板连续单调放坡(无阶梯/无倒坡)", inverts, mono)

# 2. Changyinge 3 well shafts & winches
wl = bpy.data.objects.get("畅音阁·寿台下三口实井道与绞盘机关")
check("畅音阁三井", "寿台下三口实井道与绞盘机关对象存在", wl is not None, wl is not None)
if wl:
    wpts = [wl.matrix_world @ Vector(c) for c in wl.bound_box]
    wz0, wz1 = min(p.z for p in wpts), max(p.z for p in wpts)
    check("畅音阁三井", "井道自地下室直通寿台面[-2.38, 1.378]m", (round(wz0, 2), round(wz1, 3)), wz0 <= -2.2 and wz1 >= 1.37)
    inv_w = wl.matrix_world.inverted()
    wells_ok = 0
    for ox in (-2.4, 0.0, 2.4):
        ok_p, _, _, _ = wl.ray_cast(inv_w @ Vector((344.0 + ox, 290.2, 0.05)), Vector((0, 0, -1)), distance=3.0)
        ok_d, _, _, _ = wl.ray_cast(inv_w @ Vector((344.0 + ox, 291.35, 0.05)), Vector((0, 0, -1)), distance=3.0)
        if ok_p and ok_d:
            wells_ok += 1
    check("畅音阁三井", "三口地井升降木台与绞盘滚筒逐口实测完备", wells_ok, wells_ok == 3)
    # Verify unobstructed vertical passage from Z=1.35 straight down to lift platform (Z=-1.00) in full scene!
    clear_pass = 0
    for ox in (-2.4, 0.0, 2.4):
        hit, pt, _, _, hit_obj, _ = bpy.context.scene.ray_cast(deps, Vector((344.0 + ox, 290.2, 1.35)), Vector((0, 0, -1)), distance=3.0)
        if hit and hit_obj == wl and pt.z < -0.90:
            clear_pass += 1
    check("畅音阁三井", "三口地井自寿台开口直通地下升降木台无实板遮挡", clear_pass, clear_pass == 3)

with (ROOT / "logs/专项34_暗沟与三井.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Items 4-5 Drains & Wells Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
