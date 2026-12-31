
import json, sys, statistics
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out_json = sys.argv[-1]
names_json = sys.argv[-2]
target_names = set(json.loads(open(names_json, encoding="utf-8").read()))

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()

# Collect all visible mesh/font/curve instances with world AABB and evaluated world mesh
obj_meshes = {}
aabbs = {}
for inst in deps.object_instances:
    o = inst.object
    if o.type not in ("MESH", "FONT", "CURVE"):
        continue
    if o.hide_viewport or o.hide_render:
        continue
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    if me is None or len(me.polygons) == 0:
        if me is not None:
            eo.to_mesh_clear()
        continue
    mw = inst.matrix_world.copy()
    me.transform(mw)
    verts = [v.co.copy() for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    area = sum(p.area for p in me.polygons)
    xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
    mn = Vector((min(xs), min(ys), min(zs)))
    mx = Vector((max(xs), max(ys), max(zs)))
    eo.to_mesh_clear()
    # Keep per-name (if instanced multiple times, merge or keep first; palace objects have unique names)
    if o.name not in obj_meshes:
        obj_meshes[o.name] = (verts, polys, area, mn, mx)
        aabbs[o.name] = (mn.x, mx.x, mn.y, mx.y, mn.z, mx.z)

bvh_cache = {}
def get_bvh(name):
    b = bvh_cache.get(name)
    if b is None:
        verts, polys, _, _, _ = obj_meshes[name]
        b = BVHTree.FromPolygons(verts, polys)
        bvh_cache[name] = b
    return b

out = {}
for name in sorted(target_names):
    if name not in obj_meshes:
        continue
    verts, polys, area, mn, mx = obj_meshes[name]
    vol = max(0.0, (mx.x - mn.x) * (mx.y - mn.y) * (mx.z - mn.z))
    min_z = mn.z
    bot = [v for v in verts if v.z <= min_z + 0.02]
    bot.sort(key=lambda v: (round(v.x, 3), round(v.y, 3), v.z))
    if len(bot) > 20:
        step = len(bot) / 20.0
        samples = [bot[int(i * step)] for i in range(20)]
    else:
        samples = bot

    # Find candidate support objects whose XY overlaps target XY and whose max_z >= min_z - 25.0 and min_z <= min_z + 0.05
    tx0, tx1, ty0, ty1, tz0, tz1 = aabbs[name]
    cands = []
    for oname, (x0, x1, y0, y1, z0, z1) in aabbs.items():
        if oname == name:
            continue
        if x1 < tx0 - 0.05 or x0 > tx1 + 0.05 or y1 < ty0 - 0.05 or y0 > ty1 + 0.05:
            continue
        if z1 < tz0 - 25.0 or z0 > tz0 + 0.1:
            continue
        cands.append(oname)

    gaps = []
    supported = 0
    for p in samples:
        orig = Vector((p.x, p.y, p.z + 0.002))
        best_gap = None
        for cname in cands:
            cx0, cx1, cy0, cy1, cz0, cz1 = aabbs[cname]
            if p.x < cx0 - 0.01 or p.x > cx1 + 0.01 or p.y < cy0 - 0.01 or p.y > cy1 + 0.01:
                continue
            loc, norm, idx, dist = get_bvh(cname).ray_cast(orig, Vector((0, 0, -1)), 25.0)
            if loc is not None:
                g = max(0.0, p.z - loc.z)
                if best_gap is None or g < best_gap:
                    best_gap = g
        if best_gap is not None:
            gaps.append(best_gap)
            if best_gap <= 0.025:
                supported += 1
        else:
            gaps.append(25.0)

    med_gap = statistics.median(gaps) if gaps else 25.0
    sup_ratio = supported / len(samples) if samples else 0.0
    out[name] = {
        "area": round(area, 4),
        "vol": round(vol, 4),
        "min_z": round(min_z, 4),
        "max_z": round(mx.z, 4),
        "gap_m": round(med_gap, 4),
        "sup_ratio": round(sup_ratio, 4),
        "n_samples": len(samples),
    }

with open(out_json, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(f"WROTE {len(out)} objects to {out_json}")
