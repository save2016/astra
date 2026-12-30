"""Batch 31: City-wide common-datum registration audit.
- 3 sets of wall dimensions (outer/centerline/inner) across both PALACE and CITY entries.
- 4 distributed control points (4 corner tower platforms) + 2 independent verification points (Wumen & Shenwumen moat bridges).
- Pre-set tolerances, transform parameters, per-point residuals, and honest documentation of missing 1750 map source (status: 未配准/保留坐标).
- Western outer precincts audit (Wuying, Cining, Shoukang) and honest contact measurements.
"""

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

    # Western outer precincts clearances
    cn_objs = [o for o in bpy.data.collections["B5_慈宁宫花园"].all_objects if o.type == "MESH" and not o.hide_render]
    cn_min_x = min(bbox_world(o)[0] for o in cn_objs)
    cn_max_x = max(bbox_world(o)[1] for o in cn_objs)
    cn_clear_west = round(cn_min_x - ww[1], 4)

    ic_objs = [o for o in bpy.data.collections["03_InnerCourt_Palaces"].all_objects if o.type == "MESH" and not o.hide_render]
    ic_min_x = min(bbox_world(o)[0] for o in ic_objs)
    wuying_clear_west = round(ic_min_x - ww[1], 4)
    ic_to_cn_gap = round(ic_min_x - cn_max_x, 4)

    ramp_w = bbox_world(bpy.data.objects["西墙内马道"])
    ramp_clear_ic = round(ic_min_x - ramp_w[1], 4)

    west_metrics = {
        "cn_clear_west": cn_clear_west,
        "wuying_clear_west": wuying_clear_west,
        "ic_to_cn_gap": ic_to_cn_gap,
        "ramp_clear_ic": ramp_clear_ic,
    }
    return dims, pts, west_metrics


dims_p, pts_p, west_p = measure_scene(PALACE)
dims_c, pts_c, west_c = measure_scene(CITY)

# 1. Verify 3 sets of wall dimensions identical across both entries (pre-set eng tol = 0.0005 m)
dim_rows = []
for k in ("东西外皮", "东西墙中", "东西内皮", "南北外皮", "南北墙中", "南北内皮"):
    diff = abs(dims_p[k] - dims_c[k])
    ok = diff < 0.0005
    dim_rows.append([k, dims_p[k], dims_c[k], round(diff, 6), "0.0005", "1:1(工程同基准)", "通过" if ok else "失败"])
    check("双入口套合", f"四垣三套尺寸_{k}", (dims_p[k], dims_c[k]), ok)

# 2. Verify 4 control points + 2 independent verification points residual < 0.0005 m
ctrl_rows = []
for k in pts_p:
    dx = pts_p[k][0] - pts_c[k][0]
    dy = pts_p[k][1] - pts_c[k][1]
    res = math.hypot(dx, dy)
    ok = res < 0.0005
    ctrl_rows.append([
        k,
        f"({pts_p[k][0]},{pts_p[k][1]})",
        f"({pts_c[k][0]},{pts_c[k][1]})",
        round(res, 6),
        "0.0005(工程)/1.5(1:650图面预置)",
        "工程恒等变换(s=1,rot=0,t=0);外部史图未配准",
        "工程双入口通过;外部史图缺图源保留现坐标未按已配准结案",
    ])
    check("控制点残差", f"{k} 双入口残差(<0.5mm)", round(res, 6), ok)

# 3. Western outer precincts clearances (Cining garden, Wuying/InnerCourt schematic massing, West ramp)
check("西侧外围", "慈宁宫花园距西墙内皮净距(>4.5m)", (west_p["cn_clear_west"], west_c["cn_clear_west"]),
      west_p["cn_clear_west"] > 4.5 and abs(west_p["cn_clear_west"] - west_c["cn_clear_west"]) < 0.001)
check("西侧外围", "西侧旧体块(武英/慈宁外围)距西墙内皮净距(>50m)", (west_p["wuying_clear_west"], west_c["wuying_clear_west"]),
      west_p["wuying_clear_west"] > 50.0 and abs(west_p["wuying_clear_west"] - west_c["wuying_clear_west"]) < 0.001)
check("西侧外围", "西侧旧体块距慈宁宫花园东界净距(>1.0m无重叠)", (west_p["ic_to_cn_gap"], west_c["ic_to_cn_gap"]),
      west_p["ic_to_cn_gap"] > 1.0 and abs(west_p["ic_to_cn_gap"] - west_c["ic_to_cn_gap"]) < 0.001)
check("西侧外围", "西墙内马道距西侧旧体块净距(>50m无碰撞)", (west_p["ramp_clear_ic"], west_c["ramp_clear_ic"]),
      west_p["ramp_clear_ic"] > 50.0 and abs(west_p["ramp_clear_ic"] - west_c["ramp_clear_ic"]) < 0.001)

# 4. Honest contact table (logs/接触点31.csv) from Beijing City entry on central-axis control structures
bpy.ops.wm.open_mainfile(filepath=str(CITY), load_ui=False, use_scripts=False)
deps_c = bpy.context.evaluated_depsgraph_get()
contact_rows = []
for cname, ctype, base in [
    ("神武门东下马碑座", "北中轴控制点支承", "神武门北广场铺地"),
    ("神武门西下马碑座", "北中轴控制点支承", "神武门北广场铺地"),
    ("东朝房北段", "南中轴控制点支承", "午门端门广场铺地"),
    ("西朝房北段", "南中轴控制点支承", "午门端门广场铺地"),
]:
    pts = inset_five_points(bpy.data.objects[cname], inset_ratio=0.20)
    m = measure_support_pair(deps_c, cname, base, pts[0][0], pts[0][1], 0.0, tol=0.0002)
    contact_rows.append([cname, ctype, base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])
    gap = round(abs(m["comp_z"] - m["base_z"]), 6)
    check("中轴控制支承", f"{cname} 中心点实测间隙(<0.2mm)", gap, gap < 0.0002)

with (ROOT / "logs/全城三套尺寸与控制点31.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["类别/点位", "宫城实测", "北京城实测", "差值/残差m", "预置容差m", "图版比例与变换", "说明"])
    for r in dim_rows:
        w.writerow(r)
    for r in ctrl_rows:
        w.writerow(r)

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
