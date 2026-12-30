"""Batch 15 verification: curtain walls, battlements, ramps, asymmetric corner towers, moat & clearances."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from defenses import MOAT_BED_Z, MOAT_IN_X, MOAT_IN_Y, MOAT_OUT_X, MOAT_OUT_Y, MOAT_Z, WALL_RUNS, WX, WY

log = []


def check(label, sample, value, ok):
    log.append((label, sample, value, "通过" if ok else "失败"))
    if not ok:
        print("FAIL", label, sample, value)


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def coll_bbox(name):
    c = bpy.data.collections[name]
    xs, ys, zs = [], [], []
    for o in c.all_objects:
        if o.type == "MESH" and o.data and len(o.data.vertices):
            b = bbox_world(o)
            xs.extend(b[:2])
            ys.extend(b[2:4])
            zs.extend(b[4:6])
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def verify_scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    tag = path.stem

    # 1. Verify all 8 battered curtain wall runs
    for name, axis, coord, start, end, out_sign in WALL_RUNS:
        obj = bpy.data.objects.get(name)
        check(tag, f"{name} 存在", bool(obj), obj is not None)
        if not obj:
            continue
        x0, x1, y0, y1, z0, z1 = bbox_world(obj)
        check(tag, f"{name} 墙脚至垛口总高", round(z1 - z0, 3), abs(z0) < 0.01 and abs(z1 - 11.54) < 0.05)
        # Raycast outer parapet vs inner parapet height at midpoint
        um = (start + end) / 2.0
        v_out = out_sign * 3.01
        v_in = -out_sign * 2.98
        p_out = (coord + v_out, um, 15.0) if axis == "Y" else (um, coord + v_out, 15.0)
        p_in = (coord + v_in, um, 15.0) if axis == "Y" else (um, coord + v_in, 15.0)
        ok_o, vo, _, _, _, _ = scene.ray_cast(graph, p_out, (0, 0, -1), distance=16)
        ok_i, vi, _, _, _, _ = scene.ray_cast(graph, p_in, (0, 0, -1), distance=16)
        check(tag, f"{name} 外堞高于内宇墙", (round(vo.z, 3) if ok_o else None, round(vi.z, 3) if ok_i else None), ok_o and ok_i and vo.z >= vi.z - 0.25)
        # Raycast wall top drainage slope (outer half > inner half)
        v_to = out_sign * 2.0
        v_ti = -out_sign * 2.0
        p_to = (coord + v_to, um, 12.0) if axis == "Y" else (um, coord + v_to, 12.0)
        p_ti = (coord + v_ti, um, 12.0) if axis == "Y" else (um, coord + v_ti, 12.0)
        ok_to, vto, _, _, _, _ = scene.ray_cast(graph, p_to, (0, 0, -1), distance=5)
        ok_ti, vti, _, _, _, _ = scene.ray_cast(graph, p_ti, (0, 0, -1), distance=5)
        check(tag, f"{name} 墙顶外高内低排水坡", (round(vto.z, 3) if ok_to else None, round(vti.z, 3) if ok_ti else None), ok_to and ok_ti and vto.z > vti.z + 0.04)

    # 2. Verify 4 corner bastions & 4 asymmetric corner towers
    for ctag, sx, sy in [("SW", -1, -1), ("SE", 1, -1), ("NW", -1, 1), ("NE", 1, 1)]:
        bastion = bpy.data.objects.get(f"角楼墩台_{ctag}")
        check(tag, f"角楼墩台_{ctag} 存在", bool(bastion), bastion is not None)
        tower = bpy.data.objects.get(f"角楼_{ctag}")
        check(tag, f"角楼_{ctag} 存在", bool(tower), tower is not None)
        if not tower:
            continue
        x0, x1, y0, y1, z0, z1 = bbox_world(tower)
        cx, cy = sx * WX, sy * WY
        check(tag, f"角楼_{ctag} 基座与宝顶高", (round(z0, 3), round(z1, 3)), abs(z0 - 11.0) < 0.02 and abs(z1 - 27.50) < 0.03)
        # Check asymmetric 抱厦: inward extent from center MUST exceed outward extent by ~2.38 m (3.98 - 1.60)
        out_x = (x1 - cx) if sx > 0 else (cx - x0)
        in_x = (cx - x0) if sx > 0 else (x1 - cx)
        out_y = (y1 - cy) if sy > 0 else (cy - y0)
        in_y = (cy - y0) if sy > 0 else (y1 - cy)
        check(
            tag,
            f"角楼_{ctag} 内外抱厦不对称(X)",
            (round(out_x, 2), round(in_x, 2)),
            in_x - out_x > 0.5,
        )
        check(
            tag,
            f"角楼_{ctag} 内外抱厦不对称(Y)",
            (round(out_y, 2), round(in_y, 2)),
            in_y - out_y > 0.5,
        )

    # 3. Verify 4 inner horse ramps
    for rname in ["东墙内马道", "西墙内马道", "北墙内马道", "南墙内马道"]:
        robj = bpy.data.objects.get(rname)
        check(tag, f"{rname} 存在", bool(robj), robj is not None)
        if robj:
            b = bbox_world(robj)
            check(tag, f"{rname} 登墙高度", (round(b[4], 2), round(b[5], 2)), b[4] <= 0.05 and b[5] >= 10.0)

    # 4. Verify continuous moat water, stone revetments, and 4 arched bridges
    moat = bpy.data.objects.get("筒子河水体")
    check(tag, "筒子河水体 存在", bool(moat), moat is not None)
    if moat:
        b = bbox_world(moat)
        check(tag, "筒子河范围", [round(v, 2) for v in b], abs(b[0] + MOAT_OUT_X) < 0.05 and abs(b[1] - MOAT_OUT_X) < 0.05 and abs(b[2] + MOAT_OUT_Y) < 0.05 and abs(b[3] - MOAT_OUT_Y) < 0.05)
        check(tag, "筒子河水面标高与防闪烁", round(b[5], 3), abs(b[5] - MOAT_Z) < 0.01 and b[4] > MOAT_BED_Z + 0.4)
    # Check distinction from 内金水河水体
    inner_river = bpy.data.objects.get("内金水河水体")
    if moat and inner_river:
        bz_m = bbox_world(moat)[5]
        bz_i = bbox_world(inner_river)[5]
        check(tag, "护城河与内金水河水位区分", (round(bz_m, 3), round(bz_i, 3)), abs(bz_m - bz_i) > 0.05)

    revet = bpy.data.objects.get("筒子河石砌驳岸")
    check(tag, "筒子河石砌驳岸 存在", bool(revet), revet is not None)

    for bname, bx, by in [
        ("神武门护城河桥", 0.0, 528.0),
        ("午门南护城河桥", 0.0, -528.0),
        ("东华门护城河桥", 424.0, -220.0),
        ("西华门护城河桥", -424.0, -220.0),
    ]:
        bobj = bpy.data.objects.get(bname)
        check(tag, f"{bname} 存在", bool(bobj), bobj is not None)
        if bobj:
            ok_b, vb, _, _, _, _ = scene.ray_cast(graph, (bx, by, 5.0), (0, 0, -1), distance=10)
            check(tag, f"{bname} 跨中桥面高于水面", round(vb.z, 3) if ok_b else None, ok_b and vb.z > MOAT_Z + 1.2)

    # 5. Verify three boundary clearances (no collision with walls)
    b5 = coll_bbox("B5_慈宁宫花园")
    c_west = b5[0] - (-WX + 4.20)
    check(tag, "慈宁宫花园距西墙内基净距", round(c_west, 3), c_west >= 4.5)

    b2 = coll_bbox("B2_宁寿前区")
    c_east = (WX - 4.20) - b2[1]
    check(tag, "宁寿宫区距东墙内基净距", round(c_east, 3), c_east >= 6.0)

    b6 = coll_bbox("B6_建福宫花园")
    c_north = (WY - 4.20) - b6[3]
    check(tag, "建福宫花园距北墙内基净距", round(c_north, 3), c_north >= 20.0)


verify_scene(PALACE)
verify_scene(CITY)


# Write 接触点15.csv for check_handoff.py
contact_rows = []
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
for name, axis, coord, start, end, out_sign in WALL_RUNS:
    obj = bpy.data.objects[name]
    b = bbox_world(obj)
    um = (start + end) / 2.0
    cx, cy = (coord, um) if axis == "Y" else (um, coord)
    contact_rows.append([name, "城墙", "宫城地坪与金水河岸", round(cx, 3), round(cy, 3), 0.0, round(b[4], 5), 0.0])
for ctag, sx, sy in [("SW", -1, -1), ("SE", 1, -1), ("NW", -1, 1), ("NE", 1, 1)]:
    obj = bpy.data.objects[f"角楼_{ctag}"]
    b = bbox_world(obj)
    contact_rows.append([f"角楼_{ctag}", "角楼", f"角楼墩台_{ctag}", round(sx * WX, 3), round(sy * WY, 3), 11.0, round(b[4], 5), 11.0])
for rname in ["东墙内马道", "西墙内马道", "北墙内马道", "南墙内马道"]:
    obj = bpy.data.objects[rname]
    b = bbox_world(obj)
    contact_rows.append([rname, "马道", "宫城地坪与金水河岸", round((b[0]+b[1])/2, 3), round((b[2]+b[3])/2, 3), 0.0, round(b[4], 5), 0.0])
for bname, bx, by in [("神武门护城河桥", 0.0, 528.0), ("午门南护城河桥", 0.0, -528.0), ("东华门护城河桥", 424.0, -220.0), ("西华门护城河桥", -424.0, -220.0)]:
    obj = bpy.data.objects[bname]
    b = bbox_world(obj)
    contact_rows.append([bname, "护城河桥", "筒子河石砌驳岸", bx, by, -1.5, round(b[4], 5), -1.5])
with (ROOT / "logs/接触点15.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

out_csv = ROOT / "logs/专项15.csv"
out_csv.parent.mkdir(parents=True, exist_ok=True)
with out_csv.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for row in log if row[3] != "通过")
print(f"Checks {len(log)} Failed {failed}")
assert failed == 0, f"{failed} checks failed"
