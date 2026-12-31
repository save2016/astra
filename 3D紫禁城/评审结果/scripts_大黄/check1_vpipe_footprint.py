import bpy, bmesh, csv
from collections import deque

BASE = "/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace"
bpy.ops.wm.open_mainfile(filepath=BASE + "/blender/宫城_结构校核.blend")
o_santai = bpy.data.objects["三台连座与转角栏板"]
bm = bmesh.new(); bm.from_mesh(o_santai.data); bm.transform(o_santai.matrix_world)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()

visited = set(); tiers = []
for v in bm.verts:
    if v.index in visited: continue
    q = deque([v]); visited.add(v.index); vset = set(); fset = set()
    while q:
        c = q.popleft(); vset.add(c.index)
        for f in c.link_faces: fset.add(f.index)
        for e in c.link_edges:
            ov = e.other_vert(c)
            if ov.index not in visited: visited.add(ov.index); q.append(ov)
    if len(fset) >= 100:
        zs = [bm.verts[i].co.z for i in vset]
        zmin, zmax = min(zs), max(zs)
        # Get exact 2D polygon boundary edges of top faces (edges with only 1 top face)
        top_f = [bm.faces[fi] for fi in fset if all(abs(vv.co.z - zmax) < 1e-3 for vv in bm.faces[fi].verts)]
        print(f"Tier z=[{zmin:.3f},{zmax:.3f}]: {len(top_f)} top faces")
        # Extract unique (x, y) boundary loop using ray-casting even-odd on boundary edges!
        edge_count = {}
        for f in top_f:
            vs = f.verts
            for k in range(len(vs)):
                a = (round(vs[k].co.x, 4), round(vs[k].co.y, 4))
                b = (round(vs[(k+1)%len(vs)].co.x, 4), round(vs[(k+1)%len(vs)].co.y, 4))
                key = (a, b) if a < b else (b, a)
                edge_count[key] = edge_count.get(key, 0) + 1
        bnd_edges = [k for k, cnt in edge_count.items() if cnt == 1]
        print(f"  boundary edges: {len(bnd_edges)}")
        tiers.append({"zmin": zmin, "zmax": zmax, "edges": bnd_edges})
bm.free()
tiers.sort(key=lambda t: t["zmin"])

def pt_in_poly_edges(edges, px, py):
    # Ray in +X direction
    inside = False
    for (x1, y1), (x2, y2) in edges:
        if (y1 > py) != (y2 > py):
            x_int = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if x_int > px:
                inside = not inside
    return inside

# Re-evaluate all 36 vertical pipes with exact even-odd polygon test!
o_culv = bpy.data.objects["三台·暗沟排水主干与金水河出口"]
bm2 = bmesh.new(); bm2.from_mesh(o_culv.data); bm2.transform(o_culv.matrix_world)
visited = set(); vpipes = []
for v in bm2.verts:
    if v.index in visited: continue
    q = deque([v]); visited.add(v.index); pts = []
    while q:
        c = q.popleft(); pts.append(c.co.copy())
        for e in c.link_edges:
            ov = e.other_vert(c)
            if ov.index not in visited: visited.add(ov.index); q.append(ov)
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    if abs((max(xs)-min(xs)) - 0.36) < 0.02 and (max(zs)-min(zs)) > 2.0:
        vpipes.append({"cx": (min(xs)+max(xs))/2, "cy": (min(ys)+max(ys))/2, "zmin": min(zs), "zmax": max(zs),
                       "xmin": min(xs), "xmax": max(xs), "ymin": min(ys), "ymax": max(ys)})
bm2.free()

rows = []
for i, vp in enumerate(vpipes):
    corner_cov = []
    for x in (vp["xmin"], vp["xmax"]):
        for y in (vp["ymin"], vp["ymax"]):
            cz = 0.0
            for t in tiers:
                if pt_in_poly_edges(t["edges"], x, y):
                    cz = max(cz, t["zmax"])
            corner_cov.append(cz)
    min_cov_z = min(corner_cov)
    exposed_h = max(0.0, vp["zmax"] - min_cov_z)
    side = "西" if vp["cx"] < 0 else "东"
    tier = 1 if vp["zmax"] < 4.5 else (2 if vp["zmax"] < 6.8 else 3)
    rows.append({
        "竖管序号": f"VP_{i+1:02d}", "侧别": side, "设计台层": f"第{tier}层",
        "X": round(vp["cx"], 2), "Y": round(vp["cy"], 2),
        "底Z": round(vp["zmin"], 4), "顶Z": round(vp["zmax"], 2),
        "该处三台实心覆盖最高Z": round(min_cov_z, 4),
        "外露高度m": round(exposed_h, 3),
        "是否外露": "是" if exposed_h > 0.01 else "否",
        "外露类型": ("全段露空(位于三台平面外)" if min_cov_z < 0.01 and exposed_h > 0.01
                   else (f"顶部穿出三台覆盖面(Z={min_cov_z:.2f}~{vp['zmax']:.2f})" if exposed_h > 0.01 else "隐蔽在台体内"))
    })

out_vp_csv = "/workspace/review-dahuang/3D紫禁城/评审结果/独立复核_排水36竖管外露表_大黄.csv"
with open(out_vp_csv, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

print(f"EXACT TOTAL={len(rows)}, EXPOSED={sum(1 for r in rows if r['是否外露']=='是')}, FULL_AIR={sum(1 for r in rows if '全段露空' in r['外露类型'])}, TOP_POKE={sum(1 for r in rows if '顶部穿出' in r['外露类型'])}, HIDDEN={sum(1 for r in rows if r['是否外露']=='否')}")
for r in rows[:18]:
    print(" ", r["竖管序号"], r["设计台层"], f"({r['X']},{r['Y']})", f"top={r['顶Z']}", f"cov={r['该处三台实心覆盖最高Z']}", f"exp={r['外露高度m']}", r["外露类型"])
