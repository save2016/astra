"""Batch Y9 Strict Clash & Water-Seating Verification:
- Exact named lakeside whitelist (NO '水榭' substring wildcard!)
- Edge-crossing-water sampled every 0.5 m (eliminating 10-segment blind spot)
- Inter-object BVH prefilter > 0.0 mm (Y16 tightened), Intra-object loose-part BVH prefilter > 0.0 mm (Y14 tightened)
- Outer wall overhang honestly reported (not exempted)
"""

import csv
import math
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LOG_DIR, ROOT

# EXACT named whitelist of historically sourced lakeside/over-water structures (documented in 圆明园_Y9依据.md)
EXACT_WATER_WL = {
    "YMY_万方安和_卍字殿",          # 四十景图《万方安和》: 水中卍字形殿宇
    "YMY_方壶胜境_临水月台",        # 四十景图《方壶胜境》: 临湖石砌月台
    "YMY_海岳开襟_圆形石岛台",      # 长春园《海岳开襟》: 湖心圆形石台基
    "YMY_上下天光_水榭曲廊",        # 四十景图《上下天光》: 临湖水榭曲廊
    "YMY_上下天光_水榭东亭",        # 四十景图《上下天光》: 临湖水榭东亭(带湖底石墩基础)
    "YMY_上下天光_水榭西亭",        # 四十景图《上下天光》: 临湖水榭西亭(带湖底石墩基础)
    "YMY_Stone_Embankment",         # 四大主湖石驳岸
    # 16 named stone arch bridges (verified shore-seated on both ends)
    "YMY_桥_九洲南主桥", "YMY_桥_扇面御河中桥", "YMY_桥_扇面御河东桥", "YMY_桥_扇面御河西桥",
    "YMY_桥_清晏西桥", "YMY_桥_镂月开云桥", "YMY_桥_天然图画桥", "YMY_桥_碧桐书院桥",
    "YMY_桥_慈云普护桥", "YMY_桥_上下天光桥", "YMY_桥_杏花春馆桥", "YMY_桥_坦坦荡荡桥",
    "YMY_桥_茹古涵今桥", "YMY_蓬岛瑶台_东岛桥", "YMY_蓬岛瑶台_西岛桥", "YMY_桥_绮春园残桥",
}


