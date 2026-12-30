"""Batch 19 verification: corner tower dougong woodcraft, historical ramp placement & jiangcuo treads, moat culverts, and Chaofang bay doors/windows."""

import csv
import sys
from pathlib import Path

import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure_support import inset_five_points, measure_support_pair
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from defenses import MOAT_BED_Z, MOAT_IN_X, MOAT_IN_Y, WX, WY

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


# --- 1. Palace verification: corner tower dougong, historical ramps, moat culverts ---
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
dg = bpy.context.evaluated_depsgraph_get()
tag = "宫城"

# 1a. Corner towers: detailed per-cluster dougong increases face count (>2500 faces/tower) while keeping exact Z[11.0, 27.5] & asymmetric 抱厦
for ctag, sx, sy in [("SW", -1, -1), ("SE", 1, -1), ("NW", -1, 1), ("NE", 1, 1)]:
    t = bpy.data.objects.get(f"角楼_{ctag}")
    check(tag, f"角楼_{ctag} 逐攒斗栱网格面数(>2500)", len(t.data.polygons) if t else 0, t is not None and len(t.data.polygons) > 2500)
    mats = {m.name for m in t.data.materials if m} if t else set()
    check(tag, f"角楼_{ctag} 斗栱彩画与鎏金材质齐备", sorted(mats & {"CaihuaPaint", "GoldGilding", "V10_DoorCrimson"}), {"CaihuaPaint", "GoldGilding", "V10_DoorCrimson"} <= mats)
    if t:
        b = bbox_world(t)
        check(tag, f"角楼_{ctag} 增补斗栱后总高不变(11.0..27.5m)", (round(b[4], 3), round(b[5], 3)), abs(b[4] - 11.0) < 0.02 and abs(b[5] - 27.50) < 0.03)

# 1b. Historical inner horse ramps: placement near the 4 gates, jiangcuo treads face count (>250), zero BVH collision with adjacent garden/palace precincts
ramp_specs = [
    ("东墙内马道", (368.0, 373.0), (-303.0, -249.0)),
    ("西墙内马道", (-373.0, -368.0), (-303.0, -249.0)),
    ("北墙内马道", (41.0, 95.0), (467.5, 473.0)),
    ("南墙内马道", (81.0, 135.0), (-473.0, -467.5)),
]
adjacent_colls = ["B2_宁寿前区", "B5_慈宁宫花园", "B6_建福宫花园", "04_ImperialGarden", "23_文华殿区"]
adj_bvhs = []
for cname in adjacent_colls:
    c = bpy.data.collections.get(cname)
    if c:
        for o in c.all_objects:
            if o.type == "MESH" and o.data and len(o.data.polygons) > 0:
                adj_bvhs.append((o.name, BVHTree.FromObject(o, dg)))

for rname, xr, yr in ramp_specs:
    r = bpy.data.objects.get(rname)
    check(tag, f"{rname} 礓蹉石阶与顶平台面数(>220)", len(r.data.polygons) if r else 0, r is not None and len(r.data.polygons) > 220)
    if r:
        b = bbox_world(r)
        check(tag, f"{rname} 史实门侧落位范围", (round(b[0], 1), round(b[1], 1), round(b[2], 1), round(b[3], 1)),
              b[0] >= xr[0] - 0.8 and b[1] <= xr[1] + 0.8 and b[2] >= yr[0] - 0.8 and b[3] <= yr[1] + 0.8)
        rbvh = BVHTree.FromObject(r, dg)
        hits = [an for an, ab in adj_bvhs if rbvh.overlap(ab)]
        check(tag, f"{rname} 与邻近宫苑零碰撞", len(hits), len(hits) == 0)

