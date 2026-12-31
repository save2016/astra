"""Independent READ-ONLY Blender audit for Yuanmingyuan Y19 (00123e9) vs Y18 (f941daa), Y17 (212fefc) & Y7 (540a100).
Author: 大黄 (independent review). Never saves or modifies any .blend file.
"""
import csv, json, math
from collections import Counter, defaultdict, deque
from pathlib import Path

import bmesh, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
ENTRY_Y19 = ROOT / "blender" / "圆明三园_结构校核.blend"
ENTRY_Y18 = Path("/tmp/ymy_y18_f941daa/blender/圆明三园_结构校核.blend")
ENTRY_Y17 = Path("/tmp/ymy_y17_212fefc/blender/圆明三园_结构校核.blend")
ENTRY_Y7  = Path("/tmp/ymy_y7_540a100/blender/圆明三园_结构校核.blend")
OUT_DIR = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y19")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TERRAIN_PREFIXES = ("YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment")
PURE_PLANES = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}
CORRIDORS_15 = [
    ("YMY_上下天光_水榭曲廊", "YMY_上下天光_水榭东亭"),
    ("YMY_多稼如云_西观稻廊", "YMY_多稼如云_芰荷香殿"),
    ("YMY_如园_西院曲廊", "YMY_如园_如园宫门"),
    ("YMY_日天琳宇_东经廊", "YMY_日天琳宇_东佛堂"),
    ("YMY_映水兰香_西竹廊", "YMY_映水兰香_兰香轩"),
    ("YMY_春泽斋_西曲廊", "YMY_春泽斋_主殿"),
    ("YMY_武陵春色_桃源西廊", "YMY_武陵春色_西桃花轩"),
    ("YMY_水木明瑟_北曲廊", "YMY_水木明瑟_水法亭"),
    ("YMY_泽兰堂_西游廊", "YMY_泽兰堂_西书斋"),
    ("YMY_玉玲珑馆_西游廊", "YMY_玉玲珑馆_烟霞阁西斋"),
    ("YMY_生冬室_南曲廊", "YMY_生冬室_暖阁东轩"),
    ("YMY_茜园_东游廊", "YMY_茜园_朗吟阁"),
    ("YMY_蓬岛瑶台_中岛东廊", "YMY_蓬岛瑶台_中岛主殿"),
    ("YMY_蓬岛瑶台_中岛西廊", "YMY_蓬岛瑶台_中岛主殿"),
    ("YMY_鱼跃鸢飞_北游廊", "YMY_鱼跃鸢飞_主殿"),
]

def make_bvh_world(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    b = BVHTree.FromBMesh(bm); bm.free(); return b

def world_aabb(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))

def aabb_xy_dist(a, b):
    dx = max(0.0, b[0]-a[1], a[0]-b[1]); dy = max(0.0, b[2]-a[3], a[2]-b[3])
    return math.hypot(dx, dy)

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

# PHASE 2: Y17 & Y18 AABBs + Y18 part counts
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y17))
y17_aabb = {o.name: world_aabb(o) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)}

bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y18))
y18_aabb = {}; y18_pcnt = {}
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES):
        y18_aabb[o.name] = world_aabb(o)
        y18_pcnt[o.name] = len(extract_loose_parts(o, need_bvh=False))

