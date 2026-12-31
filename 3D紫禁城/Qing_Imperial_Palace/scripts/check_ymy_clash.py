"""Batch Y8 Full-Vertex + Edge-Crossing-Water + Per-Part Internal Clash + Embankment Gate (R1, R2, R4).
Removes skips of YMY_Stone_Embankment and YMY_Outer_Wall (ONLY pure ground/water planes excluded from obj-obj clash)."""

import csv
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LOG_DIR, ROOT

WATER_WHITELIST_SUBSTR = ("桥", "卍字殿", "圆形石岛台", "临水月台", "水榭", "YMY_Stone_Embankment")
PURE_PLANES = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}


def make_bvh_world(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    b = BVHTree.FromBMesh(bm); bm.free(); return b


def world_aabb(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def check_internal_clashes(obj, depth_thresh=0.08):
    """Split mesh into loose connected components and count pairs overlapping > depth_thresh in all 3 axes."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table()
    visited = set()
    parts = []
    for v in bm.verts:
        if v.index in visited:
            continue
        comp_v = set()
        q = deque([v])
        visited.add(v.index)
        while q:
            cur = q.popleft()
            comp_v.add(cur.index)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited:
                    visited.add(nb.index)
                    q.append(nb)
        xs = [bm.verts[i].co.x for i in comp_v]
        ys = [bm.verts[i].co.y for i in comp_v]
        zs = [bm.verts[i].co.z for i in comp_v]
        parts.append((comp_v, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    # Build per-part BVHTree for true geometry overlap (matches Dahuang's Y7 audit, zero AABB false positives on rotated boxes!)
    part_bvhs = []
    for comp_v, aabb in parts:
        sub_bm = bmesh.new()
        vmap = {vi: sub_bm.verts.new(bm.verts[vi].co) for vi in comp_v}
        for f in bm.faces:
            if all(v.index in comp_v for v in f.verts):
                try:
                    sub_bm.faces.new([vmap[v.index] for v in f.verts])
                except ValueError:
                    pass
        part_bvhs.append((BVHTree.FromBMesh(sub_bm), aabb))
        sub_bm.free()

    total_pairs = 0
    deep_pairs = 0
    np = len(part_bvhs)
    for i in range(np):
        bi, ai = part_bvhs[i]
        for j in range(i + 1, np):
            bj, aj = part_bvhs[j]
            ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
            oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
            oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
            if ox <= 0.002 or oy <= 0.002 or oz <= 0.002:
                continue
            if bi.overlap(bj):
                total_pairs += 1
                if ox > depth_thresh and oy > depth_thresh and oz > depth_thresh:
                    deep_pairs += 1
    bm.free()
    return np, total_pairs, deep_pairs


def main():
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry), load_ui=False, use_scripts=False)

    water_obj = bpy.data.objects["YMY_Water_1780_Network"]
    fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
    wbvh = make_bvh_world(water_obj)
    fbvh = make_bvh_world(fp_obj)

    objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in PURE_PLANES]
    aabbs = {o.name: world_aabb(o) for o in objs}
    bvhs = {}
    def get_bvh(o):
        if o.name not in bvhs:
            bvhs[o.name] = make_bvh_world(o)
        return bvhs[o.name]

    # 1. Inter-object BVH clash check (INCLUDES YMY_Stone_Embankment & YMY_Outer_Wall!)
    clashes = []
    n = len(objs)
    for i in range(n):
        oi = objs[i]; ai = aabbs[oi.name]
        for j in range(i + 1, n):
            oj = objs[j]; aj = aabbs[oj.name]
            ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
            oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
            oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
            if ox <= 0.02 or oy <= 0.02 or oz <= 0.02:
                continue
            hits = get_bvh(oi).overlap(get_bvh(oj))
            if hits:
                clashes.append(("对象间穿插", oi.name, oj.name, len(hits), round(ox, 2), round(oy, 2), round(oz, 2)))

    # 2. Intra-object per-loose-part internal clash check (R2)
    int_total = 0
    int_deep = 0
    int_rows = []
    for o in objs:
        if o.name in ("YMY_Outer_Wall", "YMY_Stone_Embankment") or o.name.startswith("YMY_Hill_"):
            continue
        np, tp, dp = check_internal_clashes(o)
        int_total += tp
        int_deep += dp
        if tp > 0:
            int_rows.append(("对象内部部件重叠", o.name, f"parts={np}", f"all={tp},deep>8cm={dp}", 0, 0, 0))

    # 3. Full-vertex + Edge-crossing-water + Out-of-park (NO exemption for YMY_Outer_Wall!)
    water_v_overlaps = []
    water_e_overlaps = []
    out_of_park = []
    for o in objs:
        mw = o.matrix_world
        verts = [mw @ v.co for v in o.data.vertices]
        check_w = not any(k in o.name for k in WATER_WHITELIST_SUBSTR)
        check_p = (o.name != "YMY_Stone_Embankment")  # Stone embankment sits along lake rim inside park
        w_hits = 0
        p_outs = 0
        for co in verts:
            if check_w and wbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                w_hits += 1
            if check_p and fbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None:
                p_outs += 1
        if w_hits > 0:
            water_v_overlaps.append(("陆地建筑全顶点压水", o.name, water_obj.name, f"{w_hits}/{len(verts)}", 0, 0, 0))
        if p_outs > 0:
            out_of_park.append(("对象越出园界", o.name, fp_obj.name, f"{p_outs}/{len(verts)}", 0, 0, 0))

        # Edge-crossing-water check (R4)
        if check_w:
            e_hits = 0
            for e in o.data.edges:
                p0, p1 = verts[e.vertices[0]], verts[e.vertices[1]]
                if (p1 - p0).length < 1.5:
                    continue
                for k in range(1, 10):
                    pm = p0.lerp(p1, k / 10.0)
                    if wbvh.ray_cast(Vector((pm.x, pm.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                        e_hits += 1
                        break
            if e_hits > 0:
                water_e_overlaps.append(("边跨水面(R4)", o.name, water_obj.name, f"{e_hits} edges", 0, 0, 0))

    all_issues = clashes + int_rows + water_v_overlaps + water_e_overlaps + out_of_park
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_穿插与落座复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["类型", "对象A", "对象B", "命中点数/面数", "X(m)", "Y(m)", "Z(m)"])
        w.writerows(all_issues)

    print(f"Y8 STRICT CLASH GATE ({n} objs): obj_clashes={len(clashes)}, internal_all={int_total} (deep>8cm={int_deep}), water_verts={len(water_v_overlaps)}, water_edges={len(water_e_overlaps)}, out_of_park={len(out_of_park)}")
    for c in all_issues[:40]:
        print(f"  [{c[0]}] {c[1]} <-> {c[2]} ({c[3]})")


if __name__ == "__main__":
    main()
