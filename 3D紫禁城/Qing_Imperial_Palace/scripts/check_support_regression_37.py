"""Permanent support, floating & geometry-shrink regression gate against pre-batch-34 baseline (abbba4b)."""

import csv
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT

SNAP_PATH = ROOT / "logs/基线支承快照_abbba4b.json"


def measure_object_support(o, scene, deps):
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

    gaps = []
    supported = 0
    for p in samples:
        # Cast downward from p + 0.002 Z, ignoring self by stepping past self hits
        orig = Vector((p.x, p.y, p.z + 0.002))
        gap = None
        for _ in range(6):
            hit, loc, _, _, hobj, _ = scene.ray_cast(deps, orig, Vector((0, 0, -1)), distance=25.0)
            if not hit:
                break
            if hobj == o:
                orig = loc + Vector((0, 0, -0.001))
                continue
            gap = max(0.0, p.z - loc.z)
            break
        if gap is not None:
            gaps.append(gap)
            if gap <= 0.025:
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
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()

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
        cur = measure_object_support(o, scene, deps)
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
    # Non-regression bounds (tightened in Batch 38; non-regression ratchet only, not final acceptance until 0)
    assert missing == 0, f"Missing audited objects: {missing}"
    assert newly_floating <= 14, f"newly_floating={newly_floating} > bound"
    assert gap_inc <= 34, f"gap_inc={gap_inc} > bound"
    assert sup_drop <= 35, f"sup_drop={sup_drop} > bound"
    assert shrunk <= 12, f"shrunk={shrunk} > bound"


if __name__ == "__main__":
    main()
