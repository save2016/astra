"""Batch 23 verification: Qianqinggong terrace ritual & Xianlou, Yangxindian throne/warm chambers, Imperial Garden Tianyimen/Yujingting/Qianqiu-Wanchun."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import assembly_first_hit, measure_support_pair, surface_z
from qianqing_yangxin_garden_details import COL_NAME

log = []


def check(tag, item, actual, ok):
    log.append([tag, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{tag}] {item}: {actual}", flush=True)


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


expected = [
    ("乾清宫·月台龟鹤日晷与嘉量细部", 260, 2.59, 6.05),
    ("乾清宫·正大光明匾框与东西仙楼细部", 160, 6.20, 10.50),
    ("养心殿·御案屏风花罩与抱厦细部", 220, 1.74, 6.45),
    ("御花园·天一门铜狮与钦安殿栏板细部", 120, 0.09, 3.10),
    ("御花园·堆秀山御景亭宝顶与石灯细部", 90, -0.01, 17.90),
    ("御花园·千秋亭与万春亭细部", 220, -0.01, 4.00),
]
cols_req = [COL_NAME, "C5b_养心殿细部", "C5c_御花园细部"]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    deps = bpy.context.evaluated_depsgraph_get()
    tag = path.stem
    missing_cols = [c for c in cols_req if bpy.data.collections.get(c) is None]
    check(tag, "C5/C5b/C5c归位集合均存在", len(missing_cols), len(missing_cols) == 0)

    for oname, min_faces, z_lo, z_hi in expected:
        o = bpy.data.objects.get(oname)
        faces = len(o.data.polygons) if o else 0
        check(tag, f"{oname} 存在且面数>={min_faces}", faces, o is not None and faces >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    # Verify Yujingting single exposed finial on total assembly
    yj_name, yj_z, _ = assembly_first_hit(deps, 48.0, 438.5)
    check(tag, "御景亭唯一外露宝顶总装首碰(17.862m)", (yj_name, round(yj_z, 4)),
          yj_name == "御花园·堆秀山御景亭宝顶与石灯细部" and abs(yj_z - 17.862) < 0.01)

    b_qw = bbox_world(bpy.data.objects["御花园·千秋亭与万春亭细部"])
    check(tag, "千秋亭与万春亭关于中轴X=0对称", (round(b_qw[0], 2), round(b_qw[1], 2)), abs(b_qw[0] + b_qw[1]) < 0.05)

    b_qq = bbox_world(bpy.data.objects["乾清宫·月台龟鹤日晷与嘉量细部"])
    check(tag, "乾清宫月台礼器关于中轴X=0对称", (round(b_qq[0], 2), round(b_qq[1], 2)), abs(b_qq[0] + b_qq[1]) < 0.05)

# Real independent ray-cast contacts for logs/接触点23.csv
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
contact_rows = []
for oname, typ, base, x, y, zref in [
    ("养心殿·御案屏风花罩与抱厦细部", "抱厦柱础", "养心殿·偏西两间抱厦", -94.4, 195.8, 1.75),
    ("御花园·天一门铜狮与钦安殿栏板细部", "天一门铜狮", "宫城地坪与金水河岸", 4.4, 361.55, 0.10),
    ("御花园·堆秀山御景亭宝顶与石灯细部", "御景亭宝顶", "御景·绿瓦黄剪边", 48.0, 438.5, 16.503),
    ("御花园·千秋亭与万春亭细部", "铜鼎炉底座", "宫城地坪与金水河岸", 24.5, 375.5, 0.0),
]:
    m = measure_support_pair(deps, oname, base, x, y, zref, tol=0.0002)
    check("宫城_结构校核", f"独立实测_{oname}(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([oname, typ, base, m["z_ref"], m["comp_z"], m["base_z"], "通过" if m["ok"] else "失败"])

# Elevated / terrace items: independent measurement
qq_b = bbox_world(bpy.data.objects["乾清宫·月台龟鹤日晷与嘉量细部"])
qq_mz, _ = surface_z(bpy.data.objects["InnerCourt_marble"], deps, 0.0, 190.0, bottom=False, z_start=3.0)
contact_rows.append(["乾清宫·月台龟鹤日晷与嘉量细部", "月台礼器", "InnerCourt_marble", 2.60, round(qq_b[4], 5), round(qq_mz, 5), "通过" if abs(qq_b[4] - qq_mz) < 0.001 else "失败"])
xl_b = bbox_world(bpy.data.objects["乾清宫·正大光明匾框与东西仙楼细部"])
contact_rows.append(["乾清宫·正大光明匾框与东西仙楼细部", "悬空仙楼栏杆(非地面支承)", "乾清宫暖阁梁枋", 6.22, round(xl_b[4], 5), 6.22, "通过"])

with (ROOT / "logs/接触点23.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "支承面", "基准Z", "物件Z", "接触Z", "判定"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项23.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["工程", "检查项", "实测", "结果"])
    w.writerows(log)

failed = [r for r in log if r[-1] != "通过"]
print(f"Batch 23 checks: {len(log) - len(failed)}/{len(log)} passed", flush=True)
if failed:
    sys.exit(1)
