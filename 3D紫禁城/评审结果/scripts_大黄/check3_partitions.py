import bpy, bmesh, csv, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import deque

BASE = "/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace"
OUT_CSV = "/workspace/review-dahuang/3D紫禁城/评审结果/独立复核_三分区重叠与归属_大黄.csv"
OUT_JSON = "/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄/check3_summary.json"

bpy.ops.wm.open_mainfile(filepath=BASE + "/blender/宫城_结构校核.blend")

target_cols = ["D1_武英殿区", "D2_慈宁宫正殿院", "D3_寿康宫"]

def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def bbox_overlap_vol(a, b):
    dx = max(0.0, min(a[1], b[1]) - max(a[0], b[0]))
    dy = max(0.0, min(a[3], b[3]) - max(a[2], b[2]))
    dz = max(0.0, min(a[5], b[5]) - max(a[4], b[4]))
    return dx, dy, dz, dx*dy*dz

def face_signatures(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    sigs = {}
    for f in bm.faces:
        c = f.calc_center_median()
        n = f.normal
        # canonical normal (sign-invariant for coplanar check)
        nv = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        if nv < (0, 0, 0):
            nv = (-nv[0], -nv[1], -nv[2])
        key = (round(c.x, 2), round(c.y, 2), round(c.z, 2), nv, round(f.calc_area(), 2))
        sigs[key] = sigs.get(key, 0) + 1
    bm.free()
    return sigs

def build_bvh(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bvh = BVHTree.FromBMesh(bm)
    nfaces = len(bm.faces)
    bm.free()
    return bvh, nfaces

# 1. Inspect objects in the 3 target collections
targets = []
for cname in target_cols:
    col = bpy.data.collections.get(cname)
    print(f"=== COLLECTION: {cname} (objs={len(col.all_objects) if col else 0}) ===")
    if not col: continue
    for o in col.all_objects:
        if o.type != 'MESH': continue
        bb = world_bbox(o)
        bvh, ntri = build_bvh(o)
        sigs = face_signatures(o)
        # Check connected components count & XY spread
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        visited = set(); comps = []
        for v in bm.verts:
            if v.index in visited: continue
            q = deque([v]); visited.add(v.index); pts = []
            while q:
                cur = q.popleft(); pts.append(cur.co.copy())
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited: visited.add(ov.index); q.append(ov)
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            comps.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
        bm.free()
        print(f"  OBJ: {o.name} | lib={o.library.name if o.library else 'LOCAL'} | polys={len(o.data.polygons)} | tris={ntri} | comps={len(comps)} | bbox={[round(x,2) for x in bb]}")
        targets.append({
            "col": cname, "obj": o, "name": o.name, "bbox": bb, "bvh": bvh,
            "ntri": ntri, "npoly": len(o.data.polygons), "sigs": sigs, "comps": comps
        })

# 2. Check all other mesh objects in scene against the 3 targets
rows = []
target_obj_set = set(t["obj"] for t in targets)

# Also check pairwise among the 3 targets themselves!
for i in range(len(targets)):
    for j in range(i+1, len(targets)):
        ta, tb = targets[i], targets[j]
        dx, dy, dz, vol = bbox_overlap_vol(ta["bbox"], tb["bbox"])
        pairs = ta["bvh"].overlap(tb["bvh"]) if (dx > -0.01 and dy > -0.01 and dz > -0.01) else []
        dup = sum(min(ta["sigs"][k], tb["sigs"][k]) for k in ta["sigs"] if k in tb["sigs"])
        if vol > 0 or len(pairs) > 0 or dup > 0:
            rows.append({
                "目标分区": ta["col"], "目标对象": ta["name"],
                "对照分区/集合": tb["col"], "对照对象": tb["name"], "对照来源": tb["obj"].library.name if tb["obj"].library else "LOCAL",
                "对照对象面数": tb["npoly"],
                "BBox重叠XYZ_m": f"{dx:.2f}x{dy:.2f}x{dz:.2f}",
                "三角面相交/接触对数": len(pairs),
                "精确重复面数(疑似残留旧面)": dup,
                "性质初判": "新拆分区间重叠"
            })

# Now check against ALL other objects in bpy.data.objects
for t in targets:
    tbb = t["bbox"]
    # expand bbox slightly by 0.05m for touching check
    tbb_exp = (tbb[0]-0.05, tbb[1]+0.05, tbb[2]-0.05, tbb[3]+0.05, tbb[4]-0.05, tbb[5]+0.05)
    for o in bpy.data.objects:
        if o in target_obj_set or o.type != 'MESH' or not o.bound_box:
            continue
        obb = world_bbox(o)
        # Quick XY overlap test first (also catch objects directly above/below in same footprint!)
        dx_xy = min(tbb[1], obb[1]) - max(tbb[0], obb[0])
        dy_xy = min(tbb[3], obb[3]) - max(tbb[2], obb[2])
        if dx_xy < -0.05 or dy_xy < -0.05:
            continue
        dx, dy, dz, vol = bbox_overlap_vol(tbb, obb)
        cols = [c.name for c in o.users_collection]
        lib = o.library.name if o.library else "LOCAL"
        
        # Build BVH and face sigs for overlapping objects
        bvh_o, ntri_o = build_bvh(o)
        pairs = t["bvh"].overlap(bvh_o)
        
        # Face signature match (exact duplicate/coplanar leftover old faces)
        sigs_o = face_signatures(o)
        dup_faces = sum(min(t["sigs"][k], sigs_o[k]) for k in t["sigs"] if k in sigs_o)
        
        # Check how much of o's XY footprint is inside t's XY footprint (ownership check!)
        o_area = max(1e-6, (obb[1]-obb[0])*(obb[3]-obb[2]))
        ov_area = max(0.0, dx_xy) * max(0.0, dy_xy)
        o_inside_ratio = ov_area / o_area
        
        # Classify
        is_global_ground = o.name in ("OuterDefenses_outer_ground", "宫城地坪与金水河岸", "OuterDefenses_red_wall", "筒子河水体", "筒子河石砌驳岸")
        if is_global_ground:
            kind = "全宫基底/地坪/城墙接触(非分区冲突)"
        elif dup_faces > 0:
            kind = f"存在精确重复/残留旧面({dup_faces}面)!"
        elif len(pairs) > 0:
            kind = "存在网格穿插/接触"
        elif o_inside_ratio > 0.5:
            kind = "平面位于新分区内但仍在旧集合/他区(归属核查)"
        else:
            kind = "仅BBox边界相邻/包络重叠(无面相交)"
        
        rows.append({
            "目标分区": t["col"], "目标对象": t["name"],
            "对照分区/集合": ",".join(cols), "对照对象": o.name, "对照来源": lib,
            "对照对象面数": len(o.data.polygons),
            "BBox重叠XYZ_m": f"{dx:.2f}x{dy:.2f}x{dz:.2f}",
            "三角面相交/接触对数": len(pairs),
            "精确重复面数(疑似残留旧面)": dup_faces,
            "对照对象落入本区XY占比": f"{o_inside_ratio*100:.1f}%",
            "性质初判": kind,
        })

# Sort rows: put non-global-ground and high overlaps first
rows.sort(key=lambda r: (
    0 if "残留" in r["性质初判"] else (1 if "穿插" in r["性质初判"] else (2 if "归属" in r["性质初判"] else (3 if "新拆" in r["性质初判"] else 4))),
    -r["精确重复面数(疑似残留旧面)"],
    -r["三角面相交/接触对数"]
))

with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    fieldnames = ["目标分区","目标对象","对照分区/集合","对照对象","对照来源","对照对象面数","BBox重叠XYZ_m","三角面相交/接触对数","精确重复面数(疑似残留旧面)","对照对象落入本区XY占比","性质初判"]
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    for r in rows:
        if "对照对象落入本区XY占比" not in r: r["对照对象落入本区XY占比"] = "-"
        w.writerow(r)

print(f"TOTAL OVERLAP ROWS: {len(rows)}")
for r in rows:
    if "全宫基底" not in r["性质初判"] or r["精确重复面数(疑似残留旧面)"] > 0:
        print(" ", r["目标分区"], "vs", r["对照对象"], f"[{r['对照分区/集合']}|{r['对照来源']}]",
              f"bbox={r['BBox重叠XYZ_m']}", f"tris_ov={r['三角面相交/接触对数']}", f"dup={r['精确重复面数(疑似残留旧面)']}",
              f"in_xy={r['对照对象落入本区XY占比']}", "->", r["性质初判"])
