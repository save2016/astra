"""Check 3D mesh overlaps (BVHTree) across all architectural objects in 圆明三园_结构校核.blend."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LOG_DIR, ROOT


def get_world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def aabb_overlap(a, b, eps=0.05):
    return (a[0] + eps < b[1] and b[0] + eps < a[1] and
            a[2] + eps < b[3] and b[2] + eps < a[3] and
            a[4] + eps < b[5] and b[4] + eps < a[5])


def main():
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry), load_ui=False, use_scripts=False)

    skip_prefixes = ("YMY_Water_", "YMY_Island_", "YMY_Park_", "YMY_Outer_Ground")
    objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(skip_prefixes)]
    bboxes = {o.name: get_world_bbox(o) for o in objs}
    bvhs = {}

    depsgraph = bpy.context.evaluated_depsgraph_get()
    def get_bvh(o):
        if o.name not in bvhs:
            bvhs[o.name] = BVHTree.FromObject(o, depsgraph)
        return bvhs[o.name]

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
                # Compute overlap depth in XY and Z
                ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                clashes.append((oi.name, oj.name, len(hits), round(ox, 2), round(oy, 2), round(oz, 2)))

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = LOG_DIR / "圆明园_穿插与落座复测.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["对象A", "对象B", "相交面数", "X重叠(m)", "Y重叠(m)", "Z重叠(m)"])
        w.writerows(clashes)

    print(f"YMY CLASH SCAN: checked {n} objects, found {len(clashes)} overlapping pairs")
    for c in clashes[:30]:
        print(f"  CLASH: {c[0]} <-> {c[1]} (hits={c[2]}, dXYZ={c[3]}x{c[4]}x{c[5]})")
    if clashes:
        sys.exit(1)


if __name__ == "__main__":
    main()
