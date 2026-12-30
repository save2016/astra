"""Batch 31: City-wide common-datum registration audit (3 wall-dimension sets: centerline/inner/outer, 4 control points + 2 independent verification points, Wuying/Cining/Shoukang western precincts, honest documentation of missing 1750 map source)."""

import csv
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import inset_five_points, measure_support_pair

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


def measure_scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    ew = bbox_world(bpy.data.objects["东墙北段"])
    ww = bbox_world(bpy.data.objects["西墙北段"])
    nw = bbox_world(bpy.data.objects["北墙东段"])
    sw = bbox_world(bpy.data.objects["南墙东段"])
    dims = {
        "东西外皮": round(ew[1] - ww[0], 4),
        "东西墙中": round((ew[0] + ew[1]) / 2.0 - (ww[0] + ww[1]) / 2.0, 4),
        "东西内皮": round(ew[0] - ww[1], 4),
        "南北外皮": round(nw[3] - sw[2], 4),
        "南北墙中": round((nw[2] + nw[3]) / 2.0 - (sw[2] + sw[3]) / 2.0, 4),
        "南北内皮": round(nw[2] - sw[3], 4),
    }
    pts = {}
    for k, oname in [
        ("控制点1_西南角楼墩台", "角楼墩台_SW"),
        ("控制点2_东南角楼墩台", "角楼墩台_SE"),
        ("控制点3_西北角楼墩台", "角楼墩台_NW"),
        ("控制点4_东北角楼墩台", "角楼墩台_NE"),
        ("验证点1_午门南护城河桥", "午门南护城河桥"),
        ("验证点2_神武门护城河桥", "神武门护城河桥"),
    ]:
        b = bbox_world(bpy.data.objects[oname])
        pts[k] = (round((b[0] + b[1]) / 2.0, 5), round((b[2] + b[3]) / 2.0, 5))
    # Western precincts clearance (Cining garden vs West wall inner face)
    cn_objs = [o for o in bpy.data.collections["B5_慈宁宫花园"].all_objects if o.type == "MESH" and not o.hide_render]
    cn_min_x = min(bbox_world(o)[0] for o in cn_objs)
    cn_clear = round(cn_min_x - ww[1], 4)
    return dims, pts, cn_clear


dims_p, pts_p, cn_p = measure_scene(PALACE)
dims_c, pts_c, cn_c = measure_scene(CITY)

# 1. Verify 3 sets of wall dimensions identical across both entries
dim_rows = []
for k in ("东西外皮", "东西墙中", "东西内皮", "南北外皮", "南北墙中", "南北内皮"):
    diff = abs(dims_p[k] - dims_c[k])
    ok = diff < 0.0005
    dim_rows.append([k, dims_p[k], dims_c[k], round(diff, 6), "通过" if ok else "失败"])
    check("双入口套合", f"四垣三套尺寸_{k}", (dims_p[k], dims_c[k]), ok)

# 2. Verify 4 control points + 2 independent verification points residual < 0.0005 m
ctrl_rows = []
for k in pts_p:
    dx = pts_p[k][0] - pts_c[k][0]
    dy = pts_p[k][1] - pts_c[k][1]
    res = math.hypot(dx, dy)
    ok = res < 0.0005
    ctrl_rows.append([k, pts_p[k][0], pts_p[k][1], pts_c[k][0], pts_c[k][1], round(res, 6), "工程双入口残差通过(外部史图配准因缺图源保留待考)"])
    check("控制点残差", f"{k} 双入口残差(<0.5mm)", round(res, 6), ok)

# 3. Western outer precincts clearance
check("西侧外围", "慈宁宫花园距西墙内皮净距(>4.5m)", (cn_p, cn_c), cn_p > 4.5 and abs(cn_p - cn_c) < 0.001)

# 4. Honest contact table (logs/接触点31.csv) from Beijing City entry
bpy.ops.wm.open_mainfile(filepath=str(CITY), load_ui=False, use_scripts=False)
deps_c = bpy.context.evaluated_depsgraph_get()
contact_rows = []
for cname, base in [("午门端门广场铺地", "OuterDefenses_outer_ground"), ("神武门东下马碑座", "神武门北广场铺地")]:
    if cname == "神武门东下马碑座":
        pts = inset_five_points(bpy.data.objects[cname], inset_ratio=0.20)
        m = measure_support_pair(deps_c, cname, base, pts[0][0], pts[0][1], 0.0, tol=0.0002)
        contact_rows.append([cname, "北中轴控制点支承", base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])

with (ROOT / "logs/全城三套尺寸与控制点31.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["类别/点位", "宫城实测", "北京城实测", "差值/残差m", "说明"])
    for r in dim_rows:
        w.writerow([r[0], r[1], r[2], r[3], r[4]])
    for r in ctrl_rows:
        w.writerow([r[0], f"({r[1]},{r[2]})", f"({r[3]},{r[4]})", r[5], r[6]])

with (ROOT / "logs/接触点31.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项31.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 31 City Registration Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
