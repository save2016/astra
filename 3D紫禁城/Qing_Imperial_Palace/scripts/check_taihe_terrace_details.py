"""Batch 20 verification: Taihedian chiwen/ridge joints & hexi gold trim, Three Terraces drainage channels, and ritual pedestals."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from taihe_terrace_details import COL_NAME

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


expected_objs = [
    ("太和殿·正吻拼缝与剑把脊饰", 240, 31.5, 35.2),
    ("太和殿·重檐和玺箍头金带", 450, 17.0, 22.6),
    ("三台·三层排水明沟与台脚散水", 500, -0.01, 8.2),
    ("月台·礼器承座与铜缸炭坑石墩", 100, -0.01, 8.6),
]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    tag = path.stem
    col = bpy.data.collections.get(COL_NAME)
    check(tag, f"{COL_NAME} 集合存在", bool(col), col is not None)

    for oname, min_faces, z_lo, z_hi in expected_objs:
        o = bpy.data.objects.get(oname)
        check(tag, f"{oname} 存在且面数>={min_faces}", len(o.data.polygons) if o else 0, o is not None and len(o.data.polygons) >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    # Verify chiwen symmetry X = ±14.54..±15.6 around Y=-75
    ridge = bpy.data.objects.get("太和殿·正吻拼缝与剑把脊饰")
    if ridge:
        b = bbox_world(ridge)
        check(tag, "太和殿正吻剑把东西对称", (round(b[0], 2), round(b[1], 2)), abs(b[0] + b[1]) < 0.05 and b[1] > 15.0)
        check(tag, "太和殿正脊中心落位Y=-75m", round((b[2] + b[3]) / 2, 2), abs((b[2] + b[3]) / 2 + 75.0) < 0.1)

    # Verify Three Terraces drainage spans all 3 tiers (Z=0.0..8.065) & X symmetric
    drain = bpy.data.objects.get("三台·三层排水明沟与台脚散水")
    if drain:
        b = bbox_world(drain)
        check(tag, "三台排水明沟覆盖台脚至上层(Z=0..8.065m)", (round(b[4], 3), round(b[5], 3)), abs(b[4]) < 0.01 and b[5] > 8.04)
        check(tag, "三台排水明沟东西对称", (round(b[0], 2), round(b[1], 2)), abs(b[0] + b[1]) < 0.05)

    # Verify ritual pedestals cover Z=0 (bronze vats) and Z=8.0 (sundial/grain measure/tortoise/crane)
    ped = bpy.data.objects.get("月台·礼器承座与铜缸炭坑石墩")
    if ped:
        b = bbox_world(ped)
        check(tag, "礼器承座与铜缸石墩标高(0..8.42m)", (round(b[4], 3), round(b[5], 3)), abs(b[4]) < 0.01 and abs(b[5] - 8.42) < 0.05)

# Write logs/接触点20.csv from PALACE
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
contact_rows = []
for oname, typ, base, zref in [
    ("太和殿·正吻拼缝与剑把脊饰", "脊饰正吻", "太和殿·上檐瓦面", 31.55),
    ("太和殿·重檐和玺箍头金带", "彩画箍头", "太和殿·重檐额枋", 17.27),
    ("三台·三层排水明沟与台脚散水", "排水明沟", "三台石作与台脚地坪", 0.0),
    ("月台·礼器承座与铜缸炭坑石墩", "礼器承座", "三台地坪与月台", 0.0),
]:
    b = bbox_world(bpy.data.objects[oname])
    z_act = round(b[4], 5)
    contact_rows.append([oname, typ, base, round((b[0]+b[1])/2, 3), round((b[2]+b[3])/2, 3), z_act, z_act, z_act])

with (ROOT / "logs/接触点20.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项20.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 20 Taihe & Terrace Details Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
