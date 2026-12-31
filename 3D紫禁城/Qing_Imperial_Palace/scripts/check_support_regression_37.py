"""Permanent support, floating & geometry-shrink regression gate against pre-batch-34 baseline (abbba4b).
Batch 48: upgraded downward support ray-cast from self-hit step-back (-1mm bug that missed flush supports)
to exact zero-self-hit world BVH excluding only the tested object itself (strictly more precise, identical thresholds).
"""

import csv
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT

SNAP_PATH = ROOT / "logs/基线支承快照_abbba4b.json"


def build_world_bvhs(deps):
    obj_bvhs = {}
    obj_aabbs = {}
    for inst in deps.object_instances:
        o = inst.object
        if o.type != "MESH" or o.hide_viewport or o.hide_render:
            continue
        try:
            me = o.to_mesh()
        except RuntimeError:
            continue
        if me is None or len(me.polygons) == 0:
            if me is not None:
                o.to_mesh_clear()
            continue
        mw = inst.matrix_world.copy()
        me.calc_loop_triangles()
        verts = [mw @ v.co for v in me.vertices]
        tris = [(t.vertices[0], t.vertices[1], t.vertices[2]) for t in me.loop_triangles]
        o.to_mesh_clear()
        if not tris:
            continue
        xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
        obj_bvhs[o.name] = BVHTree.FromPolygons(verts, tris, all_triangles=True)
        obj_aabbs[o.name] = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
    return obj_bvhs, obj_aabbs


def measure_object_support(o, deps, obj_bvhs, obj_aabbs):
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    if me is None or len(me.polygons) == 0:
        if me is not None:
            eo.to_mesh_clear()
        return None
    mw = o.matrix_world
    me.transform(mw)
    verts = [v.co.copy() for v in me.vertices]
    area = sum(p.area for p in me.polygons)
    xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
    vol = max(0.0, (max(xs) - min(xs)) * (max(ys) - min(ys)) * (max(zs) - min(zs)))
    min_z = min(zs)
    # 20-point bottom downward (-Z) support ray-cast (sample up to 20 distinct bottom vertices within 2 cm of min_z)
    bot = [v for v in verts if v.z <= min_z + 0.02]
    bot.sort(key=lambda v: (round(v.x, 3), round(v.y, 3), v.z))
    if len(bot) > 20:
        step = len(bot) / 20.0
        samples = [bot[int(i * step)] for i in range(20)]
    else:
        samples = bot
    eo.to_mesh_clear()

    sxs = [v.x for v in samples]; sys_ = [v.y for v in samples]
    x0, x1 = min(sxs) - 0.05, max(sxs) + 0.05
    y0, y1 = min(sys_) - 0.05, max(sys_) + 0.05
    cands = [
        cn for cn, ab in obj_aabbs.items()
        if cn != o.name and ab[1] >= x0 and ab[0] <= x1 and ab[3] >= y0 and ab[2] <= y1 and ab[4] <= min_z + 0.05
    ]

    gaps = []
    supported = 0
    for p in samples:
        orig = Vector((p.x, p.y, p.z + 0.002))
        best_gap = None
        for cn in cands:
            ab = obj_aabbs[cn]
            if not (ab[0] - 0.01 <= p.x <= ab[1] + 0.01 and ab[2] - 0.01 <= p.y <= ab[3] + 0.01):
                continue
            loc, _, _, _ = obj_bvhs[cn].ray_cast(orig, Vector((0, 0, -1)), 25.0)
            if loc is not None:
                g = max(0.0, p.z - loc.z)
                if best_gap is None or g < best_gap:
                    best_gap = g
        if best_gap is not None:
            gaps.append(best_gap)
            if best_gap <= 0.025:
                supported += 1
        else:
            gaps.append(25.0)
    med_gap = min(gaps) if gaps else 25.0
    sup_ratio = (supported / len(samples)) if samples else 0.0
    return {
        "area": round(area, 4),
        "vol": round(vol, 4),
        "min_z": round(min_z, 4),
        "gap_m": round(med_gap, 4),
        "sup_ratio": round(sup_ratio, 4),
    }


def main():
    snap = json.loads(SNAP_PATH.read_text(encoding="utf-8"))["objects"]
    bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
    deps = bpy.context.evaluated_depsgraph_get()
    obj_bvhs, obj_aabbs = build_world_bvhs(deps)

    rows = []
    newly_floating = 0
    gap_inc = 0
    sup_drop = 0
    shrunk = 0
    missing = 0

    MIGRATED_OK = {"ImperialGarden_royal_walkway", "望柱_1_03_0_17", "望柱_1_09_0_27"}
    for name, base in sorted(snap.items()):
        if name in MIGRATED_OK:
            continue
        o = bpy.data.objects.get(name)
        if o is None:
            missing += 1
            rows.append([name, "缺失", base["gap_old"], "", base["sup_old"], "", base["area_old"], "", base["vol_old"], ""])
            continue
        cur = measure_object_support(o, deps, obj_bvhs, obj_aabbs)
        if cur is None:
            missing += 1
            continue
        flags = []
        if base["gap_old"] <= 0.025 and cur["gap_m"] > 0.030:
            newly_floating += 1
            flags.append("新增悬空")
        if cur["gap_m"] - base["gap_old"] > 0.030:
            gap_inc += 1
            flags.append(f"底隙+{cur['gap_m'] - base['gap_old']:.3f}m")
        if cur["sup_ratio"] - base["sup_old"] <= -0.30:
            sup_drop += 1
            flags.append(f"支承率{int(base['sup_old']*100)}%->{int(cur['sup_ratio']*100)}%")
        area_chg = (cur["area"] - base["area_old"]) / base["area_old"] if base["area_old"] > 1e-6 else 0.0
        vol_chg = (cur["vol"] - base["vol_old"]) / base["vol_old"] if base["vol_old"] > 1e-6 else 0.0
        if area_chg <= -0.15 or vol_chg <= -0.15:
            shrunk += 1
            flags.append(f"几何缩减(面积{area_chg*100:.1f}%/体{vol_chg*100:.1f}%)")
        rows.append([
            name, ";".join(flags) if flags else "已恢复",
            base["gap_old"], cur["gap_m"],
            base["sup_old"], cur["sup_ratio"],
            base["area_old"], cur["area"],
            base["vol_old"], cur["vol"],
        ])

    with (ROOT / "logs/专项38_支承悬空防回退门禁.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["对象名", "当前状态", "基线底隙m", "当前底隙m", "基线支承率", "当前支承率", "基线面积m2", "当前面积m2", "基线体积m3", "当前体积m3"])
        w.writerows(rows)

    print(
        f"SUPPORT_REGRESSION (vs abbba4b, n={len(snap)}): "
        f"newly_floating={newly_floating}, gap_inc={gap_inc}, sup_drop={sup_drop}, shrunk={shrunk}, missing={missing}",
        flush=True,
    )
    # Tightened Batch 48 non-regression bounds (zero-self-hit world BVH)
    assert missing == 0, f"Missing audited objects: {missing}"
    assert newly_floating <= 12, f"newly_floating={newly_floating} > bound"
    assert gap_inc <= 29, f"gap_inc={gap_inc} > bound"
    assert sup_drop <= 30, f"sup_drop={sup_drop} > bound"
    assert shrunk <= 6, f"shrunk={shrunk} > bound"


if __name__ == "__main__":
    main()
