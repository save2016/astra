"""Independent READ-ONLY Blender audit for Yuanmingyuan Y8 (56aa67d) vs Y7 (540a100).
Author: 大黄 (independent review). Never saves or modifies any .blend file.
"""
import csv
import json
import math
from collections import defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_Y8 = Path("/workspace/astra-ymy/3D紫禁城/Qing_Imperial_Palace")
ENTRY_Y8 = ROOT_Y8 / "blender" / "圆明三园_结构校核.blend"
ENTRY_Y7 = Path("/tmp/ymy_y7_540a100/blender/圆明三园_结构校核.blend")
OUT_DIR = Path("/workspace/astra-ymy/3D紫禁城/Qing_Imperial_Palace/logs/dahuang_y9_gate")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TERRAIN_PREFIXES = ("YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment")
PURE_PLANES = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}
WATER_WL_Y8_SUBSTR = ("桥", "卍字殿", "圆形石岛台", "临水月台", "水榭", "YMY_Stone_Embankment")
WATER_WL_Y7_EXACT = {
    "YMY_万方安和_卍字殿",
    "YMY_方壶胜境_临水月台",
    "YMY_蓬岛瑶台_圆形石岛台",
    "YMY_上下天光_水榭曲廊",
    "YMY_海岳开襟_圆形石岛台",
    "YMY_Stone_Embankment",
}

def make_bvh_world(obj):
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

def extract_loose_parts(obj, need_bvh=False):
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
        xs = [bm.verts[i].co.x for i in comp]
        ys = [bm.verts[i].co.y for i in comp]
        zs = [bm.verts[i].co.z for i in comp]
        aabb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        # Count faces in component
        f_count = 0
        bvh = None
        if need_bvh:
            sub = bmesh.new()
            vmap = {vi: sub.verts.new(bm.verts[vi].co) for vi in comp}
            for f in bm.faces:
                if all(fv.index in comp for fv in f.verts):
                    f_count += 1
                    try:
                        sub.faces.new([vmap[fv.index] for fv in f.verts])
                    except ValueError:
                        pass
            bvh = BVHTree.FromBMesh(sub)
            sub.free()
        else:
            for f in bm.faces:
                if all(fv.index in comp for fv in f.verts):
                    f_count += 1
        sx = aabb[1] - aabb[0]
        sy = aabb[3] - aabb[2]
        sz = aabb[5] - aabb[4]
        cx = 0.5 * (aabb[0] + aabb[1])
        cy = 0.5 * (aabb[2] + aabb[3])
        cz = 0.5 * (aabb[4] + aabb[5])
        parts.append({
            "obj": obj.name,
            "v": len(comp),
            "f": f_count,
            "aabb": aabb,
            "center": (cx, cy, cz),
            "dims": (sx, sy, sz),
            "bvh": bvh,
        })
    bm.free()
    return parts

def top_area_ha(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    area = sum(f.calc_area() for f in bm.faces if f.normal.z > 0.5)
    bm.free()
    return area / 1e4

def extract_wall_xy_verts(obj):
    mw = obj.matrix_world
    # Return unique (x, y) on bottom ring (z close to min_z)
    zs = [(mw @ v.co).z for v in obj.data.vertices]
    zmin = min(zs)
    pts = []
    for v in obj.data.vertices:
        p = mw @ v.co
        if p.z <= zmin + 0.05:
            pts.append((p.x, p.y))
    return pts, len(obj.data.vertices), zmin, max(zs)

def extract_footprint_ring(obj):
    mw = obj.matrix_world
    zs = [(mw @ v.co).z for v in obj.data.vertices]
    zmax = max(zs)
    # Extract boundary edges of top face
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(mw)
    top_edges = []
    for e in bm.edges:
        if e.verts[0].co.z >= zmax - 0.05 and e.verts[1].co.z >= zmax - 0.05:
            # boundary of top cap has 1 face with normal.z > 0.5 and 1 side face with normal.z ~ 0
            top_f = sum(1 for f in e.link_faces if f.normal.z > 0.5)
            side_f = sum(1 for f in e.link_faces if abs(f.normal.z) < 0.3)
            if top_f >= 1 and side_f >= 1:
                top_edges.append(((e.verts[0].co.x, e.verts[0].co.y), (e.verts[1].co.x, e.verts[1].co.y)))
    bm.free()
    return top_edges

def pt_to_seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 < 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def scene_key(name):
    # Normalize object name to landmark group key
    s = name
    if s.startswith("YMY_1783_"):
        s = "YMY_" + s[len("YMY_1783_"):]
    if s.startswith("YMY_桥_"):
        return s
    parts = s.split("_")
    if len(parts) >= 2:
        return parts[1]
    return s

# =========================================================
# PHASE 1: EXTRACT Y7 BASELINE
# =========================================================
print("=== Loading Y7 (540a100) ===")
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y7))

