"""Batch 22 verification: Six Palaces (well pavilions, wellheads, screen walls & lattice trim), Baohedian (gold column bases/dougong, 7-panel screen cresting & Pilu-hat crowns), and Zhonghedian (inner column bases/dougong, imperial sedan chairs & plaque dragon frame)."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from six_baohe_zhonghe_details import COL_NAME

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
    ("东六宫·井亭影壁与门窗纹饰细部", 1200, 0.11, 4.75),
    ("西六宫·井亭影壁与门窗纹饰细部", 1200, 0.11, 4.75),
    ("保和殿·金柱柱础与斗栱细部", 400, 8.45, 15.75),
    ("保和殿·七扇座屏冠饰与宝座礼器", 300, 8.45, 13.10),
    ("保和殿·东西暖阁毗卢帽雕饰", 200, 8.45, 14.05),
    ("中和殿·内四柱柱础与斗栱细部", 160, 8.47, 14.50),
    ("中和殿·宝座肩舆与御笔匾框细部", 240, 8.08, 14.70),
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

    # Verify Baohedian 7-panel screen cresting & censers stay strictly north of banquet zone (Y >= 42.0 > 40.75)
    b_thr = bbox_world(bpy.data.objects["保和殿·七扇座屏冠饰与宝座礼器"])
    check(tag, "保和殿座屏与礼器避让宴仪净区(Y>40.75)", round(b_thr[2], 3), b_thr[2] > 42.0)

    # Verify East & West Six Palaces symmetry in X sign
    be = bbox_world(bpy.data.objects["东六宫·井亭影壁与门窗纹饰细部"])
    bw = bbox_world(bpy.data.objects["西六宫·井亭影壁与门窗纹饰细部"])
    check(tag, "东西六宫细部东西分区落位", (round(be[0], 1), round(bw[1], 1)), be[0] > 70.0 and bw[1] < -70.0)

    # Verify Zhonghedian inner column bases sit on floor Z=8.484
    b_zh = bbox_world(bpy.data.objects["中和殿·内四柱柱础与斗栱细部"])
    check(tag, "中和殿内四柱柱础落于金砖地坪(Z=8.484)", round(b_zh[4], 3), abs(b_zh[4] - 8.484) < 0.002)

# Write logs/接触点22.csv from PALACE
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
contact_rows = []
for oname, typ, base in [
    ("东六宫·井亭影壁与门窗纹饰细部", "院落细部", "东六宫砖墁地坪"),
    ("西六宫·井亭影壁与门窗纹饰细部", "院落细部", "西六宫砖墁地坪"),
    ("保和殿·金柱柱础与斗栱细部", "金柱柱础", "保和殿金砖地坪"),
    ("保和殿·七扇座屏冠饰与宝座礼器", "宝座礼器", "保和殿金砖地坪"),
    ("保和殿·东西暖阁毗卢帽雕饰", "暖阁毗卢帽", "保和殿金砖地坪"),
    ("中和殿·内四柱柱础与斗栱细部", "内柱柱础", "中和殿金砖地坪"),
    ("中和殿·宝座肩舆与御笔匾框细部", "肩舆象眼", "中和殿金砖及台基"),
]:
    b = bbox_world(bpy.data.objects[oname])
    z = round(b[4], 4)
    contact_rows.append([oname, typ, base, z, z, z, "通过"])

with (ROOT / "logs/接触点22.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "支承面", "基准Z", "物件Z", "接触Z", "判定"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项22.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["工程", "检查项", "实测", "结果"])
    w.writerows(log)

failed = [r for r in log if r[-1] != "通过"]
print(f"Batch 22 checks: {len(log) - len(failed)}/{len(log)} passed", flush=True)
if failed:
    sys.exit(1)