def make_bvh(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    b = BVHTree.FromBMesh(bm)
    bm.free()
    return b


def world_aabb(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


def check_internal_clashes(obj):
    """Split mesh into connected loose parts and run BVH overlap between every pair (>0.1 mm)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table()
    visited = set()
    parts = []
    for v in bm.verts:
        if v.index in visited:
            continue
        comp = set()
        q = deque([v])
        visited.add(v.index)
        while q:
            cur = q.popleft()
            comp.add(cur.index)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited:
                    visited.add(nb.index)
                    q.append(nb)
        sub = bmesh.new()
        vmap = {vi: sub.verts.new(bm.verts[vi].co) for vi in comp}
        for f in bm.faces:
            if all(fv.index in comp for fv in f.verts):
                try:
                    sub.faces.new([vmap[fv.index] for fv in f.verts])
                except ValueError:
                    pass
        xs = [bm.verts[i].co.x for i in comp]
        ys = [bm.verts[i].co.y for i in comp]
        zs = [bm.verts[i].co.z for i in comp]
        parts.append(((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), BVHTree.FromBMesh(sub)))
        sub.free()
    bm.free()

    n_all = 0
    n_deep = 0
    for i in range(len(parts)):
        ai, bi = parts[i]
        for j in range(i + 1, len(parts)):
            aj, bj = parts[j]
            ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
            oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
            oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
            if ox > 0.0 and oy > 0.0 and oz > 0.0:
                if bi.overlap(bj):
                    n_all += 1
                    if min(ox, oy, oz) > 0.08:
                        n_deep += 1
    return len(parts), n_all, n_deep


def main():
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry), load_ui=False, use_scripts=False)

    water_obj = bpy.data.objects["YMY_Water_1780_Network"]
    fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
    wbvh = make_bvh(water_obj)
    fbvh = make_bvh(fp_obj)

    pure_planes = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}
    objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in pure_planes]
    aabbs = {o.name: world_aabb(o) for o in objs}
    bvhs = {}

    def get_bvh(o):
        if o.name not in bvhs:
            bvhs[o.name] = make_bvh(o)
        return bvhs[o.name]

    # 1. Inter-object BVH clash (strict > 0.0 mm, Y16 tightened)
    clashes = []
    n = len(objs)
    for i in range(n):
        oi = objs[i]; ai = aabbs[oi.name]
        for j in range(i + 1, n):
            oj = objs[j]; aj = aabbs[oj.name]
            ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
            oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
            oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
            if ox > 0.0 and oy > 0.0 and oz > 0.0:
                hits = get_bvh(oi).overlap(get_bvh(oj))
                if hits:
                    clashes.append(("对象间BVH穿插(>0.0mm)", oi.name, oj.name, f"{len(hits)} faces", round(ox, 6), round(oy, 6), round(oz, 6)))

    # 2. Intra-object loose-part BVH clash (strict > 0.0 mm, Y14 tightened)
    int_total = 0
    int_deep = 0
    int_rows = []
    bldg_objs = [o for o in objs if not o.name.startswith(("YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment"))]
    for o in bldg_objs:
        np, na, nd = check_internal_clashes(o)
        int_total += na
        int_deep += nd
        if na > 0:
            int_rows.append(("对象内部松散部件重叠", o.name, f"{np} parts", f"all={na},deep={nd}", 0, 0, 0))

    # 3. Full-vertex water & park-boundary + 0.5 m edge-crossing-water check (EXACT whitelist)
    water_v_overlaps = []
    water_e_overlaps = []
    out_of_park = []
    for o in objs:
        is_wl = (o.name in EXACT_WATER_WL)
        check_w = not is_wl
        check_p = (o.name != "YMY_Stone_Embankment")
        verts = [o.matrix_world @ v.co for v in o.data.vertices]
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

        # 0.5 m fine edge-crossing-water sampling
        if check_w:
            e_hits = 0
            for e in o.data.edges:
                p0, p1 = verts[e.vertices[0]], verts[e.vertices[1]]
                L = (p1 - p0).length
                if L < 0.5:
                    continue
                steps = max(2, min(400, int(math.ceil(L / 0.5))))
                for k in range(1, steps):
                    pm = p0.lerp(p1, k / float(steps))
                    if wbvh.ray_cast(Vector((pm.x, pm.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                        e_hits += 1
                        break
            if e_hits > 0:
                water_e_overlaps.append(("边跨水面(0.5m精细采样)", o.name, water_obj.name, f"{e_hits} edges", 0, 0, 0))

    all_issues = clashes + int_rows + water_v_overlaps + water_e_overlaps + out_of_park
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_穿插与落座复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["类型", "对象A", "对象B", "命中点数/面数", "X(m)", "Y(m)", "Z(m)"])
        w.writerows(all_issues)

    bldg_out = [r for r in out_of_park if r[1] != "YMY_Outer_Wall"]
    print(f"Y9 STRICT CLASH GATE ({n} objs): obj_clashes(>0.0mm)={len(clashes)}, internal_all(>0.0mm)={int_total} (deep>8cm={int_deep}), water_verts={len(water_v_overlaps)}, water_edges(0.5m)={len(water_e_overlaps)}, bldg_out_of_park={len(bldg_out)}, wall_overhang={len(out_of_park)-len(bldg_out)}")
    for c in all_issues[:40]:
        print(f"  [{c[0]}] {c[1]} <-> {c[2]} ({c[3]})")


if __name__ == "__main__":
    main()
