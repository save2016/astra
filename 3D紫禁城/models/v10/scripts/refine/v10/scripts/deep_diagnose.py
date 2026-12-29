import bpy, bmesh, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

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

def build_bvh(objs):
    bm = bmesh.new()
    for o in objs:
        if o.type != 'MESH' or not o.data.polygons:
            continue
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh

def ray_z(bvh, x, y, z_top=500.0):
    loc, norm, idx, dist = bvh.ray_cast(Vector((x, y, z_top)), Vector((0, 0, -1)), 1000.0)
    if loc is not None:
        return loc.z
    return None

def get_connected_components(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    mw = obj.matrix_world
    visited = set()
    comps = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        verts = []
        while stack:
            cur = stack.pop()
            verts.append(mw @ cur.co)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in visited:
                    visited.add(ov.index)
                    stack.append(ov)
        comps.append(verts)
    bm.free()
    return comps

for name, path in SCENES:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    print(f"\n================ {name} ================")
    water_objs = []
    land_objs = []
    marble_objs = []
    veg_objs = []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        nl = o.name.lower()
        mats = [m.name.lower() for m in o.data.materials if m]
        cols = [c.name for c in o.users_collection]
        if any("Vegetation" in c for c in cols):
            veg_objs.append(o)
            continue
        if "water" in nl or any("water" in m for m in mats):
            water_objs.append(o)
        elif any(k in nl for k in ["lawn", "hill", "grass", "ground", "island", "earth", "terrain", "mound"]):
            land_objs.append(o)
        if "marble" in nl or "bridge" in nl or "dike" in nl or "arch" in nl or "stone" in nl:
            if not any("V4_ArchDetail" in c for c in cols):
                marble_objs.append(o)

    print("  Water:", [(o.name, round(min((o.matrix_world @ Vector(c)).z for c in o.bound_box),2), round(max((o.matrix_world @ Vector(c)).z for c in o.bound_box),2)) for o in water_objs[:6]])
    print("  Land:", [(o.name, round(min((o.matrix_world @ Vector(c)).z for c in o.bound_box),2), round(max((o.matrix_world @ Vector(c)).z for c in o.bound_box),2)) for o in land_objs[:6]])

    if not water_objs:
        continue
    bvh_water = build_bvh(water_objs)
    bvh_land = build_bvh(land_objs)

    # Check vegetation in water
    in_water_veg = []
    for o in veg_objs:
        x, y, z = o.matrix_world.translation
        wz = ray_z(bvh_water, x, y)
        if wz is not None:
            lz = ray_z(bvh_land, x, y)
            if lz is None or lz <= wz + 0.02:
                in_water_veg.append((o.name, round(x,1), round(y,1), round(z,2), round(wz,2), None if lz is None else round(lz,2)))
    print(f"  Veg in water: {len(in_water_veg)} / {len(veg_objs)}")
    if in_water_veg:
        print("    samples:", in_water_veg[:8])

    # Check bridge/path components in marble_objs that touch water
    bridge_issues = []
    bridge_total = 0
    for o in marble_objs:
        if "dark_stone" in o.name.lower():
            continue
        comps = get_connected_components(o)
        for ci, verts in enumerate(comps):
            xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
            dx = max(xs) - min(xs); dy = max(ys) - min(ys); dz = max(zs) - min(zs)
            cx = (min(xs)+max(xs))/2; cy = (min(ys)+max(ys))/2
            length = max(dx, dy); width = min(dx, dy)
            if length < 5.0 or min(zs) > 5.0:
                continue
            # Check if center or along length is over water
            wz_c = ray_z(bvh_water, cx, cy)
            lz_c = ray_z(bvh_land, cx, cy)
            over_water = (wz_c is not None and (lz_c is None or lz_c <= wz_c + 0.02))
            # Also sample 5 points along long axis
            pts = []
            if dx >= dy:
                for t in [0.02, 0.25, 0.5, 0.75, 0.98]:
                    pts.append((min(xs) + t*dx, cy))
                end1 = (min(xs), cy)
                end2 = (max(xs), cy)
            else:
                for t in [0.02, 0.25, 0.5, 0.75, 0.98]:
                    pts.append((cx, min(ys) + t*dy))
                end1 = (cx, min(ys))
                end2 = (cx, max(ys))
            water_hits = 0
            for px, py in pts:
                w = ray_z(bvh_water, px, py)
                l = ray_z(bvh_land, px, py)
                if w is not None and (l is None or l <= w + 0.02):
                    water_hits += 1
            if water_hits >= 1 and (length / max(width, 0.1) >= 1.8 or "bridge" in o.name.lower() or "deck" in o.name.lower()):
                bridge_total += 1
                # Test endpoints
                e1w = ray_z(bvh_water, end1[0], end1[1]); e1l = ray_z(bvh_land, end1[0], end1[1])
                e2w = ray_z(bvh_water, end2[0], end2[1]); e2l = ray_z(bvh_land, end2[0], end2[1])
                e1_in_water = (e1w is not None and (e1l is None or e1l <= e1w + 0.02))
                e2_in_water = (e2w is not None and (e2l is None or e2l <= e2w + 0.02))
                if e1_in_water or e2_in_water:
                    bridge_issues.append({
                        "obj": o.name, "comp": ci, "len": round(length,1), "wid": round(width,1),
                        "z": [round(min(zs),2), round(max(zs),2)],
                        "e1": [round(end1[0],1), round(end1[1],1), "WATER" if e1_in_water else "LAND"],
                        "e2": [round(end2[0],1), round(end2[1],1), "WATER" if e2_in_water else "LAND"],
                    })
    print(f"  Bridge-like components over water: {bridge_total}, with endpoint(s) in water: {len(bridge_issues)}")
    for bi in bridge_issues[:15]:
        print("   ", bi)

    # Check V4_Arch_GreenRidge diffs if any
    if name in ("jingyiyuan_xiangshan", "yuanmingyuan"):
        g0 = bpy.data.objects.get("V4_Arch_GreenRidge")
        g1 = bpy.data.objects.get("V4_Arch_GreenRidge.001")
        if g0 and g1:
            v0 = [g0.matrix_world @ v.co for v in g0.data.vertices]
            v1 = [g1.matrix_world @ v.co for v in g1.data.vertices]
            diffs = sum(1 for a, b in zip(v0, v1) if (a - b).length > 1e-3)
            max_d = max(((a - b).length for a, b in zip(v0, v1)), default=0)
            print(f"  GreenRidge diff: len0={len(v0)} len1={len(v1)} diffs={diffs} max_d={max_d:.4f} mat0={[m.name for m in g0.data.materials]} mat1={[m.name for m in g1.data.materials]}")
