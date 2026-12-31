"""Independent READ-ONLY Blender audit for Yuanmingyuan Y10 (30507ec) vs Y7 (540a100).
Author: 大黄 (independent review). Never saves or modifies any .blend file.
"""
import csv, json, math
from collections import defaultdict, deque
from pathlib import Path

import bmesh, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_Y10 = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
ENTRY_Y10 = ROOT_Y10 / "blender" / "圆明三园_结构校核.blend"
ENTRY_Y7 = Path("/tmp/ymy_y7_540a100/blender/圆明三园_结构校核.blend")
OUT_DIR = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y10")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TERRAIN_PREFIXES = ("YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment")
PURE_PLANES = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}
SEVEN_CC = ["如园", "玉玲珑馆", "思永斋", "茜园", "泽兰堂", "映清斋", "鉴园"]

def make_bvh_world(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    b = BVHTree.FromBMesh(bm); bm.free(); return b

def world_aabb(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))

def extract_loose_parts(obj, need_bvh=False):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table()
    visited = set(); parts = []
    for v in bm.verts:
        if v.index in visited: continue
        comp = set(); q = deque([v]); visited.add(v.index)
        while q:
            cur = q.popleft(); comp.add(cur.index)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited: visited.add(nb.index); q.append(nb)
        xs = [bm.verts[i].co.x for i in comp]; ys = [bm.verts[i].co.y for i in comp]; zs = [bm.verts[i].co.z for i in comp]
        aabb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        f_count = 0; bvh = None
        if need_bvh:
            sub = bmesh.new(); vmap = {vi: sub.verts.new(bm.verts[vi].co) for vi in comp}
            for f in bm.faces:
                if all(fv.index in comp for fv in f.verts):
                    f_count += 1
                    try: sub.faces.new([vmap[fv.index] for fv in f.verts])
                    except ValueError: pass
            bvh = BVHTree.FromBMesh(sub); sub.free()
        else:
            for f in bm.faces:
                if all(fv.index in comp for fv in f.verts): f_count += 1
        parts.append({
            "obj": obj.name, "v": len(comp), "f": f_count, "aabb": aabb,
            "center": (0.5*(aabb[0]+aabb[1]), 0.5*(aabb[2]+aabb[3]), 0.5*(aabb[4]+aabb[5])),
            "dims": (aabb[1]-aabb[0], aabb[3]-aabb[2], aabb[5]-aabb[4]), "bvh": bvh,
        })
    bm.free()
    return parts

def top_area_ha(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    a = sum(f.calc_area() for f in bm.faces if f.normal.z > 0.5)
    bm.free()
    return a / 1e4

def part_repeat_rate(parts):
    if not parts: return 0.0, 0
    sigs = set((p["v"], p["f"], tuple(sorted(round(x, 1) for x in p["dims"]))) for p in parts)
    return round((len(parts) - len(sigs)) / len(parts) * 100.0, 2), len(sigs)

# PHASE 1: Y7
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y7))
y7_bldg = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
y7_parts = []
for o in y7_bldg:
    y7_parts.extend(extract_loose_parts(o, need_bvh=False))

