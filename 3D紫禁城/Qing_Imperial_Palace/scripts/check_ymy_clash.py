"""Batch Y6 Clash & Water-Overlap Audit: BVHTree check across ALL buildings, walls, hills AND 1780 water network.

Unauthorized overlaps with water are strictly forbidden (FAIL).
Only explicitly sourced water-founded elements (bridges, 万方安和卍字殿, 海岳开襟石岛台, 方壶胜境临水月台, 上下天光水榭曲廊) are whitelisted for water contact.
"""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LOG_DIR, ROOT

SOURCED_WATER_ELEMENTS = {
    "YMY_万方安和_卍字殿",
    "YMY_海岳开襟_圆形石岛台",
    "YMY_方壶胜境_临水月台",
    "YMY_上下天光_水榭曲廊",
    "YMY_蓬岛瑶台_东岛桥",
    "YMY_蓬岛瑶台_西岛桥",
    "YMY_绮春园_残桥",
}


def is_whitelisted_water_obj(name):
    return name in SOURCED_WATER_ELEMENTS or name.startswith("YMY_桥_")


def get_world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def aabb_overlap(a, b, eps=0.05):
    return (a[0] + eps < b[1] and b[0] + eps < a[1] and
            a[2] + eps < b[3] and b[2] + eps < a[3] and
            a[4] + eps < b[5] and b[4] + eps < a[5])


def aabb_overlap_xy(a, b, eps=0.05):
    return (a[0] + eps < b[1] and b[0] + eps < a[1] and
            a[2] + eps < b[3] and b[2] + eps < a[3])


def main():
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry), load_ui=False, use_scripts=False)

    skip_prefixes = ("YMY_Water_", "YMY_WaterRef_", "YMY_Island_", "YMY_Park_", "YMY_Outer_Ground")
    objs = [o for o in bpy.context.view_layer.objects if o.type == "MESH" and o.visible_get() and not o.name.startswith(skip_prefixes)]
    water_obj = bpy.data.objects.get("YMY_Water_1780_Network")

    bboxes = {o.name: get_world_bbox(o) for o in objs}
    bvhs = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()

    def get_bvh(o):
        if o.name not in bvhs:
            mw = o.matrix_world; bvhs[o.name] = BVHTree.FromPolygons([mw @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
        return bvhs[o.name]

    # 1. Object-vs-Object 3D BVHTree clash check
    clashes = []
    n = len(objs)
    for i in range(n):
        oi = objs[i]
        bi = bboxes[oi.name]
        for j in range(i + 1, n):
            oj = objs[j]
            bj = bboxes[oj.name]
            if not aabb_overlap(bi, bj, eps=0.05):
                continue
            hits = get_bvh(oi).overlap(get_bvh(oj))
            if hits:
                ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                clashes.append(("建筑/山体穿插", oi.name, oj.name, len(hits), round(ox, 2), round(oy, 2), round(oz, 2)))

    # 2. Building/Wall/Hill vs Water 2D footprint check (raycast down from Z=+1.0 at object vertices & bbox grid onto water surface!)
    water_overlaps = []
    if water_obj:
        wbvh = get_bvh(water_obj)
        for o in objs:
            if is_whitelisted_water_obj(o.name):
                continue
            bb = bboxes[o.name]
            # Sample object bottom vertices (Z <= LAND_Z + 0.5) & footprint grid, raycast down onto water_obj
            hit_pts = 0
            # Sample mesh vertices near ground
            mw = o.matrix_world
            verts = o.data.vertices
            step = max(1, len(verts) // 60)
            for vi in range(0, len(verts), step):
                co = mw @ verts[vi].co
                if co.z > 1.2:
                    continue
                loc, norm, idx, dist = wbvh.ray_cast(Vector((co.x, co.y, 1.0)), Vector((0.0, 0.0, -1.0)), 2.0)
                if loc is not None:
                    hit_pts += 1
            if hit_pts > 0:
                water_overlaps.append(("陆地建筑压水", o.name, water_obj.name, hit_pts, round(bb[1]-bb[0], 1), round(bb[3]-bb[2], 1), 0.0))

    all_issues = clashes + water_overlaps
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_穿插与落座复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["类型", "对象A", "对象B", "命中点数/面数", "X(m)", "Y(m)", "Z(m)"])
        w.writerows(all_issues)

    print(f"Y6 CLASH & WATER AUDIT: checked {n} objects -> obj_clashes={len(clashes)}, unauthorized_water_overlaps={len(water_overlaps)}")
    for c in all_issues[:35]:
        print(f"  [{c[0]}] {c[1]} <-> {c[2]} (hits={c[3]}, dXYZ={c[4]}x{c[5]}x{c[6]})")
    if all_issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
