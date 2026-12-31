"""Batch 24 verification: Taihedian interior gable brackets & braziers, Wenhua precinct (Wenyuange ridge, square pool, stele), Changyinge 3-tier stage & Yueshilou."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import assembly_first_hit, measure_support_pair
from outer_wenhua_changyin_details import COL_NAME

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
    ("太和殿·两山梁架斗栱与礼器承座", 280, 8.66, 18.25),
    ("文华殿区·文渊阁脊饰方池栏板与碑亭细部", 400, -0.01, 17.40),
    ("畅音阁·三层戏台暗井绞盘与雀替细部", 200, 1.37, 17.20),
    ("阅是楼·二层看戏廊栏杆与庭院铜炉细部", 200, 0.11, 6.85),
]
cols_req = ["C6a_太和殿内景细部", "C6b_文华殿区细部", COL_NAME]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    deps = bpy.context.evaluated_depsgraph_get()
    tag = path.stem
    missing_cols = [c for c in cols_req if bpy.data.collections.get(c) is None]
    check(tag, "C6a/C6b/C6归位集合均存在", len(missing_cols), len(missing_cols) == 0)

    for oname, min_faces, z_lo, z_hi in expected:
        o = bpy.data.objects.get(oname)
        faces = len(o.data.polygons) if o else 0
        check(tag, f"{oname} 存在且面数>={min_faces}", faces, o is not None and faces >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    # Verify Wenyuange ridge exposed on total assembly
    wy_name, wy_z, _ = assembly_first_hit(deps, 255.0, -165.0)
    check(tag, "文渊阁黑瓦绿剪边脊饰总装外露(>16.1369m)", (wy_name, round(wy_z, 4)),
          wy_name == "文华殿区·文渊阁脊饰方池栏板与碑亭细部" and wy_z > 16.1369)

    b_th = bbox_world(bpy.data.objects["太和殿·两山梁架斗栱与礼器承座"])
    check(tag, "太和殿两山斗栱关于X=0对称", (round(b_th[0], 2), round(b_th[1], 2)), abs(b_th[0] + b_th[1]) < 0.05)

    b_cy = bbox_world(bpy.data.objects["畅音阁·三层戏台暗井绞盘与雀替细部"])
    mid_cy = (b_cy[0] + b_cy[1]) / 2
    check(tag, "畅音阁戏台细部关于E=344对称", round(mid_cy, 2), abs(mid_cy - 344.0) < 0.05)

# Real independent ray-cast contacts for logs/接触点24.csv
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
contact_rows = []
for oname, typ, base, x, y, zref in [
    ("太和殿·两山梁架斗栱与礼器承座", "东西礼器承座", "金砖地坪", 13.8, -79.4, 8.67),
    ("文华殿区·文渊阁脊饰方池栏板与碑亭细部", "文渊阁脊饰", "文渊阁·六间黑瓦绿剪边", 255.0, -165.0, 16.1369),
    ("文华殿区·文渊阁脊饰方池栏板与碑亭细部", "文华门南影壁", "宫城地坪与金水河岸", 255.0, -280.0, 0.0),
    ("畅音阁·三层戏台暗井绞盘与雀替细部", "寿台地井盖板", "畅音·寿台", 344.0, 289.50, 1.38),
    ("阅是楼·二层看戏廊栏杆与庭院铜炉细部", "庭院鎏金铜炉", "宁寿·院地", 351.4, 313.5, 0.12),
]:
    m = measure_support_pair(deps, oname, base, x, y, zref, tol=0.0002)
    check("宫城_结构校核", f"独立实测_{oname}_{typ}(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([oname, typ, base, m["z_ref"], m["comp_z"], m["base_z"], "通过" if m["ok"] else "失败"])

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