# PHASE 2: Y10
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y10))
y10_all = [o for o in bpy.data.objects if o.type == "MESH"]
y10_bldg = [o for o in y10_all if o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
water_obj = bpy.data.objects["YMY_Water_1780_Network"]
fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
land_obj = bpy.data.objects["YMY_Park_Land"]
wbvh = make_bvh_world(water_obj)

y10_fp_ha = top_area_ha(fp_obj)
y10_water_ha = top_area_ha(water_obj)
y10_land_ha = top_area_ha(land_obj)

# Xieqiqu alignment check against OSM
osm = json.loads((ROOT_Y10 / "references" / "ymy_osm_registered.json").read_text(encoding="utf-8"))
lms = osm["landmarks"]
xqq_lm = lms["谐奇趣"] if isinstance(lms, dict) else next(x for x in lms if x["name"] == "谐奇趣")
xqq_obj = bpy.data.objects["YMY_西洋楼_谐奇趣"]
xa = world_aabb(xqq_obj)
xqq_err = math.hypot(0.5*(xa[0]+xa[1]) - (xqq_lm["x"] if isinstance(xqq_lm, dict) else xqq_lm[0]),
                     0.5*(xa[2]+xa[3]) - (xqq_lm["y"] if isinstance(xqq_lm, dict) else xqq_lm[1]))

# Loose parts, strict BVH (>0.0mm), support gaps, and Changchun 7 scenes inventory
y10_parts = []
y10_bldg_only_parts = []
cc7_parts = []
cc7_inventory = defaultdict(list)
internal_gt0 = 0
max_gap_m = 0.0
bad_gt1mm = []
no_sup = []

for o in y10_bldg:
    pts = extract_loose_parts(o, need_bvh=True)
    oa = world_aabb(o)
    for sc in SEVEN_CC:
        if f"YMY_{sc}_" in o.name:
            cc7_parts.extend(pts)
            cc7_inventory[sc].append({
                "name": o.name, "parts": len(pts), "verts": len(o.data.vertices),
                "dims": [round(oa[1]-oa[0],2), round(oa[3]-oa[2],2), round(oa[5]-oa[4],2)],
                "center": [round(0.5*(oa[0]+oa[1]),2), round(0.5*(oa[2]+oa[3]),2)],
            })
    # Internal BVH (>0.0mm)
    np = len(pts)
    for i in range(np):
        ai, bi = pts[i]["aabb"], pts[i]["bvh"]
        for j in range(i+1, np):
            aj = pts[j]["aabb"]
            if min(ai[1],aj[1]) > max(ai[0],aj[0]) and min(ai[3],aj[3]) > max(ai[2],aj[2]) and min(ai[5],aj[5]) > max(ai[4],aj[4]):
                if bi.overlap(pts[j]["bvh"]): internal_gt0 += 1
    # Support gaps
    obj_zmin = oa[4]
    for idx, p in enumerate(pts):
        pa = p["aabb"]; pz0 = pa[4]
        if pz0 <= obj_zmin + 0.001: continue
        best_sup = None
        for jdx, q in enumerate(pts):
            if jdx == idx: continue
            qa = q["aabb"]
            if min(pa[1],qa[1]) - max(pa[0],qa[0]) > 0.001 and min(pa[3],qa[3]) - max(pa[2],qa[2]) > 0.001:
                if qa[5] <= pz0 + 0.001:
                    if best_sup is None or qa[5] > best_sup: best_sup = qa[5]
                elif qa[4] < pz0 < qa[5]:
                    best_sup = pz0
        if best_sup is None: no_sup.append((o.name, idx))
        else:
            gz = max(0.0, pz0 - best_sup)
            if gz > max_gap_m: max_gap_m = gz
            if gz > 0.00105: bad_gt1mm.append((o.name, idx, round(gz*1000,3)))
    for p in pts: p["bvh"] = None
    y10_parts.extend(pts)
    if "桥" not in o.name:
        y10_bldg_only_parts.extend(pts)

# Inter-object BVH (>0.0mm)
non_planes = [o for o in y10_all if o.name not in PURE_PLANES]
o_aabbs = {o.name: world_aabb(o) for o in non_planes}
o_bvhs = {}
def get_obvh(o):
    if o.name not in o_bvhs: o_bvhs[o.name] = make_bvh_world(o)
    return o_bvhs[o.name]
inter_gt0 = 0
for i in range(len(non_planes)):
    oi = non_planes[i]; ai = o_aabbs[oi.name]
    for j in range(i+1, len(non_planes)):
        oj = non_planes[j]; aj = o_aabbs[oj.name]
        if min(ai[1],aj[1]) > max(ai[0],aj[0]) and min(ai[3],aj[3]) > max(ai[2],aj[2]) and min(ai[5],aj[5]) > max(ai[4],aj[4]):
            if get_obvh(oi).overlap(get_obvh(oj)): inter_gt0 += 1

# Y7 -> Y10 per-part matching & coverage against references/ymy_diff_reasons.json
grid_y7 = defaultdict(list)
for idx, p in enumerate(y7_parts):
    grid_y7[(int(math.floor(p["center"][0]/10.0)), int(math.floor(p["center"][1]/10.0)))].append((idx, p))

matched_y7 = set()
grown_gt1 = shrunk_gt1 = 0
grown_by_obj = defaultdict(int); shrunk_by_obj = defaultdict(int)
grown_samples = {}; shrunk_samples = {}
match_rows = []
for p10 in y10_parts:
    cx, cy, cz = p10["center"]
    gx, gy = int(math.floor(cx/10.0)), int(math.floor(cy/10.0))
    best = None; best_sc = 1e9
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for idx7, p7 in grid_y7.get((gx+dx, gy+dy), ()):
                if idx7 in matched_y7: continue
                dxy = math.hypot(cx-p7["center"][0], cy-p7["center"][1])
                dz = abs(cz-p7["center"][2])
                if dxy > 3.0 or dz > 3.0: continue
                sc = dxy + dz + (0.0 if (p10["v"]==p7["v"] and p10["f"]==p7["f"]) else 2.0)
                if sc < best_sc: best_sc = sc; best = (idx7, p7, dxy, dz)
    if best is not None:
        idx7, p7, dxy, dz = best; matched_y7.add(idx7)
        sx7, sy7, sz7 = p7["dims"]; sx10, sy10, sz10 = p10["dims"]
        rsx = (sx10-sx7)/sx7 if sx7>1e-4 else 0.0
        rsy = (sy10-sy7)/sy7 if sy7>1e-4 else 0.0
        rsz = (sz10-sz7)/sz7 if sz7>1e-4 else 0.0
        if max(rsx, rsy, rsz) > 0.01:
            grown_gt1 += 1; grown_by_obj[p10["obj"]] += 1
            if p10["obj"] not in grown_samples:
                grown_samples[p10["obj"]] = (p7["obj"], [round(x,3) for x in p7["dims"]], [round(x,3) for x in p10["dims"]], [round(rsx*100,2), round(rsy*100,2), round(rsz*100,2)])
        if min(rsx, rsy, rsz) < -0.01:
            shrunk_gt1 += 1; shrunk_by_obj[p10["obj"]] += 1
            if p10["obj"] not in shrunk_samples:
                shrunk_samples[p10["obj"]] = (p7["obj"], [round(x,3) for x in p7["dims"]], [round(x,3) for x in p10["dims"]], [round(rsx*100,2), round(rsy*100,2), round(rsz*100,2)])
        match_rows.append([p10["obj"], p7["obj"], p10["v"], p7["v"], round(dxy,4), round(dz,4), round(rsx*100,2), round(rsy*100,2), round(rsz*100,2)])

reasons_json = json.loads((ROOT_Y10 / "references" / "ymy_diff_reasons.json").read_text(encoding="utf-8"))
changed_y7_objs = set(grown_by_obj.keys()) | set(shrunk_by_obj.keys())
missing_in_reasons = sorted(changed_y7_objs - set(reasons_json.keys()))
extra_in_reasons = sorted(set(reasons_json.keys()) - changed_y7_objs)

# 9-island connectivity (4m)
seeds = [
    ("九洲清晏", -574.0, -238.0), ("镂月开云", -428.0, -120.0), ("天然图画", -432.0, -16.0),
    ("碧桐书院", -488.0,  128.0), ("慈云普护", -574.0,   75.0), ("上下天光", -652.0,  52.0),
    ("杏花春馆", -762.0,  -42.0), ("坦坦荡荡", -758.0, -104.0), ("茹古涵今", -739.0, -206.0),
]
step = 4.0; x0, x1, y0, y1 = -900.0, -320.0, -330.0, 260.0
nx, ny = int((x1-x0)/step)+1, int((y1-y0)/step)+1
land = [[wbvh.ray_cast(Vector((x0+ix*step, y0+iy*step, 2.0)), Vector((0,0,-1)), 5.0)[0] is None for iy in range(ny)] for ix in range(nx)]
comp = [[-1]*ny for _ in range(nx)]; cid = 0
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

rep_all_254, uniq_254 = part_repeat_rate(y10_parts)
rep_bldg_238, uniq_238 = part_repeat_rate(y10_bldg_only_parts)
rep_cc7, uniq_cc7 = part_repeat_rate(cc7_parts)

with (OUT_DIR / "audit_y10_y7_vs_y10_parts.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["y10_obj", "y7_obj", "y10_v", "y7_v", "dxy_m", "dz_m", "dsx_pct", "dsy_pct", "dsz_pct"])
    w.writerows(match_rows)

with (OUT_DIR / "audit_y10_cc7_inventory.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["scene", "obj_name", "parts", "verts", "sx", "sy", "sz", "cx", "cy"])
    for sc in SEVEN_CC:
        for it in cc7_inventory[sc]:
            w.writerow([sc, it["name"], it["parts"], it["verts"], it["dims"][0], it["dims"][1], it["dims"][2], it["center"][0], it["center"][1]])

summary = {
    "counts": {
        "y10_all_mesh": len(y10_all), "y10_bldg_objs": len(y10_bldg), "y10_loose_parts": len(y10_parts),
        "fp_ha": round(y10_fp_ha,4), "water_ha": round(y10_water_ha,4), "land_ha": round(y10_land_ha,4),
        "xieqiqu_err_m": round(xqq_err, 4),
        "inter_gt0mm": inter_gt0, "internal_gt0mm": internal_gt0,
        "max_gap_mm": round(max_gap_m*1000, 4), "bad_gt1mm": len(bad_gt1mm), "no_support": len(no_sup),
        "islands_4m": len(seen), "island_groups": list(seen.values()),
    },
    "repetition": {
        "all_254_objs_parts": len(y10_parts), "all_254_rep_pct": rep_all_254, "all_254_uniq": uniq_254,
        "bldg_238_objs_parts": len(y10_bldg_only_parts), "bldg_238_rep_pct": rep_bldg_238, "bldg_238_uniq": uniq_238,
        "cc7_44_objs_parts": len(cc7_parts), "cc7_rep_pct": rep_cc7, "cc7_uniq": uniq_cc7,
    },
    "y7_vs_y10_diff": {
        "matched": len(match_rows), "grown_gt1pct": grown_gt1, "shrunk_gt1pct": shrunk_gt1,
        "changed_objs_count": len(changed_y7_objs),
        "reasons_json_count": len(reasons_json),
        "missing_in_reasons": missing_in_reasons,
        "extra_in_reasons_count": len(extra_in_reasons),
        "top_grown_objs": sorted(grown_by_obj.items(), key=lambda x: -x[1])[:15],
        "grown_samples": {k: grown_samples[k] for k, _ in sorted(grown_by_obj.items(), key=lambda x: -x[1])[:10]},
        "top_shrunk_objs": sorted(shrunk_by_obj.items(), key=lambda x: -x[1])[:12],
    },
    "cc7_counts": {sc: {"objs": len(cc7_inventory[sc]), "parts": sum(x["parts"] for x in cc7_inventory[sc]), "names": [x["name"] for x in cc7_inventory[sc]]} for sc in SEVEN_CC},
}
(OUT_DIR / "audit_y10_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Y10_AUDIT_DONE_OK")