y7_bldg_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
y7_parts = []
y7_obj_meta = {}
for o in y7_bldg_objs:
    pts = extract_loose_parts(o, need_bvh=False)
    y7_parts.extend(pts)
    y7_obj_meta[o.name] = {
        "aabb": world_aabb(o),
        "n_parts": len(pts),
        "n_verts": len(o.data.vertices),
        "n_faces": len(o.data.polygons),
        "scene": scene_key(o.name),
    }

y7_fp_ha = top_area_ha(bpy.data.objects["YMY_Park_Footprint_Base"])
y7_water_ha = top_area_ha(bpy.data.objects["YMY_Water_1780_Network"])
y7_land_ha = top_area_ha(bpy.data.objects["YMY_Park_Land"])
y7_fp_edges = extract_footprint_ring(bpy.data.objects["YMY_Park_Footprint_Base"])
y7_wall_pts, y7_wall_nverts, y7_wall_z0, y7_wall_z1 = extract_wall_xy_verts(bpy.data.objects["YMY_Outer_Wall"])
print(f"Y7 extracted: {len(y7_bldg_objs)} bldg objs, {len(y7_parts)} loose parts, fp={y7_fp_ha:.4f}ha, water={y7_water_ha:.4f}ha")

# =========================================================
# PHASE 2: AUDIT Y8 (56aa67d)
# =========================================================
print("=== Loading Y8 (56aa67d) ===")
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y8))

