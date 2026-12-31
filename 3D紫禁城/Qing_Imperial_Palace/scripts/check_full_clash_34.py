"""Batch 34 permanent world-coordinate full partition-pair clash regression gate (using clash_engine_34 exact metrics)."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT
from clash_engine_34 import extract_mesh_data, measure_pair

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()

palace_cfg = json.loads((ROOT / "layout/palace.json").read_text(encoding="utf-8-sig"))
col_to_part = {}
for c in palace_cfg["local"]:
    col_to_part[c] = "本地:" + c
for part, cols in palace_cfg["modules"].items():
    for c in cols:
        col_to_part[c] = part

obj_parts = {}
def walk(col, inherited=None):
    p = col_to_part.get(col.name, inherited)
    for o in col.objects:
        obj_parts[o.name] = p or "本地:未分配"
    for ch in col.children:
        walk(ch, p)
walk(scene.collection)

inst_by_name = {}
mesh_cache = {}
aabb_list = []
for inst in deps.object_instances:
    o = inst.object
    if o.type not in ("MESH", "FONT", "CURVE"):
        continue
    p = obj_parts.get(o.name)
    if p is None and inst.parent is not None:
        p = obj_parts.get(inst.parent.name, "本地:未分配")
    if p is None:
        p = "本地:未分配"
    mw = inst.matrix_world.copy()
    inst_by_name[o.name] = (o, mw, p)
    if not (o.hide_viewport or o.hide_render):
        if o.type in ("FONT", "CURVE"):
            md = extract_mesh_data(o, mw, p)
            if md is not None:
                mesh_cache[o.name] = md
                aabb_list.append((o.name, p, md.aabb_min.x, md.aabb_max.x, md.aabb_min.y, md.aabb_max.y, md.aabb_min.z, md.aabb_max.z))
        else:
            corners = [mw @ Vector(c) for c in o.bound_box]
            xs = [c.x for c in corners]; ys = [c.y for c in corners]; zs = [c.z for c in corners]
            aabb_list.append((o.name, p, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

def get_mesh(name):
    if name not in mesh_cache:
        o, mw, p = inst_by_name[name]
        mesh_cache[name] = extract_mesh_data(o, mw, p)
    return mesh_cache[name]

# 1. Re-evaluate all 107 baseline pairs (keyed 1..107 to logs/基线70对33.csv / 小黑 107 CSV)
rows107 = []
with (ROOT / "logs/基线70对33.csv").open(encoding="utf-8-sig", newline="") as f:
    for idx, r in enumerate(csv.DictReader(f), 1):
        na, nb = r["对象A"], r["对象B"]
        if na in inst_by_name and nb in inst_by_name:
            res = measure_pair(get_mesh(na), get_mesh(nb), scene, deps, do_visibility=True)
        else:
            res = {"raw_bvh_pairs": -1, "max_depth_m": 0.0, "depth_ratio": 0.0, "visible": False, "visible_dirs": 0, "category": "对象缺失"}
        rows107.append({
            "序号": idx, "编号": r["编号"], "对象A": na, "对象B": nb,
            "原33批分类": r["严格复审分类"],
            "BVH": res["raw_bvh_pairs"], "最大穿深m": res["max_depth_m"],
            "穿深尺比": res["depth_ratio"], "外部可见": "是" if res["visible"] else "否",
            "可见方向数": res["visible_dirs"], "小黑引擎分类": res["category"],
        })
with (ROOT / "logs/第34批_107对复测_小黑引擎.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows107[0].keys()))
    w.writeheader(); w.writerows(rows107)
c107 = Counter(r["小黑引擎分类"] for r in rows107)
print("107-PAIR (XIAOHEI ENGINE):", dict(c107))

# 2. Re-evaluate all 146 same-zone pairs (keyed 1..146 to logs/同区新增命中32.csv)
rows146 = []
with (ROOT / "logs/同区新增命中32.csv").open(encoding="utf-8-sig", newline="") as f:
    for idx, r in enumerate(csv.DictReader(f), 1):
        na, nb = r["新增细部对象"], r["同区主体对象"]
        if na in inst_by_name and nb in inst_by_name:
            res = measure_pair(get_mesh(na), get_mesh(nb), scene, deps, do_visibility=True)
        else:
            res = {"raw_bvh_pairs": -1, "max_depth_m": 0.0, "depth_ratio": 0.0, "visible": False, "visible_dirs": 0, "category": "对象缺失"}
        rows146.append({
            "序号": idx, "分区": r["分区"], "新增细部对象": na, "同区主体对象": nb,
            "BVH": res["raw_bvh_pairs"], "最大穿深m": res["max_depth_m"],
            "穿深尺比": res["depth_ratio"], "外部可见": "是" if res["visible"] else "否",
            "可见方向数": res["visible_dirs"], "小黑引擎分类": res["category"],
        })
with (ROOT / "logs/第34批_146行复测_小黑引擎.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows146[0].keys()) if rows146 else ["行号","分区","对象A","对象B","BVH","最大穿深m","穿深尺比","外部可见","可见方向数","小黑引擎分类"])
    w.writeheader(); w.writerows(rows146)
c146 = Counter(r["小黑引擎分类"] for r in rows146)
print("146-PAIR (XIAOHEI ENGINE):", dict(c146))

# 3. Full cross-partition world-coordinate sweep across ALL meshes in different partitions
cross_rows = []
aabb_list.sort(key=lambda t: t[2])
n = len(aabb_list)
for i in range(n):
    na, pa, x0a, x1a, y0a, y1a, z0a, z1a = aabb_list[i]
    for j in range(i + 1, n):
        nb, pb, x0b, x1b, y0b, y1b, z0b, z1b = aabb_list[j]
        if x0b > x1a:
            break
        if pa == pb:
            continue
        if y1a < y0b or y1b < y0a or z1a < z0b or z1b < z0a:
            continue
        ma, mb = get_mesh(na), get_mesh(nb)
        if ma is None or mb is None:
            continue
        res = measure_pair(ma, mb, scene, deps, do_visibility=True)
        if res["raw_bvh_pairs"] == 0:
            continue
        ka = "本地" if pa.startswith("本地:") else "模块"
        kb = "本地" if pb.startswith("本地:") else "模块"
        ctype = f"{ka}-{kb}" if ka <= kb else f"{kb}-{ka}"
        cross_rows.append({
            "跨区类型": ctype, "分区A": pa, "对象A": na, "分区B": pb, "对象B": nb,
            "BVH": res["raw_bvh_pairs"], "最大穿深m": res["max_depth_m"],
            "穿深尺比": res["depth_ratio"], "外部可见": "是" if res["visible"] else "否",
            "可见方向数": res["visible_dirs"], "小黑引擎分类": res["category"],
        })

cross_rows.sort(key=lambda r: -r["最大穿深m"])
with (ROOT / "logs/第34批_全分区穿插扫查.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["跨区类型","分区A","对象A","分区B","对象B","BVH","最大穿深m","穿深尺比","外部可见","可见方向数","小黑引擎分类"])
    w.writeheader(); w.writerows(cross_rows)

cc = Counter(r["小黑引擎分类"] for r in cross_rows)
legacy_deep = [
    r for r in cross_rows
    if ("本地:03_InnerCourt_Palaces" in (r["分区A"], r["分区B"]) or "本地:01_OuterDefenses_Moat_Walls" in (r["分区A"], r["分区B"]))
    and r["最大穿深m"] >= 1.0
]
jinshui_hits = [r for r in cross_rows if "三台·暗沟" in (r["对象A"], r["对象B"]) and "金水桥" in (r["对象A"], r["对象B"])]

print("FULL CROSS-PARTITION (XIAOHEI ENGINE):", dict(cc), "TOTAL:", len(cross_rows))
print("LEGACY >= 1.0m REMAINING:", len(legacy_deep), [(r["对象A"], r["对象B"], r["最大穿深m"]) for r in legacy_deep[:5]])
print("TOP 8 REMAINING CROSS:", [(r["分区A"], r["对象A"], r["分区B"], r["对象B"], r["最大穿深m"], r["小黑引擎分类"]) for r in cross_rows[:8]])

check("107对复测", "107对中真实穿插与外部可见浅穿插全部清零(0)", c107.get("真实穿插(需核查)", 0) + c107.get("外部可见浅穿插(待确认)", 0), (c107.get("真实穿插(需核查)", 0) + c107.get("外部可见浅穿插(待确认)", 0)) == 0)
check("146行复测", "146行中外部可见穿插全部清零(含三台36处暗立管原生留孔全部清零=0)", c146.get("真实穿插(需核查)", 0) + c146.get("外部可见浅穿插(待确认)", 0), (c146.get("真实穿插(需核查)", 0) + c146.get("外部可见浅穿插(待确认)", 0)) == 0)
check("全分区扫查", "旧集合03_InnerCourt/01_OuterDefenses与新模块>=1.0m重叠全部清零", len(legacy_deep), len(legacy_deep) == 0)
check("全分区扫查", "三台暗沟主干避让金水桥(0重叠)", len(jinshui_hits), len(jinshui_hits) == 0)
check("全分区扫查", "全分区跨区真实穿插数<=40(第41批防回退上限，非最终合格标准)", cc.get("真实穿插(需核查)", 0), cc.get("真实穿插(需核查)", 0) <= 40)
check("全分区扫查", "全分区跨区外部可见浅穿插数<=13(第41批防回退上限，非最终合格标准)", cc.get("外部可见浅穿插(待确认)", 0), cc.get("外部可见浅穿插(待确认)", 0) <= 13)

with (ROOT / "logs/专项37_全分区穿插门禁.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Full Clash Gate Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
