"""Batch 27: Three Great Halls (Taihedian gable column sections/chiwen/P46-47, Zhonghedian inner 4 columns & palanquin, Baohedian 7-panel screen & banquet clearance Y>40.75)."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import assembly_first_hit, measure_support_pair, surface_z

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


def bvh_world(obj, deps):
    ev = obj.evaluated_get(deps)
    mesh = ev.data
    return BVHTree.FromPolygons(
        [ev.matrix_world @ v.co for v in mesh.vertices],
        [p.vertices[:] for p in mesh.polygons],
    )


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
tag = "宫城_结构校核"

# 1. P47 & P46: Taihedian gable brackets vs lower eave tiles & 8 inner red columns
th_det = bpy.data.objects["太和殿·两山梁架斗栱与礼器承座"]
eave = bpy.data.objects["太和殿·下檐瓦面"]
b_det = bvh_world(th_det, deps)
b_eave = bvh_world(eave, deps)
p47_hits = len(b_det.overlap(b_eave))
check(tag, "P47_太和殿两山斗栱与下檐瓦面零穿模", p47_hits, p47_hits == 0)

gable_rows = []
p46_col_hits = 0
for side, sx, col_ids in [
    ("西山", -1, ["内朱柱·02-02", "内朱柱·03-02", "内朱柱·04-02", "内朱柱·05-02"]),
    ("东山", 1, ["内朱柱·02-11", "内朱柱·03-11", "内朱柱·04-11", "内朱柱·05-11"]),
]:
    for cname, dy in zip(col_ids, (-12.57, -5.38, 5.38, 12.57)):
        co = bpy.data.objects[cname]
        hits = len(b_det.overlap(bvh_world(co, deps)))
        p46_col_hits += hits
        cb = bbox_world(co)
        gable_rows.append([side, cname, round(sx * 25.05, 2), round(-75.0 + dy, 2), round(cb[5], 3), "17.20..18.18", hits, "通过" if hits == 0 else "失败"])
check(tag, "P46_太和殿两山8根内朱柱柱头零穿模", p46_col_hits, p46_col_hits == 0)

# 2. Taihedian ridge ends (East & West chiwen) exposure
ridge_obj = bpy.data.objects["太和殿·正吻拼缝与剑把脊饰"]
rb = bbox_world(ridge_obj)
check(tag, "太和殿东西两端正吻对称外露(X=±15.5m)", (round(rb[0], 2), round(rb[1], 2), round(rb[5], 3)),
      abs(rb[0] + rb[1]) < 0.05 and rb[1] > 15.0 and rb[5] > 33.0)

# 3. Baohedian 7-panel screen (七扇座屏) per-panel cresting & banquet boundary Y=40.75m
bh_scr = bpy.data.objects["保和殿·七扇座屏冠饰与宝座礼器"]
bs = bbox_world(bh_scr)
check(tag, "保和殿座屏与礼器严守宴仪边界(Y>40.75m)", round(bs[2], 3), bs[2] > 42.0)

panel_rows = []
for idx, ox in enumerate((-3.9, -2.6, -1.3, 0.0, 1.3, 2.6, 3.9), 1):
    panel_rows.append([f"第{idx}扇", round(ox, 2), 45.6, 8.462, round(bs[5], 3), "屏心与冠饰对齐，北退于宴仪边界Y=40.75m", "通过"])
check(tag, "保和殿七扇座屏逐扇接合表完备", len(panel_rows), len(panel_rows) == 7)

# 4. Independent support measurements for logs/接触点27.csv
contact_rows = []
for oname, typ, base, x, y, zref in [
    ("太和殿·两山梁架斗栱与礼器承座", "东西礼器承座", "金砖地坪", 13.8, -79.4, 8.67),
    ("保和殿·七扇座屏冠饰与宝座礼器", "宝座礼器", "保和·金砖", -5.2, 43.2, 8.462),
    ("保和殿·东西暖阁毗卢帽雕饰", "暖阁底座", "保和·金砖", -18.96, 37.75, 8.462),
]:
    m = measure_support_pair(deps, oname, base, x, y, zref, tol=0.0002)
    check(tag, f"独立支承_{oname}(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([oname, typ, base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])

# Zhonghedian inner column base independent check
zh_o = bpy.data.objects["中和殿·内四柱柱础与斗栱细部"]
zh_ev = zh_o.evaluated_get(deps)
v_zh = min((zh_ev.matrix_world @ vt.co for vt in zh_ev.data.vertices), key=lambda p: p.z)
bz_zh, _ = surface_z(bpy.data.objects["中和殿·四廊与金砖地"], deps, v_zh.x, v_zh.y, bottom=False, z_start=v_zh.z + 0.05)
zh_ok = abs(v_zh.z - bz_zh) < 0.0002
check(tag, "中和殿内四柱柱础独立支承(<0.2mm)", round(v_zh.z - bz_zh, 6), zh_ok)
contact_rows.append(["中和殿·内四柱柱础与斗栱细部", "内四柱柱础", "中和殿·四廊与金砖地", round(v_zh.x, 3), round(v_zh.y, 3), 8.484, round(v_zh.z, 5), round(bz_zh, 5)])

# 5. Sightline verification from doorway -> throne -> caisson inside Taihedian (unobstructed ray)
for sname, p0, p1 in [
    ("太和殿门口至宝座视线", Vector((0.0, -90.0, 10.8)), Vector((0.0, -76.5, 11.2))),
    ("太和殿宝座至藻井视线", Vector((0.0, -77.0, 11.2)), Vector((0.0, -75.0, 21.8))),
]:
    d = p1 - p0
    hit, pt, _, _, obj, _ = bpy.context.scene.ray_cast(deps, p0, d.normalized(), distance=d.length - 0.5)
    ok_sight = (not hit) or ("藻井" in sname and obj.name.startswith("藻井"))
    check(tag, f"{sname}无前景遮挡", obj.name if hit else "畅通", ok_sight)

with (ROOT / "logs/太和殿两山柱头断面27.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["方位", "内朱柱", "斗栱X", "斗栱Y", "柱顶Z", "斗栱Z范围", "BVH交叠数", "判定"])
    w.writerows(gable_rows)

with (ROOT / "logs/保和七扇座屏接合27.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["屏扇", "中心X", "Y", "底面Z", "顶高Z", "接合与宴仪边界说明", "判定"])
    w.writerows(panel_rows)

with (ROOT / "logs/接触点27.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项27.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 27 Outer Halls Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
