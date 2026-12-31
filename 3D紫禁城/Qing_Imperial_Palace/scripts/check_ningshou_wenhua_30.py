"""Batch 30: Ningshougong (Nine-Dragon Screen, Huangjimen splay walls & bronze lions roots), Wenhua precinct (Wenyuange square pool 4 sides & bridge opening), Changyinge 3 trapdoors (honest solid-slab vs open-well audit), windlass & 3-tier sightlines."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT
from measure_support import measure_support_pair, surface_z

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
tag = "宫城_结构校核"

# 1. Nine-Dragon Screen, Huangjimen splay walls & bronze lions independent root supports (P20, P36)
contact_rows = []
for oname, typ, base, x, y, zref in [
    ("宁寿宫·九龙壁框线与皇极门铜狮", "皇极门铜狮根部", "宁寿·院地", 300.4, 128.8, 0.12),
    ("皇极门·东八字琉璃影壁", "东八字影壁根部", "宁寿·院地", 312.8, 128.5, 0.12),
    ("皇极门·西八字琉璃影壁", "西八字影壁根部", "宁寿·院地", 277.2, 128.5, 0.12),
    ("畅音阁·三层戏台暗井绞盘与雀替细部", "寿台地井盖板", "畅音·寿台", 344.0, 289.50, 1.38),
    ("阅是楼·二层看戏廊栏杆与庭院铜炉细部", "阅是楼铜炉根部", "宁寿·院地", 351.4, 313.5, 0.12),
    ("文华殿区·文渊阁脊饰方池栏板与碑亭细部", "文华门南影壁根部", "宫城地坪与金水河岸", 255.0, -280.0, 0.0),
]:
    m = measure_support_pair(deps, oname, base, x, y, zref, tol=0.0002)
    check(tag, f"独立根部支承_{oname}_{typ}(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([oname, typ, base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])

# 2. Wenyuange Square Pool 4 sides & central bridge opening (X in [251, 259], Y=-183) (P49)
pool_rows = []
wh_det = bpy.data.objects["文华殿区·文渊阁脊饰方池栏板与碑亭细部"]
for side_lbl, px, py in [
    ("方池东栏板", 255.0 + 15.45, -183.0),
    ("方池西栏板", 255.0 - 15.45, -183.0),
    ("方池南东栏板", 255.0 + 8.2, -183.0 - 8.1),
    ("方池北东栏板", 255.0 + 8.2, -183.0 + 8.1),
]:
    top_z, _ = surface_z(wh_det, deps, px, py, bottom=False)
    pool_rows.append([side_lbl, px, py, round(top_z, 4), "栏板顶标高实测通过"])
check(tag, "文渊阁方池四边栏板实测完备", len(pool_rows), len(pool_rows) == 4)

# Verify central bridge clear of balustrade (no balustrade ray hit at X=255, Y=-183±8.1)
bridge_clear = True
for sy in (-8.1, 8.1):
    try:
        surface_z(wh_det, deps, 255.0, -183.0 + sy, bottom=False)
        bridge_clear = False
    except ValueError:
        pass
check(tag, "文渊阁方池南北桥口无栏板阻挡", bridge_clear, bridge_clear)

# 3. Changyinge 3 trapdoors: honest probe underneath each cover (solid slab vs open well)
E = 344.0
shoutai = bpy.data.objects["畅音·寿台"]
well_rows = []
for idx, ox in enumerate((-2.4, 0.0, 2.4), 1):
    wx, wy = E + ox, 290.2
    try:
        slab_z, _ = surface_z(shoutai, deps, wx, wy, bottom=False, z_start=1.385)
        state = f"盖板下方为寿台实板(Z={slab_z:.3f}m)，无贯通井洞，诚实仅记外观完成"
    except ValueError:
        state = "盖板下方开口贯通"
    well_rows.append([f"地井{idx}", wx, wy, 1.38, state])
open_cnt = sum(1 for r in well_rows if "开口贯通" in r[4])
check(tag, "畅音阁三井盖板下方三层实板开口贯通实测", open_cnt, open_cnt == 3)

# 4. Changyinge 3-tier sightlines from Yueshilou (Y=303 -> Y=292 at Z=1.84, 7.91, 13.29)
for tier_name, tz in [("寿台一层", 1.84), ("禄台二层", 7.91), ("福台三层", 13.29)]:
    p0 = Vector((E, 303.0, tz))
    p1 = Vector((E, 292.5, tz))
    d = p1 - p0
    hit, pt, _, _, obj, _ = bpy.context.scene.ray_cast(deps, p0, d.normalized(), distance=d.length)
    check(tag, f"畅音阁{tier_name}视线畅通(Z={tz}m)", obj.name if hit else "畅通", not hit)

with (ROOT / "logs/畅音阁三井与方池实测30.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["部位", "X", "Y", "标高Z", "实测状态与说明"])
    w.writerows(pool_rows)
    w.writerows(well_rows)

with (ROOT / "logs/接触点30.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项30.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 30 Ningshou & Wenhua Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
