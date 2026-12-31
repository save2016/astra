import bpy, bmesh, csv, math, os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND = os.path.join(ROOT, "blender", "宫城_结构校核.blend")
CSV70 = os.path.join(ROOT, "logs", "严格复审107对33.csv")
CSV146 = os.path.join(ROOT, "logs", "同区新增命中32.csv")
OUT70 = os.path.join(ROOT, "logs", "第34批_70对断面与可见性取证.csv")
OUT146 = os.path.join(ROOT, "logs", "第34批_146对断面与可见性取证.csv")

# 26 directions (6 axis, 12 edge, 8 corner)
DIRS26 = []
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx == 0 and dy == 0 and dz == 0:
                continue
            DIRS26.append(Vector((dx, dy, dz)).normalized())

bpy.ops.wm.open_mainfile(filepath=BLEND)
deps = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene

bvh_cache = {}
bm_cache = {}

def get_world_bvh(name):
    if name in bvh_cache:
        return bvh_cache[name], bm_cache[name]
    obj = bpy.data.objects.get(name)
    if obj is None or obj.type != "MESH":
        return None, None
    eo = obj.evaluated_get(deps)
    bm = bmesh.new()
    bm.from_mesh(eo.to_mesh())
    bm.transform(eo.matrix_world)
    bm.faces.ensure_lookup_table()
    bvh = BVHTree.FromBMesh(bm)
    bvh_cache[name] = bvh
    bm_cache[name] = bm
    return bvh, bm

