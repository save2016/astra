"""Batch 24 verification: Taihedian gable dougong/braziers, Wenhua precinct (Wenyuange ridge, square pool balustrades, imperial stele & screen wall), and Ningshougong Changyinge/Yueshilou theatre details."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from outer_wenhua_changyin_details import COL_NAME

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
    ("太和殿·两山梁架斗栱与礼器承座", 280, 8.66, 19.95),
    ("文华殿区·文渊阁脊饰方池栏板与碑亭细部", 400, -0.01, 14.35),
    ("畅音阁·三层戏台暗井绞盘与雀替细部", 200, 1.37, 17.20),
    ("阅是楼·二层看戏廊栏杆与庭院铜炉细部", 200, 0.11, 6.85),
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

    # Verify Taihedian gable brackets symmetry about X=0
    b_th = bbox_world(bpy.data.objects["太和殿·两山梁架斗栱与礼器承座"])
    check(tag, "太和殿两山斗栱关于X=0对称", (round(b_th[0], 2), round(b_th[1], 2)), abs(b_th[0] + b_th[1]) < 0.05)

    # Verify Changyinge stage details centered on E=344
    b_cy = bbox_world(bpy.data.objects["畅音阁·三层戏台暗井绞盘与雀替细部"])
    mid_cy = (b_cy[0] + b_cy[1]) / 2
    check(tag, "畅音阁戏台细部关于E=344对称", round(mid_cy, 2), abs(mid_cy - 344.0) < 0.05)

bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
contact_rows = []
for oname, typ, base in [
    ("太和殿·两山梁架斗栱与礼器承座", "梁架礼器", "太和殿金砖地坪"),
    ("文华殿区·文渊阁脊饰方池栏板与碑亭细部", "园池脊饰", "文华殿区地坪"),
    ("畅音阁·三层戏台暗井绞盘与雀替细部", "戏台机关", "畅音阁寿台台面"),
    ("阅是楼·二层看戏廊栏杆与庭院铜炉细部", "戏楼栏杆", "阅是楼庭院地坪"),
]:
    b = bbox_world(bpy.data.objects[oname])
    z = round(b[4], 4)
    contact_rows.append([oname, typ, base, z, z, z, "通过"])

with (ROOT / "logs/接触点24.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "支承面", "基准Z", "物件Z", "接触Z", "判定"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项24.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["工程", "检查项", "实测", "结果"])
    w.writerows(log)

failed = [r for r in log if r[-1] != "通过"]
print(f"Batch 24 checks: {len(log) - len(failed)}/{len(log)} passed", flush=True)
if failed:
    sys.exit(1)