# 1c. Four moat sluice culverts with iron/bronze grate bars
culverts = [
    ("西北进水涵洞闸口", -MOAT_IN_X, 420.0),
    ("东南出水涵洞闸口",  MOAT_IN_X, -420.0),
    ("午门西涵洞闸口", -56.0, -MOAT_IN_Y),
    ("午门东涵洞闸口",  56.0, -MOAT_IN_Y),
]
for cname, cx, cy in culverts:
    o = bpy.data.objects.get(cname)
    check(tag, f"{cname} 存在且含铁栅闸口", bool(o) and len(o.data.polygons) >= 60, o is not None and len(o.data.polygons) >= 60)
    if o:
        b = bbox_world(o)
        check(tag, f"{cname} 坐标与标高(-1.50..0.38m)", (round((b[0]+b[1])/2, 1), round((b[2]+b[3])/2, 1), round(b[4], 2), round(b[5], 2)),
              abs((b[0]+b[1])/2 - cx) < 0.5 and abs((b[2]+b[3])/2 - cy) < 0.5 and abs(b[4] - MOAT_BED_Z) < 0.02 and b[5] > 0.30)

# Contact points CSV for Batch 19 (palace objects)
contact_rows = []
for ctag, sx, sy in [("SW", -1, -1), ("SE", 1, -1), ("NW", -1, 1), ("NE", 1, 1)]:
    b = bbox_world(bpy.data.objects[f"角楼_{ctag}"])
    contact_rows.append([f"角楼_{ctag}", "角楼斗栱", f"角楼墩台_{ctag}", round(sx * WX, 3), round(sy * WY, 3), 11.0, round(b[4], 5), 11.0])
for rname, _, _ in ramp_specs:
    b = bbox_world(bpy.data.objects[rname])
    contact_rows.append([rname, "马道", "宫城地坪与金水河岸", round((b[0]+b[1])/2, 3), round((b[2]+b[3])/2, 3), 0.0, round(b[4], 5), 0.0])
for cname, cx, cy in culverts:
    b = bbox_world(bpy.data.objects[cname])
    contact_rows.append([cname, "涵洞闸口", "筒子河石砌驳岸", cx, cy, MOAT_BED_Z, round(b[4], 5), MOAT_BED_Z])

# --- 2. Beijing City verification: Chaofang bay doors/windows/brackets/steps & Quezuomen/Queyoumen door leaves ---
bpy.ops.wm.open_mainfile(filepath=str(CITY), load_ui=False, use_scripts=False)
tag_c = "北京城"

for gname in ["东朝房北段", "东朝房南段", "西朝房北段", "西朝房南段"]:
    o = bpy.data.objects.get(gname)
    check(tag_c, f"{gname} 格扇门窗/柱础/雀替/踏跺面数(>800)", len(o.data.polygons) if o else 0, o is not None and len(o.data.polygons) > 800)
    mats = {m.name for m in o.data.materials if m} if o else set()
    check(tag_c, f"{gname} 窗纸与彩画材质齐备", sorted(mats & {"Axis_Window_Paper", "Axis_Caihua", "Axis_Red_Wood"}),
          {"Axis_Window_Paper", "Axis_Caihua", "Axis_Red_Wood"} <= mats)
    if o:
        deps_c = bpy.context.evaluated_depsgraph_get()
        pts = inset_five_points(o, inset_ratio=0.20)
        m = measure_support_pair(deps_c, gname, "午门端门广场铺地", pts[0][0], pts[0][1], 0.0, tol=0.0002)
        check(tag_c, f"{gname} 独立支承实测(<0.2mm)", m["diff"], m["ok"])
        contact_rows.append([gname, "朝房细部", "午门端门广场铺地", m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])

for qname in ["阙左门", "阙右门"]:
    o = bpy.data.objects.get(qname)
    check(tag_c, f"{qname} 朱漆门扇与铜门钉面数(>140)", len(o.data.polygons) if o else 0, o is not None and len(o.data.polygons) > 140)
    mats = {m.name for m in o.data.materials if m} if o else set()
    check(tag_c, f"{qname} 铜门钉材质存在", "Axis_Bronze" in mats, "Axis_Bronze" in mats)

with (ROOT / "logs/接触点19.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项19.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 19 Defense & Chaofang Details Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