def analyze_pair(name_a, name_b):
    bvh_a, bm_a = get_world_bvh(name_a)
    bvh_b, bm_b = get_world_bvh(name_b)
    if bvh_a is None or bvh_b is None:
        return {"bvh": -1, "dx": 0, "dy": 0, "dz": 0, "pen_m": 0, "ratio": 0, "ext_rays": 0, "coplanar": 0, "verdict": "对象缺失"}
    ov = bvh_a.overlap(bvh_b)
    n = len(ov)
    if n == 0:
        return {"bvh": 0, "dx": 0, "dy": 0, "dz": 0, "pen_m": 0, "ratio": 0, "ext_rays": 0, "coplanar": 0, "verdict": "已清零(BVH=0)"}

    # Sample up to 24 overlap pairs for centroid, bbox, coplanarity, and exterior visibility rays
    step = max(1, n // 24)
    pts = []
    coplanar_cnt = 0
    sampled = 0
    for idx in range(0, n, step):
        fa_i, fb_i = ov[idx]
        fa = bm_a.faces[fa_i]
        fb = bm_b.faces[fb_i]
        ca = fa.calc_center_median()
        cb = fb.calc_center_median()
        pts.append(ca)
        pts.append(cb)
        na = fa.normal
        nb = fb.normal
        if abs(na.dot(nb)) > 0.995:
            dist = abs((ca - cb).dot(na))
            if dist < 0.003:
                coplanar_cnt += 1
        sampled += 1

    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    dx = max(xs) - min(xs); dy = max(ys) - min(ys); dz = max(zs) - min(zs)
    # Overlap bbox penetration proxy
    obj_a = bpy.data.objects[name_a]; obj_b = bpy.data.objects[name_b]
    bb_a = [obj_a.matrix_world @ Vector(c) for c in obj_a.bound_box]
    bb_b = [obj_b.matrix_world @ Vector(c) for c in obj_b.bound_box]
    ix = max(0.0, min(max(v.x for v in bb_a), max(v.x for v in bb_b)) - max(min(v.x for v in bb_a), min(v.x for v in bb_b)))
    iy = max(0.0, min(max(v.y for v in bb_a), max(v.y for v in bb_b)) - max(min(v.y for v in bb_a), min(v.y for v in bb_b)))
    iz = max(0.0, min(max(v.z for v in bb_a), max(v.z for v in bb_b)) - max(min(v.z for v in bb_a), min(v.z for v in bb_b)))
    pen_m = min(ix, iy, iz) if min(ix, iy, iz) > 0 else max(dx, dy, dz)
    min_dim = min(
        max(0.01, max(v.x for v in bb_a) - min(v.x for v in bb_a)),
        max(0.01, max(v.y for v in bb_a) - min(v.y for v in bb_a)),
        max(0.01, max(v.z for v in bb_a) - min(v.z for v in bb_a)),
        max(0.01, max(v.x for v in bb_b) - min(v.x for v in bb_b)),
        max(0.01, max(v.y for v in bb_b) - min(v.y for v in bb_b)),
        max(0.01, max(v.z for v in bb_b) - min(v.z for v in bb_b)),
    )
    ratio = pen_m / max(0.01, min_dim)

    # Multi-direction exterior visibility: pick up to 4 representative overlap midpoints, cast 26 rays each
    # A ray is "externally visible" if from origin + 0.03*d it travels >= 3.0 m without hitting anything (open sky/courtyard)
    ext_hits = 0
    rep_pts = pts[::max(1, len(pts)//4)][:4]
    for p in rep_pts:
        for d in DIRS26:
            hit, loc, norm, idx_f, hit_obj, mat = scene.ray_cast(deps, p + d * 0.03, d, distance=3.0)
            if not hit:
                ext_hits += 1

    if coplanar_cnt >= max(1, sampled // 2):
        verdict = "需修复:共面叠面"
    elif ext_hits > 0:
        verdict = "需修复:外部可见穿插"
    elif ratio > 0.25:
        verdict = "需修复:穿深尺比过大"
    else:
        verdict = "疑似隐蔽榫接(待人工复核)"
    return {
        "bvh": n, "dx": round(dx, 3), "dy": round(dy, 3), "dz": round(dz, 3),
        "pen_m": round(pen_m, 4), "ratio": round(ratio, 3),
        "ext_rays": ext_hits, "coplanar": coplanar_cnt, "verdict": verdict
    }

# Run on 70 pairs
rows70 = []
with open(CSV70, encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if "同区" in r["严格复审分类"] or "嵌接" in r["严格复审分类"]:
            res = analyze_pair(r["对象A"], r["对象B"])
            rows70.append((r["编号"], r["对象A"], r["对象B"], res))

with open(OUT70, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "对象A", "对象B", "世界BVH", "交集DX", "交集DY", "交集DZ", "穿深m", "穿深尺比", "外部可见射线数", "共面样本数", "判定"])
    for code, a, b, res in rows70:
        w.writerow([code, a, b, res["bvh"], res["dx"], res["dy"], res["dz"], res["pen_m"], res["ratio"], res["ext_rays"], res["coplanar"], res["verdict"]])

# Run on 146 pairs
rows146 = []
with open(CSV146, encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        res = analyze_pair(r["新增细部对象"], r["同区主体对象"])
        rows146.append((r["分区"], r["新增细部对象"], r["同区主体对象"], res))

with open(OUT146, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["分区", "新增细部对象", "同区主体对象", "世界BVH", "交集DX", "交集DY", "交集DZ", "穿深m", "穿深尺比", "外部可见射线数", "共面样本数", "判定"])
    for part, a, b, res in rows146:
        w.writerow([part, a, b, res["bvh"], res["dx"], res["dy"], res["dz"], res["pen_m"], res["ratio"], res["ext_rays"], res["coplanar"], res["verdict"]])

from collections import Counter
print("70-PAIR VERDICTS:", dict(Counter(r[3]["verdict"] for r in rows70)))
print("146-PAIR VERDICTS:", dict(Counter(r[3]["verdict"] for r in rows146)))

# Print grouped summary for 146 by (分区, 新增细部对象)
grp146 = {}
for part, a, b, res in rows146:
    k = (part, a)
    grp146.setdefault(k, []).append((b, res["bvh"], res["ext_rays"], res["verdict"]))
print("\n146 GROUPED BY DETAIL OBJECT:")
for (part, a), lst in grp146.items():
    nz = [x for x in lst if x[1] > 0]
    vis = [x for x in nz if "外部可见" in x[3]]
    cop = [x for x in nz if "共面" in x[3]]
    print(f"  [{part}] {a}: total={len(lst)}, nz={len(nz)}, vis={len(vis)}, cop={len(cop)} | top3={[(x[0], x[1], x[3]) for x in nz[:3]]}")
