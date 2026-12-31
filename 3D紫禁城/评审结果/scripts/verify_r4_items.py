"""
Targeted Round-4 geometric verification for specific items 1-6 at commit 726bef6.
Uses direct world-space BVHTrees excluding self so zero self-hit artifacts are possible.
"""
import sys, os, json
from collections import deque
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, "/tmp/r4_work/scripts")
from clash_engine import extract_mesh_data, measure_pair

deps = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene

# Collect all evaluated mesh instances AND check duplicate names (Item 5: Plaque FONT duplicates)
name_counts = {}
obj_map = {}
aabb_map = {}
for inst in deps.object_instances:
    o = inst.object
    if o.type != 'MESH':
        continue
    name = o.name
    name_counts[name] = name_counts.get(name, 0) + 1
    orig = bpy.data.objects.get(name)
    if orig is None:
        continue
    mw = inst.matrix_world.copy()
    corners = [mw @ Vector(c) for c in o.bound_box]
    xs = [c.x for c in corners]; ys = [c.y for c in corners]; zs = [c.z for c in corners]
    obj_map[name] = (orig.name, mw)
    aabb_map[name] = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

dups = {k: v for k, v in name_counts.items() if v > 1}
print("=== ITEM 5: Depsgraph duplicate mesh instance names ===")
print(f"Total unique mesh names={len(name_counts)}, duplicated names={len(dups)}: {dups}")

bvh_cache = {}
def get_md(name):
    if name in bvh_cache:
        return bvh_cache[name]
    pair = obj_map.get(name)
    if pair is None:
        return None
    md = extract_mesh_data(bpy.data.objects[pair[0]].evaluated_get(deps), pair[1], "check")
    bvh_cache[name] = md
    return md