y8_all_mesh = [o for o in bpy.data.objects if o.type == "MESH"]
y8_bldg_objs = [o for o in y8_all_mesh if o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
water_obj = bpy.data.objects["YMY_Water_1780_Network"]
fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
land_obj = bpy.data.objects["YMY_Park_Land"]
wall_obj = bpy.data.objects["YMY_Outer_Wall"]
hills = [o for o in y8_all_mesh if o.name.startswith("YMY_Hill_")]

wbvh = make_bvh_world(water_obj)
fbvh = make_bvh_world(fp_obj)
lbvh = make_bvh_world(land_obj)
hill_bvhs = [(h.name, make_bvh_world(h)) for h in hills]

y8_fp_ha = top_area_ha(fp_obj)
y8_water_ha = top_area_ha(water_obj)
y8_land_ha = top_area_ha(land_obj)
y8_fp_edges = extract_footprint_ring(fp_obj)
y8_wall_pts, y8_wall_nverts, y8_wall_z0, y8_wall_z1 = extract_wall_xy_verts(wall_obj)

# --- CHECK 1A: Loose parts, internal clashes (strict 0.0 & 0.02 & 0.08), and vertical support gaps ---
y8_parts = []
y8_obj_meta = {}
internal_exact_pairs = 0
internal_gt2cm_pairs = 0
internal_deep_pairs = 0
internal_clash_details = []

part_gap_rows = []
gap_buckets = defaultdict(int)
no_support_parts = []
large_gap_parts = []

for o in y8_bldg_objs:
    pts = extract_loose_parts(o, need_bvh=True)
    y8_obj_meta[o.name] = {
        "aabb": world_aabb(o),
        "n_parts": len(pts),
        "n_verts": len(o.data.vertices),
        "n_faces": len(o.data.polygons),
        "scene": scene_key(o.name),
    }
    # Intra-object BVH overlap (zero AABB pre-filter threshold except >0)
    np = len(pts)
    for i in range(np):
        ai = pts[i]["aabb"]
        bi = pts[i]["bvh"]
        for j in range(i + 1, np):
            aj = pts[j]["aabb"]
            ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
            oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
            oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
            if ox > 0.0001 and oy > 0.0001 and oz > 0.0001:
                hits = bi.overlap(pts[j]["bvh"])
                if hits:
                    internal_exact_pairs += 1
                    min_ov = min(ox, oy, oz)
                    if min_ov > 0.02:
                        internal_gt2cm_pairs += 1
                    if min_ov > 0.08:
                        internal_deep_pairs += 1
                    if len(internal_clash_details) < 50:
                        internal_clash_details.append((o.name, i, j, len(hits), round(ox,4), round(oy,4), round(oz,4)))

    # Vertical support gap for each loose part inside this object
    obj_zmin = y8_obj_meta[o.name]["aabb"][4]
    for idx, p in enumerate(pts):
        pa = p["aabb"]
        pz0 = pa[4]
        if pz0 <= obj_zmin + 0.005:
            gap_buckets["base_seated"] += 1
            continue
        # Find highest top (max_z <= pz0 + 0.005) among other loose parts in same object with XY overlap > 0.005
        best_sup_z = None
        for jdx, q in enumerate(pts):
            if jdx == idx:
                continue
            qa = q["aabb"]
            ox = min(pa[1], qa[1]) - max(pa[0], qa[0])
            oy = min(pa[3], qa[3]) - max(pa[2], qa[2])
            if ox > 0.005 and oy > 0.005:
                if qa[5] <= pz0 + 0.005:
                    if best_sup_z is None or qa[5] > best_sup_z:
                        best_sup_z = qa[5]
                elif qa[4] < pz0 < qa[5]:
                    # Side/embracing part overlapping in Z
                    best_sup_z = pz0
        if best_sup_z is None:
            gap_buckets["no_same_obj_support_below"] += 1
            no_support_parts.append((o.name, idx, round(pz0 - obj_zmin, 4), p["v"], p["f"], [round(x,3) for x in p["dims"]], [round(x,2) for x in p["center"]]))
            part_gap_rows.append([o.name, idx, round(pz0, 4), round(obj_zmin, 4), "NONE", round(pz0 - obj_zmin, 4), p["v"], p["f"], round(p["dims"][0],3), round(p["dims"][1],3), round(p["dims"][2],3)])
        else:
            gz = pz0 - best_sup_z
            if gz <= 0.005:
                gap_buckets["contact_<=5mm"] += 1
            elif gz <= 0.015:
                gap_buckets["craft_gap_5to15mm"] += 1
            elif gz <= 0.025:
                gap_buckets["craft_gap_15to25mm"] += 1
            elif gz <= 0.05:
                gap_buckets["gap_25to50mm"] += 1
                large_gap_parts.append((o.name, idx, round(gz, 4), p["v"], p["f"], [round(x,3) for x in p["dims"]]))
            else:
                gap_buckets["gap_>50mm"] += 1
                large_gap_parts.append((o.name, idx, round(gz, 4), p["v"], p["f"], [round(x,3) for x in p["dims"]]))
            part_gap_rows.append([o.name, idx, round(pz0, 4), round(best_sup_z, 4), round(gz, 4), round(pz0 - obj_zmin, 4), p["v"], p["f"], round(p["dims"][0],3), round(p["dims"][1],3), round(p["dims"][2],3)])

    # Free BVHs before storing
    for p in pts:
        p["bvh"] = None
    y8_parts.extend(pts)

# Object-level inter-object BVH clash (BOTH >0.001 m AND >0.02 m)
non_plane_objs = [o for o in y8_all_mesh if o.name not in PURE_PLANES]
obj_aabbs = {o.name: world_aabb(o) for o in non_plane_objs}
obj_bvhs = {}
def get_obj_bvh(o):
    if o.name not in obj_bvhs:
        obj_bvhs[o.name] = make_bvh_world(o)
    return obj_bvhs[o.name]

inter_exact = []
inter_gt2cm = []
for i in range(len(non_plane_objs)):
    oi = non_plane_objs[i]; ai = obj_aabbs[oi.name]
    for j in range(i + 1, len(non_plane_objs)):
        oj = non_plane_objs[j]; aj = obj_aabbs[oj.name]
        ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
        oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
        oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
        if ox > 0.001 and oy > 0.001 and oz > 0.001:
            hits = get_obj_bvh(oi).overlap(get_obj_bvh(oj))
            if hits:
                rec = (oi.name, oj.name, len(hits), round(ox,4), round(oy,4), round(oz,4))
                inter_exact.append(rec)
                if ox > 0.02 and oy > 0.02 and oz > 0.02:
                    inter_gt2cm.append(rec)

# Object-level floating check against actual terrain/hill/water below object center
obj_floating = []
for o in y8_bldg_objs:
    a = y8_obj_meta[o.name]["aabb"]
    cx, cy, z0 = 0.5*(a[0]+a[1]), 0.5*(a[2]+a[3]), a[4]
    # Check raycast onto land, hills, water
    sup_z = None
    sup_src = "none"
    h_land = lbvh.ray_cast(Vector((cx, cy, z0 + 20.0)), Vector((0, 0, -1)), 40.0)
    if h_land[0] is not None:
        sup_z = h_land[0].z; sup_src = "land"
    for hname, hb in hill_bvhs:
        hh = hb.ray_cast(Vector((cx, cy, z0 + 20.0)), Vector((0, 0, -1)), 40.0)
        if hh[0] is not None and (sup_z is None or hh[0].z > sup_z):
            sup_z = hh[0].z; sup_src = hname
    hw = wbvh.ray_cast(Vector((cx, cy, z0 + 20.0)), Vector((0, 0, -1)), 40.0)
    if hw[0] is not None and sup_z is None:
        sup_z = -0.80; sup_src = "lakebed"
    if sup_z is not None:
        dz = z0 - sup_z
        if abs(dz) > 0.05:
            obj_floating.append((o.name, round(z0,3), round(sup_z,3), round(dz,3), sup_src))

# --- CHECK 1B & CHECK 4: Y7 vs Y8 PART-LEVEL & SCENE-LEVEL MATCHING ---
# Group Y7 parts by spatial grid (10m cells) for fast nearest matching
grid_y7 = defaultdict(list)
for idx, p in enumerate(y7_parts):
    gx = int(math.floor(p["center"][0] / 10.0))
    gy = int(math.floor(p["center"][1] / 10.0))
    grid_y7[(gx, gy)].append((idx, p))

matched_y7_indices = set()
part_match_rows = []
shrink_gt1 = 0
shrink_gt5 = 0
shrink_gt10 = 0
shrink_z_gt1 = 0
shrink_xy_gt1 = 0
moved_gt5cm = 0
moved_gt50cm = 0
exact_matched_count = 0
shrank_examples = []

for p8 in y8_parts:
    cx, cy, cz = p8["center"]
    gx, gy = int(math.floor(cx / 10.0)), int(math.floor(cy / 10.0))
    best = None
    best_score = 1e9
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for idx7, p7 in grid_y7.get((gx + dx, gy + dy), ()):
                if idx7 in matched_y7_indices:
                    continue
                dxy = math.hypot(cx - p7["center"][0], cy - p7["center"][1])
                dz = abs(cz - p7["center"][2])
                if dxy > 3.0 or dz > 3.0:
                    continue
                vf_pen = 0.0 if (p8["v"] == p7["v"] and p8["f"] == p7["f"]) else 2.0
                score = dxy + dz + vf_pen
                if score < best_score:
                    best_score = score
                    best = (idx7, p7, dxy, dz)
    if best is not None:
        idx7, p7, dxy, dz = best
        matched_y7_indices.add(idx7)
        exact_matched_count += 1
        sx7, sy7, sz7 = p7["dims"]
        sx8, sy8, sz8 = p8["dims"]
        rsx = (sx8 - sx7) / sx7 if sx7 > 1e-4 else 0.0
        rsy = (sy8 - sy7) / sy7 if sy7 > 1e-4 else 0.0
        rsz = (sz8 - sz7) / sz7 if sz7 > 1e-4 else 0.0
        v7 = max(1e-6, sx7 * sy7 * sz7)
        v8 = max(1e-6, sx8 * sy8 * sz8)
        rvol = (v8 - v7) / v7
        min_r = min(rsx, rsy, rsz)
        if min_r < -0.01:
            shrink_gt1 += 1
        if min_r < -0.05:
            shrink_gt5 += 1
        if min_r < -0.10:
            shrink_gt10 += 1
        if rsz < -0.01:
            shrink_z_gt1 += 1
        if min(rsx, rsy) < -0.01:
            shrink_xy_gt1 += 1
        if dxy > 0.05 or dz > 0.05:
            moved_gt5cm += 1
        if dxy > 0.5 or dz > 0.5:
            moved_gt50cm += 1
        if min_r < -0.05 and len(shrank_examples) < 30:
            shrank_examples.append((p8["obj"], p7["obj"], round(rsx*100,2), round(rsy*100,2), round(rsz*100,2), round(dxy,3), round(dz,3), [round(x,2) for x in p7["dims"]], [round(x,2) for x in p8["dims"]]))
        part_match_rows.append([p8["obj"], p7["obj"], p8["v"], p7["v"], round(dxy,4), round(dz,4), round(rsx*100,2), round(rsy*100,2), round(rsz*100,2), round(rvol*100,2)])

# Scene-level reconciliation (Y7 80 objs vs Y8 210 objs)
y7_by_scene = defaultdict(list)
for name, m in y7_obj_meta.items():
    y7_by_scene[m["scene"]].append((name, m))
y8_by_scene = defaultdict(list)
for name, m in y8_obj_meta.items():
    y8_by_scene[m["scene"]].append((name, m))

all_scenes = sorted(set(y7_by_scene.keys()) | set(y8_by_scene.keys()))
scene_recon = []
for sc in all_scenes:
    l7 = y7_by_scene.get(sc, [])
    l8 = y8_by_scene.get(sc, [])
    p7 = sum(m["n_parts"] for _, m in l7)
    p8 = sum(m["n_parts"] for _, m in l8)
    v7 = sum(m["n_verts"] for _, m in l7)
    v8 = sum(m["n_verts"] for _, m in l8)
    scene_recon.append({
        "scene": sc,
        "y7_objs": len(l7), "y8_objs": len(l8),
        "y7_parts": p7, "y8_parts": p8, "delta_parts": p8 - p7,
        "y7_verts": v7, "y8_verts": v8,
        "y7_names": [n for n, _ in l7],
        "y8_names": [n for n, _ in l8],
    })

# Duplicate objects check among 210 Y8 building objects
dup_objs = []
for i in range(len(y8_bldg_objs)):
    oi = y8_bldg_objs[i]; ai = y8_obj_meta[oi.name]["aabb"]
    ci = (0.5*(ai[0]+ai[1]), 0.5*(ai[2]+ai[3]), 0.5*(ai[4]+ai[5]))
    for j in range(i + 1, len(y8_bldg_objs)):
        oj = y8_bldg_objs[j]; aj = y8_obj_meta[oj.name]["aabb"]
        cj = (0.5*(aj[0]+aj[1]), 0.5*(aj[2]+aj[3]), 0.5*(aj[4]+aj[5]))
        d = math.hypot(ci[0]-cj[0], ci[1]-cj[1])
        if d < 1.0 and abs(ci[2]-cj[2]) < 1.0:
            dup_objs.append((oi.name, oj.name, round(d,3), y8_obj_meta[oi.name]["n_verts"], y8_obj_meta[oj.name]["n_verts"]))

# Recompute template repeat rates independently
sig_vfd = defaultdict(int)
sig_vf = defaultdict(int)
for p in y8_parts:
    d_sorted = tuple(sorted(round(x, 1) for x in p["dims"]))
    sig_vfd[(p["v"], p["f"], d_sorted)] += 1
    sig_vf[(p["v"], p["f"])] += 1
part_rep_vfd = (len(y8_parts) - len(sig_vfd)) / max(1, len(y8_parts))
part_rep_vf = (len(y8_parts) - len(sig_vf)) / max(1, len(y8_parts))

# --- CHECK 2: OUTER WALL OFFSET ---
# Compare Y8 wall bottom-ring vertices to Y8 footprint boundary AND to Y7 wall vertices
wall_offsets_to_fp = []
wall_offsets_to_y7 = []
y8_wall_out_count = 0
y8_wall_water_count = 0
mw_w = wall_obj.matrix_world
for v in wall_obj.data.vertices:
    p = mw_w @ v.co
    if fbvh.ray_cast(Vector((p.x, p.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None:
        y8_wall_out_count += 1
    if wbvh.ray_cast(Vector((p.x, p.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
        y8_wall_water_count += 1

for x, y in y8_wall_pts:
    d_fp = min(pt_to_seg_dist(x, y, a[0], a[1], b[0], b[1]) for a, b in y8_fp_edges)
    d_y7 = min(math.hypot(x - x7, y - y7) for x7, y7 in y7_wall_pts)
    wall_offsets_to_fp.append((x, y, d_fp, d_y7))
    wall_offsets_to_y7.append(d_y7)

# Footprint diff Y7 vs Y8
fp_diff_dists = []
y7_fp_pts = [a for a, _ in y7_fp_edges]
y8_fp_pts = [a for a, _ in y8_fp_edges]
for x, y in y8_fp_pts:
    d = min(pt_to_seg_dist(x, y, a[0], a[1], b[0], b[1]) for a, b in y7_fp_edges)
    fp_diff_dists.append(d)

# --- CHECK 3: WATER GRAZING AUDIT (ALL 210 OBJECTS, 3 METHODS) ---
grazing_rows = []
for o in y8_bldg_objs:
    mw = o.matrix_world
    verts = [mw @ v.co for v in o.data.vertices]
    in_y8_wl = any(s in o.name for s in WATER_WL_Y8_SUBSTR)
    in_y7_wl = (o.name in WATER_WL_Y7_EXACT) or ("桥" in o.name)
    v_hits = sum(1 for co in verts if wbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None)
    e_hits_10 = 0
    e_hits_2m = 0
    e_hits_fine = 0
    fine_details = []
    for e in o.data.edges:
        p0, p1 = verts[e.vertices[0]], verts[e.vertices[1]]
        L = (p1 - p0).length
        # Method A (Y8 check_ymy_clash.py: L>=1.5, k/10 for k=1..9)
        if L >= 1.5:
            for k in range(1, 10):
                pm = p0.lerp(p1, k / 10.0)
                if wbvh.ray_cast(Vector((pm.x, pm.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                    e_hits_10 += 1
                    break
        # Method B (Y7 audit_ymy_y7_main.py: L>2.0, steps=min(20, max(2, int(L/2.0))))
        if L > 2.0:
            steps = min(20, max(2, int(L / 2.0)))
            for k in range(1, steps):
                pm = p0.lerp(p1, k / float(steps))
                if wbvh.ray_cast(Vector((pm.x, pm.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                    e_hits_2m += 1
                    break
        # Method C (Fine 0.5m sampling, up to 400 steps, all edges L>=0.5m)
        if L >= 0.5:
            fsteps = min(400, max(4, int(L / 0.5)))
            hit_ks = []
            for k in range(1, fsteps):
                pm = p0.lerp(p1, k / float(fsteps))
                if wbvh.ray_cast(Vector((pm.x, pm.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                    hit_ks.append(k)
            if hit_ks:
                e_hits_fine += 1
                if len(fine_details) < 8:
                    span_m = (hit_ks[-1] - hit_ks[0] + 1) * (L / fsteps)
                    mid_p = p0.lerp(p1, hit_ks[len(hit_ks)//2] / float(fsteps))
                    fine_details.append(f"L={L:.1f}m,span~{span_m:.2f}m@({mid_p.x:.1f},{mid_p.y:.1f})")
    if v_hits > 0 or e_hits_10 > 0 or e_hits_2m > 0 or e_hits_fine > 0:
        grazing_rows.append([o.name, in_y8_wl, in_y7_wl, v_hits, len(verts), e_hits_10, e_hits_2m, e_hits_fine, "; ".join(fine_details)])

# --- CHECK 5: 9-ISLAND CONNECTIVITY AT 4m, 2m, 1m GRIDS ---
seeds = [
    ("九洲清晏", -574.0, -238.0), ("镂月开云", -428.0, -120.0), ("天然图画", -432.0, -16.0),
    ("碧桐书院", -488.0,  128.0), ("慈云普护", -574.0,   75.0), ("上下天光", -652.0,  52.0),
    ("杏花春馆", -762.0,  -42.0), ("坦坦荡荡", -758.0, -104.0), ("茹古涵今", -739.0, -206.0),
]
island_results = {}
for step in (4.0, 2.0, 1.0):
    x0, x1, y0, y1 = -900.0, -320.0, -330.0, 260.0
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    land = [[wbvh.ray_cast(Vector((x0 + ix * step, y0 + iy * step, 2.0)), Vector((0, 0, -1)), 5.0)[0] is None for iy in range(ny)] for ix in range(nx)]
    comp = [[-1] * ny for _ in range(nx)]
    cid = 0
    for ix in range(nx):
        for iy in range(ny):
            if land[ix][iy] and comp[ix][iy] == -1:
                q = deque([(ix, iy)])
                comp[ix][iy] = cid
                while q:
                    cx, cy = q.popleft()
                    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        nx2, ny2 = cx+dx, cy+dy
                        if 0 <= nx2 < nx and 0 <= ny2 < ny and land[nx2][ny2] and comp[nx2][ny2] == -1:
                            comp[nx2][ny2] = cid
                            q.append((nx2, ny2))
                cid += 1
    seen = defaultdict(list)
    for sname, sx, sy in seeds:
        c = comp[int(round((sx - x0) / step))][int(round((sy - y0) / step))]
        seen[c].append(sname)
    island_results[f"{step}m"] = {
        "n_independent": len(seen),
        "groups": list(seen.values()),
    }

# =========================================================
# WRITE CSVs & JSON SUMMARY
# =========================================================
with (OUT_DIR / "audit_y8_part_gaps.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["obj", "part_idx", "part_min_z", "support_max_z", "gap_z_m", "height_above_obj_base", "verts", "faces", "sx", "sy", "sz"])
    w.writerows(part_gap_rows)

with (OUT_DIR / "audit_y8_y7_vs_y8_parts.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["y8_obj", "y7_obj", "y8_v", "y7_v", "dxy_m", "dz_m", "dsx_pct", "dsy_pct", "dsz_pct", "dvol_pct"])
    w.writerows(part_match_rows)

with (OUT_DIR / "audit_y8_outer_wall.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["x", "y", "dist_to_y8_fp_m", "dist_to_y7_wall_m"])
    for x, y, dfp, dy7 in wall_offsets_to_fp:
        w.writerow([round(x,3), round(y,3), round(dfp,4), round(dy7,4)])

with (OUT_DIR / "audit_y8_water_grazing.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["obj", "in_y8_wl", "in_y7_wl", "vert_hits", "total_verts", "edge_hits_10pt", "edge_hits_y7_2m", "edge_hits_fine_0.5m", "fine_details"])
    w.writerows(grazing_rows)

with (OUT_DIR / "audit_y8_scene_recon.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["scene", "y7_objs", "y8_objs", "y7_parts", "y8_parts", "delta_parts", "y7_verts", "y8_verts"])
    for r in scene_recon:
        w.writerow([r["scene"], r["y7_objs"], r["y8_objs"], r["y7_parts"], r["y8_parts"], r["delta_parts"], r["y7_verts"], r["y8_verts"]])

fp_dists_sorted = sorted(d for _, _, d, _ in wall_offsets_to_fp)
y7_dists_sorted = sorted(wall_offsets_to_y7)
summary = {
    "y7_counts": {"bldg_objs": len(y7_bldg_objs), "loose_parts": len(y7_parts), "fp_ha": round(y7_fp_ha,4), "water_ha": round(y7_water_ha,4), "land_ha": round(y7_land_ha,4)},
    "y8_counts": {"all_mesh": len(y8_all_mesh), "bldg_objs": len(y8_bldg_objs), "loose_parts": len(y8_parts), "fp_ha": round(y8_fp_ha,4), "water_ha": round(y8_water_ha,4), "land_ha": round(y8_land_ha,4)},
    "check1_clashes_and_gaps": {
        "inter_obj_exact_gt1mm": len(inter_exact),
        "inter_obj_gt2cm": len(inter_gt2cm),
        "inter_obj_exact_list": inter_exact[:20],
        "internal_exact_gt0.1mm": internal_exact_pairs,
        "internal_gt2cm": internal_gt2cm_pairs,
        "internal_deep_gt8cm": internal_deep_pairs,
        "internal_clash_details": internal_clash_details[:20],
        "obj_floating_gt5cm": obj_floating,
        "part_gap_buckets": dict(gap_buckets),
        "no_same_obj_support_count": len(no_support_parts),
        "no_same_obj_support_sample": no_support_parts[:20],
        "large_gap_gt25mm_count": len(large_gap_parts),
        "large_gap_gt25mm_sample": large_gap_parts[:20],
        "y7_to_y8_matched_parts": exact_matched_count,
        "shrink_gt1pct": shrink_gt1,
        "shrink_gt5pct": shrink_gt5,
        "shrink_gt10pct": shrink_gt10,
        "shrink_z_gt1pct": shrink_z_gt1,
        "shrink_xy_gt1pct": shrink_xy_gt1,
        "moved_gt5cm": moved_gt5cm,
        "moved_gt50cm": moved_gt50cm,
        "shrank_examples": shrank_examples[:15],
    },
    "check2_outer_wall": {
        "y7_wall_nverts": y7_wall_nverts, "y8_wall_nverts": y8_wall_nverts,
        "y8_wall_out_of_park": y8_wall_out_count, "y8_wall_on_water": y8_wall_water_count,
        "dist_to_y8_fp_min_med_mean_max": [round(fp_dists_sorted[0],3), round(fp_dists_sorted[len(fp_dists_sorted)//2],3), round(sum(fp_dists_sorted)/len(fp_dists_sorted),3), round(fp_dists_sorted[-1],3)],
        "dist_to_y7_wall_min_med_mean_max": [round(y7_dists_sorted[0],3), round(y7_dists_sorted[len(y7_dists_sorted)//2],3), round(sum(y7_dists_sorted)/len(y7_dists_sorted),3), round(y7_dists_sorted[-1],3)],
        "fp_y7_vs_y8_max_diff_m": round(max(fp_diff_dists), 3),
        "fp_y7_vs_y8_area_delta_ha": round(y8_fp_ha - y7_fp_ha, 4),
    },
    "check3_water_grazing": {
        "total_flagged_any_method": len(grazing_rows),
        "non_y8_wl_fine_hits": [r for r in grazing_rows if not r[1] and (r[3] > 0 or r[7] > 0)],
        "non_y7_wl_fine_hits": [r for r in grazing_rows if not r[2] and (r[3] > 0 or r[7] > 0)],
    },
    "check4_splitting": {
        "y7_objs": len(y7_bldg_objs), "y8_objs": len(y8_bldg_objs),
        "y7_parts": len(y7_parts), "y8_parts": len(y8_parts), "delta_parts": len(y8_parts) - len(y7_parts),
        "missing_scenes_in_y8": [r["scene"] for r in scene_recon if r["y7_objs"] > 0 and r["y8_objs"] == 0],
        "new_scenes_in_y8": [r["scene"] for r in scene_recon if r["y7_objs"] == 0 and r["y8_objs"] > 0],
        "top_part_drops": sorted(scene_recon, key=lambda r: r["delta_parts"])[:12],
        "top_part_gains": sorted(scene_recon, key=lambda r: -r["delta_parts"])[:8],
        "duplicate_objs_within_1m": dup_objs,
        "part_repeat_vfd_pct": round(part_rep_vfd * 100, 2),
        "part_repeat_vf_pct": round(part_rep_vf * 100, 2),
        "unique_vfd": len(sig_vfd),
        "unique_vf": len(sig_vf),
    },
    "check5_islands": island_results,
}

(OUT_DIR / "audit_y8_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("DONE! Summary written to", OUT_DIR / "audit_y8_summary.json")
