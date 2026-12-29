import bpy, bmesh, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def build_bvh(objs):
    bm = bmesh.new()
    for o in objs:
        if o.type != 'MESH' or not o.data.polygons: continue
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh

def ray_z(bvh, x, y):
    loc, _, _, _ = bvh.ray_cast(Vector((x, y, 500.0)), Vector((0, 0, -1)), 1000.0)
    return loc.z if loc is not None else None

def is_water(bvh_w, bvh_l, x, y):
    wz = ray_z(bvh_w, x, y)
    if wz is None: return False
    lz = ray_z(bvh_l, x, y)
    return (lz is None or lz <= wz + 0.02)

def cluster_water_structures(scene_path, scene_name):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(scene_path))
    water_objs = [o for o in bpy.data.objects if o.type=='MESH' and ("water" in o.name.lower() or any("water" in m.name.lower() for m in o.data.materials if m))]
    land_objs = [o for o in bpy.data.objects if o.type=='MESH' and not any("Vegetation" in c.name for c in o.users_collection) and any(k in o.name.lower() for k in ["lawn","hill","grass","ground"])]
    if not water_objs: return
    bvh_w = build_bvh(water_objs)
    bvh_l = build_bvh(land_objs)
    
    # Inspect all marble/stone meshes (not V4_ArchDetail)
    cand_objs = [o for o in bpy.data.objects if o.type=='MESH' and not any(k in c.name for c in o.users_collection for k in ["Vegetation","V4_ArchDetail","08_Beijing"]) and any(k in o.name.lower() for k in ["marble","dark_stone","bridge","deck","arch","dike","road","path"])]
    
    # Collect components that have at least one vertex/center over water and low Z (< 15m)
    water_comps = []
    for o in cand_objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        mw = o.matrix_world
        visited = set()
        for v in bm.verts:
            if v.index in visited: continue
            stack = [v]; visited.add(v.index); pts = []
            while stack:
                cur = stack.pop()
                pts.append(mw @ cur.co)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index); stack.append(ov)
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            if min(zs) > 8.0 or max(zs) < 0.2: continue
            cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
            # check center or corners over water
            test_pts = [(cx,cy), (min(xs),cy), (max(xs),cy), (cx,min(ys)), (cx,max(ys))]
            if any(is_water(bvh_w, bvh_l, px, py) for px, py in test_pts):
                water_comps.append({
                    "obj": o.name, "x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys),
                    "z0": min(zs), "z1": max(zs), "cx": cx, "cy": cy, "n": len(pts)
                })
        bm.free()

    # Cluster nearby water_comps (within 6m XY bbox distance)
    clusters = []
    used = [False]*len(water_comps)
    for i in range(len(water_comps)):
        if used[i]: continue
        used[i] = True
        grp = [water_comps[i]]
        q = [water_comps[i]]
        while q:
            a = q.pop()
            for j in range(len(water_comps)):
                if used[j]: continue
                b = water_comps[j]
                dx = max(0.0, max(a["x0"]-b["x1"], b["x0"]-a["x1"]))
                dy = max(0.0, max(a["y0"]-b["y1"], b["y0"]-a["y1"]))
                if dx < 6.0 and dy < 6.0:
                    used[j] = True
                    grp.append(b)
                    q.append(b)
        clusters.append(grp)

    print(f"=== {scene_name}: {len(water_comps)} water-touching comps -> {len(clusters)} clusters ===")
    for ci, grp in enumerate(clusters):
        x0 = min(c["x0"] for c in grp); x1 = max(c["x1"] for c in grp)
        y0 = min(c["y0"] for c in grp); y1 = max(c["y1"] for c in grp)
        z0 = min(c["z0"] for c in grp); z1 = max(c["z1"] for c in grp)
        dx = x1-x0; dy = y1-y0
        objs = sorted(set(c["obj"] for c in grp))
        # Determine 2 endpoints along major axis (or 4 sides if roughly square)
        cx, cy = (x0+x1)/2, (y0+y1)/2
        if dx >= dy:
            e1 = (x0, cy); e2 = (x1, cy)
            # also check just outside endpoints (1m beyond)
            e1_in = is_water(bvh_w, bvh_l, x0+0.5, cy)
            e2_in = is_water(bvh_w, bvh_l, x1-0.5, cy)
        else:
            e1 = (cx, y0); e2 = (cx, y1)
            e1_in = is_water(bvh_w, bvh_l, cx, y0+0.5)
            e2_in = is_water(bvh_w, bvh_l, cx, y1-0.5)
        if e1_in or e2_in:
            print(f"  Cluster {ci:2d} ({len(grp):3d} comps, {objs}): XY=[{x0:.1f}..{x1:.1f}, {y0:.1f}..{y1:.1f}] size={dx:.1f}x{dy:.1f} Z=[{z0:.2f}..{z1:.2f}] E1={'WATER' if e1_in else 'LAND'} E2={'WATER' if e2_in else 'LAND'}")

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
for name, path in SCENES:
    cluster_water_structures(path, name)
