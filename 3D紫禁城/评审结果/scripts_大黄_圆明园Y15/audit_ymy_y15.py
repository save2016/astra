"""Independent READ-ONLY Blender audit for Yuanmingyuan Y15 (6ce8684) vs Y14 (0e921c0) & Y7 (540a100).
Author: 大黄 (independent review). Never saves or modifies any .blend file.
"""
import csv, json, math
from collections import Counter, defaultdict, deque
from pathlib import Path

import bmesh, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
ENTRY_Y15 = ROOT / "blender" / "圆明三园_结构校核.blend"
ENTRY_Y14 = Path("/tmp/ymy_y14_0e921c0/blender/圆明三园_结构校核.blend")
ENTRY_Y7  = Path("/tmp/ymy_y7_540a100/blender/圆明三园_结构校核.blend")
OUT_DIR = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y15")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TERRAIN_PREFIXES = ("YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment")
PURE_PLANES = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}
FH_PREFIX = tuple(f"YMY_{s}_" for s in ("方壶胜境", "蓬岛瑶台", "涵虚朗鉴", "接秀山房", "别有洞天", "夹镜鸣琴", "平湖秋月", "廓然大公", "澡身浴德", "四宜书屋", "曲院风荷"))
JZ_PREFIX = tuple(f"YMY_{s}_" for s in ("九洲清晏", "镂月开云", "天然图画", "碧桐书院", "慈云普护", "上下天光", "杏花春馆", "坦坦荡荡", "茹古涵今"))
XY_KEYS = ("谐奇趣", "海晏堂", "远瀛观", "方外观", "大水法", "观水法", "黄花阵", "养雀笼", "线法山", "万花阵", "蓄水楼", "线法画")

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
    bm.free(); return a / 1e4

def part_sig(p):
    return (p["v"], p["f"], tuple(sorted(round(x, 1) for x in p["dims"])))

def rep_metrics(parts):
    if not parts: return {"parts": 0, "uniq": 0, "excess_pct": 0.0, "non_singleton_pct": 0.0}
    c = Counter(part_sig(p) for p in parts)
    n = len(parts); u = len(c); ns = sum(v for v in c.values() if v > 1)
    return {"parts": n, "uniq": u, "excess_pct": round((n-u)/n*100, 2), "non_singleton_pct": round(ns/n*100, 2)}

def match_spatial_1to1(y7_parts, cur_parts, max_d=3.0):
    grid = defaultdict(list)
    for idx, p in enumerate(y7_parts):
        grid[(int(math.floor(p["center"][0]/10.0)), int(math.floor(p["center"][1]/10.0)))].append((idx, p))
    used = set(); changed_objs = set()
    for pc in cur_parts:
        cx, cy, cz = pc["center"]
        gx, gy = int(math.floor(cx/10.0)), int(math.floor(cy/10.0))
        best = None; best_sc = 1e9
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for idx7, p7 in grid.get((gx+dx, gy+dy), ()):
                    if idx7 in used: continue
                    dxy = math.hypot(cx-p7["center"][0], cy-p7["center"][1])
                    dz = abs(cz-p7["center"][2])
                    if dxy > max_d or dz > max_d: continue
                    sc = dxy + dz + (0.0 if (pc["v"]==p7["v"] and pc["f"]==p7["f"]) else 2.0)
                    if sc < best_sc: best_sc = sc; best = (idx7, p7)
        if best is not None:
            idx7, p7 = best; used.add(idx7)
            rs = [(pc["dims"][k]-p7["dims"][k])/p7["dims"][k] if p7["dims"][k]>1e-4 else 0.0 for k in range(3)]
            if min(rs) < -0.01 or max(rs) > 0.01: changed_objs.add(pc["obj"])
    return changed_objs

def match_by_name(y7_by_obj, cur_by_obj, max_d=2.5):
    changed_objs = set()
    for oname, pl in cur_by_obj.items():
        bpl = y7_by_obj.get(oname)
        if not bpl: continue
        for pc in pl:
            best = None; best_d = 1e9
            for pb in bpl:
                dxy = math.hypot(pc["center"][0]-pb["center"][0], pc["center"][1]-pb["center"][1])
                dz = abs(pc["center"][2]-pb["center"][2])
                if dxy <= max_d and dz <= max_d and (dxy+dz) < best_d:
                    best_d = dxy + dz; best = pb
            if best is not None:
                rs = [(pc["dims"][k]-best["dims"][k])/best["dims"][k] if best["dims"][k]>1e-4 else 0.0 for k in range(3)]
                if min(rs) < -0.01 or max(rs) > 0.01: changed_objs.add(oname)
    return changed_objs

# PHASE 1: Y7
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y7))
y7_parts = []; y7_by_obj = defaultdict(list)
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES):
        pts = extract_loose_parts(o, need_bvh=False)
        y7_parts.extend(pts); y7_by_obj[o.name] = pts

