"""Batch 17: Imperial City central axis refinement checks (Wumen-Duanmen forecourt & Shenwumen-Jingshan link)."""

import csv
from pathlib import Path

import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure_support import inset_five_points, measure_support_pair

ROOT = Path(__file__).resolve().parents[1]
CITY = ROOT / "scenes/北京城_对位.blend"
COL_NAME = "C1_皇城中轴衔接"

log = []


def check(scene_tag, item, actual, passed):
    log.append([scene_tag, item, str(actual), "通过" if passed else "失败"])
    if not passed:
        print(f"FAIL [{scene_tag}] {item}: {actual}", flush=True)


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


bpy.ops.wm.open_mainfile(filepath=str(CITY), load_ui=False, use_scripts=False)
depsgraph = bpy.context.evaluated_depsgraph_get()
tag = "北京城"

# 1. Single library link preserved
direct_libs = [l.filepath for l in bpy.data.libraries if not l.parent]
check(tag, "单库相对链接保持不变", direct_libs, direct_libs == ["//../blender/宫城_结构校核.blend"])

# 2. Collection and all 11 objects present
col = bpy.data.collections.get(COL_NAME)
check(tag, f"{COL_NAME} 集合存在", bool(col), col is not None)
expected_objs = [
    "午门端门广场铺地",
    "东朝房北段",
    "东朝房南段",
    "西朝房北段",
    "西朝房南段",
    "阙左门",
    "阙右门",
    "神武门北广场铺地",
    "神武门景山衔接御路",
    "神武门东下马碑座",
    "神武门西下马碑座",
]
for name in expected_objs:
    o = bpy.data.objects.get(name)
    check(tag, f"构件存在_{name}", bool(o), o is not None and o.type == "MESH")

# 3. Wumen-Duanmen plaza elevation & bounds (no coplanar Z-fighting with outer ground -0.050 / surround -0.070 / royal walkway +0.060)
plaza = bbox_world(bpy.data.objects["午门端门广场铺地"])
og = bbox_world(bpy.data.objects["OuterDefenses_outer_ground"])
sg = bbox_world(bpy.data.objects["SurroundGround_outer_ground"])
rw = bbox_world(bpy.data.objects["Huangcheng_royal_walkway"])
check(tag, "午门端门广场北端接驳岸(Y=-555.5)", round(plaza[3], 3), abs(plaza[3] - (-555.5)) < 0.05)
check(tag, "午门端门广场南端接端门(Y=-838.0)", round(plaza[2], 3), abs(plaza[2] - (-838.0)) < 0.05)
check(tag, "午门端门广场与地坪/御道无共面闪烁", (round(sg[5], 3), round(og[5], 3), round(plaza[5], 3), round(rw[5], 3)),
      sg[5] < og[5] - 0.015 and og[5] < plaza[5] - 0.015 and plaza[5] < rw[5] - 0.05)

# 4. East-West Chaofang galleries symmetry, height, and side-gate passage gap (Y[-712, -696])
for side, sgn in [("东", 1), ("西", -1)]:
    bn = bbox_world(bpy.data.objects[f"{side}朝房北段"])
    bs = bbox_world(bpy.data.objects[f"{side}朝房南段"])
    cx_n = (bn[0] + bn[1]) / 2
    cx_s = (bs[0] + bs[1]) / 2
    check(tag, f"{side}朝房轴线对中(X={sgn*96}m)", (round(cx_n, 2), round(cx_s, 2)), abs(cx_n - sgn * 96.0) < 0.1 and abs(cx_s - sgn * 96.0) < 0.1)
    check(tag, f"{side}朝房坐落Z=0且脊高>6.5m", (round(bn[4], 3), round(bn[5], 2)), abs(bn[4]) < 0.001 and bn[5] > 6.5)
    passage = bn[2] - bs[3]
    check(tag, f"{side}朝房中段过道净宽(>12m)", round(passage, 2), passage > 12.0)

