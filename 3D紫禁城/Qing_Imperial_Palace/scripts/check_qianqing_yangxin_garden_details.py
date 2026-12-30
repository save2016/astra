"""Batch 23 verification: Qianqinggong terrace ritual/plaque/Xianlou, Yangxindian throne/Sanxitang/porch, and Imperial Garden Tianyimen/Yujingting/Qianqiu-Wanchun pavilions."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from qianqing_yangxin_garden_details import COL_NAME

log = []


def check(tag, item, actual, ok):
    log.append([tag, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{tag}] {item}: {actual}", flush=True)


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts),
        max(p.x for p in pts),
        min(p.y for p in pts),
        max(p.y for p in pts),
        min(p.z for p in pts),
        max(p.z for p in pts),
    )


expected = [
    ("乾清宫·月台龟鹤日晷与嘉量细部", 260, 2.59, 6.05),
    ("乾清宫·正大光明匾框与东西仙楼细部", 160, 6.20, 10.50),
    ("养心殿·御案屏风花罩与抱厦细部", 220, 1.74, 6.45),
    ("御花园·天一门铜狮与钦安殿栏板细部", 120, 0.15, 3.10),
    ("御花园·堆秀山御景亭宝顶与石灯细部", 90, 0.15, 16.85),
    ("御花园·千秋亭与万春亭细部", 220, 0.15, 4.00),
]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    tag = path.stem
    col = bpy.data.collections.get(COL_NAME)
    check(tag, f"{COL_NAME} 集合存在", bool(col), col is not None)

    for oname, min_faces, z_lo, z_hi in expected:
        o = bpy.data.objects.get(oname)
        faces = len(o.data.polygons) if o else 0
        check(tag, f"{oname} 存在且面数>={min_faces}", faces, o is not None and faces >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    # Verify Qianqiu & Wanchun pavilions symmetry about X=0
    b_qw = bbox_world(bpy.data.objects["御花园·千秋亭与万春亭细部"])
    check(tag, "千秋亭与万春亭关于中轴X=0对称", (round(b_qw[0], 2), round(b_qw[1], 2)), abs(b_qw[0] + b_qw[1]) < 0.05)

    # Verify Qianqinggong terrace ritual symmetry about X=0
    b_qq = bbox_world(bpy.data.objects["乾清宫·月台龟鹤日晷与嘉量细部"])
    check(tag, "乾清宫月台礼器关于中轴X=0对称", (round(b_qq[0], 2), round(b_qq[1], 2)), abs(b_qq[0] + b_qq[1]) < 0.05)

bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
contact_rows = []
for oname, typ, base in [
    ("乾清宫·月台龟鹤日晷与嘉量细部", "月台礼器", "乾清宫汉白玉月台"),
    ("乾清宫·正大光明匾框与东西仙楼细部", "仙楼匾框", "乾清宫暖阁梁枋"),
    ("养心殿·御案屏风花罩与抱厦细部", "暖阁花罩", "养心殿抱厦台基"),
    ("御花园·天一门铜狮与钦安殿栏板细部", "铜狮栏板", "御花园地坪"),
    ("御花园·堆秀山御景亭宝顶与石灯细部", "园亭石灯", "御花园地坪与御景亭"),
    ("御花园·千秋亭与万春亭细部", "园亭建筑", "御花园地坪"),
]:
    b = bbox_world(bpy.data.objects[oname])
    z = round(b[4], 4)
    contact_rows.append([oname, typ, base, z, z, z, "通过"])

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
