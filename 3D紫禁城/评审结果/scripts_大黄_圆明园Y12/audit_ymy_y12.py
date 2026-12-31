"""Independent READ-ONLY Blender audit for Yuanmingyuan Y12 (50792ba) vs Y7 (540a100).
Author: 大黄 (independent review). Never saves or modifies any .blend file.
"""
import csv, json, math
from collections import Counter, defaultdict, deque
from pathlib import Path

import bmesh, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
ENTRY_Y12 = ROOT / "blender" / "圆明三园_结构校核.blend"
ENTRY_Y7  = Path("/tmp/ymy_y7_540a100/blender/圆明三园_结构校核.blend")
OUT_DIR = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y12")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TERRAIN_PREFIXES = ("YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_", "YMY_Outer_Wall", "YMY_Stone_Embankment")
PURE_PLANES = {"YMY_Outer_Ground", "YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network"}
NW10 = ["日天琳宇", "水木明瑟", "鱼跃鸢飞", "多稼如云", "北远山村", "映水兰香", "武陵春色", "汇芳书院", "月地云居", "洞天深处"]
QC4  = ["敷春堂", "春泽斋", "展诗应律", "生冬室"]
CC7  = ["如园", "玉玲珑馆", "思永斋", "茜园", "泽兰堂", "映清斋", "鉴园"]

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
    used = set(); changed_objs = set(); shrunk = 0; grown = 0; matched = 0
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
            idx7, p7 = best; used.add(idx7); matched += 1
            rs = [(pc["dims"][k]-p7["dims"][k])/p7["dims"][k] if p7["dims"][k]>1e-4 else 0.0 for k in range(3)]
            if min(rs) < -0.01: shrunk += 1; changed_objs.add(pc["obj"])
            if max(rs) > 0.01: grown += 1; changed_objs.add(pc["obj"])
    return matched, shrunk, grown, changed_objs

def match_by_name(y7_by_obj, cur_by_obj, max_d=2.5):
    changed_objs = set(); shrunk = 0; grown = 0; matched = 0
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
                matched += 1
                rs = [(pc["dims"][k]-best["dims"][k])/best["dims"][k] if best["dims"][k]>1e-4 else 0.0 for k in range(3)]
                if min(rs) < -0.01: shrunk += 1; changed_objs.add(oname)
                if max(rs) > 0.01: grown += 1; changed_objs.add(oname)
    return matched, shrunk, grown, changed_objs

# PHASE 1: Y7
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y7))
y7_parts = []; y7_by_obj = defaultdict(list)
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES):
        pts = extract_loose_parts(o, need_bvh=False)
        y7_parts.extend(pts); y7_by_obj[o.name] = pts

# PHASE 2: Y12
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y12))
y12_all = [o for o in bpy.data.objects if o.type == "MESH"]
y12_bldg = [o for o in y12_all if o.name.startswith("YMY_") and not o.name.startswith(TERRAIN_PREFIXES)]
water_obj = bpy.data.objects["YMY_Water_1780_Network"]
fp_obj = bpy.data.objects["YMY_Park_Footprint_Base"]
land_obj = bpy.data.objects["YMY_Park_Land"]
wbvh = make_bvh_world(water_obj)

y12_parts = []; y12_bldg_only = []; y12_by_obj = defaultdict(list)
parts_by_group = defaultdict(list); parts_by_scene = defaultdict(list)
ruyuan_layout = []; pav_col_verts = Counter()
internal_gt0 = 0; max_gap_m = 0.0; bad_gt1mm = 0; no_sup = 0

