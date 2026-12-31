"""Batch Y3: Build 福海与四十景 module (蓬岛瑶台, 方壶胜境, 万方安和卍字殿, 淡泊宁静田字房, 山高水长, 鸿慈永祜, 舍卫城及福海环岸诸景)."""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAKEBED_Z,
    LAND_Z,
    MOD_DIR,
    add_box,
    add_cylinder,
    add_pitched_roof,
    build_arch_bridge,
    build_chinese_hall,
    build_courtyard_enclosure,
    clear_scene,
    get_or_create_collection,
    load_osm,
    merge_part_bmeshes,
    save_module,
)


def lm_xy(osm, name, fallback):
    lm = osm["landmarks"].get(name)
    return (lm["x"], lm["y"]) if lm else fallback


def build_wanfang_anhe(col, cx, cy):
    """Build 万方安和: iconic 33-bay '卍' (swastika) shaped water palace seated on lakebed foundation."""
    parts = {
        "YMY_Marble": bmesh.new(),
        "YMY_RedWall": bmesh.new(),
        "YMY_RedWood": bmesh.new(),
        "YMY_GreyTile": bmesh.new(),
        "YMY_Gold": bmesh.new(),
    }
    z_base = LAND_Z + 0.6  # Platform top above water
    # Solid stone foundation down to LAKEBED_Z so it rises cleanly out of water
    add_box(parts["YMY_Marble"], cx, cy, LAKEBED_Z, 12.0, 12.0, z_base - LAKEBED_Z)
    # 4 rotated arms forming the 卍 shape
    arm_len = 22.0
    tip_len = 18.0
    w = 7.2
    eave_h = 4.0
    roof_h = 2.6
    for k in range(4):
        ang = k * (math.pi / 2.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Main radial arm
        ax = cx + ca * (arm_len * 0.5)
        ay = cy + sa * (arm_len * 0.5)
        add_box(parts["YMY_Marble"], ax, ay, LAKEBED_Z, arm_len + 1.4, w + 1.4, z_base - LAKEBED_Z, rot_z=ang)
        add_box(parts["YMY_RedWall"], ax, ay, z_base, arm_len, w - 0.8, eave_h, rot_z=ang)
        add_pitched_roof(parts["YMY_GreyTile"], ax, ay, z_base + eave_h, arm_len + 1.6, w + 1.6, roof_h, "xieshan", rot_z=ang)
        # Perpendicular hook tip (forming 卍)
        hx = cx + ca * arm_len - sa * (tip_len * 0.5 - w * 0.5)
        hy = cy + sa * arm_len + ca * (tip_len * 0.5 - w * 0.5)
        ang2 = ang + math.pi / 2.0
        add_box(parts["YMY_Marble"], hx, hy, LAKEBED_Z, tip_len + 1.4, w + 1.4, z_base - LAKEBED_Z, rot_z=ang2)
        add_box(parts["YMY_RedWall"], hx, hy, z_base, tip_len, w - 0.8, eave_h, rot_z=ang2)
        add_pitched_roof(parts["YMY_GreyTile"], hx, hy, z_base + eave_h, tip_len + 1.6, w + 1.6, roof_h, "xieshan", rot_z=ang2)

    # Central pavilion taller than arms
    add_box(parts["YMY_RedWall"], cx, cy, z_base, 10.5, 10.5, eave_h + 1.2)
    add_pitched_roof(parts["YMY_GreyTile"], cx, cy, z_base + eave_h + 1.2, 12.6, 12.6, 3.6, "cuanjian")
    add_cylinder(parts["YMY_Gold"], cx, cy, z_base + eave_h + 4.8, 0.4, 1.3, segs=8)
    merge_part_bmeshes("YMY_万方安和_卍字殿", parts, col)


def build_danbo_ningjing(col, cx, cy):
    """Build 淡泊宁静: iconic '田' (cruciform) hall."""
    parts = {
        "YMY_Marble": bmesh.new(),
        "YMY_RedWall": bmesh.new(),
        "YMY_GreyTile": bmesh.new(),
        "YMY_Gold": bmesh.new(),
    }
    add_box(parts["YMY_Marble"], cx, cy, LAND_Z, 34.0, 14.0, 0.9)
    add_box(parts["YMY_Marble"], cx, cy, LAND_Z, 14.0, 34.0, 0.9)
    z1 = LAND_Z + 0.9
    add_box(parts["YMY_RedWall"], cx, cy, z1, 31.0, 10.5, 4.2)
    add_box(parts["YMY_RedWall"], cx, cy, z1, 10.5, 31.0, 4.2)
    add_pitched_roof(parts["YMY_GreyTile"], cx, cy, z1 + 4.2, 33.5, 13.0, 3.0, "xieshan", rot_z=0.0)
    add_pitched_roof(parts["YMY_GreyTile"], cx, cy, z1 + 4.2, 33.5, 13.0, 3.0, "xieshan", rot_z=math.pi / 2.0)
    add_cylinder(parts["YMY_Gold"], cx, cy, z1 + 7.2, 0.35, 1.0, segs=8)
    merge_part_bmeshes("YMY_淡泊宁静_田字房", parts, col)
    build_courtyard_enclosure(col, "YMY_淡泊宁静_院墙", cx, cy, LAND_Z, 64.0, 64.0, wall_h=2.8, gate_south=10.0)


def build_fuhai_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_03_Fuhai_FortyViews")
    col_fh = get_or_create_collection("YMY_福海景区", col_root)
    col_nw = get_or_create_collection("YMY_西北四十景", col_root)

    # =========================================================================
    # 1. 蓬岛瑶台 (福海湖心三岛, OSM实测中心)
    # =========================================================================
    px, py = lm_xy(osm, "蓬岛瑶台", (95.57, 338.85))
    build_chinese_hall(
        col_fh, "YMY_蓬岛瑶台_中岛主殿", px, py, LAND_Z,
        length=24.0, depth=12.5, eave_h=4.8, roof_h=4.4, platform_h=1.2,
        roof_type="xieshan", tile_mat="YMY_YellowTile", double_eave=True, bays=5,
        front_terrace=(20.0, 7.0),
    )
    build_chinese_hall(
        col_fh, "YMY_蓬岛瑶台_东配阁", px + 22.0, py - 2.0, LAND_Z,
        length=12.0, depth=10.0, eave_h=4.0, roof_h=3.2, platform_h=0.9,
        roof_type="cuanjian", tile_mat="YMY_GreenTile", bays=3,
    )
    build_chinese_hall(
        col_fh, "YMY_蓬岛瑶台_西配阁", px - 22.0, py - 2.0, LAND_Z,
        length=12.0, depth=10.0, eave_h=4.0, roof_h=3.2, platform_h=0.9,
        roof_type="cuanjian", tile_mat="YMY_GreenTile", bays=3,
    )
    # 东、西小岛上的小亭（连接石桥）
    build_chinese_hall(
        col_fh, "YMY_蓬岛瑶台_东小岛亭", px + 58.0, py - 22.0, LAND_Z,
        length=10.0, depth=10.0, eave_h=3.8, roof_h=3.0, platform_h=0.8,
        roof_type="cuanjian", tile_mat="YMY_YellowTile", bays=3,
    )
    build_chinese_hall(
        col_fh, "YMY_蓬岛瑶台_西小岛亭", px - 52.0, py - 25.0, LAND_Z,
        length=10.0, depth=10.0, eave_h=3.8, roof_h=3.0, platform_h=0.8,
        roof_type="cuanjian", tile_mat="YMY_YellowTile", bays=3,
    )
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_东岛桥", (px + 33.0, py - 11.0), (px + 49.0, py - 17.5), width=3.8, arch_h=1.4)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_西岛桥", (px - 33.0, py - 11.0), (px - 44.0, py - 18.0), width=3.8, arch_h=1.4)

    # =========================================================================
    # 2. 方壶胜境 (福海东北岸, 著名“山”字形三座重檐殿阁)
    # =========================================================================
    fx, fy = lm_xy(osm, "方壶胜境", (279.58, 740.02))
    build_chinese_hall(
        col_fh, "YMY_方壶胜境_中阁", fx, fy, LAND_Z,
        length=28.0, depth=14.0, eave_h=5.2, roof_h=4.6, platform_h=1.5,
        roof_type="wudian", tile_mat="YMY_YellowTile", double_eave=True, bays=5,
        front_terrace=(32.0, 10.0),
    )
    build_chinese_hall(
        col_fh, "YMY_方壶胜境_东阁", fx + 26.0, fy - 8.0, LAND_Z,
        length=16.0, depth=11.0, eave_h=4.4, roof_h=3.8, platform_h=1.3,
        roof_type="xieshan", tile_mat="YMY_YellowTile", double_eave=True, bays=3,
    )
    build_chinese_hall(
        col_fh, "YMY_方壶胜境_西阁", fx - 26.0, fy - 8.0, LAND_Z,
        length=16.0, depth=11.0, eave_h=4.4, roof_h=3.8, platform_h=1.3,
        roof_type="xieshan", tile_mat="YMY_YellowTile", double_eave=True, bays=3,
    )
    build_courtyard_enclosure(col_fh, "YMY_方壶胜境_北院墙", fx, fy + 22.0, LAND_Z, 94.0, 52.0, wall_h=3.2, gate_south=74.0)

    # =========================================================================
    # 3. 福海环岸诸景 (全部按 OSM 实测点位归位)
    # =========================================================================
    fuhai_shore_sites = [
        ("涵虚朗鉴", (332.11, 539.20), 26.0, 12.5, True,  "YMY_GreyTile",   (64.0, 56.0)),
        ("接秀山房", (375.90, 227.20), 24.0, 11.5, False, "YMY_GreyTile",   (58.0, 50.0)),
        ("别有洞天", (348.80,  66.20), 22.0, 11.0, False, "YMY_GreyTile",   (56.0, 48.0)),
        ("夹镜鸣琴", (129.30,  33.70), 24.0, 11.0, True,  "YMY_GreenTile",  (58.0, 46.0)),
        ("平湖秋月", (-114.3, 595.40), 24.0, 11.5, False, "YMY_GreyTile",   (58.0, 50.0)),
        ("廓然大公", (-255.7, 566.90), 28.0, 13.0, False, "YMY_GreyTile",   (76.0, 68.0)),
        ("澡身浴德", (-197.3, 440.00), 20.0, 10.5, True,  "YMY_GreyTile",   (48.0, 44.0)),
        ("四宜书屋", (-49.70, 777.10), 22.0, 11.0, False, "YMY_GreyTile",   (58.0, 54.0)),
    ]
    for label, fb, ml, md, dbl, tile, csz in fuhai_shore_sites:
        cx, cy = lm_xy(osm, label, fb)
        build_chinese_hall(
            col_fh, f"YMY_{label}_主殿", cx, cy, LAND_Z,
            length=ml, depth=md, eave_h=4.6, roof_h=4.2 if dbl else 3.2,
            platform_h=0.95, roof_type="xieshan", tile_mat=tile, double_eave=dbl, bays=5,
        )
        build_courtyard_enclosure(col_fh, f"YMY_{label}_院墙", cx, cy, LAND_Z, csz[0], csz[1], wall_h=2.8, gate_south=12.0)

    # =========================================================================
    # 4. 西北/北部四十景核心组群 (万方安和, 淡泊宁静, 山高水长, 鸿慈永祜, 舍卫城等)
    # =========================================================================
    wx, wy = lm_xy(osm, "万方安和", (-893.41, 54.19))
    build_wanfang_anhe(col_nw, wx, wy)

    dx, dy = lm_xy(osm, "淡泊宁静", (-583.2, 300.6))
    build_danbo_ningjing(col_nw, dx, dy)

    # 山高水长 (9-bay 2-story grand pavilion overlooking archery/fireworks lawn)
    sx, sy = lm_xy(osm, "山高水长", (-918.5, -196.3))
    build_chinese_hall(
        col_nw, "YMY_山高水长_主楼", sx, sy, LAND_Z,
        length=42.0, depth=14.0, eave_h=5.2, roof_h=4.4, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_GreyTile", double_eave=True, bays=9,
        front_terrace=(36.0, 9.0),
    )

    # 鸿慈永祜 / 安佑宫 (圆明园规格最高的皇家祖庙, 黄琉璃重檐庑殿)
    hx, hy = lm_xy(osm, "日光琳宇", (-989.6, 380.8))
    build_chinese_hall(
        col_nw, "YMY_鸿慈永祜_安佑宫主殿", hx, hy + 18.0, LAND_Z,
        length=36.0, depth=18.0, eave_h=5.8, roof_h=5.2, platform_h=1.5,
        roof_type="wudian", tile_mat="YMY_YellowTile", double_eave=True, bays=7,
        front_terrace=(34.0, 11.0),
    )
    build_chinese_hall(
        col_nw, "YMY_鸿慈永祜_大宫门", hx, hy - 42.0, LAND_Z,
        length=22.0, depth=10.5, eave_h=4.6, roof_h=3.4, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_YellowTile", bays=5,
    )
    build_courtyard_enclosure(col_nw, "YMY_鸿慈永祜_围墙", hx, hy - 6.0, LAND_Z, 96.0, 108.0, wall_h=3.6, cap_mat="YMY_YellowTile", gate_south=22.0)

    # 舍卫城 (方形佛城)
    swx, swy = lm_xy(osm, "舍卫城", (-385.5, 410.5))
    build_chinese_hall(
        col_nw, "YMY_舍卫城_主殿", swx, swy + 8.0, LAND_Z,
        length=24.0, depth=13.0, eave_h=5.0, roof_h=3.8, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_YellowTile", bays=5,
    )
    build_courtyard_enclosure(col_nw, "YMY_舍卫城_城墙", swx, swy, LAND_Z, 68.0, 68.0, wall_h=4.2, thick=1.4, wall_mat="YMY_GreyWall", cap_mat="YMY_GreyTile", gate_south=10.0)

    # 其余西北/北部四十景节点
    other_40 = [
        ("武陵春色", (-834.7, 137.5), 22.0, 11.0, False, (56.0, 50.0)),
        ("月地云居", (-1114.6, 108.2), 24.0, 12.0, False, (60.0, 54.0)),
        ("汇芳书院", (-983.0, 574.7), 24.0, 11.5, False, (62.0, 54.0)),
        ("濂溪乐处", (-811.8, 484.3), 26.0, 12.5, False, (68.0, 58.0)),
        ("北远山村", (-750.9, 716.8), 22.0, 10.5, False, (62.0, 52.0)),
        ("多稼如云", (-657.3, 635.1), 22.0, 11.0, False, (58.0, 50.0)),
        ("映水兰香", (-677.7, 224.7), 22.0, 11.0, False, (56.0, 48.0)),
        ("坐石临流", (-428.5, 346.2), 22.0, 11.0, False, (56.0, 48.0)),
        ("曲院风荷", (-280.8, -31.2), 24.0, 11.5, False, (60.0, 50.0)),
        ("洞天深处", (-190.7, -256.0), 26.0, 12.0, False, (68.0, 58.0)),
    ]
    for label, fb, ml, md, dbl, csz in other_40:
        cx, cy = lm_xy(osm, label, fb)
        build_chinese_hall(
            col_nw, f"YMY_{label}_主殿", cx, cy, LAND_Z,
            length=ml, depth=md, eave_h=4.4, roof_h=3.0, platform_h=0.85,
            roof_type="xieshan", tile_mat="YMY_GreyTile", double_eave=dbl, bays=5,
        )
        build_courtyard_enclosure(col_nw, f"YMY_{label}_院墙", cx, cy, LAND_Z, csz[0], csz[1], wall_h=2.7, gate_south=10.0)

    out_path = MOD_DIR / "福海与四十景.blend"
    size = save_module(out_path)
    print(f"BUILT {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_fuhai_module()
