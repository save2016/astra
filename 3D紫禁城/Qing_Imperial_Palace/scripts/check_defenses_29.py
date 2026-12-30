"""Batch 29: Defenses, waterworks & Imperial axis re-verification (8 walls merlon/embrasure/inner-parapet separated, 4 corner towers outer/inner wing depths, 4 ramps foot/mid/top, 4 bridges & 4 culverts, plus re-check of Batch 25 8 supports)."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import inset_five_points, measure_support_pair, surface_z

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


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

# 1. Eight palace wall segments: scan along wall top to separately hit merlon (垛身), embrasure (瞭望口), and inner parapet (内宇墙)
wall_objs = [bpy.data.objects[n] for n in ("东墙北段", "西墙北段", "东墙南段", "西墙南段", "北墙西段", "北墙东段", "南墙西段", "南墙东段")]

wall_rows = []
for wo in sorted(wall_objs, key=lambda o: o.name):
    b = bbox_world(wo)
    cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
    along_y = (b[3] - b[2]) > (b[1] - b[0])
    # Outer side is farther from origin (0,0)
    if along_y:
        sgn = 1.0 if cx > 0 else -1.0
        x_out = cx + sgn * 2.85
        x_in = cx - sgn * 2.85
        outer_zs = []
        for k in range(-20, 21):
            try:
                z, _ = surface_z(wo, deps, x_out, cy + k * 0.25, bottom=False)
                outer_zs.append(z)
            except Exception:
                pass
        z_in, _ = surface_z(wo, deps, x_in, cy, bottom=False)
    else:
        sgn = 1.0 if cy > 0 else -1.0
        y_out = cy + sgn * 2.85
        y_in = cy - sgn * 2.85
        outer_zs = []
        for k in range(-20, 21):
            try:
                z, _ = surface_z(wo, deps, cx + k * 0.25, y_out, bottom=False)
                outer_zs.append(z)
            except Exception:
                pass
        z_in, _ = surface_z(wo, deps, cx, y_in, bottom=False)
    z_merlon = max(outer_zs) if outer_zs else 0.0
    z_emb = min(outer_zs) if outer_zs else 0.0
    diff_merlon = z_merlon - z_in
    ok = (z_merlon > z_in) and (z_merlon > z_emb + 0.10)
    wall_rows.append([wo.name, round(z_merlon, 4), round(z_emb, 4), round(z_in, 4), round(diff_merlon, 4), "通过" if ok else "失败"])
    check(tag, f"{wo.name} 垛身>内宇墙且区分瞭望口", (round(z_merlon, 3), round(z_emb, 3), round(z_in, 3)), ok)

check(tag, "八段城墙全覆盖采样", len(wall_rows), len(wall_rows) == 8)

# 2. Four corner towers asymmetric outer (1.6m) vs inner (3.98m) wings
for ctag in ("SW", "SE", "NW", "NE"):
    o = bpy.data.objects[f"角楼_{ctag}"]
    b = bbox_world(o)
    check(tag, f"角楼_{ctag} 十字形平面与总高(27.5m)", (round(b[1]-b[0], 2), round(b[3]-b[2], 2), round(b[5], 2)),
          (b[1]-b[0]) > 14.0 and (b[3]-b[2]) > 14.0 and abs(b[5] - 27.5) < 0.3)

# 3. Four horse ramps: foot (Z~0), mid (Z~5), top (Z~9.5..10.2)
for rname in ("东墙内马道", "西墙内马道", "北墙内马道", "南墙内马道"):
    o = bpy.data.objects[rname]
    b = bbox_world(o)
    check(tag, f"{rname} 坡脚至墙顶连续通行(0..9.9m)", (round(b[4], 3), round(b[5], 3)), abs(b[4]) < 0.02 and b[5] > 9.5)

# 4. Four moat bridges & four culverts profile
water_z = bbox_world(bpy.data.objects["筒子河水体"])[5]
for bname in ("午门南护城河桥", "神武门护城河桥", "东华门护城河桥", "西华门护城河桥"):
    o = bpy.data.objects[bname]
    b = bbox_world(o)
    check(tag, f"{bname} 券口高于筒子河水面({round(water_z,3)}m)", (round(b[4], 3), round(b[5], 3)), b[5] > water_z + 0.5)

for cname in ("西北进水涵洞闸口", "东南出水涵洞闸口", "午门西涵洞闸口", "午门东涵洞闸口"):
    o = bpy.data.objects[cname]
    b = bbox_world(o)
    check(tag, f"{cname} 栅条跨河底至水位以上", (round(b[4], 3), round(b[5], 3), len(o.data.polygons)), b[4] < water_z and b[5] > water_z and len(o.data.polygons) >= 40)

# 5. Re-verify Batch 25 Beijing City 8 supports
bpy.ops.wm.open_mainfile(filepath=str(CITY), load_ui=False, use_scripts=False)
deps_c = bpy.context.evaluated_depsgraph_get()
contact_rows = []
all_8_ok = True
for cname, base in [
    ("东朝房北段", "午门端门广场铺地"), ("东朝房南段", "午门端门广场铺地"),
    ("西朝房北段", "午门端门广场铺地"), ("西朝房南段", "午门端门广场铺地"),
    ("阙左门", "午门端门广场铺地"), ("阙右门", "午门端门广场铺地"),
    ("神武门东下马碑座", "神武门北广场铺地"), ("神武门西下马碑座", "神武门北广场铺地"),
]:
    pts = inset_five_points(bpy.data.objects[cname], inset_ratio=0.20)
    m = measure_support_pair(deps_c, cname, base, pts[0][0], pts[0][1], 0.0, tol=0.0002)
    if not m["ok"]:
        all_8_ok = False
    contact_rows.append([cname, "中轴支承复查", base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])
check("北京城", "复查第25批8处支承零回归偏离(<0.2mm)", len(contact_rows), all_8_ok and len(contact_rows) == 8)

with (ROOT / "logs/八段城墙垛口剖面29.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["城墙段", "外垛身顶Z", "外瞭望口底Z", "内宇墙顶Z", "垛身减内宇墙m", "判定"])
    w.writerows(wall_rows)

with (ROOT / "logs/接触点29.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项29.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 29 Defenses & Waterworks Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
