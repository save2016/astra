"""
Dump world-space geometry stats and bottom-support downward raycast gaps
for all scene mesh objects, with detailed bottom-support raycasts for
all objects involved in Round-1 clashes.
"""
import sys, os, json, csv, time
import bpy
from mathutils import Vector

PALACE_DIR = "/workspace/review-xiaohei/3D紫禁城/Qing_Imperial_Palace"
R1_CSV_DIR = "/tmp/r2_work/r1_csvs"


def parse_out_path():
    if "--" in sys.argv:
        rest = sys.argv[sys.argv.index("--") + 1:]
        for i, a in enumerate(rest):
            if a == "--out" and i + 1 < len(rest):
                return rest[i + 1]
    return "/tmp/r2_work/stats.json"


def load_r1_clash_objects():
    names = set()
    # 107 CSV
    with open(os.path.join(R1_CSV_DIR, "独立复核_107对结果.csv"), "r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if int(r["复核BVH三角对数"]) > 0:
                names.add(r["对象A"])
                names.add(r["对象B"])
    # 146 CSV
    with open(os.path.join(R1_CSV_DIR, "独立复核_146行同区结果.csv"), "r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if int(r["复核BVH三角对数"]) > 0:
                names.add(r["新增细部对象"])
                names.add(r["同区主体对象"])
    # Sweep CSV
    with open(os.path.join(R1_CSV_DIR, "独立复核_全分区漏检新增.csv"), "r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            names.add(r["对象A"])
            names.add(r["对象B"])
    return names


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


def select_spread_points(pts, max_n=24):
    if len(pts) <= max_n:
        return pts
    step = max(1, len(pts) // (max_n * 4))
    pool = pts[::step]
    sel = [pool[0]]
    while len(sel) < max_n and len(sel) < len(pool):
        best_p, best_d = None, -1.0
        for p in pool:
            md = min((p - s).length_squared for s in sel)
            if md > best_d:
                best_d = md
                best_p = p
        if best_p is None or best_d < 1e-6:
            break
        sel.append(best_p)
    return sel


def measure_bottom_support(scene, deps, obj_name, verts, z_min):
    """
    Cast downward (-Z) rays from up to 24 spatially spread bottom vertices (within 3cm of z_min).
    Starts 5cm above each bottom point and steps past self-hits so resting/slightly-embedded
    objects report gap=0.0, while floating objects report exact vertical gap to nearest surface below.
    """
    bottom_pts = [v for v in verts if v.z <= z_min + 0.03]
    if not bottom_pts:
        bottom_pts = verts[:1]
    samples = select_spread_points(bottom_pts, max_n=20)
    down = Vector((0.0, 0.0, -1.0))
    gaps = []
    support_hits = {}
    for p in samples:
        origin = Vector((p.x, p.y, p.z + 0.05))
        remaining = 60.0
        found_gap = None
        for _ in range(12):
            hit, loc, norm, idx, hit_obj, mat = scene.ray_cast(deps, origin, down, distance=remaining)
            if not hit or hit_obj is None:
                break
            if hit_obj.name == obj_name:
                step_dist = (origin - loc).length + 0.003
                origin = loc + down * 0.003
                remaining -= step_dist
                if remaining <= 0:
                    break
                continue
            # Hit another object!
            gap = p.z - loc.z
            if gap < 0.0:
                gap = 0.0
            found_gap = gap
            support_hits[hit_obj.name] = support_hits.get(hit_obj.name, 0) + 1
            break
        if found_gap is not None:
            gaps.append(found_gap)
    if not gaps:
        return {"min_gap_m": None, "median_gap_m": None, "supported_frac": 0.0, "samples": len(samples), "hits": 0, "support_obj": ""}
    gaps.sort()
    min_g = gaps[0]
    med_g = gaps[len(gaps) // 2]
    sup_frac = sum(1 for g in gaps if g <= 0.025) / float(len(samples))
    top_sup = max(support_hits.items(), key=lambda x: x[1])[0] if support_hits else ""
    return {
        "min_gap_m": round(min_g, 4),
        "median_gap_m": round(med_g, 4),
        "supported_frac": round(sup_frac, 3),
        "samples": len(samples),
        "hits": len(gaps),
        "support_obj": top_sup,
    }


def main():
    t0 = time.time()
    out_path = parse_out_path()
    targets = load_r1_clash_objects()
    obj_parts = build_partition_map()
    deps = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene

    stats = {}
    for inst in deps.object_instances:
        o = inst.object
        if o.type != 'MESH':
            continue
        name = o.name
        part = obj_parts.get(name)
        if part is None and inst.parent is not None:
            part = obj_parts.get(inst.parent.name, "未分配")
        part = part or "未分配"
        mw = inst.matrix_world.copy()
        try:
            me = o.to_mesh()
        except RuntimeError:
            continue
        if me is None or len(me.vertices) == 0:
            if me is not None:
                o.to_mesh_clear()
            continue
        me.calc_loop_triangles()
        n_verts = len(me.vertices)
        n_tris = len(me.loop_triangles)
        if n_tris == 0:
            o.to_mesh_clear()
            continue
        verts = [mw @ v.co for v in me.vertices]
        xs = [v.x for v in verts]
        ys = [v.y for v in verts]
        zs = [v.z for v in verts]
        bmin = [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)]
        bmax = [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)]
        dims = [round(bmax[i] - bmin[i], 4) for i in range(3)]
        vol = round(dims[0] * dims[1] * dims[2], 4)

        area = 0.0
        if name in targets:
            for t in me.loop_triangles:
                v0, v1, v2 = verts[t.vertices[0]], verts[t.vertices[1]], verts[t.vertices[2]]
                area += 0.5 * (v1 - v0).cross(v2 - v0).length
            sup = measure_bottom_support(scene, deps, name, verts, min(zs))
        else:
            sup = None

        o.to_mesh_clear()
        stats[name] = {
            "partition": part,
            "hidden": bool(o.hide_viewport or o.hide_render),
            "verts": n_verts,
            "tris": n_tris,
            "bmin": bmin,
            "bmax": bmax,
            "dims": dims,
            "vol": vol,
            "area": round(area, 4) if sup is not None else None,
            "support": sup,
        }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"total_meshes": len(stats), "r1_targets": len(targets), "objects": stats}, f, ensure_ascii=False)
    print(f"[dump_obj_stats] Done in {time.time() - t0:.1f}s: {len(stats)} meshes ({len(targets)} R1 targets) -> {out_path}")


if __name__ == "__main__":
    main()
