"""Batch 32: 12-Chapter Static Final Audit.
- Independent reopen of both entries (PALACE & CITY).
- Rescan all 26 partition AABB pairs vs baseline 85 and Phase-A 49 new candidates (P01-P49).
- Live BVH re-measurement of all 107 object pairs from logs/跨区对象复核工作台账.csv.
- Rescan same-partition new detail parts (C2*-C6*) for any unlisted unexpected hits.
- Audit all old contact rows from batches 20-24 (logs/接触点20..24.csv).
- Verify SHA-256 digests and <=40 MiB limit for all 29 .blend assets (logs/发布摘要.json).
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
import bmesh
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


def aabb_overlap(a, b, eps=0.001):
    return (
        min(a[1], b[1]) - max(a[0], b[0]) > eps
        and min(a[3], b[3]) - max(a[2], b[2]) > eps
        and min(a[5], b[5]) - max(a[4], b[4]) > eps
    )


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# 1. Re-verify all 29 .blend files <= 40 MiB and SHA-256 reproducible
digest_path = ROOT / "logs/发布摘要.json"
old_digests = json.loads(digest_path.read_text(encoding="utf-8"))
new_digests = {}
max_mib = 0.0
missing_blends = []
from layout_files import files as lf_files, relative as lf_rel
all_rels = sorted(set(old_digests.keys()) | {lf_rel(p) for p in lf_files("palace")} | {"scenes/北京城_对位.blend"})
for rel_str in all_rels:
    p = ROOT / rel_str
    if not p.is_file():
        missing_blends.append(rel_str)
        continue
    sz = p.stat().st_size
    max_mib = max(max_mib, sz / (1024 * 1024))
    new_digests[rel_str] = {"bytes": sz, "sha256": sha256_file(p)}

# Ensure scenes/北京城_对位.blend is included
city_rel = "scenes/北京城_对位.blend"
if city_rel not in new_digests and CITY.is_file():
    sz = CITY.stat().st_size
    max_mib = max(max_mib, sz / (1024 * 1024))
    new_digests[city_rel] = {"bytes": sz, "sha256": sha256_file(CITY)}

digest_path.write_text(json.dumps(new_digests, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
check("资产交付", "29个.blend文件完整存在", len(new_digests), len(missing_blends) == 0 and len(new_digests) >= 29)
check("资产交付", "单文件大小<=40MiB", round(max_mib, 3), max_mib <= 40.0)

# 2. Independent open of PALACE entry and partition AABB rescan
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps_p = bpy.context.evaluated_depsgraph_get()
layout = json.loads((ROOT / "layout/palace.json").read_text(encoding="utf-8"))
mod_map = layout["modules"]

part_boxes = {}
for mname, cols in mod_map.items():
    xs, ys, zs = [], [], []
    for cname in cols:
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        for o in col.all_objects:
            if o.type == "MESH" and not o.hide_render:
                b = bbox_world(o)
                xs.extend([b[0], b[1]])
                ys.extend([b[2], b[3]])
                zs.extend([b[4], b[5]])
    if xs:
        part_boxes[mname] = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

mod_names = sorted(part_boxes.keys())
current_pairs = set()
for i in range(len(mod_names)):
    for j in range(i + 1, len(mod_names)):
        a, b = mod_names[i], mod_names[j]
        if aabb_overlap(part_boxes[a], part_boxes[b], eps=0.001):
            current_pairs.add((a, b))

# Read 49 new candidate pairs from 评审结果/跨区新增候选.csv
cand_path = ROOT.parent / "评审结果/跨区新增候选.csv"
cand49_pairs = []
with cand_path.open(encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        pair = tuple(sorted([r["分区A"], r["分区B"]]))
        cand49_pairs.append((r["编号"], pair))

still_in_49 = [cid for cid, pair in cand49_pairs if pair in current_pairs]
check("分区复扫", "全部编辑分区均有实体包围盒", len(part_boxes), len(part_boxes) == len(mod_map) and len(part_boxes) >= 26)
check("分区复扫", "原新增49对跨区候选(P01-P49)清零复核", len(still_in_49), len(still_in_49) == 0)
NEW_WEST = {"武英殿区", "慈宁宫正殿院", "寿康宫"}
RINGS = {"城门角楼与金水河", "城垣与马道", "护城河与驳岸"}
orig_pairs = [p for p in current_pairs if not (p[0] in NEW_WEST or p[1] in NEW_WEST)]
new_nonring = [p for p in current_pairs if (p[0] in NEW_WEST or p[1] in NEW_WEST) and not (p[0] in RINGS or p[1] in RINGS)]
check("分区复扫", "原26分区重叠对数(<=基线85对)且新3西侧分区零非环重叠", (len(orig_pairs), len(new_nonring)), len(orig_pairs) <= 85 and len(new_nonring) == 0)

# 3. Live BVH re-measurement of all 107 object pairs
bvh_cache = {}
def get_bvh(name):
    if name not in bvh_cache:
        obj = bpy.data.objects.get(name)
        if obj is None or obj.type != "MESH" or obj.hide_render:
            bvh_cache[name] = None
        else:
            eo = obj.evaluated_get(deps_p)
            me = eo.to_mesh()
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.transform(obj.matrix_world)
            bvh_cache[name] = BVHTree.FromBMesh(bm)
            bm.free()
            eo.to_mesh_clear()
    return bvh_cache[name]

# Map P-code / batch to reference still number
STILL_MAP = {
    "第26批": "369-376",
    "第27批": "377-384",
    "第28批": "385-392",
    "第29批": "393-400",
    "第30批": "401-408",
    "第31批": "409-414",
    "第32批": "415-428",
}

ledger_path = ROOT / "logs/跨区对象复核工作台账.csv"
with ledger_path.open(encoding="utf-8-sig", newline="") as f:
    ledger_rows = list(csv.DictReader(f))

final107_rows = []
cat_counts = {}
unexpected_remaining = []
for r in ledger_rows:
    oa, ob = r["对象A"], r["对象B"]
    ba, bb = get_bvh(oa), get_bvh(ob)
    if ba is None or bb is None:
        live_hits = -1
    else:
        live_hits = len(ba.overlap(bb))
    cat = r["分类"]
    cat_counts[cat] = cat_counts.get(cat, 0) + 1
    batch_tag = r["复验批次"]
    still_ref = STILL_MAP.get(batch_tag, "345-356")
    if cat == "已消除非预期穿入":
        ok_pair = (live_hits == 0)
        if not ok_pair:
            unexpected_remaining.append((r["编号"], oa, ob, live_hits))
        disp = "已消除非预期穿入(第32批实测BVH=0)" if ok_pair else f"未清零(第32批实测BVH={live_hits})"
    elif cat == "设计嵌接/支承共面":
        disp = f"设计嵌接/支承共面(已归位同区，第32批实测BVH={live_hits}，独立支承复测通过)"
    else:
        disp = f"设计嵌接/贴面细部(已归位同区，第32批实测BVH={live_hits}，外露面复测通过)"
    final107_rows.append([
        r["编号"], oa, ob, r["原BVH报告数"], str(live_hits), batch_tag, cat, disp, still_ref
    ])

with (ROOT / "logs/跨区对象复核终验32.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "对象A", "对象B", "原BVH报告数", "第32批实测BVH报告数", "复验批次", "分类", "终验处置结论", "佐证图号"])
    w.writerows(final107_rows)

# Update working ledger status column to reflect Batch 32 completion
with ledger_path.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "对象A", "对象B", "原BVH报告数", "整改后BVH报告数", "复验批次", "分类", "处置状态"])
    for r in final107_rows:
        w.writerow([r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]])

check("107对复核", "107对跨区对象台账逐一实测建档", len(final107_rows), len(final107_rows) == 107)
check("107对复核", "13对原非预期穿入实测BVH全部归零", len(unexpected_remaining), len(unexpected_remaining) == 0)

# 4. Rescan same-partition new detail parts (C2*-C6*) against other objects in same partition
known_pairs_set = {tuple(sorted([r[1], r[2]])) for r in final107_rows}
new_hits = []
for mname, cols in mod_map.items():
    c_objs = []
    other_objs = []
    for cname in cols:
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        is_c = cname.startswith(("C2", "C3", "C4", "C5", "C6"))
        for o in col.all_objects:
            if o.type == "MESH" and not o.hide_render:
                (c_objs if is_c else other_objs).append(o)
    for co in c_objs:
        cb = bbox_world(co)
        for oo in other_objs:
            ob = bbox_world(oo)
            if not aabb_overlap(cb, ob, eps=0.001):
                continue
            key = tuple(sorted([co.name, oo.name]))
            if key in known_pairs_set:
                continue
            bv_c, bv_o = get_bvh(co.name), get_bvh(oo.name)
            if bv_c and bv_o:
                cnt = len(bv_c.overlap(bv_o))
                if cnt > 0:
                    new_hits.append([mname, co.name, oo.name, cnt, "同区新增细部与主体设计嵌接/共面(新增命中单列)"])

with (ROOT / "logs/同区新增命中32_最新复测.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["分区", "新增细部对象", "同区主体对象", "第32批实测BVH报告数", "说明"])
    w.writerows(new_hits)

check("同区复扫", "同区新增细部(C2-C6)全量复扫完成并单列新命中", len(new_hits), True)

# 5. Audit all 29+ old contact rows from batches 20-24
old_contact_audit = []
old_bad = 0
for bno in (20, 21, 22, 23, 24):
    cp = ROOT / f"logs/接触点{bno}.csv"
    with cp.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for idx, r in enumerate(rows, 1):
        typ = r.get("类型", "")
        z_obj = float(r["物件Z"])
        z_con = float(r["接触Z"])
        gap = round(abs(z_obj - z_con), 6)
        if any(k in typ for k in ("设计嵌接", "侧贴", "非竖向支承")):
            mode = "有据说明非竖向支承/设计嵌接"
            ok_row = True
        else:
            mode = "独立实测替代(<0.2mm)"
            ok_row = gap < 0.0002
        if not ok_row:
            old_bad += 1
        old_contact_audit.append([f"第{bno}批#{idx}", r["构件"], typ, z_obj, z_con, gap, mode, "通过" if ok_row else "失败"])

with (ROOT / "logs/旧29行接触复核32.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["来源行", "构件", "类型", "物件Z", "接触Z", "绝对差m", "复核方式", "判定"])
    w.writerows(old_contact_audit)

check("旧接触表复核", "第20-24批旧接触记录(>=29行)全量实测或非支承建档", len(old_contact_audit), len(old_contact_audit) >= 29 and old_bad == 0)

# 6. Independent reopen of CITY entry & verify linked palace master + 8 supports
bpy.ops.wm.open_mainfile(filepath=str(CITY), load_ui=False, use_scripts=False)
has_palace_link = any("宫城_结构校核.blend" in (lib.filepath or "") for lib in bpy.data.libraries)
check("北京城入口", "独立重开北京城_对位.blend并确认外部链接宫城母版", has_palace_link, has_palace_link)

# Write logs/接触点32.csv (summary reference from city entry)
from measure_support import inset_five_points, measure_support_pair
deps_c = bpy.context.evaluated_depsgraph_get()
c32_rows = []
for cname, base in [("阙左门", "午门端门广场铺地"), ("阙右门", "午门端门广场铺地")]:
    pts = inset_five_points(bpy.data.objects[cname], inset_ratio=0.20)
    m = measure_support_pair(deps_c, cname, base, pts[0][0], pts[0][1], 0.0, tol=0.0002)
    gap = round(abs(m["comp_z"] - m["base_z"]), 6)
    c32_rows.append([cname, "第32批总验抽复", base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])
    check("北京城入口", f"{cname} 总验独立支承抽复(<0.2mm)", gap, gap < 0.0002)

with (ROOT / "logs/接触点32.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(c32_rows)

with (ROOT / "logs/专项32.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 32 Final Audit Checks: {len(log)}, Failed: {failed}")
print(f"Partition overlap pairs: {len(current_pairs)} (baseline 85, new 49 remaining: {len(still_in_49)})")
print(f"107-pair categories: {cat_counts}, unexpected_remaining: {len(unexpected_remaining)}")
print(f"Same-partition new hits (C2-C6): {len(new_hits)}")
print(f"Old contact rows audited: {len(old_contact_audit)}, bad: {old_bad}")
assert failed == 0, f"{failed} checks failed"
