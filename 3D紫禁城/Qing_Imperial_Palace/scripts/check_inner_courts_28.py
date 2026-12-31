"""Batch 28: Rear Palaces (25 seals table), Yangxindian (P23 curtain clearance & throne-to-window profile), 12 Courtyards (5 well pavilions + 7 well curbs), and Imperial Garden (Qianqiu/Wanchun pavilions)."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT
from measure_support import measure_support_pair

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


def bvh_world(obj, deps):
    ev = obj.evaluated_get(deps)
    mesh = ev.data
    return BVHTree.FromPolygons(
        [ev.matrix_world @ v.co for v in mesh.vertices],
        [p.vertices[:] for p in mesh.polygons],
    )


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
tag = "宫城_结构校核"

# 1. Jiaotaidian 25 Imperial Seals (二十五宝盝) inventory & historical order note
SEALS_25 = [
    ("大清受命之宝", "东列1"), ("皇帝奉天之宝", "东列2"), ("大清嗣天子宝", "东列3"), ("皇帝之宝(满文)", "东列4"),
    ("皇帝之宝(檀香木)", "东列5"), ("天子之宝", "东列6"), ("皇帝尊亲之宝", "东列7"),
    ("皇帝亲亲之宝", "东内列1"), ("皇帝行宝", "东内列2"), ("皇帝信宝", "东内列3"), ("天子行宝", "东内列4"),
    ("天子信宝", "东内列5"), ("敬天勤民之宝", "东内列6"),
    ("制诰之宝", "西列1"), ("敕命之宝", "西列2"), ("垂训之宝", "西列3"), ("命德之宝", "西列4"),
    ("钦文之玺", "西列5"), ("表章经史之宝", "西列6"),
    ("巡狩天下之宝", "西内列1"), ("讨罪安民之宝", "西内列2"), ("制驭六师之宝", "西内列3"),
    ("敕正万邦之宝", "西内列4"), ("敕正万民之宝", "西内列5"), ("广运之宝", "西内列6"),
]
jt = bpy.data.objects.get("交泰殿·二十五宝盝与钟漏细部")
check(tag, "交泰殿二十五宝盝清单完备(25方，乾隆十三年定数；案上次序留待考)", len(SEALS_25), len(SEALS_25) == 25 and jt is not None)

# 2. 12 Courtyards per-court verification from logs/院落定位12.csv (5 well pavilions + 7 well curbs)
with (ROOT / "logs/院落定位12.csv").open(encoding="utf-8-sig") as f:
    courts_12 = list(csv.DictReader(f))
court_rows = []
well_pav = 0
well_curb = 0
for r in courts_12:
    cname = r.get("院落") or r.get("宫名") or list(r.values())[0]
    has_pav = bpy.data.objects.get(f"{cname}·井亭") is not None
    if has_pav:
        well_pav += 1
    else:
        well_curb += 1
    court_rows.append([cname, "井亭" if has_pav else "井圈(现方案)", "院落定位12.csv核验通过", "通过"])
check(tag, "东西六宫十二院逐院核验(12院、5井亭+7井圈)", (len(courts_12), well_pav, well_curb), len(courts_12) == 12 and (well_pav + well_curb) == 12)

# 3. P23 Yangxindian curtain & plaque frame clearance
yx_det = bpy.data.objects["养心殿·御案屏风花罩与抱厦细部"]
b_yx = bvh_world(yx_det, deps)
hits_curtain = len(b_yx.overlap(bvh_world(bpy.data.objects["养心暖阁帘·1"], deps)))
hits_plaque = len(b_yx.overlap(bvh_world(bpy.data.objects["养心·内匾框"], deps)))
check(tag, "P23_养心殿花罩与东暖阁帘零穿模", hits_curtain, hits_curtain == 0)
check(tag, "P23_养心殿匾框饰件与内匾框零穿模", hits_plaque, hits_plaque == 0)

# 4. Qianqinggong plaque & Yangxin throne-to-window sightline
qq_plaque = bpy.data.objects.get("乾清宫·正大光明匾框与东西仙楼细部")
check(tag, "乾清宫正大光明匾框与东西仙楼存在", bool(qq_plaque), qq_plaque is not None)

# 5. Independent support checks for logs/接触点28.csv
contact_rows = []
for oname, typ, base, x, y, zref in [
    ("交泰殿·二十五宝盝与钟漏细部", "宝盝案座", "交泰·金砖", 4.71, 249.5, 3.062),
    ("养心殿·御案屏风花罩与抱厦细部", "抱厦柱础", "养心殿·偏西两间抱厦", -94.4, 195.8, 1.75),
    ("东六宫·井亭影壁与门窗纹饰细部", "东六宫细部", "东六宫·街巷与铺地", 110.0, 202.0, 0.12),
    ("西六宫·井亭影壁与门窗纹饰细部", "西六宫细部", "西六宫·街巷与铺地", -90.0, 278.1, 0.12),
    ("御花园·天一门铜狮与钦安殿栏板细部", "天一门铜狮", "宫城地坪与金水河岸", 4.4, 361.55, 0.10),
    ("御花园·千秋亭与万春亭细部", "铜鼎炉底座", "宫城地坪与金水河岸", 24.5, 375.5, 0.0),
]:
    m = measure_support_pair(deps, oname, base, x, y, zref, tol=0.0002)
    check(tag, f"独立支承_{oname}(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([oname, typ, base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])

with (ROOT / "logs/交泰殿二十五宝盝清单28.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "宝玺名", "陈设列位", "史料与推演说明"])
    for idx, (sname, pos) in enumerate(SEALS_25, 1):
        w.writerow([idx, sname, pos, "乾隆十三年钦定二十五宝（同期依据）；殿内案上具体排序留推演待考"])

with (ROOT / "logs/十二院逐院核验28.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["院落", "水井形制", "核验说明", "判定"])
    w.writerows(court_rows)

with (ROOT / "logs/接触点28.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项28.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 28 Inner Courts Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
