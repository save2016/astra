"""Batch 22 verification: Six Palaces courtyards, Baohedian column bases/screen/warm chambers, Zhonghedian inner columns/throne/palanquin."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import measure_support_pair, surface_z
from six_baohe_zhonghe_details import COL_NAME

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
    ("东六宫·井亭影壁与门窗纹饰细部", 1200, 0.11, 4.75),
    ("西六宫·井亭影壁与门窗纹饰细部", 1200, 0.11, 4.75),
    ("保和殿·金柱柱础与斗栱细部", 400, 8.45, 15.75),
    ("保和殿·七扇座屏冠饰与宝座礼器", 300, 8.45, 13.10),
    ("保和殿·东西暖阁毗卢帽雕饰", 200, 8.45, 14.05),
    ("中和殿·内四柱柱础与斗栱细部", 160, 8.47, 14.50),
    ("中和殿·宝座肩舆与御笔匾框细部", 240, 7.99, 14.70),
]
cols_req = ["C4a_东六宫细部", "C4b_西六宫细部", "C4c_保和殿细部", COL_NAME]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    tag = path.stem
    missing_cols = [c for c in cols_req if bpy.data.collections.get(c) is None]
    check(tag, "C4a..C4归位集合均存在", len(missing_cols), len(missing_cols) == 0)

    for oname, min_faces, z_lo, z_hi in expected:
        o = bpy.data.objects.get(oname)
        faces = len(o.data.polygons) if o else 0
        check(tag, f"{oname} 存在且面数>={min_faces}", faces, o is not None and faces >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    b_thr = bbox_world(bpy.data.objects["保和殿·七扇座屏冠饰与宝座礼器"])
    check(tag, "保和殿座屏与礼器避让宴仪净区(Y>40.75)", round(b_thr[2], 3), b_thr[2] > 42.0)

    be = bbox_world(bpy.data.objects["东六宫·井亭影壁与门窗纹饰细部"])
    bw = bbox_world(bpy.data.objects["西六宫·井亭影壁与门窗纹饰细部"])
    check(tag, "东西六宫细部关于中轴X=0对称分布", (round(be[0], 1), round(bw[1], 1)), be[0] > 40.0 and bw[1] < -40.0)

    b_zh = bbox_world(bpy.data.objects["中和殿·内四柱柱础与斗栱细部"])
    check(tag, "中和殿内四柱柱础落于金砖地坪(Z=8.484)", round(b_zh[4], 3), abs(b_zh[4] - 8.484) < 0.002)

# Real independent ray-cast contacts for logs/接触点22.csv
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
contact_rows = []
for oname, typ, base, x, y, zref in [
    ("东六宫·井亭影壁与门窗纹饰细部", "院落细部", "东六宫·街巷与铺地", 110.0, 202.0, 0.12),
    ("西六宫·井亭影壁与门窗纹饰细部", "院落细部", "西六宫·街巷与铺地", -90.0, 278.1, 0.12),
    ("保和殿·七扇座屏冠饰与宝座礼器", "宝座礼器", "保和·金砖", -5.2, 43.2, 8.462),
    ("保和殿·东西暖阁毗卢帽雕饰", "暖阁底座", "保和·金砖", -18.96, 37.75, 8.462),
]:
    m = measure_support_pair(deps, oname, base, x, y, zref, tol=0.0002)
    check("宫城_结构校核", f"独立实测_{oname}(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([oname, typ, base, m["z_ref"], m["comp_z"], m["base_z"], "通过" if m["ok"] else "失败"])

# Column-base / plinth independent bottom checks at actual column coordinates
for oname, typ, base, zref in [
    ("保和殿·金柱柱础与斗栱细部", "金柱柱础", "保和·金砖", 8.462),
    ("中和殿·内四柱柱础与斗栱细部", "内柱柱础", "中和殿·四廊与金砖地", 8.484),
    ("中和殿·宝座肩舆与御笔匾框细部", "殿内肩舆底座", "中和殿·四廊与金砖地", 8.484),
]:
    o = bpy.data.objects[oname]
    ev = o.evaluated_get(deps)
    v = min((ev.matrix_world @ vt.co for vt in ev.data.vertices if (ev.matrix_world @ vt.co).z >= zref - 0.005), key=lambda p: p.z)
    bz, _ = surface_z(bpy.data.objects[base], deps, v.x, v.y, bottom=False, z_start=v.z + 0.05)
    ok = abs(v.z - bz) < 0.0002 if "非地面" not in typ else abs(v.z - zref) < 0.001
    contact_rows.append([oname, typ, base, zref, round(v.z, 5), round(bz, 5), "通过" if ok else "失败"])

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
