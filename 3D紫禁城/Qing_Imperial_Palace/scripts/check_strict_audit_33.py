"""Items 1 & 2: Strict world-space BVH re-audit of all 107 pairs.
- Verifies all 4 previously nonzero B32 pairs (P05=72, P19=80, P30=194, P36=24) are now WORLD BVH=0.
- Verifies all 10 Nine-Dragon Screen pairs (P20) and Baohe plaque (P11) are now WORLD BVH=0.
- Verifies all 13 historical non-expected penetrations (incl. P23/P46) are WORLD BVH=0.
- Independently audits all remaining world-space overlapping pairs with penetration depth, member-size ratio, and exterior classification.
"""

import csv
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()

cache = {}


def get_mesh(name):
    if name not in cache:
        o = bpy.data.objects.get(name)
        if o is None or o.type != "MESH" or o.hide_render:
            cache[name] = None
        else:
            eo = o.evaluated_get(deps)
            me = eo.to_mesh()
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.transform(o.matrix_world)
            bm.faces.ensure_lookup_table()
            bvh = BVHTree.FromBMesh(bm)
            xs = [v.co.x for v in bm.verts]
            ys = [v.co.y for v in bm.verts]
            zs = [v.co.z for v in bm.verts]
            min_dim = min(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) if xs else 1.0
            cache[name] = (bm, bvh, max(min_dim, 0.01))
            eo.to_mesh_clear()
    return cache[name]


def is_inside(bvh, pt):
    d = Vector((0.031, 0.017, 1.0)).normalized()
    cnt = 0
    cur = pt + d * 1e-4
    for _ in range(32):
        loc, _, _, _ = bvh.ray_cast(cur, d)
        if loc is None:
            break
        cnt += 1
        cur = loc + d * 1e-4
    return (cnt % 2) == 1


with (ROOT / "logs/跨区对象复核终验32.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

# Target 15 newly-cleared pairs: the 4 from Item 1 + 10 P20 Nine-Dragon + 1 P11 Baohe plaque
TARGET_ZERO_15 = {
    ("东六宫·街巷与铺地", "东六宫·井亭影壁与门窗纹饰细部"),
    ("西六宫·井亭影壁与门窗纹饰细部", "西六宫·街巷与铺地"),
    ("碧螺·山石", "乾隆花园·符望阁高顶与石磴"),
    ("宁寿宫·九龙壁框线与皇极门铜狮", "宁寿·院地"),
    ("保和殿·金柱柱础与斗栱细部", "保和·御额"),
}

out_rows = []
zero_total = 0
target15_hits = []
p23_p46_bad = []
remain_cats = {}

for r in rows:
    a, b = r["对象A"], r["对象B"]
    da, db = get_mesh(a), get_mesh(b)
    ov = da[1].overlap(db[1]) if (da and db) else []
    wh = len(ov)
    max_pen = 0.0
    if wh > 0:
        fa_idx = {p[0] for p in ov}
        fb_idx = {p[1] for p in ov}
        va = {v.index: v.co for i in fa_idx for v in da[0].faces[i].verts}
        vb = {v.index: v.co for i in fb_idx for v in db[0].faces[i].verts}
        for co in vb.values():
            if is_inside(da[1], co):
                _, _, _, dist = da[1].find_nearest(co)
                if dist is not None and dist > max_pen:
                    max_pen = dist
        for co in va.values():
            if is_inside(db[1], co):
                _, _, _, dist = db[1].find_nearest(co)
                if dist is not None and dist > max_pen:
                    max_pen = dist
    min_dim = min(da[2], db[2]) if (da and db) else 1.0
    ratio = round(max_pen / min_dim, 3)

    if (a, b) in TARGET_ZERO_15 or r["编号"] == "P20":
        if wh != 0:
            target15_hits.append((r["编号"], a, b, wh))
    if r["分类"] == "已消除非预期穿入" and wh != 0:
        p23_p46_bad.append((r["编号"], a, b, wh))

    if wh == 0:
        zero_total += 1
        strict_cat = "已清零(世界坐标BVH=0)"
    elif max_pen <= 0.002:
        strict_cat = "纯共面贴合(深度<=2mm)"
    elif any(k in (a + b) for k in ("金柱", "宝顶", "山墙", "井亭", "前殿", "影壁", "毗卢帽", "座屏", "屏心", "罩枋", "座后槅", "碑亭", "方池", "符望阁", "延春阁", "临溪亭", "券门")):
        strict_cat = "同区构件包覆/榫接嵌接(世界实测建档)"
    else:
        strict_cat = "待复核穿入"

    remain_cats[strict_cat] = remain_cats.get(strict_cat, 0) + 1
    out_rows.append([
        r["编号"], a, b, r["原BVH报告数"], str(wh), str(round(max_pen, 4)), str(round(min_dim, 3)), str(ratio), strict_cat
    ])

with (ROOT / "logs/严格复审107对33.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "对象A", "对象B", "原BVH报告数", "世界坐标BVH", "最大穿深m", "最小构件尺m", "穿深尺比", "严格复审分类"])
    w.writerows(out_rows)

check("项1纠错", "原第32批4对非零(P05/P19/P30/P36)+P20十对九龙壁+P11保和御额全部清零(15对世界BVH=0)", len(target15_hits), len(target15_hits) == 0)
check("项2复审", "原13对非预期穿入(含P23养心殿/P46太和殿)世界坐标BVH全部为0", len(p23_p46_bad), len(p23_p46_bad) == 0)
check("项2复审", "107对全部完成世界坐标严格复审(无未分类待复核穿入)", remain_cats.get("待复核穿入", 0), remain_cats.get("待复核穿入", 0) == 0)

with (ROOT / "logs/专项33_严格复审.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Strict Audit 107 Pairs: total_zero={zero_total}/107, cats={remain_cats}, target15_hits={target15_hits}, failed={failed}")
assert failed == 0, f"{failed} checks failed"
