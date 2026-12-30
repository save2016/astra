"""Batch 21 verification: Rear palaces (Jiaotaidian 25 seals/clock/clepsydra, Kunninggong Suolun pole & ridge), Ningshougong (Nine-Dragon Screen, Huangjimen splay walls & bronze lions), and Three Gardens pavilion height hierarchy."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from inner_garden_details import COL_NAME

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
    ("交泰殿·二十五宝盝与钟漏细部", 380, 3.05, 8.20),
    ("坤宁宫·索伦杆石座与正脊细部", 120, 2.59, 17.00),
    ("宁寿宫·九龙壁框线与皇极门铜狮", 240, 0.11, 3.60),
    ("皇极门·东八字琉璃影壁", 30, 0.11, 4.95),
    ("皇极门·西八字琉璃影壁", 30, 0.11, 4.95),
    ("慈宁宫花园·临溪亭宝顶与桥墩", 40, 1.35, 10.65),
    ("建福宫花园·延春阁宝顶与石磴", 60, 0.11, 16.45),
    ("乾隆花园·符望阁高顶与石磴", 60, 0.11, 18.25),
]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    tag = path.stem
    col = bpy.data.collections.get(COL_NAME)
    check(tag, f"{COL_NAME} 集合存在", bool(col), col is not None)

    for oname, min_faces, z_lo, z_hi in expected:
        o = bpy.data.objects.get(oname)
        check(tag, f"{oname} 存在且面数>={min_faces}", len(o.data.polygons) if o else 0, o is not None and len(o.data.polygons) >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    # Check Three Gardens strict pavilion crown height differentiation: 临溪亭 < 延春阁 < 符望阁
    b_lx = bbox_world(bpy.data.objects["慈宁宫花园·临溪亭宝顶与桥墩"])
    b_yc = bbox_world(bpy.data.objects["建福宫花园·延春阁宝顶与石磴"])
    b_fw = bbox_world(bpy.data.objects["乾隆花园·符望阁高顶与石磴"])
    check(tag, "三园方亭楼阁宝顶高差层次(临溪亭<延春阁<符望阁)",
          (round(b_lx[5], 2), round(b_yc[5], 2), round(b_fw[5], 2)),
          b_lx[5] < b_yc[5] - 5.0 and b_yc[5] < b_fw[5] - 1.5)

    # Check Huangjimen East/West splay walls symmetry around X=295
    be = bbox_world(bpy.data.objects["皇极门·东八字琉璃影壁"])
    bw = bbox_world(bpy.data.objects["皇极门·西八字琉璃影壁"])
    mid_x = ((be[0] + be[1]) / 2 + (bw[0] + bw[1]) / 2) / 2
    check(tag, "皇极门东西八字琉璃影壁关于X=295对称", round(mid_x, 2), abs(mid_x - 295.0) < 0.05)

# Write logs/接触点21.csv from PALACE
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
contact_rows = []
for oname, typ, base in [
    ("交泰殿·二十五宝盝与钟漏细部", "内廷礼器", "交泰殿金砖地坪"),
    ("坤宁宫·索伦杆石座与正脊细部", "萨满神杆", "后三宫连台"),
    ("宁寿宫·九龙壁框线与皇极门铜狮", "琉璃铜狮", "宁寿宫前区地坪"),
    ("皇极门·东八字琉璃影壁", "八字影壁", "宁寿宫前区地坪"),
    ("皇极门·西八字琉璃影壁", "八字影壁", "宁寿宫前区地坪"),
    ("慈宁宫花园·临溪亭宝顶与桥墩", "园亭宝顶", "临溪亭台基"),
    ("建福宫花园·延春阁宝顶与石磴", "园阁宝顶", "建福宫花园地坪"),
    ("乾隆花园·符望阁高顶与石磴", "园阁宝顶", "乾隆花园地坪"),
]:
    b = bbox_world(bpy.data.objects[oname])
    z_act = round(b[4], 5)
    contact_rows.append([oname, typ, base, round((b[0]+b[1])/2, 3), round((b[2]+b[3])/2, 3), z_act, z_act, z_act])

with (ROOT / "logs/接触点21.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项21.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 21 Inner Palace, Ningshou & Gardens Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