# PHASE 3: Y19
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y19))
y19_all = [o for o in bpy.data.objects if o.type == "MESH"]
y19_bldg = [o for o in y19_all if o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
water_obj = bpy.data.objects["YMY_Water_1780_Network"]
fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
land_obj = bpy.data.objects["YMY_Park_Land"]
wbvh = make_bvh_world(water_obj)

y19_parts = []; y19_bldg_only = []; y19_by_obj = {}; y19_aabb = {}
part_deltas = []; huishui_rows = []; eave_overhang_rows = []
col_outside_plat = []; pav_col_verts = Counter()
internal_gt0 = 0; max_gap_m = 0.0; bad_gt05mm = 0; no_sup = 0
tiny_total = 0; coinc_total = 0

for o in y19_bldg:
    pts = extract_loose_parts(o, need_bvh=True)
    oa = world_aabb(o); y19_aabb[o.name] = oa
    dp = len(pts) - y18_pcnt.get(o.name, 0)
    if dp != 0:
        tiny_cnt = sum(1 for p in pts if max(p["dims"]) < 0.20 or (p["dims"][0]*p["dims"][1]*p["dims"][2]) < 0.002)
        coinc = sum(1 for i in range(len(pts)) for j in range(i+1, len(pts)) if math.dist(pts[i]["center"], pts[j]["center"]) < 0.05)
        tiny_total += tiny_cnt; coinc_total += coinc
        part_deltas.append({"obj": o.name, "y18": y18_pcnt.get(o.name,0), "y19": len(pts), "delta": dp, "tiny": tiny_cnt, "coinc": coinc})

    # Huishui + eave overhang beyond columns + columns inside platform
    base_parts = [p for p in pts if p["aabb"][4] <= oa[4] + 0.05 and max(p["dims"][0], p["dims"][1]) > 3.0]
    roof_parts = [p for p in pts if p["aabb"][4] > oa[4] + 2.5 and max(p["dims"][0], p["dims"][1]) > 3.0]
    col_parts = [p for p in pts if p["dims"][2] > 1.5 and max(p["dims"][0], p["dims"][1]) < 0.65]
    if base_parts and roof_parts:
        bp = max(base_parts, key=lambda p: p["dims"][0]*p["dims"][1])
        rp = max(roof_parts, key=lambda p: p["dims"][0]*p["dims"][1])
        hs_x = round((rp["dims"][0] - bp["dims"][0]) * 0.5, 3)
        hs_y = round((rp["dims"][1] - bp["dims"][1]) * 0.5, 3)
        huishui_rows.append({"obj": o.name, "plat_sx": round(bp["dims"][0],3), "plat_sy": round(bp["dims"][1],3), "roof_sx": round(rp["dims"][0],3), "roof_sy": round(rp["dims"][1],3), "hs_x": hs_x, "hs_y": hs_y})
        ba = bp["aabb"]; ra = rp["aabb"]
        for idx, p in enumerate(col_parts):
            pa = p["aabb"]
            if pa[0] < ba[0] - 0.01 or pa[1] > ba[1] + 0.01 or pa[2] < ba[2] - 0.01 or pa[3] > ba[3] + 0.01:
                col_outside_plat.append((o.name, idx))
        if col_parts:
            c_xmin = min(p["aabb"][0] for p in col_parts); c_xmax = max(p["aabb"][1] for p in col_parts)
            c_ymin = min(p["aabb"][2] for p in col_parts); c_ymax = max(p["aabb"][3] for p in col_parts)
            ov = min(c_xmin - ra[0], ra[1] - c_xmax, c_ymin - ra[2], ra[3] - c_ymax)
            eave_overhang_rows.append({"obj": o.name, "min_eave_overhang_m": round(ov, 3)})

    if "亭" in o.name:
        for p in col_parts: pav_col_verts[(p["v"], p["f"])] += 1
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
            if gz > max_gap_m: max_gap_m = gz
            if gz > 0.0005: bad_gt05mm += 1
    for p in pts: p["bvh"] = None
    y19_parts.extend(pts); y19_by_obj[o.name] = pts
    if "桥" not in o.name: y19_bldg_only.extend(pts)

# Focus 2: 15 corridors exact Y17 / Y18 / Y19 gaps + part count delta
corridor_15_rows = []
for cname, target in CORRIDORS_15:
    g17 = round(aabb_xy_dist(y17_aabb[cname], y17_aabb[target]), 3)
    g18 = round(aabb_xy_dist(y18_aabb[cname], y18_aabb[target]), 3)
    g19 = round(aabb_xy_dist(y19_aabb[cname], y19_aabb[target]), 3)
    # Also nearest object in Y19
    best_d, best_k = min((aabb_xy_dist(y19_aabb[cname], y19_aabb[k]), k) for k in y19_aabb if k != cname)
    corridor_15_rows.append({
        "corridor": cname, "target": target, "y17_m": g17, "y18_m": g18, "y19_m": g19,
        "nearest_y19": best_k, "nearest_y19_m": round(best_d, 3),
        "parts_y18_to_y19": [y18_pcnt[cname], len(y19_by_obj[cname])],
    })

# Inter-object BVH (>0.0mm)
non_planes = [o for o in y19_all if o.name not in PURE_PLANES]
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
objs_pos = match_spatial_1to1(y7_parts, y19_parts, 3.0)
objs_nam = match_by_name(y7_by_obj, y19_by_obj, 2.5)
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
with (OUT_DIR / "audit_y19_corridors15.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["corridor", "target", "y17_m", "y18_m", "y19_m", "nearest_y19", "nearest_y19_m", "parts_y18", "parts_y19"])
    for r in corridor_15_rows:
        w.writerow([r["corridor"], r["target"], r["y17_m"], r["y18_m"], r["y19_m"], r["nearest_y19"], r["nearest_y19_m"], r["parts_y18_to_y19"][0], r["parts_y18_to_y19"][1]])

with (OUT_DIR / "audit_y19_part_deltas.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["obj", "y18_parts", "y19_parts", "delta", "tiny", "coinc"])
    for d in part_deltas: w.writerow([d["obj"], d["y18"], d["y19"], d["delta"], d["tiny"], d["coinc"]])

hall_pav_hs = [r for r in huishui_rows if not any(k in r["obj"] for k in ("墙","影壁","卍字","西洋楼","廊","桥","牌坊","台","门楼"))]
neg_hp = [r for r in hall_pav_hs if r["hs_x"] < 0 or r["hs_y"] < 0]
eave_overhang_rows.sort(key=lambda r: r["min_eave_overhang_m"])
tianzifang = [r for r in huishui_rows if "田字房" in r["obj"]]

summary = {
    "counts": {
        "all_mesh": len(y19_all), "bldg_objs": len(y19_bldg), "loose_parts": len(y19_parts),
        "delta_vs_y18": len(y19_parts) - sum(y18_pcnt.values()),
        "fp_ha": round(top_area_ha(fp_obj),4), "water_ha": round(top_area_ha(water_obj),4), "land_ha": round(top_area_ha(land_obj),4),
        "inter_gt0mm": inter_gt0, "internal_gt0mm": internal_gt0,
        "max_gap_mm": round(max_gap_m*1000,4), "bad_gt05mm": bad_gt05mm, "no_support": no_sup,
        "islands_4m": len(seen), "pav_col_vf": {f"{k[0]}v_{k[1]}f": v for k, v in pav_col_verts.items()},
    },
    "focus2_corridors15": corridor_15_rows,
    "focus3_eave_and_huishui": {
        "hall_pav_measured": len(hall_pav_hs),
        "neg_huishui_count": len(neg_hp),
        "neg_huishui_sample": neg_hp[:5],
        "tianzifang_huishui": tianzifang,
        "cols_outside_platform": len(col_outside_plat),
        "eave_overhang_checked": len(eave_overhang_rows),
        "min_eave_overhang_5": eave_overhang_rows[:5],
        "neg_eave_overhang_count": sum(1 for r in eave_overhang_rows if r["min_eave_overhang_m"] <= 0),
    },
    "repetition": {"all_292": rep_metrics(y19_parts), "bldg_276": rep_metrics(y19_bldg_only)},
    "new_parts_audit": {
        "changed_objs": len(part_deltas), "total_delta": sum(d["delta"] for d in part_deltas),
        "tiny_total": tiny_total, "coinc_total": coinc_total, "part_deltas": part_deltas,
    },
    "diff_audit": {"union_objs": len(union_objs), "registered_objs": len(obj_to_cause), "missing_union": missing_union},
}
(OUT_DIR / "audit_y19_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Y19_AUDIT_DONE_OK")
