"""Batch Y7 Strict Terrain & Water Verification:
- Zero dry_pads / zero synthetic ellipses / zero hidden water references
- Water preservation (no area removed from OSM source) & ellipse/circle detector
- Georeferencing check (样1203号, >=6 GCPs, >=2 independent checks)
- 4m-grid connected components proving 9/9 Houhu islands are genuinely separated
- Full-vertex world-coordinate checks for YMY_Outer_Wall and ALL YMY_Hill_* (0 in water, 0 outside park)
"""

import json
import sys
from collections import deque
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAND_Z, ROOT, WATER_Z

ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
TERRAIN_SCRIPT = ROOT / "scripts" / "ymy_terrain.py"
REG_JSON = ROOT / "references" / "ymy_dipan_1203_reg.json"
WATER_TABLE_JSON = ROOT / "references" / "ymy_water_table.json"


def top_area(obj):
    mw = obj.matrix_world
    me = obj.data
    total = 0.0
    for p in me.polygons:
        n = (mw.to_3x3() @ p.normal).normalized()
        if n.z > 0.5:
            total += p.area
    return total


def bvh_of(obj):
    mw = obj.matrix_world
    verts = [mw @ v.co for v in obj.data.vertices]
    polys = [tuple(p.vertices) for p in obj.data.polygons]
    return BVHTree.FromPolygons(verts, polys)


def z_bounds(obj):
    mw = obj.matrix_world
    zs = [(mw @ v.co).z for v in obj.data.vertices]
    return (min(zs), max(zs)) if zs else (0.0, 0.0)


