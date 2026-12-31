"""Batch Y7 Strict Full-Vertex World-Coordinate Clash, Water-Overlap & Park-Boundary Audit:
- Tests ALL vertices in WORLD coordinates (zero 60-vertex sampling, zero Z<=1.2 cutoff)
- Includes Water & Park Footprint in BVH
- Strictly sourced water-structure whitelist only
"""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAND_Z, ROOT

ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
LOG_DIR = ROOT / "references"

WATER_WHITELIST_EXACT = {
    "YMY_万方安和_卍字殿",
    "YMY_海岳开襟_圆形石岛台",
    "YMY_方壶胜境_临水月台",
    "YMY_上下天光_水榭曲廊",
    "YMY_濂溪乐处_临水荷风亭",
    "YMY_曲院风荷_临水风荷亭",
    "YMY_Stone_Embankment",
}


def is_whitelisted_water_obj(name):
    if name in WATER_WHITELIST_EXACT:
        return True
    if "桥" in name:
        return True
    return False


def world_bvh(obj):
    mw = obj.matrix_world
    verts = [mw @ v.co for v in obj.data.vertices]
    polys = [tuple(p.vertices) for p in obj.data.polygons]
    return BVHTree.FromPolygons(verts, polys)


def world_bbox(obj):
    mw = obj.matrix_world
    pts = [mw @ v.co for v in obj.data.vertices]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def main():
    bpy.ops.wm.open_mainfile(filepath=str(ENTRY))
    water_obj = bpy.data.objects.get("YMY_Water_1780_Network")
    fp_obj = bpy.data.objects.get("YMY_Park_Footprint_Base")
    wbvh = world_bvh(water_obj)
    fbvh = world_bvh(fp_obj)

    skip_prefixes = ("YMY_Water", "YMY_Park_", "YMY_Outer_Ground", "YMY_Stone_Embankment")
    objs = [
        o for o in bpy.data.objects
        if o.type == "MESH" and not o.hide_viewport and not any(o.name.startswith(p) for p in skip_prefixes)
    ]

    bboxes = {o.name: world_bbox(o) for o in objs}
    bvhs = {}

    def get_bvh(o):
        if o.name not in bvhs:
            bvhs[o.name] = world_bvh(o)
        return bvhs[o.name]

    clashes = []
    n = len(objs)
    for i in range(n):
        oi = objs[i]
        bi = bboxes[oi.name]
        for j in range(i + 1, n):
            oj = objs[j]
            bj = bboxes[oj.name]
            ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
            oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
            oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
            if ox <= 0.08 or oy <= 0.08 or oz <= 0.08:
                continue
            hits = get_bvh(oi).overlap(get_bvh(oj))
            if hits:
                clashes.append(("建筑/山体穿插", oi.name, oj.name, len(hits), round(ox, 2), round(oy, 2), round(oz, 2)))

    # Full-vertex world-coordinate check against Water AND Park Boundary!
    water_overlaps = []
    out_of_park = []
    for o in objs:
        mw = o.matrix_world
        verts = o.data.vertices
        w_hits = 0
        p_outs = 0
        check_w = not is_whitelisted_water_obj(o.name)
        check_p = (o.name != "YMY_Outer_Wall")
        for v in verts:
            co = mw @ v.co
            if check_w:
                if wbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0.0, 0.0, -1.0)), 5.0)[0] is not None:
                    w_hits += 1
            if check_p:
                if fbvh.ray_cast(Vector((co.x, co.y, 2.0)), Vector((0.0, 0.0, -1.0)), 5.0)[0] is None:
                    p_outs += 1
        if w_hits > 0:
            water_overlaps.append(("陆地建筑全顶点压水", o.name, water_obj.name, f"{w_hits}/{len(verts)}", 0, 0, 0))
        if p_outs > 0:
            out_of_park.append(("对象越出园界", o.name, fp_obj.name, f"{p_outs}/{len(verts)}", 0, 0, 0))

    all_issues = clashes + water_overlaps + out_of_park
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_穿插与落座复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["类型", "对象A", "对象B", "命中点数/面数", "X(m)", "Y(m)", "Z(m)"])
        w.writerows(all_issues)

    print(f"Y7 FULL-VERTEX AUDIT: checked {n} objects -> obj_clashes={len(clashes)}, water_overlaps={len(water_overlaps)}, out_of_park={len(out_of_park)}")
    for c in all_issues[:40]:
        print(f"  [{c[0]}] {c[1]} <-> {c[2]} ({c[3]})")
    if all_issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