# PHASE 2: Y14 (also find exact parts with gap > 0.55 mm!)
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y14))
y14_by_obj = {}; y14_all_parts = []; y14_big_gaps = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES):
        pts = extract_loose_parts(o, need_bvh=False)
        y14_by_obj[o.name] = pts; y14_all_parts.extend(pts)
        oa = world_aabb(o); obj_zmin = oa[4]
        for idx, p in enumerate(pts):
            pa = p["aabb"]; pz0 = pa[4]
            if pz0 <= obj_zmin + 0.001: continue
            best_sup = None
            for jdx, q in enumerate(pts):
                if jdx == idx: continue
                qa = q["aabb"]
                if min(pa[1],qa[1])-max(pa[0],qa[0]) > 0.001 and min(pa[3],qa[3])-max(pa[2],qa[2]) > 0.001:
                    if qa[5] <= pz0 + 0.001:
                        if best_sup is None or qa[5] > best_sup: best_sup = qa[5]
                    elif qa[4] < pz0 < qa[5]: best_sup = pz0
            if best_sup is not None:
                gz = (pz0 - best_sup) * 1000.0
                if gz > 0.55:
                    y14_big_gaps.append({"obj": o.name, "part": idx, "gap_mm": round(gz, 4), "z0": round(pz0, 4)})
y14_sig_counts = Counter(part_sig(p) for p in y14_all_parts)

