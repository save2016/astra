"""Independent READ-ONLY Blender audit for Yuanmingyuan Y9 (1a30051) vs Y7 (540a100).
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

ROOT_Y9 = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
ENTRY_Y9 = ROOT_Y9 / "blender" / "圆明三园_结构校核.blend"
ENTRY_Y7 = Path("/tmp/ymy_y7_540a100/blender/圆明三园_结构校核.blend")
OUT_DIR = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y9")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TERRAIN_PREFIXES = ("YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment")
PURE_PLANES = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}
SEVEN_CHANGCHUN = ["如园", "玉玲珑馆", "思永斋", "茜园", "泽兰堂", "映清斋", "鉴园"]
EXACT_WL_Y9 = {
    "YMY_万方安和_卍字殿", "YMY_方壶胜境_临水月台", "YMY_蓬岛瑶台_圆形石岛台",
    "YMY_海岳开襟_圆形石岛台", "YMY_上下天光_水榭曲廊", "YMY_上下天光_水榭东亭",
    "YMY_上下天光_水榭西亭", "YMY_Stone_Embankment",
}

def make_bvh_world(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    b = BVHTree.FromBMesh(bm); bm.free(); return b

def world_aabb(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )

def extract_loose_parts(obj, need_bvh=False):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table()
    visited = set()
    parts = []
    for v in bm.verts:
        if v.index in visited:
            continue
        comp = set()
        q = deque([v]); visited.add(v.index)
        while q:
            cur = q.popleft(); comp.add(cur.index)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited:
                    visited.add(nb.index); q.append(nb)
        xs = [bm.verts[i].co.x for i in comp]
        ys = [bm.verts[i].co.y for i in comp]
        zs = [bm.verts[i].co.z for i in comp]
        aabb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        f_count = 0
        bvh = None
        if need_bvh:
            sub = bmesh.new()
            vmap = {vi: sub.verts.new(bm.verts[vi].co) for vi in comp}
            for f in bm.faces:
                if all(fv.index in comp for fv in f.verts):
                    f_count += 1
                    try: sub.faces.new([vmap[fv.index] for fv in f.verts])
                    except ValueError: pass
            bvh = BVHTree.FromBMesh(sub); sub.free()
        else:
            for f in bm.faces:
                if all(fv.index in comp for fv in f.verts):
                    f_count += 1
        sx, sy, sz = aabb[1]-aabb[0], aabb[3]-aabb[2], aabb[5]-aabb[4]
        parts.append({
            "obj": obj.name, "v": len(comp), "f": f_count, "aabb": aabb,
            "center": (0.5*(aabb[0]+aabb[1]), 0.5*(aabb[2]+aabb[3]), 0.5*(aabb[4]+aabb[5])),
            "dims": (sx, sy, sz), "bvh": bvh,
        })
    bm.free()
    return parts

def top_area_ha(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    a = sum(f.calc_area() for f in bm.faces if f.normal.z > 0.5)
    bm.free()
    return a / 1e4

def extract_wall_pts(obj):
    mw = obj.matrix_world
    zs = [(mw @ v.co).z for v in obj.data.vertices]
    zmin = min(zs)
    return [( (mw @ v.co).x, (mw @ v.co).y ) for v in obj.data.vertices if (mw @ v.co).z <= zmin + 0.05], len(obj.data.vertices)

def extract_fp_edges(obj):
    mw = obj.matrix_world
    zs = [(mw @ v.co).z for v in obj.data.vertices]
    zmax = max(zs)
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(mw)
    edges = []
    for e in bm.edges:
        if e.verts[0].co.z >= zmax - 0.05 and e.verts[1].co.z >= zmax - 0.05:
            tf = sum(1 for f in e.link_faces if f.normal.z > 0.5)
            sf = sum(1 for f in e.link_faces if abs(f.normal.z) < 0.3)
            if tf >= 1 and sf >= 1:
                edges.append(((e.verts[0].co.x, e.verts[0].co.y), (e.verts[1].co.x, e.verts[1].co.y)))
    bm.free()
    return edges

def pt_to_seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx*dx + dy*dy
    if L2 < 1e-12: return math.hypot(px-ax, py-ay)
    t = max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy) / L2))
    return math.hypot(px - (ax + t*dx), py - (ay + t*dy))

# =========================================================
# PHASE 1: Y7 (540a100) BASELINE
# =========================================================
print("=== Loading Y7 (540a100) ===")
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y7))
y7_bldg = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
y7_parts = []
y7_7scenes = {}
for o in y7_bldg:
    pts = extract_loose_parts(o, need_bvh=False)
    y7_parts.extend(pts)
    for sc in SEVEN_CHANGCHUN:
        if sc in o.name:
            a = world_aabb(o)
            y7_7scenes[sc] = {
                "objs": [o.name], "n_objs": 1, "n_parts": len(pts),
                "n_verts": len(o.data.vertices), "n_faces": len(o.data.polygons),
                "aabb": [round(x,2) for x in a],
                "sx": round(a[1]-a[0],2), "sy": round(a[3]-a[2],2), "sz": round(a[5]-a[4],2),
                "cx": round(0.5*(a[0]+a[1]),2), "cy": round(0.5*(a[2]+a[3]),2),
            }

y7_fp_ha = top_area_ha(bpy.data.objects["YMY_Park_Footprint_Base"])
y7_fp_edges = extract_fp_edges(bpy.data.objects["YMY_Park_Footprint_Base"])
y7_wall_pts, y7_wall_nv = extract_wall_pts(bpy.data.objects["YMY_Outer_Wall"])
print(f"Y7 loaded: {len(y7_bldg)} objs, {len(y7_parts)} parts, fp={y7_fp_ha:.4f} ha")

# =========================================================
# PHASE 2: Y9 (1a30051) AUDIT
# =========================================================
print("=== Loading Y9 (1a30051) ===")
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y9))
y9_all = [o for o in bpy.data.objects if o.type == "MESH"]
y9_bldg = [o for o in y9_all if o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
water_obj = bpy.data.objects["YMY_Water_1780_Network"]
fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
land_obj = bpy.data.objects["YMY_Park_Land"]
wall_obj = bpy.data.objects["YMY_Outer_Wall"]
hills = [o for o in y9_all if o.name.startswith("YMY_Hill_")]

wbvh = make_bvh_world(water_obj)
fbvh = make_bvh_world(fp_obj)

y9_fp_ha = top_area_ha(fp_obj)
y9_water_ha = top_area_ha(water_obj)
y9_land_ha = top_area_ha(land_obj)
y9_fp_edges = extract_fp_edges(fp_obj)
y9_wall_pts, y9_wall_nv = extract_wall_pts(wall_obj)

# Footprint & outer wall diff vs Y7
fp_max_diff = max(min(pt_to_seg_dist(x, y, a[0], a[1], b[0], b[1]) for a, b in y7_fp_edges) for x, y in [e[0] for e in y9_fp_edges])
wall_max_diff = max(min(math.hypot(x-x7, y-y7) for x7, y7 in y7_wall_pts) for x, y in y9_wall_pts)
mw_w = wall_obj.matrix_world
wall_out = sum(1 for v in wall_obj.data.vertices if fbvh.ray_cast(Vector(((mw_w@v.co).x, (mw_w@v.co).y, 2.0)), Vector((0,0,-1)), 5.0)[0] is None)
wall_wat = sum(1 for v in wall_obj.data.vertices if wbvh.ray_cast(Vector(((mw_w@v.co).x, (mw_w@v.co).y, 2.0)), Vector((0,0,-1)), 5.0)[0] is not None)

# Extract Y9 loose parts, strict internal BVH (>0.0mm & >0.1mm), and exact per-part vertical support gaps!
y9_parts = []
internal_gt0 = 0
internal_gt01mm = 0
internal_details = []
gap_buckets = defaultdict(int)
max_gap_m = 0.0
max_gap_part = None
bad_gt1mm = []
no_sup = []
pailou_audit = {}
bridge_pier_audit = {}

y9_7scenes_objs = defaultdict(list)

for o in y9_bldg:
    pts = extract_loose_parts(o, need_bvh=True)
    oa = world_aabb(o)
    for sc in SEVEN_CHANGCHUN:
        if sc in o.name:
            y9_7scenes_objs[sc].append((o, pts, oa))
    # Internal BVH (strict >0.0mm)
    np = len(pts)
    for i in range(np):
        ai, bi = pts[i]["aabb"], pts[i]["bvh"]
        for j in range(i + 1, np):
            aj = pts[j]["aabb"]
            ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
            oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
            oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
            if ox > 0.0 and oy > 0.0 and oz > 0.0:
                hits = bi.overlap(pts[j]["bvh"])
                if hits:
                    internal_gt0 += 1
                    if min(ox, oy, oz) > 0.0001:
                        internal_gt01mm += 1
                    if len(internal_details) < 30:
                        internal_details.append((o.name, i, j, len(hits), round(ox*1000,3), round(oy*1000,3), round(oz*1000,3)))

    # Per-part vertical support gap
    obj_zmin = oa[4]
    p_details = []
    for idx, p in enumerate(pts):
        pa = p["aabb"]; pz0 = pa[4]
        if pz0 <= obj_zmin + 0.001:
            gap_buckets["base_seated"] += 1
            p_details.append((idx, round(pz0,4), round(pa[5],4), "BASE", 0.0, [round(x,3) for x in p["dims"]]))
            continue
        best_sup = None
        for jdx, q in enumerate(pts):
            if jdx == idx: continue
            qa = q["aabb"]
            ox = min(pa[1], qa[1]) - max(pa[0], qa[0])
            oy = min(pa[3], qa[3]) - max(pa[2], qa[2])
            if ox > 0.001 and oy > 0.001:
                if qa[5] <= pz0 + 0.001:
                    if best_sup is None or qa[5] > best_sup:
                        best_sup = qa[5]
                elif qa[4] < pz0 < qa[5]:
                    best_sup = pz0
        if best_sup is None:
            gap_buckets["no_support"] += 1
            no_sup.append((o.name, idx, round(pz0,4), [round(x,3) for x in p["dims"]]))
            p_details.append((idx, round(pz0,4), round(pa[5],4), "NONE", -1.0, [round(x,3) for x in p["dims"]]))
        else:
            gz = max(0.0, pz0 - best_sup)
            if gz > max_gap_m:
                max_gap_m = gz; max_gap_part = (o.name, idx, round(gz*1000, 4))
            if gz <= 0.0006: gap_buckets["contact_<=0.6mm"] += 1
            elif gz <= 0.00105: gap_buckets["contact_0.6to1mm"] += 1
            elif gz <= 0.005: gap_buckets["gap_1to5mm"] += 1; bad_gt1mm.append((o.name, idx, round(gz*1000,3)))
            else: gap_buckets["gap_>5mm"] += 1; bad_gt1mm.append((o.name, idx, round(gz*1000,3)))
            p_details.append((idx, round(pz0,4), round(pa[5],4), round(best_sup,4), round(gz*1000,3), [round(x,3) for x in p["dims"]]))
    if "牌坊" in o.name:
        pailou_audit[o.name] = p_details
    if "桥" in o.name:
        bridge_pier_audit[o.name] = p_details

    for p in pts: p["bvh"] = None
    y9_parts.extend(pts)

# Inter-object BVH clash (strict >0.0mm & >1mm)
non_planes = [o for o in y9_all if o.name not in PURE_PLANES]
o_aabbs = {o.name: world_aabb(o) for o in non_planes}
o_bvhs = {}
def get_obvh(o):
    if o.name not in o_bvhs: o_bvhs[o.name] = make_bvh_world(o)
    return o_bvhs[o.name]

inter_gt0 = []
inter_gt1mm = []
for i in range(len(non_planes)):
    oi = non_planes[i]; ai = o_aabbs[oi.name]
    for j in range(i + 1, len(non_planes)):
        oj = non_planes[j]; aj = o_aabbs[oj.name]
        ox = min(ai[1], aj[1]) - max(ai[0], aj[0])
        oy = min(ai[3], aj[3]) - max(ai[2], aj[2])
        oz = min(ai[5], aj[5]) - max(ai[4], aj[4])
        if ox > 0.0 and oy > 0.0 and oz > 0.0:
            hits = get_obvh(oi).overlap(get_obvh(oj))
            if hits:
                rec = (oi.name, oj.name, len(hits), round(ox*1000,3), round(oy*1000,3), round(oz*1000,3))
                inter_gt0.append(rec)
                if ox > 0.001 and oy > 0.001 and oz > 0.001:
                    inter_gt1mm.append(rec)

# Focus Point 1: 7 Changchun scenes detailed comparison
seven_comp = []
for sc in SEVEN_CHANGCHUN:
    y7s = y7_7scenes.get(sc, {})
    items = y9_7scenes_objs.get(sc, [])
    if items:
        xs0 = [a[0] for _, _, a in items]; xs1 = [a[1] for _, _, a in items]
        ys0 = [a[2] for _, _, a in items]; ys1 = [a[3] for _, _, a in items]
        zs0 = [a[4] for _, _, a in items]; zs1 = [a[5] for _, _, a in items]
        y9_aabb = [round(min(xs0),2), round(max(xs1),2), round(min(ys0),2), round(max(ys1),2), round(min(zs0),2), round(max(zs1),2)]
        y9_sx = round(y9_aabb[1]-y9_aabb[0], 2); y9_sy = round(y9_aabb[3]-y9_aabb[2], 2); y9_sz = round(y9_aabb[5]-y9_aabb[4], 2)
        y9_cx = round(0.5*(y9_aabb[0]+y9_aabb[1]), 2); y9_cy = round(0.5*(y9_aabb[2]+y9_aabb[3]), 2)
    else:
        y9_aabb = []; y9_sx = y9_sy = y9_sz = y9_cx = y9_cy = 0
    seven_comp.append({
        "scene": sc,
        "y7_objs": y7s.get("n_objs", 0), "y9_objs": len(items),
        "y9_obj_names": [o.name for o, _, _ in items],
        "y7_parts": y7s.get("n_parts", 0), "y9_parts": sum(len(pts) for _, pts, _ in items),
        "y7_verts": y7s.get("n_verts", 0), "y9_verts": sum(len(o.data.vertices) for o, _, _ in items),
        "y7_faces": y7s.get("n_faces", 0), "y9_faces": sum(len(o.data.polygons) for o, _, _ in items),
        "y7_dims_xy": [y7s.get("sx",0), y7s.get("sy",0)], "y9_dims_xy": [y9_sx, y9_sy],
        "y7_center": [y7s.get("cx",0), y7s.get("cy",0)], "y9_center": [y9_cx, y9_cy],
        "center_shift_m": round(math.hypot(y9_cx - y7s.get("cx",0), y9_cy - y7s.get("cy",0)), 2),
    })

# Focus Points 3 & 4: Y7 vs Y9 per-part matching (shrinkage AND stretching!)
grid_y7 = defaultdict(list)
for idx, p in enumerate(y7_parts):
    grid_y7[(int(math.floor(p["center"][0]/10.0)), int(math.floor(p["center"][1]/10.0)))].append((idx, p))

matched_y7 = set()
match_rows = []
shrink_gt1 = shrink_gt5 = shrink_gt10 = 0
stretch_gt1 = stretch_gt5 = stretch_gt10 = 0
shrink_by_obj = defaultdict(int)
stretch_by_obj = defaultdict(int)
shrink_samples_by_obj = {}
stretch_samples_by_obj = {}

for p9 in y9_parts:
    cx, cy, cz = p9["center"]
    gx, gy = int(math.floor(cx/10.0)), int(math.floor(cy/10.0))
    best = None; best_score = 1e9
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for idx7, p7 in grid_y7.get((gx+dx, gy+dy), ()):
                if idx7 in matched_y7: continue
                dxy = math.hypot(cx-p7["center"][0], cy-p7["center"][1])
                dz = abs(cz-p7["center"][2])
                if dxy > 3.0 or dz > 3.0: continue
                vf_pen = 0.0 if (p9["v"]==p7["v"] and p9["f"]==p7["f"]) else 2.0
                sc = dxy + dz + vf_pen
                if sc < best_score:
                    best_score = sc; best = (idx7, p7, dxy, dz)
    if best is not None:
        idx7, p7, dxy, dz = best
        matched_y7.add(idx7)
        sx7, sy7, sz7 = p7["dims"]; sx9, sy9, sz9 = p9["dims"]
        rsx = (sx9-sx7)/sx7 if sx7>1e-4 else 0.0
        rsy = (sy9-sy7)/sy7 if sy7>1e-4 else 0.0
        rsz = (sz9-sz7)/sz7 if sz7>1e-4 else 0.0
        min_r = min(rsx, rsy, rsz); max_r = max(rsx, rsy, rsz)
        if min_r < -0.01:
            shrink_gt1 += 1; shrink_by_obj[p9["obj"]] += 1
            if p9["obj"] not in shrink_samples_by_obj:
                shrink_samples_by_obj[p9["obj"]] = (p7["obj"], [round(x,3) for x in p7["dims"]], [round(x,3) for x in p9["dims"]], [round(rsx*100,2), round(rsy*100,2), round(rsz*100,2)], round(dxy,3))
        if min_r < -0.05: shrink_gt5 += 1
        if min_r < -0.10: shrink_gt10 += 1
        if max_r > 0.01:
            stretch_gt1 += 1; stretch_by_obj[p9["obj"]] += 1
            if p9["obj"] not in stretch_samples_by_obj:
                stretch_samples_by_obj[p9["obj"]] = (p7["obj"], [round(x,3) for x in p7["dims"]], [round(x,3) for x in p9["dims"]], [round(rsx*100,2), round(rsy*100,2), round(rsz*100,2)], round(dxy,3))
        if max_r > 0.05: stretch_gt5 += 1
        if max_r > 0.10: stretch_gt10 += 1
        match_rows.append([p9["obj"], p7["obj"], p9["v"], p7["v"], round(dxy,4), round(dz,4), round(rsx*100,2), round(rsy*100,2), round(rsz*100,2)])

# Water grazing (0.5m fine) & 16 bridges check
fine_grazing_nonwl = []
bridge_water_stats = []
for o in y9_bldg:
    mw = o.matrix_world
    verts = [mw @ v.co for v in o.data.vertices]
    vh = sum(1 for co in verts if wbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0,0,-1)), 5.0)[0] is not None)
    if "桥" in o.name:
        pct = vh / max(1, len(verts)) * 100.0
        bridge_water_stats.append((o.name, vh, len(verts), round(pct, 1), 10.0 < pct < 95.0))
        continue
    if o.name in EXACT_WL_Y9:
        continue
    eh = 0
    for e in o.data.edges:
        p0, p1 = verts[e.vertices[0]], verts[e.vertices[1]]
        L = (p1 - p0).length
        if L < 0.5: continue
        steps = min(400, max(2, int(math.ceil(L / 0.5))))
        for k in range(1, steps):
            pm = p0.lerp(p1, k / float(steps))
            if wbvh.ray_cast(Vector((pm.x, pm.y, 2.0)), Vector((0,0,-1)), 5.0)[0] is not None:
                eh += 1; break
    if vh > 0 or eh > 0:
        fine_grazing_nonwl.append((o.name, vh, eh))

# 9-island connectivity at 4m, 2m, 1m
seeds = [
    ("九洲清晏", -574.0, -238.0), ("镂月开云", -428.0, -120.0), ("天然图画", -432.0, -16.0),
    ("碧桐书院", -488.0,  128.0), ("慈云普护", -574.0,   75.0), ("上下天光", -652.0,  52.0),
    ("杏花春馆", -762.0,  -42.0), ("坦坦荡荡", -758.0, -104.0), ("茹古涵今", -739.0, -206.0),
]
islands = {}
for step in (4.0, 2.0, 1.0):
    x0, x1, y0, y1 = -900.0, -320.0, -330.0, 260.0
    nx, ny = int((x1-x0)/step)+1, int((y1-y0)/step)+1
    land = [[wbvh.ray_cast(Vector((x0+ix*step, y0+iy*step, 2.0)), Vector((0,0,-1)), 5.0)[0] is None for iy in range(ny)] for ix in range(nx)]
    comp = [[-1]*ny for _ in range(nx)]
    cid = 0
    for ix in range(nx):
        for iy in range(ny):
            if land[ix][iy] and comp[ix][iy] == -1:
                q = deque([(ix, iy)]); comp[ix][iy] = cid
                while q:
                    cx, cy = q.popleft()
                    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        nx2, ny2 = cx+dx, cy+dy
                        if 0<=nx2<nx and 0<=ny2<ny and land[nx2][ny2] and comp[nx2][ny2]==-1:
                            comp[nx2][ny2] = cid; q.append((nx2, ny2))
                cid += 1
    seen = defaultdict(list)
    for sn, sx, sy in seeds:
        seen[comp[int(round((sx-x0)/step))][int(round((sy-y0)/step))]].append(sn)
    islands[f"{step}m"] = {"n_independent": len(seen), "groups": list(seen.values())}

# Also export all Y9 building+hill XY AABBs for Focus Point 2 (checking excluded lakes conflict!)
bldg_hill_aabbs = []
for o in y9_bldg + hills:
    a = world_aabb(o)
    bldg_hill_aabbs.append({"name": o.name, "aabb": [round(x,2) for x in a]})
(OUT_DIR / "y9_bldg_hill_aabbs.json").write_text(json.dumps(bldg_hill_aabbs, ensure_ascii=False), encoding="utf-8")

# Write CSVs
with (OUT_DIR / "audit_y9_7changchun.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["scene", "y7_objs", "y9_objs", "y7_parts", "y9_parts", "y7_verts", "y9_verts", "y7_sx", "y7_sy", "y9_sx", "y9_sy", "center_shift_m"])
    for r in seven_comp:
        w.writerow([r["scene"], r["y7_objs"], r["y9_objs"], r["y7_parts"], r["y9_parts"], r["y7_verts"], r["y9_verts"], r["y7_dims_xy"][0], r["y7_dims_xy"][1], r["y9_dims_xy"][0], r["y9_dims_xy"][1], r["center_shift_m"]])

with (OUT_DIR / "audit_y9_y7_vs_y9_parts.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["y9_obj", "y7_obj", "y9_v", "y7_v", "dxy_m", "dz_m", "dsx_pct", "dsy_pct", "dsz_pct"])
    w.writerows(match_rows)

with (OUT_DIR / "audit_y9_bridges.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["bridge", "water_verts", "total_verts", "water_pct", "pass_10_95"])
    w.writerows(bridge_water_stats)

summary = {
    "counts": {
        "y9_all_mesh": len(y9_all), "y9_bldg_objs": len(y9_bldg), "y9_loose_parts": len(y9_parts),
        "fp_ha": round(y9_fp_ha,4), "y7_fp_ha": round(y7_fp_ha,4), "fp_delta_ha": round(y9_fp_ha-y7_fp_ha,4),
        "fp_max_diff_m": round(fp_max_diff,4), "wall_max_diff_m": round(wall_max_diff,4),
        "wall_out_of_park": wall_out, "wall_on_water": wall_wat, "wall_nverts": y9_wall_nv,
        "water_ha": round(y9_water_ha,4), "land_ha": round(y9_land_ha,4),
    },
    "focus1_7changchun": seven_comp,
    "focus3_4_contacts_shrink_stretch": {
        "inter_gt0mm": len(inter_gt0), "inter_gt1mm": len(inter_gt1mm), "inter_list": inter_gt0[:20],
        "internal_gt0mm": internal_gt0, "internal_gt01mm": internal_gt01mm, "internal_list": internal_details[:20],
        "part_gap_buckets": dict(gap_buckets), "max_gap_mm": round(max_gap_m*1000, 4), "max_gap_part": max_gap_part,
        "bad_gt1mm": bad_gt1mm[:20], "no_support": no_sup[:20],
        "y7_matched": len(match_rows),
        "shrink_gt1pct": shrink_gt1, "shrink_gt5pct": shrink_gt5, "shrink_gt10pct": shrink_gt10,
        "stretch_gt1pct": stretch_gt1, "stretch_gt5pct": stretch_gt5, "stretch_gt10pct": stretch_gt10,
        "shrink_obj_count": len(shrink_by_obj),
        "top_shrink_objs": sorted(shrink_by_obj.items(), key=lambda x: -x[1])[:25],
        "shrink_samples": {k: shrink_samples_by_obj[k] for k, _ in sorted(shrink_by_obj.items(), key=lambda x: -x[1])[:15]},
        "stretch_obj_count": len(stretch_by_obj),
        "top_stretch_objs": sorted(stretch_by_obj.items(), key=lambda x: -x[1])[:20],
        "stretch_samples": {k: stretch_samples_by_obj[k] for k, _ in sorted(stretch_by_obj.items(), key=lambda x: -x[1])[:10]},
        "pailou_audit_counts": {k: {"n_parts": len(v), "max_gap_mm": max(x[4] for x in v), "any_none": any(x[3]=="NONE" for x in v)} for k, v in pailou_audit.items()},
        "bridge_pier_max_gap_mm": {k: max(x[4] for x in v) for k, v in bridge_pier_audit.items()},
    },
    "water_grazing_nonwl_0.5m": fine_grazing_nonwl,
    "bridges_pass": sum(1 for r in bridge_water_stats if r[4]),
    "bridges_failed": [r for r in bridge_water_stats if not r[4]],
    "islands": islands,
}
(OUT_DIR / "audit_y9_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Y9_AUDIT_DONE_OK")
