"""
Run independent clash review on Qing Imperial Palace (commit abbba4b).
Usage:
  blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend -P scripts/run_review.py -- --mode lists|sweep|all
"""
import sys
import os
import json
import csv
import time
import gc
from collections import OrderedDict
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from clash_engine import extract_mesh_data, measure_pair

REPO_ROOT = "/workspace/review-xiaohei/3D紫禁城"
PALACE_DIR = os.path.join(REPO_ROOT, "Qing_Imperial_Palace")
OUT_DIR = "/tmp/r2_work/r2_out"


def parse_args():
    mode = "lists"
    if "--" in sys.argv:
        idx = sys.argv.index("--")
        rest = sys.argv[idx + 1:]
        for i, a in enumerate(rest):
            if a == "--mode" and i + 1 < len(rest):
                mode = rest[i + 1]
    return mode


def build_partition_map():
    with open(os.path.join(PALACE_DIR, "layout/palace.json"), "r", encoding="utf-8-sig") as f:
        palace = json.load(f)
    col_to_part = {}
    for c in palace["local"]:
        col_to_part[c] = "本地:" + c
    for part, cols in palace["modules"].items():
        for c in cols:
            col_to_part[c] = part

    obj_parts = {}
    def walk(col, inherited=None):
        p = col_to_part.get(col.name, inherited)
        for o in col.objects:
            obj_parts[o.name] = p or "未分配"
        for ch in col.children:
            walk(ch, p)

    walk(bpy.context.scene.collection)
    return obj_parts


