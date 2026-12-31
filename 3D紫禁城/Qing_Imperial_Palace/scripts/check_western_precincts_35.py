"""Item 6: Verification of newly split & refined western precincts (武英殿区, 慈宁宫正殿院, 寿康宫)."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT
from measure_support import measure_support_pair

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


def bb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()

ww = bb(bpy.data.objects["西墙北段"])
cn_max_x = max(bb(o)[1] for o in bpy.data.collections["B5_慈宁宫花园"].all_objects if o.type == "MESH" and not o.hide_render)
w6_min_x = min(bb(o)[0] for o in bpy.data.collections["B1_西六宫"].all_objects if o.type == "MESH" and not o.hide_render)

for cname, oname in [
    ("D1_武英殿区", "武英殿区·门殿廊庑与院地"),
    ("D2_慈宁宫正殿院", "慈宁宫正殿院·门殿东西庑与院地"),
    ("D3_寿康宫", "寿康宫·门殿影壁廊庑与院地"),
]:
    o = bpy.data.objects.get(oname)
    check("西侧分模", f"{oname} 存在且独立分模", o is not None and o.library is not None, o is not None and o.library is not None)
    if o:
        b = bb(o)
        check("西侧分模", f"{cname} 距西城墙内皮净距(>50m)", round(b[0] - ww[1], 3), b[0] - ww[1] > 50.0)
        check("西侧分模", f"{cname} 位于慈宁宫花园以东且无重叠", round(b[0] - cn_max_x, 3), b[0] > cn_max_x + 1.0)
        check("西侧分模", f"{cname} 位于西六宫以西且无重叠", round(w6_min_x - b[1], 3), b[1] < w6_min_x - 1.0)
        # Ground support check at court center
        cx = (b[0] + b[1]) / 2.0
        cy = (b[2] + b[3]) / 2.0
        m = measure_support_pair(deps, oname, "宫城地坪与金水河岸", cx, cy, 0.0, tol=0.0002)
        check("西侧分模", f"{cname} 院地底面支承(<0.2mm)", m["diff"], m["ok"])

with (ROOT / "logs/专项35_西侧分模.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Item 6 Western Precincts Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