def main():
    bpy.ops.wm.open_mainfile(filepath=str(ENTRY))
    fails = 0
    total = 0

    def check(name, actual, expected, note, ok):
        nonlocal fails, total
        total += 1
        tag = "PASS" if ok else "FAIL"
        if not ok:
            fails += 1
        print(f"  [{tag}] {name}: actual={actual} | expected={expected} ({note})")

    print("=== Y7 TERRAIN & WATER STRICT CHECKS ===")

    # 1. Anti-cheat source audit: zero dry_pads, zero ellipse_ring, zero hidden water ref
    tsrc = TERRAIN_SCRIPT.read_text(encoding="utf-8")
    has_pads = ("dry_pads" in tsrc) or ("get_dry_land_pads" in tsrc) or ("wall_dry_rings" in tsrc)
    has_ellipse = "ellipse_ring" in tsrc
    has_hidden_fuhai = bpy.data.objects.get("YMY_WaterRef_Fuhai_1780") is not None
    check("零dry_pads挖水", str(not has_pads), "True", "源码无dry_pads/wall_dry_rings", not has_pads)
    check("零手填椭圆(ellipse_ring)", str(not has_ellipse), "True", "源码无ellipse_ring", not has_ellipse)
    check("无隐藏福海专用参考外壳", str(not has_hidden_fuhai), "True", "已删除YMY_WaterRef_Fuhai_1780", not has_hidden_fuhai)

    # 2. Historical plan georeferencing (样1203号)
    reg = json.loads(REG_JSON.read_text(encoding="utf-8"))
    n_gcp = len(reg.get("gcps", []))
    n_chk = len(reg.get("checks", []))
    check("古图配准控制点与独立检查点", f"GCP={n_gcp}(RMS={reg['control_rms_m']}m), CHK={n_chk}(RMS={reg['check_rms_m']}m)", "GCP>=6, CHK>=2", "样式雷样1203号", n_gcp >= 6 and n_chk >= 2)

    # 3. Per-water-body table & ellipse/circle detector
    wt = json.loads(WATER_TABLE_JSON.read_text(encoding="utf-8"))
    waters = wt["waters"]
    unsourced = [w["name"] for w in waters if not w.get("has_source")]
    bad_ellipse = [f"{w['name']}(cv={w['ellipse_cv']})" for w in waters if w["n_verts"] >= 8 and w["ellipse_cv"] < 0.04]
    check("逐水体来源表完整", f"{len(waters)}处, 无来源={len(unsourced)}", "unsourced=0", "OSM+样1203号+扇面御河", len(unsourced) == 0)
    check("规则椭圆/圆形检测器", f"suspect={len(bad_ellipse)}", "0 (cv>=0.04)", ",".join(bad_ellipse[:5]) or "全部有机/河道", len(bad_ellipse) == 0)

    # 4. Water preservation & land-water topological conservation
    fp = bpy.data.objects.get("YMY_Park_Footprint_Base")
    water = bpy.data.objects.get("YMY_Water_1780_Network")
    land = bpy.data.objects.get("YMY_Park_Land")
    pa_ha = top_area(fp) / 1e4 if fp else 0.0
    wa_ha = top_area(water) / 1e4 if water else 0.0
    la_ha = top_area(land) / 1e4 if land else 0.0
    osm_ha = wt["osm_net_water_ha"]
    check("OSM实测水面零挖减(ha)", f"{wa_ha:.2f} >= {osm_ha:.2f}", f">={osm_ha:.2f}", "不低于OSM实测水体面积", wa_ha >= osm_ha - 0.05)
    cons_err = abs((la_ha + wa_ha) - pa_ha) / max(pa_ha, 1e-6) * 100.0
    check("水陆面积拓扑守恒(ha)", f"{la_ha:.2f}+{wa_ha:.2f}={la_ha+wa_ha:.2f} vs {pa_ha:.2f}", "err<0.5%", f"err={cons_err:.3f}%", cons_err < 0.5)

    # 5. Z alignments
    wz = z_bounds(water)[1] if water else -999.0
    lz = z_bounds(land)[1] if land else -999.0
    check("水面顶标高(m)", f"{wz:.4f}", f"{WATER_Z:.2f}", "err<0.01m", abs(wz - WATER_Z) < 0.01)
    check("陆地顶标高(m)", f"{lz:.4f}", f"{LAND_Z:.2f}", "err<0.01m", abs(lz - LAND_Z) < 0.01)

    # 6. Full-vertex world-coordinate checks: YMY_Outer_Wall & ALL YMY_Hill_*
    wbvh = bvh_of(water)
    lbvh = bvh_of(land)
    fbvh = bvh_of(fp)

    def in_water(x, y):
        return wbvh.ray_cast(Vector((x, y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None

    def in_park(x, y):
        return fbvh.ray_cast(Vector((x, y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None

    ow = bpy.data.objects.get("YMY_Outer_Wall")
    ow_w = sum(1 for v in ow.data.vertices if in_water((ow.matrix_world @ v.co).x, (ow.matrix_world @ v.co).y)) if ow else 999
    check("外园墙全顶点零入水", f"{ow_w}/{len(ow.data.vertices) if ow else 0}", "0", "世界坐标全顶点", ow_w == 0)

    hills = [o for o in bpy.data.objects if o.name.startswith("YMY_Hill_")]
    hill_w_bad = []
    hill_p_bad = []
    min_hz = 999.0
    for h in hills:
        mw = h.matrix_world
        min_hz = min(min_hz, z_bounds(h)[0])
        hw = sum(1 for v in h.data.vertices if in_water((mw @ v.co).x, (mw @ v.co).y))
        hp = sum(1 for v in h.data.vertices if not in_park((mw @ v.co).x, (mw @ v.co).y))
        if hw: hill_w_bad.append(f"{h.name}({hw})")
        if hp: hill_p_bad.append(f"{h.name}({hp})")
    check("堆山全顶点零入水", f"bad={len(hill_w_bad)}/{len(hills)}", "0", ",".join(hill_w_bad) or "OK", len(hill_w_bad) == 0)
    check("堆山全顶点在园界内", f"bad={len(hill_p_bad)}/{len(hills)}", "0", ",".join(hill_p_bad) or "OK", len(hill_p_bad) == 0)
    check("堆山最低标高零穿底(m)", f"{min_hz:.3f}", f">={LAND_Z-0.02:.2f}", "全部坐落陆地", min_hz >= LAND_Z - 0.02)

    # 7. Stone embankment check
    bank = bpy.data.objects.get("YMY_Stone_Embankment")
    bank_polys = len(bank.data.polygons) if bank else 0
    check("主湖石驳岸", f"faces={bank_polys}", ">=1000", "福海/后湖/长春园/绮春园主湖", bank_polys >= 1000)

    # 8. 后湖九洲 9/9 distinct topological islands (4m grid connected components)
    step = 4.0
    xs = list(range(-860, -336, 4))
    ys = list(range(-300, 264, 4))
    nx, ny = len(xs), len(ys)
    grid = [[1 if lbvh.ray_cast(Vector((xs[ix], ys[iy], 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None else 0 for iy in range(ny)] for ix in range(nx)]
    comp = [[-1] * ny for _ in range(nx)]
    cid = 0
    for ix in range(nx):
        for iy in range(ny):
            if grid[ix][iy] == 1 and comp[ix][iy] == -1:
                q = deque([(ix, iy)])
                comp[ix][iy] = cid
                while q:
                    cx, cy = q.popleft()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx2, ny2 = cx + dx, cy + dy
                        if 0 <= nx2 < nx and 0 <= ny2 < ny and grid[nx2][ny2] == 1 and comp[nx2][ny2] == -1:
                            comp[nx2][ny2] = cid
                            q.append((nx2, ny2))
                cid += 1

    islands9 = [
        ("九洲清晏", -565, -205), ("镂月开云", -446, -145), ("天然图画", -438, -1),
        ("碧桐书院", -488, 128),  ("慈云普护", -574, 75),   ("上下天光", -652, 52),
        ("杏花春馆", -762, -42),  ("坦坦荡荡", -758, -134), ("茹古涵今", -740, -206),
    ]
    cids = {}
    for nm, x, y in islands9:
        ix = min(max(int(round((x - xs[0]) / step)), 0), nx - 1)
        iy = min(max(int(round((y - ys[0]) / step)), 0), ny - 1)
        cids.setdefault(comp[ix][iy], []).append(nm)
    n_distinct = len([k for k in cids if k != -1])
    check("后湖九洲独立成岛连通分量(4m网格)", f"{n_distinct}/9", "9/9", "九岛全由水网分隔", n_distinct == 9)

    print(f"TERRAIN CHECK SUMMARY: {total - fails}/{total} PASS")
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