# PHASE 3: Y15
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y15))
y15_all = [o for o in bpy.data.objects if o.type == "MESH"]
y15_bldg = [o for o in y15_all if o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
water_obj = bpy.data.objects["YMY_Water_1780_Network"]
fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
land_obj = bpy.data.objects["YMY_Park_Land"]
wbvh = make_bvh_world(water_obj)

y15_parts = []; y15_bldg_only = []; y15_by_obj = {}
part_deltas = []; hhz_neighborhood = []
parts_by_scene = defaultdict(list)
pav_col_verts = Counter()
internal_gt0 = 0; max_gap_m = 0.0; bad_gt05mm = 0; bad_gt1mm = 0; no_sup = 0
max_gap_info = None

for o in y15_bldg:
    pts = extract_loose_parts(o, need_bvh=True)
    oa = world_aabb(o)
    y14_pts = y14_by_obj.get(o.name, [])
    dp = len(pts) - len(y14_pts)
    if dp != 0:
        part_deltas.append({"obj": o.name, "y14": len(y14_pts), "y15": len(pts), "delta": dp})
    if any(k in o.name for k in ("黄花阵", "谐奇趣", "养雀笼", "方外观")):
        hhz_neighborhood.append({
            "name": o.name, "x0": round(oa[0],2), "x1": round(oa[1],2), "y0": round(oa[2],2), "y1": round(oa[3],2),
            "cx": round(0.5*(oa[0]+oa[1]),2), "cy": round(0.5*(oa[2]+oa[3]),2),
            "sx": round(oa[1]-oa[0],2), "sy": round(oa[3]-oa[2],2), "sz": round(oa[5]-oa[4],2), "parts": len(pts)
        })
    if any(k in o.name for k in XY_KEYS): parts_by_scene["西洋楼全组"].extend(pts)
    if o.name.startswith(FH_PREFIX): parts_by_scene["福海环湖"].extend(pts)
    if o.name.startswith(JZ_PREFIX): parts_by_scene["后湖九洲"].extend(pts)
    if "正觉寺" in o.name: parts_by_scene["正觉寺"].extend(pts)
    if any(k in o.name for k in ("大宫门", "正大光明", "出入贤良", "勤政亲贤", "朝房")): parts_by_scene["前朝"].extend(pts)
    if any(k in o.name for k in ("长春仙馆", "万方安和", "藻园", "山高水长", "鸿慈永祜")): parts_by_scene["西南诸景"].extend(pts)
    if "亭" in o.name:
        for p in pts:
            if p["dims"][2] > 1.5 and max(p["dims"][0], p["dims"][1]) < 0.6:
                pav_col_verts[(p["v"], p["f"])] += 1
    np = len(pts)
    for i in range(np):
        ai, bi = pts[i]["aabb"], pts[i]["bvh"]
        for j in range(i+1, np):
            aj = pts[j]["aabb"]
            if min(ai[1],aj[1])>max(ai[0],aj[0]) and min(ai[3],aj[3])>max(ai[2],aj[2]) and min(ai[5],aj[5])>max(ai[4],aj[4]):
                if bi.overlap(pts[j]["bvh"]): internal_gt0 += 1
    obj_zmin = oa[4]
    for idx, p in enumerate(pts):
        pa = p["aabb"]; pz0 = pa[4]
        if pz0 <= obj_zmin + 0.001: continue
        best_sup = None
        for jdx, q in enumerate(pts):
            if jdx == idx: continue
            qa = q["aabb"]
            if min(pa[1],qa[1])-max(pa[0],qa[0]) > 0.001 and min(pa[3],qa[3])-max(pa[2],qa[2]) > 0.001:
                if qa[5] <= pz0 + 0.001:
                    if best_sup is None or qa[5] > best_sup: best_sup = qa[5]
                elif qa[4] < pz0 < qa[5]: best_sup = pz0
        if best_sup is None: no_sup += 1
        else:
            gz = max(0.0, pz0 - best_sup)
            if gz > max_gap_m:
                max_gap_m = gz; max_gap_info = {"obj": o.name, "part": idx, "gap_mm": round(gz*1000, 4)}
            if gz > 0.0005: bad_gt05mm += 1
            if gz > 0.00105: bad_gt1mm += 1
    for p in pts: p["bvh"] = None
    y15_parts.extend(pts); y15_by_obj[o.name] = pts
    if "桥" not in o.name: y15_bldg_only.extend(pts)

# Quantitatively decompose Y14->Y15 signature & non-singleton shift (Focus Point 3)
y15_sig_counts = Counter(part_sig(p) for p in y15_parts)
brand_new_sigs = {s: c for s, c in y15_sig_counts.items() if s not in y14_sig_counts}
new_singletons = sum(1 for c in brand_new_sigs.values() if c == 1)
new_pairs_sigs = sum(1 for c in brand_new_sigs.values() if c >= 2)
new_pairs_parts = sum(c for c in brand_new_sigs.values() if c >= 2)
removed_sigs = len(set(y14_sig_counts.keys()) - set(y15_sig_counts.keys()))

# Inter-object BVH (>0.0mm)
non_planes = [o for o in y15_all if o.name not in PURE_PLANES]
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
        if min(ai[1],aj[1])>max(ai[0],aj[0]) and min(ai[3],aj[3])>max(ai[2],aj[2]) and min(ai[5],aj[5])>max(ai[4],aj[4]):
            if get_obvh(oi).overlap(get_obvh(oj)): inter_gt0 += 1

# Dual diff matching vs Y7
objs_pos = match_spatial_1to1(y7_parts, y15_parts, 3.0)
objs_nam = match_by_name(y7_by_obj, y15_by_obj, 2.5)
union_objs = objs_pos | objs_nam
cfg = json.loads((ROOT / "references" / "ymy_diff_reasons.json").read_text(encoding="utf-8"))
obj_to_cause = {oname: c["id"] for c in cfg.get("causes", []) for oname in c.get("objects", [])}
missing_union = sorted(union_objs - set(obj_to_cause.keys()))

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

part_deltas.sort(key=lambda x: -x["delta"])
with (OUT_DIR / "audit_y15_part_deltas.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["obj", "y14_parts", "y15_parts", "delta"])
    for d in part_deltas: w.writerow([d["obj"], d["y14"], d["y15"], d["delta"]])

with (OUT_DIR / "audit_y15_hhz_neighborhood.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["name", "x0", "x1", "y0", "y1", "cx", "cy", "sx", "sy", "sz", "parts"])
    for r in hhz_neighborhood: w.writerow([r["name"], r["x0"], r["x1"], r["y0"], r["y1"], r["cx"], r["cy"], r["sx"], r["sy"], r["sz"], r["parts"]])

scene_reps = {sc: rep_metrics(pts) for sc, pts in sorted(parts_by_scene.items())}
summary = {
    "counts": {
        "all_mesh": len(y15_all), "bldg_objs": len(y15_bldg), "loose_parts": len(y15_parts),
        "delta_vs_y14": len(y15_parts) - len(y14_all_parts),
        "fp_ha": round(top_area_ha(fp_obj),4), "water_ha": round(top_area_ha(water_obj),4), "land_ha": round(top_area_ha(land_obj),4),
        "inter_gt0mm": inter_gt0, "internal_gt0mm": internal_gt0,
        "max_gap_mm": round(max_gap_m*1000,4), "max_gap_info": max_gap_info,
        "bad_gt05mm": bad_gt05mm, "bad_gt1mm": bad_gt1mm, "no_support": no_sup,
        "islands_4m": len(seen), "pav_col_vf": {f"{k[0]}v_{k[1]}f": v for k, v in pav_col_verts.items()},
    },
    "y14_big_gaps_gt055mm": y14_big_gaps,
    "repetition": {
        "all_292": rep_metrics(y15_parts),
        "bldg_276": rep_metrics(y15_bldg_only),
        "by_scene": scene_reps,
        "sig_decomposition": {
            "y14_uniq": len(y14_sig_counts), "y15_uniq": len(y15_sig_counts),
            "net_uniq_delta": len(y15_sig_counts) - len(y14_sig_counts),
            "brand_new_sigs": len(brand_new_sigs), "removed_sigs": removed_sigs,
            "new_singleton_sigs": new_singletons, "new_paired_sigs_ge2": new_pairs_sigs,
            "new_paired_parts_ge2": new_pairs_parts,
        },
    },
    "part_deltas": part_deltas,
    "hhz_neighborhood": hhz_neighborhood,
    "diff_audit": {
        "union_objs": len(union_objs), "registered_objs": len(obj_to_cause), "missing_union": missing_union,
    },
}
(OUT_DIR / "audit_y15_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Y15_AUDIT_DONE_OK")
