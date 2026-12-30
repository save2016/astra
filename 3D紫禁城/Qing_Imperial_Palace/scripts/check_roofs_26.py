"""Batch 26: Six roofs (Kunninggong, Linxiting, Yanchunge, Fuwangge, Yujingting, Wenyuange) center/edge/flank profile & single exposed finial verification."""

import csv
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import assembly_first_hit, measure_support_pair, surface_z

log = []
profile_rows = []
contact_rows = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


ROOF_SPECS = [
    ("坤宁宫", "坤宁·重檐庑殿与正脊", "坤宁宫·索伦杆石座与正脊细部", [(0.0, 296.0, "中心"), (-10.0, 296.0, "西段"), (10.0, 296.0, "东段")]),
    ("文渊阁", "文渊阁·六间黑瓦绿剪边", "文华殿区·文渊阁脊饰方池栏板与碑亭细部", [(255.0, -165.0, "中心"), (245.0, -165.0, "西段"), (265.0, -165.0, "东段")]),
    ("御景亭", "御景·绿瓦黄剪边", "御花园·堆秀山御景亭宝顶与石灯细部", [(48.0, 438.5, "中心")]),
    ("临溪亭", "临溪亭", "慈宁宫花园·临溪亭宝顶与桥墩", [(-342.0, 41.0, "中心")]),
    ("延春阁", "延春阁", "建福宫花园·延春阁宝顶与石磴", [(-296.0, 409.0, "中心")]),
    ("符望阁", "符望阁", "乾隆花园·符望阁高顶与石磴", [(246.0, 417.0, "中心")]),
]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    deps = bpy.context.evaluated_depsgraph_get()
    tag = path.stem
    tops = {}
    for label, host, detail, pts in ROOF_SPECS:
        all_exposed = True
        for x, y, pos in pts:
            hz, _ = surface_z(bpy.data.objects[host], deps, x, y, bottom=False)
            dz, _ = surface_z(bpy.data.objects[detail], deps, x, y, bottom=False)
            aname, az, _ = assembly_first_hit(deps, x, y)
            ok = (aname == detail) and (dz > hz + 0.05) and (abs(az - dz) < 0.001)
            if not ok:
                all_exposed = False
            profile_rows.append([tag, label, pos, x, y, host, round(hz, 5), detail, round(dz, 5), aname, round(az, 5), "通过" if ok else "失败"])
            if pos == "中心":
                tops[label] = az
        check(tag, f"{label} 唯一外露顶饰与中缝/两端剖面", round(tops[label], 4), all_exposed)

    d1 = tops["延春阁"] - tops["临溪亭"]
    d2 = tops["符望阁"] - tops["延春阁"]
    check(tag, "三园总装顶高相邻差(>5m, >1.5m)", (round(d1, 4), round(d2, 4)), d1 > 5.0 and d2 > 1.5)

# Independent contact points on PALACE (finial/ridge bottom vs host roof apex/ridge top)
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
for label, host, detail, x, y, zref in [
    ("坤宁宫正脊细部", "坤宁·重檐庑殿与正脊", "坤宁宫·索伦杆石座与正脊细部", 0.0, 296.0, 21.730),
    ("文渊阁黑瓦绿剪边脊饰", "文渊阁·六间黑瓦绿剪边", "文华殿区·文渊阁脊饰方池栏板与碑亭细部", 255.0, -165.0, 16.1369),
    ("御景亭唯一宝顶", "御景·绿瓦黄剪边", "御花园·堆秀山御景亭宝顶与石灯细部", 48.0, 438.5, 16.503),
    ("临溪亭唯一宝顶", "临溪亭", "慈宁宫花园·临溪亭宝顶与桥墩", -342.0, 41.0, 8.807),
    ("延春阁唯一宝顶", "延春阁", "建福宫花园·延春阁宝顶与石磴", -296.0, 409.0, 16.120),
    ("符望阁唯一宝顶", "符望阁", "乾隆花园·符望阁高顶与石磴", 246.0, 417.0, 17.920),
]:
    m = measure_support_pair(deps, detail, host, x, y, zref, tol=0.0002)
    check("宫城_结构校核", f"{label} 独立底面承接实测(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([detail, label, host, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])

with (ROOT / "logs/屋面套合剖面26.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["入口", "建筑", "位置", "X", "Y", "主体", "主体顶Z", "细部", "细部顶Z", "总装首碰", "总装顶Z", "判定"])
    w.writerows(profile_rows)

with (ROOT / "logs/接触点26.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项26.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 26 Roof Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