for o in y12_bldg:
    pts = extract_loose_parts(o, need_bvh=True)
    oa = world_aabb(o)
    if o.name.startswith("YMY_如园_"):
        # Also find largest wall/body box inside pts to verify hall body dims
        ruyuan_layout.append({
            "name": o.name, "cx": round(0.5*(oa[0]+oa[1]),2), "cy": round(0.5*(oa[2]+oa[3]),2),
            "sx": round(oa[1]-oa[0],2), "sy": round(oa[3]-oa[2],2), "sz": round(oa[5]-oa[4],2), "parts": len(pts)
        })
    if "亭" in o.name:
        for p in pts:
            if p["dims"][2] > 1.5 and max(p["dims"][0], p["dims"][1]) < 0.6:
                pav_col_verts[(p["v"], p["f"])] += 1
    for sc in NW10:
        if sc in o.name: parts_by_group["NW10"].extend(pts); parts_by_scene[sc].extend(pts)
    if "正觉寺" in o.name: parts_by_group["正觉寺"].extend(pts); parts_by_scene["正觉寺"].extend(pts)
    for sc in QC4:
        if sc in o.name: parts_by_group["绮春4景"].extend(pts); parts_by_scene[sc].extend(pts)
    for sc in CC7:
        if sc in o.name: parts_by_group["长春7景"].extend(pts); parts_by_scene[sc].extend(pts)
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
            if gz > 0.00105: bad_gt1mm += 1
    for p in pts: p["bvh"] = None
    y12_parts.extend(pts); y12_by_obj[o.name] = pts
    if "桥" not in o.name: y12_bldg_only.extend(pts)

# Inter-object BVH (>0.0mm)
non_planes = [o for o in y12_all if o.name not in PURE_PLANES]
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
m_pos, sh_pos, gr_pos, objs_pos = match_spatial_1to1(y7_parts, y12_parts, 3.0)
m_nam, sh_nam, gr_nam, objs_nam = match_by_name(y7_by_obj, y12_by_obj, 2.5)
union_objs = objs_pos | objs_nam

cfg = json.loads((ROOT / "references" / "ymy_diff_reasons.json").read_text(encoding="utf-8"))
obj_to_cause = {}
for c in cfg.get("causes", []):
    for oname in c.get("objects", []):
        obj_to_cause[oname] = c["id"]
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

group_reps = {g: rep_metrics(pts) for g, pts in parts_by_group.items()}
scene_reps = {sc: rep_metrics(pts) for sc, pts in sorted(parts_by_scene.items())}

with (OUT_DIR / "audit_y12_scene_repetition.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["scene", "parts", "uniq", "excess_pct", "non_singleton_pct"])
    for sc, info in scene_reps.items():
        w.writerow([sc, info["parts"], info["uniq"], info["excess_pct"], info["non_singleton_pct"]])

with (OUT_DIR / "audit_y12_ruyuan_layout.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["name", "cx", "cy", "sx", "sy", "sz", "parts"])
    for r in ruyuan_layout:
        w.writerow([r["name"], r["cx"], r["cy"], r["sx"], r["sy"], r["sz"], r["parts"]])

summary = {
    "counts": {
        "all_mesh": len(y12_all), "bldg_objs": len(y12_bldg), "loose_parts": len(y12_parts),
        "fp_ha": round(top_area_ha(fp_obj),4), "water_ha": round(top_area_ha(water_obj),4), "land_ha": round(top_area_ha(land_obj),4),
        "inter_gt0mm": inter_gt0, "internal_gt0mm": internal_gt0,
        "max_gap_mm": round(max_gap_m*1000,4), "bad_gt1mm": bad_gt1mm, "no_support": no_sup,
        "islands_4m": len(seen), "pav_col_vf": {f"{k[0]}v_{k[1]}f": v for k, v in pav_col_verts.items()},
    },
    "repetition": {
        "all_292": rep_metrics(y12_parts),
        "bldg_276": rep_metrics(y12_bldg_only),
        "by_group": group_reps,
        "by_scene": scene_reps,
    },
    "diff_audit": {
        "pos_matched": m_pos, "pos_shrunk": sh_pos, "pos_grown": gr_pos, "pos_objs": len(objs_pos),
        "name_matched": m_nam, "name_shrunk": sh_nam, "name_grown": gr_nam, "name_objs": len(objs_nam),
        "union_objs": len(union_objs), "registered_objs": len(obj_to_cause),
        "missing_union": missing_union,
        "shuanghezhai_cause": obj_to_cause.get("YMY_廓然大公_双鹤斋", "MISSING"),
        "danhuaitang_cause": obj_to_cause.get("YMY_澹怀堂_正殿", "MISSING"),
    },
    "ruyuan_layout": ruyuan_layout,
}
(OUT_DIR / "audit_y12_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Y12_AUDIT_DONE_OK")
