import bpy, bmesh, math, json, os, hashlib
from mathutils import Vector, Matrix

SCENES = [
    ("beihai_xiyuan", "refine/v10/before/beihai_xiyuan_refined.blend"),
    ("changchunyuan", "refine/v10/before/changchunyuan_refined.blend"),
    ("chengde_bishushanzhuang", "refine/v10/before/chengde_bishushanzhuang_refined.blend"),
    ("jingmingyuan_yuquanshan", "refine/v10/before/jingmingyuan_yuquanshan_refined.blend"),
    ("jingshan_huangcheng_beijing", "refine/v10/before/jingshan_huangcheng_beijing_refined.blend"),
    ("jingyiyuan_xiangshan", "refine/v10/before/jingyiyuan_xiangshan_refined.blend"),
    ("nanyuan", "refine/v10/before/nanyuan_refined.blend"),
    ("qingyiyuan", "refine/v10/before/qingyiyuan_refined.blend"),
    ("yuanmingyuan", "refine/v10/before/yuanmingyuan_refined.blend"),
]

def mesh_sig(obj):
    me = obj.data
    if not me or obj.type != 'MESH':
        return None
    nv = len(me.vertices)
    np = len(me.polygons)
    # hash rounded vertex coords + poly counts
    h = hashlib.md5()
    h.update(f"{nv}:{np}:".encode())
    # sample or full hash
    step = max(1, nv // 200)
    for i in range(0, nv, step):
        v = me.vertices[i].co
        h.update(f"{v.x:.3f},{v.y:.3f},{v.z:.3f};".encode())
    # world matrix
    mw = obj.matrix_world
    mstr = ",".join(f"{mw[r][c]:.3f}" for r in range(4) for c in range(4))
    mats = tuple(m.name if m else "" for m in me.materials)
    return (nv, np, h.hexdigest(), mstr, mats)

report = {}

for name, path in SCENES:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    info = {
        "collections": {},
        "cameras": [],
        "fonts": [],
        "v4_arch_total": 0,
        "v4_arch_exact_dups": 0,
        "v4_arch_same_pos_diff": 0,
        "water_objs": [],
        "bridge_path_objs": [],
        "tree_flower_collections": {},
    }
    for col in bpy.data.collections:
        info["collections"][col.name] = len(col.objects)
    
    for obj in bpy.data.objects:
        if obj.type == 'CAMERA':
            info["cameras"].append({
                "name": obj.name,
                "clip_start": round(obj.data.clip_start, 3),
                "clip_end": round(obj.data.clip_end, 1),
                "loc": [round(x, 1) for x in obj.location],
            })
        elif obj.type == 'FONT':
            info["fonts"].append({
                "name": obj.name,
                "body": obj.data.body,
                "loc": [round(x, 1) for x in obj.location],
                "size": round(obj.data.size, 2),
            })

    # V4_ArchDetail analysis
    v4_objs = [o for o in bpy.data.objects if "V4_ArchDetail" in o.name or any("V4_ArchDetail" in c.name for c in o.users_collection)]
    info["v4_arch_total"] = len(v4_objs)
    sig_map = {}
    for o in v4_objs:
        s = mesh_sig(o)
        sig_map.setdefault(s, []).append(o.name)
    exact_dups = 0
    for s, names in sig_map.items():
        if len(names) > 1:
            exact_dups += len(names) - 1
    info["v4_arch_exact_dups"] = exact_dups
    # Also check base name pairs like foo and foo.001 that are NOT exact dups
    base_map = {}
    for o in v4_objs:
        base = o.name.split(".")[0]
        base_map.setdefault(base, []).append(o)
    diff_pairs = []
    for base, objs in base_map.items():
        if len(objs) > 1:
            sigs = set(mesh_sig(o) for o in objs)
            if len(sigs) > 1:
                diff_pairs.append({"base": base, "count": len(objs), "unique_sigs": len(sigs), "names": [o.name for o in objs[:6]]})
    info["v4_arch_diff_pairs_count"] = len(diff_pairs)
    info["v4_arch_diff_pairs_sample"] = diff_pairs[:10]

    # Water, Bridge/Path/Road, Island objects
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        nl = o.name.lower()
        mats = [m.name.lower() for m in o.data.materials if m]
        if any(k in nl for k in ["water", "lake", "pond", "moat", "river", "canal", "fuhai", "kunming", "hai", "hu"]) or any("water" in m for m in mats):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            zs = [v.z for v in bb]
            xs = [v.x for v in bb]
            ys = [v.y for v in bb]
            if len(info["water_objs"]) < 40:
                info["water_objs"].append({
                    "name": o.name,
                    "mats": [m.name for m in o.data.materials if m][:3],
                    "z": [round(min(zs), 2), round(max(zs), 2)],
                    "xy": [round(min(xs), 1), round(max(xs), 1), round(min(ys), 1), round(max(ys), 1)],
                    "polys": len(o.data.polygons),
                })
        if any(k in nl for k in ["bridge", "qiao", "causeway", "dike", "di_", "path", "road", "walk", "pier", "dock", "lang", "corridor"]):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            xs = [v.x for v in bb]; ys = [v.y for v in bb]; zs = [v.z for v in bb]
            info["bridge_path_objs"].append({
                "name": o.name,
                "z": [round(min(zs), 2), round(max(zs), 2)],
                "xy": [round(min(xs), 1), round(max(xs), 1), round(min(ys), 1), round(max(ys), 1)],
                "polys": len(o.data.polygons),
            })

    report[name] = info

with open("refine/v10/work/inspect_report.json", "w") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

# Print compact summary
for name, info in report.items():
    print(f"=== {name} ===")
    print("  Cols:", {k: v for k, v in info["collections"].items() if v > 0})
    cams_lt10 = [c["name"] + f"({c['clip_start']})" for c in info["cameras"] if c["clip_start"] < 10]
    print(f"  Cams ({len(info['cameras'])}), clip<10: {cams_lt10}")
    print(f"  Fonts ({len(info['fonts'])}): {[f['body'] + '@' + str(f['loc'][:2]) for f in info['fonts'][:12]]}")
    print(f"  V4_Arch: total={info['v4_arch_total']}, exact_dups={info['v4_arch_exact_dups']}, diff_bases={info['v4_arch_diff_pairs_count']}")
    if info["v4_arch_diff_pairs_sample"]:
        print("    diff sample:", [d["base"] + f"({d['count']}/{d['unique_sigs']})" for d in info["v4_arch_diff_pairs_sample"][:6]])
    print(f"  Water objs: {len(info['water_objs'])}, Bridge/Path objs: {len(info['bridge_path_objs'])}")