def check_support_no_self(target_name, max_samples=40):
    """Cast downward (-Z) and upward (+Z from below) rays against ALL OTHER nearby objects' BVHs (zero self-hit)."""
    md = get_md(target_name)
    if md is None:
        return {"error": "missing"}
    ta = aabb_map[target_name]
    # Find all OTHER objects whose XY AABB overlaps target's XY AABB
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
    # Spread sample up to max_samples
    if len(bottom_pts) > max_samples:
        step = max(1, len(bottom_pts) // max_samples)
        samples = bottom_pts[::step][:max_samples]
    else:
        samples = bottom_pts

    down = Vector((0, 0, -1))
    up = Vector((0, 0, 1))
    gaps = []
    hit_z_list = []
    hit_objs = {}
    up_hits = {}
    for p in samples:
        # 1) Downward ray from p.z + 0.05 against ONLY other objects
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
            hit_z_list.append(best_z)
            hit_objs[best_obj] = hit_objs.get(best_obj, 0) + 1
        # 2) Upward ray from p.z - 0.25 against ONLY other objects (catches thin slabs / undersides)
        u_orig = Vector((p.x, p.y, p.z - 0.25))
        for on, om in other_mds:
            if not (om.aabb_min.x - 0.01 <= p.x <= om.aabb_max.x + 0.01 and om.aabb_min.y - 0.01 <= p.y <= om.aabb_max.y + 0.01):
                continue
            loc, norm, idx, dist = om.bvh.ray_cast(u_orig, up, 0.30)
            if loc is not None and loc.z <= p.z + 0.01:
                up_hits[on] = max(up_hits.get(on, -1e9), round(loc.z, 4))

    gaps.sort()
    sup_25mm = sum(1 for g in gaps if g <= 0.025) / max(1, len(samples))
    sup_5mm = sum(1 for g in gaps if g <= 0.005) / max(1, len(samples))
    return {
        "z_min": round(z_min, 4),
        "z_max": round(md.aabb_max.z, 4),
        "samples": len(samples),
        "min_gap_m": round(gaps[0], 4) if gaps else None,
        "median_gap_m": round(gaps[len(gaps)//2], 4) if gaps else None,
        "max_gap_m": round(gaps[-1], 4) if gaps else None,
        "sup_rate_25mm": round(sup_25mm, 3),
        "sup_rate_5mm": round(sup_5mm, 3),
        "surface_z_min": round(min(hit_z_list), 4) if hit_z_list else None,
        "surface_z_max": round(max(hit_z_list), 4) if hit_z_list else None,
        "hit_objs": hit_objs,
        "up_ray_top_z": up_hits,
    }

print("\n=== ITEM 1, 2, 4: Zero-self-hit support verification ===")
for tname in ["太和南门外接阶", "太和北门外接阶", "宫城地坪与金水河岸", "东六宫·井亭影壁与门窗纹饰细部"]:
    res = check_support_no_self(tname)
    print(f"  {tname}: {json.dumps(res, ensure_ascii=False)}")

# Check what objects clash with 太和南门外接阶 / 太和北门外接阶 now
print("\n=== ITEM 1b: Clashes of 太和南门外接阶 / 太和北门外接阶 ===")
for sname in ["太和南门外接阶", "太和北门外接阶"]:
    ms = get_md(sname)
    ta = aabb_map[sname]
    hits = []
    for n, ba in aabb_map.items():
        if n == sname: continue
        if ba[1] + 0.002 < ta[0] or ta[1] + 0.002 < ba[0]: continue
        if ba[3] + 0.002 < ta[2] or ta[3] + 0.002 < ba[2]: continue
        if ba[5] + 0.002 < ta[4] or ta[5] + 0.002 < ba[4]: continue
        mo = get_md(n)
        if mo is None: continue
        ov = ms.bvh.overlap(mo.bvh)
        if len(ov) > 0:
            m = measure_pair(ms, mo, scene, deps, do_visibility=True)
            hits.append((n, m["raw_bvh_pairs"], m["max_depth_m"], m["visible"], m["category"]))
    print(f"  {sname} clashes: {hits}")

# ITEM 3: 太和殿·正吻拼缝与剑把脊饰 deep mesh audit
print("\n=== ITEM 3: 太和殿·正吻拼缝与剑把脊饰 mesh audit ===")
chi = get_md("太和殿·正吻拼缝与剑把脊饰")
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

# Connected components via vertex adjacency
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

# Self-intersection (non-adjacent triangles overlapping)
self_ov = chi.bvh.overlap(chi.bvh)
non_adj_self = 0
for a, b in self_ov:
    if a >= b: continue
    ta_v = set(chi.tris[a]); tb_v = set(chi.tris[b])
    if ta_v.isdisjoint(tb_v):
        non_adj_self += 1

print(f"  verts={len(chi.verts)}, tris={len(chi.tris)}, area={area:.4f}m2, dims={[round(d,4) for d in chi.dims]}, z=[{chi.aabb_min.z:.4f}, {chi.aabb_max.z:.4f}]")
print(f"  duplicate_coincident_tris={dup_faces}, non_adjacent_self_overlaps={non_adj_self}, connected_components={len(comp_sizes)} (sizes top10={sorted(comp_sizes, reverse=True)[:10]})")
for partner in ["太和殿·正脊", "太和殿·西正吻", "太和殿·东正吻", "太和殿·上檐瓦面"]:
    mp = get_md(partner)
    m = measure_pair(chi, mp, scene, deps, do_visibility=True)
    print(f"  vs {partner}: bvh={m['raw_bvh_pairs']}, depth={m['max_depth_m']}m, vis={m['visible']}({m['visible_dirs']}/26), cat={m['category']}")

# ITEM 6a: 三台·三层排水明沟与台脚散水 connected components & gaps
print("\n=== ITEM 6a: 三台·三层排水明沟与台脚散水 continuity & gaps ===")
drain = get_md("三台·三层排水明沟与台脚散水")
d_area = sum(0.5 * (drain.verts[t[1]] - drain.verts[t[0]]).cross(drain.verts[t[2]] - drain.verts[t[0]]).length for t in drain.tris)
d_adj = [set() for _ in range(len(drain.verts))]
for t in drain.tris:
    d_adj[t[0]].update((t[1], t[2]))
    d_adj[t[1]].update((t[0], t[2]))
    d_adj[t[2]].update((t[0], t[1]))
d_vis = [False] * len(drain.verts)
d_comps = []
for i in range(len(drain.verts)):
    if not d_vis[i]:
        q = deque([i]); d_vis[i] = True; pts = []
        while q:
            u = q.popleft(); pts.append(drain.verts[u])
            for w in d_adj[u]:
                if not d_vis[w]:
                    d_vis[w] = True; q.append(w)
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        d_comps.append((len(pts), round(min(xs),2), round(max(xs),2), round(min(ys),2), round(max(ys),2), round(min(zs),2), round(max(zs),2)))
print(f"  verts={len(drain.verts)}, tris={len(drain.tris)}, area={d_area:.2f}m2, components={len(d_comps)}")
# Check if drain overlaps any steps/stairs now
drain_hits = []
da = aabb_map["三台·三层排水明沟与台脚散水"]
for n, ba in aabb_map.items():
    if n == "三台·三层排水明沟与台脚散水": continue
    if ba[1] + 0.002 < da[0] or da[1] + 0.002 < ba[0]: continue
    if ba[3] + 0.002 < da[2] or da[3] + 0.002 < ba[2]: continue
    if ba[5] + 0.002 < da[4] or da[5] + 0.002 < ba[4]: continue
    mo = get_md(n)
    if mo is None: continue
    ov = drain.bvh.overlap(mo.bvh)
    if len(ov) > 0:
        m = measure_pair(drain, mo, scene, deps, do_visibility=False)
        drain_hits.append((n, m["raw_bvh_pairs"], m["max_depth_m"]))
print(f"  current BVH overlaps with other objects ({len(drain_hits)}): {drain_hits[:10]}")

# ITEM 6b: 踏跺 (steps) support check (zero self-hit)
print("\n=== ITEM 6b: 踏跺与垂带 bottom support check (zero self-hit) ===")
step_names = sorted([n for n in obj_map.keys() if "踏跺" in n or "御路石" in n])
floating_steps = []
for sn in step_names:
    r = check_support_no_self(sn, max_samples=20)
    if r.get("min_gap_m") is None or r["min_gap_m"] > 0.025 or r["sup_rate_25mm"] < 0.5:
        floating_steps.append((sn, r["z_min"], r["min_gap_m"], r["median_gap_m"], r["sup_rate_25mm"], list(r["hit_objs"].keys())[:3]))
print(f"  Total 踏跺/御路石 objects={len(step_names)}, with min_gap>2.5cm or sup_rate<50%: {len(floating_steps)}")
for fs in floating_steps[:25]:
    print("   ", fs)
