"""Batch 21 verification: Rear palaces (Jiaotaidian 25 seals/clock/clepsydra, Kunninggong Suolun pole & ridge), Ningshougong (Nine-Dragon Screen, Huangjimen splay walls & lions), and Three Gardens total-assembly crown height hierarchy."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import assembly_first_hit, measure_support_pair

log = []


def check(tag, item, actual, ok):
    log.append([tag, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{tag}] {item}: {actual}", flush=True)


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


expected = [
    ("交泰殿·二十五宝盝与钟漏细部", 380, 3.05, 8.20),
    ("坤宁宫·索伦杆石座与正脊细部", 120, 2.59, 23.00),
    ("宁寿宫·九龙壁框线与皇极门铜狮", 240, 0.11, 3.60),
    ("皇极门·东八字琉璃影壁", 30, 0.11, 4.95),
    ("皇极门·西八字琉璃影壁", 30, 0.11, 4.95),
    ("慈宁宫花园·临溪亭宝顶与桥墩", 40, 1.35, 10.65),
    ("建福宫花园·延春阁宝顶与石磴", 60, 0.11, 17.55),
    ("乾隆花园·符望阁高顶与石磴", 60, 0.11, 19.45),
]
cols_req = ["C3a_交泰殿细部", "C3b_坤宁宫细部", "C3c_宁寿前区细部", "C3d_慈宁园细部", "C3e_建福园细部", "C3f_乾隆园细部"]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    deps = bpy.context.evaluated_depsgraph_get()
    tag = path.stem
    missing_cols = [c for c in cols_req if bpy.data.collections.get(c) is None]
    check(tag, "C3a..C3f归位集合均存在", len(missing_cols), len(missing_cols) == 0)

    for oname, min_faces, z_lo, z_hi in expected:
        o = bpy.data.objects.get(oname)
        check(tag, f"{oname} 存在且面数>={min_faces}", len(o.data.polygons) if o else 0, o is not None and len(o.data.polygons) >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    # Verify REAL TOTAL-ASSEMBLY crown heights via ray-cast from Z=50 (no detail-only cheat!)
    h_kn_name, h_kn_z, _ = assembly_first_hit(deps, 0.0, 296.0)
    check(tag, "坤宁宫正脊细部总装外露(>21.73m)", (h_kn_name, round(h_kn_z, 4)), h_kn_name == "坤宁宫·索伦杆石座与正脊细部" and h_kn_z > 21.73)

    n_lx, z_lx, _ = assembly_first_hit(deps, -342.0, 41.0)
    n_yc, z_yc, _ = assembly_first_hit(deps, -296.0, 409.0)
    n_fw, z_fw, _ = assembly_first_hit(deps, 246.0, 417.0)
    check(tag, "三园方亭楼阁总装顶高层次(Δ>5m,Δ>1.5m)",
          (round(z_lx, 3), round(z_yc, 3), round(z_fw, 3)),
          n_lx == "慈宁宫花园·临溪亭宝顶与桥墩"
          and n_yc == "建福宫花园·延春阁宝顶与石磴"
          and n_fw == "乾隆花园·符望阁高顶与石磴"
          and (z_yc - z_lx) > 5.0 and (z_fw - z_yc) > 1.5)

    be = bbox_world(bpy.data.objects["皇极门·东八字琉璃影壁"])
    bw = bbox_world(bpy.data.objects["皇极门·西八字琉璃影壁"])
    mid_x = ((be[0] + be[1]) / 2 + (bw[0] + bw[1]) / 2) / 2
    check(tag, "皇极门东西八字琉璃影壁关于X=295对称", round(mid_x, 2), abs(mid_x - 295.0) < 0.05)

# Real independent ray-cast contacts for logs/接触点21.csv
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
contact_rows = []
for oname, typ, base, x, y, zref in [
    ("交泰殿·二十五宝盝与钟漏细部", "宝盝案座", "交泰·金砖", 3.95, 249.6, 3.062),
    ("坤宁宫·索伦杆石座与正脊细部", "索伦杆石座", "InnerCourt_marble", 14.5, 283.2, 2.60),
    ("坤宁宫·索伦杆石座与正脊细部", "正脊细部", "坤宁·重檐庑殿与正脊", 0.0, 296.0, 21.73),
    ("宁寿宫·九龙壁框线与皇极门铜狮", "皇极门铜狮", "宁寿·院地", 300.4, 128.8, 0.12),
    ("皇极门·东八字琉璃影壁", "八字影壁", "宁寿·院地", 312.8, 128.5, 0.12),
    ("皇极门·西八字琉璃影壁", "八字影壁", "宁寿·院地", 277.2, 128.5, 0.12),
    ("慈宁宫花园·临溪亭宝顶与桥墩", "临溪亭宝顶", "临溪亭", -342.0, 41.0, 8.807),
    ("建福宫花园·延春阁宝顶与石磴", "延春阁宝顶", "延春阁", -296.0, 409.0, 16.120),
    ("乾隆花园·符望阁高顶与石磴", "符望阁宝顶", "符望阁", 246.0, 417.0, 17.920),
]:
    m = measure_support_pair(deps, oname, base, x, y, zref, tol=0.0002)
    check("宫城_结构校核", f"独立实测_{oname}_{typ}(<0.2mm)", m["diff"], m["ok"])
    contact_rows.append([oname, typ, base, m["x"], m["y"], m["z_ref"], m["comp_z"], m["base_z"]])

with (ROOT / "logs/接触点21.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项21.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 21 Inner Palace, Ningshou & Gardens Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"
