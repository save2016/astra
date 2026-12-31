"""Items 4 & 5: Continuity verification for Three Terraces 36-outlet hidden drains to Inner Golden Water River + Changyinge 3 subterranean well shafts & winches."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE, ROOT

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()

# 1. Item 4: Hidden drains continuity check
dr = bpy.data.objects.get("三台·暗沟排水主干与金水河出口")
rv = bpy.data.objects.get("内金水河水体")
check("三台暗沟", "暗沟主干与金水河出口对象存在", dr is not None, dr is not None)
if dr and rv:
    pts = [dr.matrix_world @ Vector(c) for c in dr.bound_box]
    d_ymin, d_ymax = min(p.y for p in pts), max(p.y for p in pts)
    d_zmin, d_zmax = min(p.z for p in pts), max(p.z for p in pts)
    rpts = [rv.matrix_world @ v.co for v in rv.data.vertices if abs((rv.matrix_world @ v.co).x) > 30 and abs((rv.matrix_world @ v.co).x) < 40]
    r_ymax = max(p.y for p in rpts)
    r_zmin, r_zmax = min(p.z for p in rpts), max(p.z for p in rpts)
    # Outfall Y reaches river north bank (<= r_ymax + 0.5) and Z lies within river channel [r_zmin, r_zmax+0.1]
    check("三台暗沟", "暗沟南端出口接通内金水河北岸(Y<=河岸)", (round(d_ymin, 2), round(r_ymax, 2)), d_ymin <= r_ymax + 0.5)
    check("三台暗沟", "暗沟出口标高落于内金水河槽内(-1.49<Z<-0.75)", (round(d_zmin, 3), round(r_zmin, 3), round(r_zmax, 3)), r_zmin < d_zmin < r_zmax)
    # Verify all 36 outlets have vertical riser geometry directly below them
    with (ROOT / "logs/三台分层排水25.csv").open(encoding="utf-8-sig", newline="") as f:
        outlets = list(csv.DictReader(f))
    connected = 0
    inv = dr.matrix_world.inverted()
    for r in outlets:
        ox, oy, zg = float(r["X"]), float(r["Y"]), float(r["沟底设计Z"])
        ok, loc, _, _ = dr.ray_cast(inv @ Vector((ox, oy, zg + 0.2)), Vector((0, 0, -1)), distance=10.0)
        if ok:
            connected += 1
    check("三台暗沟", "全部36处收水口均有暗立管贯通连接", connected, connected == 36)

# 2. Item 5: Changyinge 3 subterranean well shafts & capstan winch chamber
wl = bpy.data.objects.get("畅音阁·寿台下三口实井道与绞盘机关")
check("畅音阁三井", "寿台下三口实井道与绞盘机关对象存在", wl is not None, wl is not None)
if wl:
    wpts = [wl.matrix_world @ Vector(c) for c in wl.bound_box]
    wz0, wz1 = min(p.z for p in wpts), max(p.z for p in wpts)
    check("畅音阁三井", "地下井室深度覆盖[-2.38, 0.08]m", (round(wz0, 2), round(wz1, 2)), wz0 <= -2.2 and wz1 >= 0.05)
    # Verify each of the 3 wells (X=344+[-2.4,0,2.4], Y=290.2) has lift platform & winch drum below
    inv_w = wl.matrix_world.inverted()
    wells_ok = 0
    for ox in (-2.4, 0.0, 2.4):
        ok_p, loc_p, _, _ = wl.ray_cast(inv_w @ Vector((344.0 + ox, 290.2, 0.05)), Vector((0, 0, -1)), distance=3.0)
        ok_d, loc_d, _, _ = wl.ray_cast(inv_w @ Vector((344.0 + ox, 291.35, 0.05)), Vector((0, 0, -1)), distance=3.0)
        if ok_p and ok_d:
            wells_ok += 1
    check("畅音阁三井", "三口地井升降木台与绞盘滚筒逐口实测完备", wells_ok, wells_ok == 3)

with (ROOT / "logs/专项34_暗沟与三井.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Items 4-5 Drains & Wells Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