# 5. Quezuomen & Queyoumen symmetry & clearance from moat outer bank (Y=-555.5)
qz = bbox_world(bpy.data.objects["阙左门"])
qy = bbox_world(bpy.data.objects["阙右门"])
check(tag, "阙左门/阙右门东西对称(X=±72m)", (round((qz[0]+qz[1])/2, 2), round((qy[0]+qy[1])/2, 2)),
      abs((qz[0]+qz[1])/2 - 72.0) < 0.1 and abs((qy[0]+qy[1])/2 + 72.0) < 0.1)
check(tag, "阙左门/阙右门距护城河南岸净距(>6m)", (round(-555.5 - qz[3], 2), round(-555.5 - qy[3], 2)),
      (-555.5 - qz[3]) > 6.0 and (-555.5 - qy[3]) > 6.0)
check(tag, "阙左门/阙右门脊高(>8.5m)", (round(qz[5], 2), round(qy[5], 2)), qz[5] > 8.5 and qy[5] > 8.5)

# 6. Shenwumen - Jingshan north plaza & 44.5m walkway link
np_b = bbox_world(bpy.data.objects["神武门北广场铺地"])
nw_b = bbox_world(bpy.data.objects["神武门景山衔接御路"])
js_p = bbox_world(bpy.data.objects["Jingshan_path"])
js_w = bbox_world(bpy.data.objects["Jingshan_red_wall"])
sb = bbox_world(bpy.data.objects["神武门护城河桥"])
check(tag, "神武门北广场接北岸与景山南墙", (round(np_b[2], 2), round(np_b[3], 2)),
      abs(np_b[2] - 555.5) < 0.05 and abs(np_b[3] - 597.3) < 0.1)
check(tag, "神武门—景山御路无缝闭合(Y[555.5,600.0])", (round(nw_b[2], 2), round(nw_b[3], 2)),
      nw_b[2] <= sb[3] + 0.05 and nw_b[3] >= js_p[2] - 0.05)
check(tag, "神武门—景山御路顶标高与南御道一致", round(nw_b[5], 3), abs(nw_b[5] - 0.080) < 0.03)
check(tag, "神武门北广场与地坪错层防闪烁", (round(og[5], 3), round(np_b[5], 3)), np_b[5] - og[5] >= 0.015)

# 7. Zero BVH collision between new C1_皇城中轴衔接 buildings and moat water / palace walls
moat_bvh = BVHTree.FromObject(bpy.data.objects["筒子河水体"], depsgraph)
for bname in ["东朝房北段", "东朝房南段", "西朝房北段", "西朝房南段", "阙左门", "阙右门", "神武门东下马碑座", "神武门西下马碑座"]:
    ob = bpy.data.objects[bname]
    hits = BVHTree.FromObject(ob, depsgraph).overlap(moat_bvh)
    check(tag, f"{bname} 与筒子河零交叠", len(hits), len(hits) == 0)

# 8. Independent ray-cast support verification (>=5 points per building = 40 points) & logs/接触点17.csv
contact_rows = []
for cname, typ, base, zref in [
    ("东朝房北段", "朝房", "午门端门广场铺地", 0.0),
    ("东朝房南段", "朝房", "午门端门广场铺地", 0.0),
    ("西朝房北段", "朝房", "午门端门广场铺地", 0.0),
    ("西朝房南段", "朝房", "午门端门广场铺地", 0.0),
    ("阙左门", "宫门", "午门端门广场铺地", 0.0),
    ("阙右门", "宫门", "午门端门广场铺地", 0.0),
    ("神武门东下马碑座", "碑座", "神武门北广场铺地", 0.0),
    ("神武门西下马碑座", "碑座", "神武门北广场铺地", 0.0),
]:
    pts = inset_five_points(bpy.data.objects[cname], inset_ratio=0.20)
    diffs = []
    for px, py in pts:
        m = measure_support_pair(depsgraph, cname, base, px, py, zref, tol=0.0002)
        diffs.append(abs(m["diff"]))
        contact_rows.append([cname, typ, base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])
    check(tag, f"{cname} 独立五点支承实测(<0.2mm)", round(max(diffs), 6), max(diffs) < 0.0002)

with (ROOT / "logs/接触点17.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项17.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 17 Imperial Axis Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