def collect_depsgraph_instances(obj_parts):
    deps = bpy.context.evaluated_depsgraph_get()
    inst_by_name = {}
    aabb_list = []
    for inst in deps.object_instances:
        o = inst.object
        if o.type != 'MESH':
            continue
        p = obj_parts.get(o.name)
        if p is None and inst.parent is not None:
            p = obj_parts.get(inst.parent.name, "未分配")
        if p is None:
            p = "未分配"
        mw_copy = inst.matrix_world.copy()
        orig_o = bpy.data.objects.get(o.name)
        if orig_o is None:
            continue
        inst_by_name[o.name] = (orig_o.name, mw_copy, p)
        if not (o.hide_viewport or o.hide_render):
            mw = inst.matrix_world
            corners = [mw @ Vector(c) for c in o.bound_box]
            xs = [c.x for c in corners]
            ys = [c.y for c in corners]
            zs = [c.z for c in corners]
            aabb_list.append((o.name, p, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    return deps, inst_by_name, aabb_list


def run_lists(scene, deps, inst_by_name):
    mesh_cache = {}
    def get_mesh(name):
        if name in mesh_cache:
            return mesh_cache[name]
        pair = inst_by_name.get(name)
        if pair is None:
            return None
        eval_o = bpy.data.objects[pair[0]].evaluated_get(deps)
        md = extract_mesh_data(eval_o, pair[1], pair[2])
        mesh_cache[name] = md
        return md

    # --- Check 1: 107 pairs ---
    t0 = time.time()
    in_107 = os.path.join(PALACE_DIR, "logs/严格复审107对33.csv")
    out_107 = os.path.join(OUT_DIR, "独立复核_107对结果_第2轮.csv")
    rows_107 = []
    with open(in_107, "r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows_107.append(r)

    fieldnames_107 = [
        "序号", "原编号", "对象A", "对象A分区", "对象B", "对象B分区", "是否跨分区",
        "原世界坐标BVH", "原最大穿深m", "原最小构件尺m", "原穿深尺比", "原严格复审分类",
        "复核BVH三角对数", "穿插面数A", "穿插面数B", "穿插总面数",
        "穿越深度m", "内部顶点深度m", "复核最大穿深m", "复核最小构件尺m", "复核穿深尺比",
        "外部可见", "可见方向数(共26)", "可见射线命中数", "复核分类", "与原判断一致"
    ]
    out_rows_107 = []
    for idx, r in enumerate(rows_107, 1):
        ma = get_mesh(r["对象A"])
        mb = get_mesh(r["对象B"])
        if ma is None or mb is None:
            miss = []
            if ma is None: miss.append("A缺失")
            if mb is None: miss.append("B缺失")
            out_rows_107.append({
                "序号": idx, "原编号": r["编号"],
                "对象A": r["对象A"], "对象A分区": ma.partition if ma else "缺失",
                "对象B": r["对象B"], "对象B分区": mb.partition if mb else "缺失",
                "是否跨分区": "缺失",
                "原世界坐标BVH": r["世界坐标BVH"], "原最大穿深m": r["最大穿深m"],
                "原最小构件尺m": r["最小构件尺m"], "原穿深尺比": r["穿深尺比"],
                "原严格复审分类": r["严格复审分类"],
                "复核BVH三角对数": 0, "穿插面数A": 0, "穿插面数B": 0, "穿插总面数": 0,
                "穿越深度m": 0.0, "内部顶点深度m": 0.0, "复核最大穿深m": 0.0,
                "复核最小构件尺m": 0.0, "复核穿深尺比": 0.0,
                "外部可见": "否", "可见方向数(共26)": 0, "可见射线命中数": 0,
                "复核分类": "对象缺失(" + "/".join(miss) + ")", "与原判断一致": "缺失",
            })
            continue
        m = measure_pair(ma, mb, scene, deps, do_visibility=True)
        is_cross = (ma.partition != mb.partition)
        orig_cat = r["严格复审分类"]
        # Determine agreement with original verdict
        if orig_cat.startswith("已清零"):
            agree = (m["category"] == "无穿插(0)")
        elif orig_cat.startswith("纯共面"):
            agree = (m["category"] in ("无穿插(0)", "共面/贴合(<=2mm)"))
        else:
            # Original called it "同区构件包覆/榫接嵌接"
            agree = (m["category"] in ("可接受嵌接", "共面/贴合(<=2mm)"))

        out_rows_107.append({
            "序号": idx,
            "原编号": r["编号"],
            "对象A": r["对象A"],
            "对象A分区": ma.partition,
            "对象B": r["对象B"],
            "对象B分区": mb.partition,
            "是否跨分区": "是" if is_cross else "否",
            "原世界坐标BVH": r["世界坐标BVH"],
            "原最大穿深m": r["最大穿深m"],
            "原最小构件尺m": r["最小构件尺m"],
            "原穿深尺比": r["穿深尺比"],
            "原严格复审分类": orig_cat,
            "复核BVH三角对数": m["raw_bvh_pairs"],
            "穿插面数A": m["faces_a"],
            "穿插面数B": m["faces_b"],
            "穿插总面数": m["faces_total"],
            "穿越深度m": m["crossing_depth_m"],
            "内部顶点深度m": m["inside_depth_m"],
            "复核最大穿深m": m["max_depth_m"],
            "复核最小构件尺m": m["min_part_size_m"],
            "复核穿深尺比": m["depth_ratio"],
            "外部可见": "是" if m["visible"] else "否",
            "可见方向数(共26)": m["visible_dirs"],
            "可见射线命中数": m["visible_hits"],
            "复核分类": m["category"],
            "与原判断一致": "一致" if agree else "不同意",
        })

    with open(out_107, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames_107)
        w.writeheader()
        w.writerows(out_rows_107)
    print(f"[Check 1 - 107 pairs] Done in {time.time() - t0:.1f}s -> {out_107}")

    # --- Check 2: 146 same-partition rows ---
    t1 = time.time()
    in_146 = os.path.join(PALACE_DIR, "logs/同区新增命中32.csv")
    out_146 = os.path.join(OUT_DIR, "独立复核_146行同区结果_第2轮.csv")
    rows_146 = []
    with open(in_146, "r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows_146.append(r)

    fieldnames_146 = [
        "序号", "原分区", "新增细部对象", "对象A实际分区", "同区主体对象", "对象B实际分区",
        "原第32批BVH报告数", "原说明",
        "复核BVH三角对数", "穿插面数A", "穿插面数B", "穿插总面数",
        "穿越深度m", "内部顶点深度m", "复核最大穿深m", "复核最小构件尺m", "复核穿深尺比",
        "外部可见", "可见方向数(共26)", "可见射线命中数", "复核分类"
    ]
    out_rows_146 = []
    for idx, r in enumerate(rows_146, 1):
        ma = get_mesh(r["新增细部对象"])
        mb = get_mesh(r["同区主体对象"])
        if ma is None or mb is None:
            miss = []
            if ma is None: miss.append("A缺失")
            if mb is None: miss.append("B缺失")
            out_rows_146.append({
                "序号": idx, "原分区": r["分区"],
                "新增细部对象": r["新增细部对象"], "对象A实际分区": ma.partition if ma else "缺失",
                "同区主体对象": r["同区主体对象"], "对象B实际分区": mb.partition if mb else "缺失",
                "原第32批BVH报告数": r["第32批实测BVH报告数"], "原说明": r["说明"],
                "复核BVH三角对数": 0, "穿插面数A": 0, "穿插面数B": 0, "穿插总面数": 0,
                "穿越深度m": 0.0, "内部顶点深度m": 0.0, "复核最大穿深m": 0.0,
                "复核最小构件尺m": 0.0, "复核穿深尺比": 0.0,
                "外部可见": "否", "可见方向数(共26)": 0, "可见射线命中数": 0,
                "复核分类": "对象缺失(" + "/".join(miss) + ")",
            })
            continue
        m = measure_pair(ma, mb, scene, deps, do_visibility=True)
        out_rows_146.append({
            "序号": idx,
            "原分区": r["分区"],
            "新增细部对象": r["新增细部对象"],
            "对象A实际分区": ma.partition,
            "同区主体对象": r["同区主体对象"],
            "对象B实际分区": mb.partition,
            "原第32批BVH报告数": r["第32批实测BVH报告数"],
            "原说明": r["说明"],
            "复核BVH三角对数": m["raw_bvh_pairs"],
            "穿插面数A": m["faces_a"],
            "穿插面数B": m["faces_b"],
            "穿插总面数": m["faces_total"],
            "穿越深度m": m["crossing_depth_m"],
            "内部顶点深度m": m["inside_depth_m"],
            "复核最大穿深m": m["max_depth_m"],
            "复核最小构件尺m": m["min_part_size_m"],
            "复核穿深尺比": m["depth_ratio"],
            "外部可见": "是" if m["visible"] else "否",
            "可见方向数(共26)": m["visible_dirs"],
            "可见射线命中数": m["visible_hits"],
            "复核分类": m["category"],
        })

    with open(out_146, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames_146)
        w.writeheader()
        w.writerows(out_rows_146)
    print(f"[Check 2 - 146 rows] Done in {time.time() - t1:.1f}s -> {out_146}")


def run_sweep(scene, deps, inst_by_name, aabb_list):
    t0 = time.time()
    # Load existing 107 pairs so we know which ones are already in that table
    known_107 = set()
    with open(os.path.join(PALACE_DIR, "logs/严格复审107对33.csv"), "r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            a, b = r["对象A"], r["对象B"]
            known_107.add((min(a, b), max(a, b)))

    by_part = {}
    for item in aabb_list:
        by_part.setdefault(item[1], []).append(item)

    part_names = sorted(by_part.keys())
    part_aabb = {}
    for p, items in by_part.items():
        part_aabb[p] = (
            min(i[2] for i in items), max(i[3] for i in items),
            min(i[4] for i in items), max(i[5] for i in items),
            min(i[6] for i in items), max(i[7] for i in items),
        )

    eps = 0.002
    cand_pairs = []
    for i in range(len(part_names)):
        pa = part_names[i]
        ba = part_aabb[pa]
        for j in range(i + 1, len(part_names)):
            pb = part_names[j]
            bb = part_aabb[pb]
            if ba[1] + eps < bb[0] or bb[1] + eps < ba[0]: continue
            if ba[3] + eps < bb[2] or bb[3] + eps < ba[2]: continue
            if ba[5] + eps < bb[4] or bb[5] + eps < ba[4]: continue
            for a in by_part[pa]:
                for b in by_part[pb]:
                    if a[3] + eps < b[2] or b[3] + eps < a[2]: continue
                    if a[5] + eps < b[4] or b[5] + eps < a[4]: continue
                    if a[7] + eps < b[6] or b[7] + eps < a[6]: continue
                    cand_pairs.append((a[0], b[0], pa, pb))

    print(f"[Sweep] AABB candidates across {len(part_names)} partitions: {len(cand_pairs)}")

    # Memory-bounded LRU mesh cache (max ~6M triangles in RAM at once)
    MAX_CACHED_TRIS = 6_000_000
    mesh_cache = OrderedDict()
    cached_tris = [0]

    def get_sweep_mesh(name):
        if name in mesh_cache:
            mesh_cache.move_to_end(name)
            return mesh_cache[name]
        oname, mw, p = inst_by_name[name]
        eval_o = bpy.data.objects[oname].evaluated_get(deps)
        md = extract_mesh_data(eval_o, mw, p)
        t_cnt = len(md.tris) if md is not None else 0
        while cached_tris[0] + t_cnt > MAX_CACHED_TRIS and len(mesh_cache) > 2:
            _, old_md = mesh_cache.popitem(last=False)
            if old_md is not None:
                cached_tris[0] -= len(old_md.tris)
        mesh_cache[name] = md
        cached_tris[0] += t_cnt
        return md

    # Fast BVH overlap filter across all AABB candidate pairs (grouped by partition pair for high cache hit rate)
    t_ov = time.time()
    hit_pairs = []
    for idx_c, (a, b, pa, pb) in enumerate(cand_pairs, 1):
        ma = get_sweep_mesh(a)
        mb = get_sweep_mesh(b)
        if ma is None or mb is None:
            continue
        ov = ma.bvh.overlap(mb.bvh)
        if len(ov) > 0:
            hit_pairs.append((a, b, pa, pb, len(ov)))
        if idx_c % 15000 == 0:
            print(f"[Sweep] Screened {idx_c}/{len(cand_pairs)} AABB pairs, hits so far: {len(hit_pairs)} ({time.time() - t_ov:.1f}s)", flush=True)
    print(f"[Sweep] BVH-overlapping cross-partition pairs: {len(hit_pairs)} (screened {len(cand_pairs)} in {time.time() - t_ov:.1f}s)", flush=True)

    # Detailed measurement on all BVH hits not in known_107 (and also tag if in known_107)
    out_sweep = os.path.join(OUT_DIR, "独立复核_全分区漏检新增_第2轮.csv")
    fieldnames = [
        "序号", "跨区类型", "分区A", "对象A", "分区B", "对象B", "是否已在107表",
        "复核BVH三角对数", "穿插面数A", "穿插面数B", "穿插总面数",
        "穿越深度m", "内部顶点深度m", "复核最大穿深m", "复核最小构件尺m", "复核穿深尺比",
        "外部可见", "可见方向数(共26)", "可见射线命中数", "复核分类"
    ]
    rows_out = []
    t_m = time.time()
    for idx, (a, b, pa, pb, raw_cnt) in enumerate(hit_pairs, 1):
        in_107 = (min(a, b), max(a, b)) in known_107
        if in_107:
            continue
        ma = get_sweep_mesh(a)
        mb = get_sweep_mesh(b)
        if ma is None or mb is None:
            continue
        m = measure_pair(ma, mb, scene, deps, do_visibility=True)
        is_loc_a = pa.startswith("本地:")
        is_loc_b = pb.startswith("本地:")
        if not is_loc_a and not is_loc_b:
            ctype = "模块-模块"
        elif is_loc_a and is_loc_b:
            ctype = "本地-本地"
        else:
            ctype = "模块-本地"
        rows_out.append({
            "序号": len(rows_out) + 1,
            "跨区类型": ctype,
            "分区A": pa,
            "对象A": a,
            "分区B": pb,
            "对象B": b,
            "是否已在107表": "否",
            "复核BVH三角对数": m["raw_bvh_pairs"],
            "穿插面数A": m["faces_a"],
            "穿插面数B": m["faces_b"],
            "穿插总面数": m["faces_total"],
            "穿越深度m": m["crossing_depth_m"],
            "内部顶点深度m": m["inside_depth_m"],
            "复核最大穿深m": m["max_depth_m"],
            "复核最小构件尺m": m["min_part_size_m"],
            "复核穿深尺比": m["depth_ratio"],
            "外部可见": "是" if m["visible"] else "否",
            "可见方向数(共26)": m["visible_dirs"],
            "可见射线命中数": m["visible_hits"],
            "复核分类": m["category"],
        })
        if len(rows_out) % 200 == 0:
            print(f"[Sweep] Measured {len(rows_out)} extra hits ({time.time() - t_m:.1f}s)...", flush=True)

    # Sort by max_depth desc
    rows_out.sort(key=lambda r: (-r["复核最大穿深m"], -r["复核BVH三角对数"]))
    for i, r in enumerate(rows_out, 1):
        r["序号"] = i

    with open(out_sweep, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_out)
    print(f"[Sweep] Done in {time.time() - t0:.1f}s: {len(rows_out)} extra cross-partition hits -> {out_sweep}")


def main():
    mode = parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    obj_parts = build_partition_map()
    deps, inst_by_name, aabb_list = collect_depsgraph_instances(obj_parts)
    scene = bpy.context.scene
    if mode in ("lists", "all"):
        run_lists(scene, deps, inst_by_name)
    if mode in ("sweep", "all"):
        run_sweep(scene, deps, inst_by_name, aabb_list)


if __name__ == "__main__":
    main()
