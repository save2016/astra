import sys, os, csv, json, time, bpy
sys.path.insert(0, "/tmp/r2_work/scripts")
from clash_engine import extract_mesh_data, measure_pair

PALACE_DIR = "/workspace/review-xiaohei/3D紫禁城/Qing_Imperial_Palace"
IN_146 = "/tmp/r2_work/r1_csvs/独立复核_146行同区结果.csv"
OUT_146 = "/tmp/r2_work/r2_out/独立复核_146行同区结果_第2轮.csv"

with open(os.path.join(PALACE_DIR, "layout/palace.json"), "r", encoding="utf-8-sig") as f:
    palace = json.load(f)
col_to_part = {c: "本地:" + c for c in palace["local"]}
for part, cols in palace["modules"].items():
    for c in cols:
        col_to_part[c] = part

obj_parts = {}
def walk(col, inh=None):
    p = col_to_part.get(col.name, inh)
    for o in col.objects:
        obj_parts[o.name] = p or "未分配"
    for ch in col.children:
        walk(ch, p)
walk(bpy.context.scene.collection)

deps = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene
inst_by_name = {}
for inst in deps.object_instances:
    o = inst.object
    if o.type != 'MESH': continue
    orig = bpy.data.objects.get(o.name)
    if orig is None: continue
    p = obj_parts.get(o.name) or (obj_parts.get(inst.parent.name, "未分配") if inst.parent else "未分配")
    inst_by_name[o.name] = (orig.name, inst.matrix_world.copy(), p)

mesh_cache = {}
def get_mesh(name):
    if name in mesh_cache: return mesh_cache[name]
    pair = inst_by_name.get(name)
    if pair is None: return None
    md = extract_mesh_data(bpy.data.objects[pair[0]].evaluated_get(deps), pair[1], pair[2])
    mesh_cache[name] = md
    return md

t0 = time.time()
rows_in = []
with open(IN_146, "r", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows_in.append(r)

fieldnames = [
    "序号", "原分区", "新增细部对象", "对象A实际分区", "同区主体对象", "对象B实际分区",
    "第1轮BVH三角对数", "第1轮最大穿深m", "第1轮复核分类",
    "复核BVH三角对数", "穿插面数A", "穿插面数B", "穿插总面数",
    "穿越深度m", "内部顶点深度m", "复核最大穿深m", "复核最小构件尺m", "复核穿深尺比",
    "外部可见", "可见方向数(共26)", "可见射线命中数", "复核分类"
]
out_rows = []
for idx, r in enumerate(rows_in, 1):
    a, b = r["新增细部对象"], r["同区主体对象"]
    ma, mb = get_mesh(a), get_mesh(b)
    if ma is None or mb is None:
        miss = ("A缺失" if ma is None else "") + ("/" if ma is None and mb is None else "") + ("B缺失" if mb is None else "")
        out_rows.append({
            "序号": idx, "原分区": r["原分区"], "新增细部对象": a, "对象A实际分区": ma.partition if ma else "缺失",
            "同区主体对象": b, "对象B实际分区": mb.partition if mb else "缺失",
            "第1轮BVH三角对数": r["复核BVH三角对数"], "第1轮最大穿深m": r["复核最大穿深m"], "第1轮复核分类": r["复核分类"],
            "复核BVH三角对数": 0, "穿插面数A": 0, "穿插面数B": 0, "穿插总面数": 0,
            "穿越深度m": 0.0, "内部顶点深度m": 0.0, "复核最大穿深m": 0.0, "复核最小构件尺m": 0.0, "复核穿深尺比": 0.0,
            "外部可见": "否", "可见方向数(共26)": 0, "可见射线命中数": 0, "复核分类": f"对象缺失({miss})"
        })
        continue
    m = measure_pair(ma, mb, scene, deps, do_visibility=True)
    out_rows.append({
        "序号": idx, "原分区": r["原分区"], "新增细部对象": a, "对象A实际分区": ma.partition,
        "同区主体对象": b, "对象B实际分区": mb.partition,
        "第1轮BVH三角对数": r["复核BVH三角对数"], "第1轮最大穿深m": r["复核最大穿深m"], "第1轮复核分类": r["复核分类"],
        "复核BVH三角对数": m["raw_bvh_pairs"], "穿插面数A": m["faces_a"], "穿插面数B": m["faces_b"], "穿插总面数": m["faces_total"],
        "穿越深度m": m["crossing_depth_m"], "内部顶点深度m": m["inside_depth_m"], "复核最大穿深m": m["max_depth_m"],
        "复核最小构件尺m": m["min_part_size_m"], "复核穿深尺比": m["depth_ratio"],
        "外部可见": "是" if m["visible"] else "否", "可见方向数(共26)": m["visible_dirs"], "可见射线命中数": m["visible_hits"],
        "复核分类": m["category"]
    })

with open(OUT_146, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(out_rows)
print(f"[Rescan 146 from R1] Done in {time.time() - t0:.1f}s -> {len(out_rows)} rows")
