"""
Round-5 targeted checks: chiwen self-intersection audit and self-hit-free step support.
"""
import sys, os, json
from collections import deque
import bpy
from mathutils import Vector

sys.path.insert(0, "/tmp/r5_work/scripts")
from clash_engine import extract_mesh_data, measure_pair

deps = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene

obj_map = {}
aabb_map = {}
for inst in deps.object_instances:
    o = inst.object
    if o.type != 'MESH':
        continue
    name = o.name
    orig = bpy.data.objects.get(name)
    if orig is None:
        continue
    mw = inst.matrix_world.copy()
    corners = [mw @ Vector(c) for c in o.bound_box]
    xs = [c.x for c in corners]; ys = [c.y for c in corners]; zs = [c.z for c in corners]
    obj_map[name] = (orig.name, mw)
    aabb_map[name] = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

cache = {}
def get_md(name):
    if name in cache:
        return cache[name]
    pair = obj_map.get(name)
    if pair is None:
        return None
    md = extract_mesh_data(bpy.data.objects[pair[0]].evaluated_get(deps), pair[1], "check")
    cache[name] = md
    return md

def check_support_no_self(target_name, max_samples=40):
    md = get_md(target_name)
    if md is None:
        return {"error": "missing"}
    ta = aabb_map[target_name]
    other_names = []
    for n, ba in aabb_map.items():
        if n == target_name: continue
        if ba[1] + 0.05 < ta[0] or ta[1] + 0.05 < ba[0]: continue
        if ba[3] + 0.05 < ta[2] or ta[3] + 0.05 < ba[2]: continue
        if ba[4] > ta[5] + 0.5: continue
        other_names.append(n)
    other_mds = [(n, get_md(n)) for n in other_names]
    other_mds = [(n, m) for n, m in other_mds if m is not None]

    z_min = md.aabb_min.z
    bottom_pts = [v for v in md.verts if v.z <= z_min + 0.015]
    if len(bottom_pts) > max_samples:
        step = max(1, len(bottom_pts) // max_samples)
        samples = bottom_pts[::step][:max_samples]
    else:
        samples = bottom_pts

    down = Vector((0, 0, -1))
    gaps = []
    hit_objs = {}
    hit_z = []
    for p in samples:
        origin = Vector((p.x, p.y, p.z + 0.05))
        best_dist = 1e9
        best_z = None
        best_obj = None
        for on, om in other_mds:
            if not (om.aabb_min.x - 0.01 <= p.x <= om.aabb_max.x + 0.01 and om.aabb_min.y - 0.01 <= p.y <= om.aabb_max.y + 0.01):
                continue
            loc, norm, idx, dist = om.bvh.ray_cast(origin, down, 50.0)
            if loc is not None and dist < best_dist:
                best_dist = dist
                best_z = loc.z
                best_obj = on
        if best_obj is not None:
            gap = max(0.0, p.z - best_z)
            gaps.append(gap)
            hit_z.append(best_z)
            hit_objs[best_obj] = hit_objs.get(best_obj, 0) + 1
    gaps.sort()
    sup = sum(1 for g in gaps if g <= 0.025) / max(1, len(samples))
    return {
        "z_min": round(z_min, 4),
        "z_max": round(md.aabb_max.z, 4),
        "samples": len(samples),
        "bottom_pts": len(bottom_pts),
        "hits": len(gaps),
        "min_gap_m": round(gaps[0], 4) if gaps else None,
        "median_gap_m": round(gaps[len(gaps)//2], 4) if gaps else None,
        "max_gap_m": round(gaps[-1], 4) if gaps else None,
        "sup_rate_25mm": round(sup, 3),
        "surface_z": [round(min(hit_z), 4), round(max(hit_z), 4)] if hit_z else None,
        "hit_objs": hit_objs,
    }

print("=== ITEM 1 chiwen ===")
name = "太和殿·正吻拼缝与剑把脊饰"
chi = get_md(name)
area = 0.0
face_sigs = {}
dup_faces = 0
for ti, t in enumerate(chi.tris):
    v0, v1, v2 = chi.verts[t[0]], chi.verts[t[1]], chi.verts[t[2]]
    area += 0.5 * (v1 - v0).cross(v2 - v0).length
    sig = tuple(sorted((round(v.x, 3), round(v.y, 3), round(v.z, 3)) for v in (v0, v1, v2)))
    if sig in face_sigs:
        dup_faces += 1
    else:
        face_sigs[sig] = ti

adj = [set() for _ in range(len(chi.verts))]
for t in chi.tris:
    adj[t[0]].update((t[1], t[2]))
    adj[t[1]].update((t[0], t[2]))
    adj[t[2]].update((t[0], t[1]))
visited = [False] * len(chi.verts)
comp_sizes = []
for i in range(len(chi.verts)):
    if not visited[i]:
        q = deque([i]); visited[i] = True; cnt = 0
        while q:
            u = q.popleft(); cnt += 1
            for w in adj[u]:
                if not visited[w]:
                    visited[w] = True; q.append(w)
        comp_sizes.append(cnt)

self_ov = chi.bvh.overlap(chi.bvh)
non_adj_self = 0
for a, b in self_ov:
    if a >= b: continue
    if set(chi.tris[a]).isdisjoint(set(chi.tris[b])):
        non_adj_self += 1

print(json.dumps({
    "verts": len(chi.verts), "tris": len(chi.tris), "area": round(area, 4),
    "dims": [round(d, 4) for d in chi.dims],
    "z": [round(chi.aabb_min.z, 4), round(chi.aabb_max.z, 4)],
    "bbox": [[round(chi.aabb_min.x, 4), round(chi.aabb_min.y, 4), round(chi.aabb_min.z, 4)],
             [round(chi.aabb_max.x, 4), round(chi.aabb_max.y, 4), round(chi.aabb_max.z, 4)]],
    "dup_faces": dup_faces, "non_adj_self": non_adj_self,
    "components": len(comp_sizes), "comp_top": sorted(comp_sizes, reverse=True)[:12],
}, ensure_ascii=False))
for partner in ["太和殿·正脊", "太和殿·西正吻", "太和殿·东正吻", "太和殿·上檐瓦面"]:
    mp = get_md(partner)
    if mp is None:
        print(" missing", partner); continue
    m = measure_pair(chi, mp, scene, deps, do_visibility=True)
    print(f"  vs {partner}: bvh={m['raw_bvh_pairs']}, depth={m['max_depth_m']}m, vis={m['visible']}({m['visible_dirs']}/26), cat={m['category']}")

print("=== ITEM 2 steps ===")
steps = [
    "保和殿北·上层·踏跺与垂带",
    "保和殿北·中层·踏跺与垂带",
    "保和殿北·下层·踏跺与垂带",
    "太和殿南·上层·踏跺与垂带",
    "太和殿南·中层·踏跺与垂带",
    "太和殿南·下层·踏跺与垂带",
]
for sn in steps:
    print(sn, json.dumps(check_support_no_self(sn, max_samples=40), ensure_ascii=False))

print("=== support objects geometry ===")
for n in ["三台连座与转角栏板", "宫城地坪与金水河岸", "OuterDefenses_outer_ground", "三台·三层排水明沟与台脚散水"]:
    md = get_md(n)
    if md is None:
        print(n, "missing"); continue
    area = sum(0.5 * (md.verts[t[1]] - md.verts[t[0]]).cross(md.verts[t[2]] - md.verts[t[0]]).length for t in md.tris)
    print(n, json.dumps({
        "verts": len(md.verts), "tris": len(md.tris), "area": round(area, 2),
        "z": [round(md.aabb_min.z, 4), round(md.aabb_max.z, 4)],
        "dims": [round(d, 4) for d in md.dims],
    }, ensure_ascii=False))
