"""Batch Y6: Individualized 1780 plans for 福海与四十景 (蓬岛瑶台三岛, 方壶胜境山字临水大殿, 万方安和卍字殿+石桥, 西峰秀色真址, 淡泊宁静田字房, 山高水长, 鸿慈永祜, 舍卫城等)."""

import math
import sys
from pathlib import Path

import bmesh
import bpy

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
    """万方安和: 33间“卍”字水上殿宇 (坐实湖底石基, 南接石桥通陆岸 [文献值])."""
    parts = {
        "YMY_Marble": bmesh.new(),
        "YMY_RedWall": bmesh.new(),
        "YMY_RedWood": bmesh.new(),
        "YMY_GreyTile": bmesh.new(),
        "YMY_Gold": bmesh.new(),
    }
    z_base = LAND_Z + 0.6
    add_box(parts["YMY_Marble"], cx, cy, LAKEBED_Z, 12.0, 12.0, z_base - LAKEBED_Z)
    arm_len, tip_len, w, eave_h, roof_h = 22.0, 18.0, 7.2, 4.0, 2.6
    for k in range(4):
        ang = k * (math.pi / 2.0)
        ca, sa = math.cos(ang), math.sin(ang)
        ax, ay = cx + ca * (arm_len * 0.5), cy + sa * (arm_len * 0.5)
        add_box(parts["YMY_Marble"], ax, ay, LAKEBED_Z, arm_len + 1.4, w + 1.4, z_base - LAKEBED_Z, rot_z=ang)
        add_box(parts["YMY_RedWall"], ax, ay, z_base, arm_len, w - 0.8, eave_h, rot_z=ang)
        add_pitched_roof(parts["YMY_GreyTile"], ax, ay, z_base + eave_h, arm_len + 1.6, w + 1.6, roof_h, "xieshan", rot_z=ang)
        hx = cx + ca * arm_len - sa * (tip_len * 0.5 - w * 0.5)
        hy = cy + sa * arm_len + ca * (tip_len * 0.5 - w * 0.5)
        ang2 = ang + math.pi / 2.0
        add_box(parts["YMY_Marble"], hx, hy, LAKEBED_Z, tip_len + 1.4, w + 1.4, z_base - LAKEBED_Z, rot_z=ang2)
        add_box(parts["YMY_RedWall"], hx, hy, z_base, tip_len, w - 0.8, eave_h, rot_z=ang2)
        add_pitched_roof(parts["YMY_GreyTile"], hx, hy, z_base + eave_h, tip_len + 1.6, w + 1.6, roof_h, "xieshan", rot_z=ang2)
    add_box(parts["YMY_RedWall"], cx, cy, z_base, 10.5, 10.5, eave_h + 1.2)
    add_pitched_roof(parts["YMY_GreyTile"], cx, cy, z_base + eave_h + 1.2, 12.6, 12.6, 3.6, "cuanjian")
    add_cylinder(parts["YMY_Gold"], cx, cy, z_base + eave_h + 4.8, 0.4, 1.3, segs=8)
    merge_part_bmeshes("YMY_万方安和_卍字殿", parts, col)
    # 南向石桥通往陆岸
    build_arch_bridge(col, "YMY_桥_万方安和桥", (cx, cy - 28.0), (cx, cy - 48.0), width=4.0, arch_h=1.4, z0=LAND_Z)


def build_danbo_ningjing(col, cx, cy):
    """淡泊宁静: “田”字房平面 [文献值]."""
    parts = {"YMY_Marble": bmesh.new(), "YMY_RedWall": bmesh.new(), "YMY_GreyTile": bmesh.new(), "YMY_Gold": bmesh.new()}
    add_box(parts["YMY_Marble"], cx, cy, LAND_Z, 34.0, 14.0, 0.9)
    add_box(parts["YMY_Marble"], cx, cy, LAND_Z, 14.0, 34.0, 0.9)
    z1 = LAND_Z + 0.9
    add_box(parts["YMY_RedWall"], cx, cy, z1, 31.0, 10.5, 4.2)
    add_box(parts["YMY_RedWall"], cx, cy, z1, 10.5, 31.0, 4.2)
    add_pitched_roof(parts["YMY_GreyTile"], cx, cy, z1 + 4.2, 33.5, 13.0, 3.0, "xieshan", rot_z=0.0)
    add_pitched_roof(parts["YMY_GreyTile"], cx, cy, z1 + 4.2, 33.5, 13.0, 3.0, "xieshan", rot_z=math.pi / 2.0)
    add_cylinder(parts["YMY_Gold"], cx, cy, z1 + 7.2, 0.35, 1.0, segs=8)
    merge_part_bmeshes("YMY_淡泊宁静_田字房", parts, col)


def build_fuhai_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_03_Fuhai_FortyViews")
    col_fh = get_or_create_collection("YMY_福海景区", col_root)
    col_nw = get_or_create_collection("YMY_西北四十景", col_root)

    # =========================================================================
    # 1. 蓬岛瑶台 (福海湖心三岛: 中岛宫门3间+正殿7间+东畅襟楼+西神洲三岛+随安室+日日平安报好音; 东岛瀛海仙山亭; 西/北岛3间殿 + 双桥 [文献值])
    # =========================================================================
    px, py = lm_xy(osm, "蓬岛瑶台", (95.57, 338.85))
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_中岛主殿", px, py + 4.0, LAND_Z, 26.0, 12.0, 4.8, 4.4, 1.2, "xieshan", "YMY_YellowTile", double_eave=True, bays=7)
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_宫门",     px, py - 14.0, LAND_Z, 12.0, 6.5, 3.6, 2.4, 0.8, "xieshan", "YMY_YellowTile", bays=3)
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_畅襟楼",   px + 24.5, py - 4.0, LAND_Z, 12.0, 9.5, 4.4, 3.6, 0.9, "xieshan", "YMY_GreenTile", double_eave=True, bays=3)
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_神洲三岛", px - 24.5, py - 4.0, LAND_Z, 12.0, 9.5, 4.4, 3.6, 0.9, "xieshan", "YMY_GreenTile", double_eave=True, bays=3)
    # 东岛: 瀛海仙山亭
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_东小岛亭", px + 58.0, py - 22.0, LAND_Z, 10.0, 10.0, 3.8, 3.2, 0.85, "cuanjian", "YMY_YellowTile", bays=3)
    # 西/北岛: 三间殿宇
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_西小岛殿", px - 52.0, py - 25.0, LAND_Z, 13.0, 8.0, 3.8, 2.6, 0.85, "xieshan", "YMY_YellowTile", bays=3)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_东岛桥", (px + 35.5, py - 11.5), (px + 49.5, py - 17.5), width=3.8, arch_h=1.4)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_西岛桥", (px - 33.0, py - 11.0), (px - 43.0, py - 18.0), width=3.8, arch_h=1.4)

    # =========================================================================
    # 2. 方壶胜境 (福海东北隅: 山字形临水大月台伸入水中 + 三座重檐黄瓦大殿 + 后琼华楼 [文献值])
    # =========================================================================
    fx, fy = lm_xy(osm, "方壶胜境", (279.58, 740.02))
    # 临水“山”字形须弥座大月台 (sourced water-pier terrace seated to LAKEBED_Z!)
    fh_plat = {"YMY_Marble": bmesh.new()}
    add_box(fh_plat["YMY_Marble"], fx, fy - 22.5, LAKEBED_Z, 78.0, 14.0, LAND_Z - LAKEBED_Z + 1.1)
    add_box(fh_plat["YMY_Marble"], fx, fy - 34.0, LAKEBED_Z, 26.0, 11.0, LAND_Z - LAKEBED_Z + 1.1)
    add_box(fh_plat["YMY_Marble"], fx - 28.0, fy - 33.0, LAKEBED_Z, 18.0, 9.0, LAND_Z - LAKEBED_Z + 1.1)
    add_box(fh_plat["YMY_Marble"], fx + 28.0, fy - 33.0, LAKEBED_Z, 18.0, 9.0, LAND_Z - LAKEBED_Z + 1.1)
    merge_part_bmeshes("YMY_方壶胜境_临水月台", fh_plat, col_fh)

    build_chinese_hall(col_fh, "YMY_方壶胜境_中阁",   fx, fy + 2.0, LAND_Z, 28.0, 14.0, 5.2, 4.6, 1.5, "wudian", "YMY_YellowTile", double_eave=True, bays=5)
    build_chinese_hall(col_fh, "YMY_方壶胜境_东阁",   fx + 28.0, fy - 4.0, LAND_Z, 16.0, 11.0, 4.4, 3.8, 1.3, "xieshan", "YMY_YellowTile", double_eave=True, bays=3)
    build_chinese_hall(col_fh, "YMY_方壶胜境_西阁",   fx - 28.0, fy - 4.0, LAND_Z, 16.0, 11.0, 4.4, 3.8, 1.3, "xieshan", "YMY_YellowTile", double_eave=True, bays=3)
    build_chinese_hall(col_fh, "YMY_方壶胜境_琼华楼", fx, fy + 28.0, LAND_Z, 30.0, 12.0, 4.8, 4.0, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=7)

    # =========================================================================
    # 3. 西峰秀色 (真址: 舍卫城以北、廓然大公以西 (-380, 565), 背倚五老峰假山, 主殿+含韵斋+敞亭 [文献值])
    # =========================================================================
    xfx, xfy = -380.0, 565.0
    build_chinese_hall(col_nw, "YMY_西峰秀色_主殿",   xfx, xfy + 8.0, LAND_Z, 24.0, 11.5, 4.6, 3.4, 0.95, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_nw, "YMY_西峰秀色_含韵斋", xfx + 20.0, xfy - 10.0, LAND_Z, 16.0, 8.5, 3.8, 2.5, 0.75, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    build_chinese_hall(col_nw, "YMY_西峰秀色_西敞亭", xfx - 18.0, xfy - 10.0, LAND_Z, 10.0, 10.0, 3.6, 2.8, 0.7, "cuanjian", "YMY_GreenTile", bays=3)

    # =========================================================================
    # 4. 福海环岸诸景 (去除无根据方墙, 按临水敞厅/楼阁/书院格局区分 [推算/示意])
    # =========================================================================
    # 涵虚朗鉴 (雷峰夕照: 临湖重檐主阁 + 南北配亭)
    hx, hy = lm_xy(osm, "涵虚朗鉴", (332.11, 539.20))
    build_chinese_hall(col_fh, "YMY_涵虚朗鉴_主殿", hx, hy, LAND_Z, 26.0, 12.0, 4.8, 4.2, 1.0, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    build_chinese_hall(col_fh, "YMY_涵虚朗鉴_南亭", hx + 4.0, hy - 18.0, LAND_Z, 10.0, 10.0, 3.6, 2.8, 0.75, "cuanjian", "YMY_GreenTile", bays=3)

    # 接秀山房 / 别有洞天 / 夹镜鸣琴 / 平湖秋月 / 澡身浴德 (临水敞景, 不加封闭方墙)
    open_lakeside = [
        ("接秀山房", (375.90, 227.20), 22.0, 11.0, False, "YMY_GreyTile"),
        ("别有洞天", (348.80,  66.20), 20.0, 10.5, False, "YMY_GreyTile"),
        ("夹镜鸣琴", (129.30,  33.70), 24.0, 11.0, True,  "YMY_GreenTile"),
        ("平湖秋月", (-114.3, 595.40), 24.0, 11.5, False, "YMY_GreyTile"),
        ("澡身浴德", (-197.3, 440.00), 18.0, 10.0, True,  "YMY_GreyTile"),
    ]
    for label, fb, ml, md, dbl, tile in open_lakeside:
        cx, cy = lm_xy(osm, label, fb)
        build_chinese_hall(col_fh, f"YMY_{label}_主殿", cx, cy, LAND_Z, ml, md, 4.5, 4.0 if dbl else 3.0, 0.9, "xieshan", tile, double_eave=dbl, bays=5)

    # 廓然大公 (双鹤斋, 历史有院落围合) & 四宜书屋 (历史四合院书屋)
    for label, fb, ml, md, csz in [
        ("廓然大公", (-255.7, 566.90), 28.0, 13.0, (74.0, 66.0)),
        ("四宜书屋", (-49.70, 777.10), 22.0, 11.0, (56.0, 52.0)),
    ]:
        cx, cy = lm_xy(osm, label, fb)
        build_chinese_hall(col_fh, f"YMY_{label}_主殿", cx, cy + 6.0, LAND_Z, ml, md, 4.6, 3.2, 0.95, "xieshan", "YMY_GreyTile", bays=5)
        build_courtyard_enclosure(col_fh, f"YMY_{label}_院墙", cx, cy, LAND_Z, csz[0], csz[1], wall_h=2.8, gate_south=12.0)

    # =========================================================================
    # 5. 西北四十景核心节点 (万方安和, 淡泊宁静, 山高水长, 鸿慈永祜, 舍卫城等)
    # =========================================================================
    wx, wy = lm_xy(osm, "万方安和", (-893.41, 54.19))
    build_wanfang_anhe(col_nw, wx, wy)

    dx, dy = lm_xy(osm, "淡泊宁静", (-583.2, 300.6))
    build_danbo_ningjing(col_nw, dx, dy)

    sx, sy = lm_xy(osm, "山高水长", (-918.5, -196.3))
    build_chinese_hall(col_nw, "YMY_山高水长_主楼", sx, sy, LAND_Z, 42.0, 14.0, 5.2, 4.4, 1.1, "xieshan", "YMY_GreyTile", double_eave=True, bays=9, front_terrace=(36.0, 9.0))

    ayx, ayy = lm_xy(osm, "日光琳宇", (-989.6, 380.8))
    build_chinese_hall(col_nw, "YMY_鸿慈永祜_安佑宫主殿", ayx, ayy + 18.0, LAND_Z, 36.0, 18.0, 5.8, 5.2, 1.5, "wudian", "YMY_YellowTile", double_eave=True, bays=7, front_terrace=(34.0, 11.0))
    build_chinese_hall(col_nw, "YMY_鸿慈永祜_大宫门",     ayx, ayy - 42.0, LAND_Z, 22.0, 10.5, 4.6, 3.4, 1.0, "xieshan", "YMY_YellowTile", bays=5)
    build_courtyard_enclosure(col_nw, "YMY_鸿慈永祜_围墙", ayx, ayy - 6.0, LAND_Z, 96.0, 108.0, wall_h=3.6, cap_mat="YMY_YellowTile", gate_south=22.0)

    swx, swy = lm_xy(osm, "舍卫城", (-385.5, 410.5))
    build_chinese_hall(col_nw, "YMY_舍卫城_主殿", swx, swy + 8.0, LAND_Z, 24.0, 13.0, 5.0, 3.8, 1.1, "xieshan", "YMY_YellowTile", bays=5)
    build_courtyard_enclosure(col_nw, "YMY_舍卫城_城墙", swx, swy, LAND_Z, 68.0, 68.0, wall_h=4.2, thick=1.4, wall_mat="YMY_GreyWall", cap_mat="YMY_GreyTile", gate_south=10.0)

    # 其余西北四十景 (不统一套方墙, 按敞景/村居/书院做差异化组合 [示意])
    nw_others = [
        ("武陵春色", (-834.7, 137.5), 20.0, 10.0, False),
        ("月地云居", (-1114.6, 108.2), 22.0, 11.5, False),
        ("汇芳书院", (-983.0, 574.7), 24.0, 11.0, False),
        ("濂溪乐处", (-811.8, 484.3), 26.0, 12.0, False),
        ("北远山村", (-750.9, 716.8), 20.0, 10.0, False),
        ("多稼如云", (-657.3, 635.1), 22.0, 10.5, False),
        ("映水兰香", (-677.7, 224.7), 20.0, 10.5, False),
        ("坐石临流", (-428.5, 346.2), 20.0, 10.5, False),
        ("曲院风荷", (-280.8, -31.2), 22.0, 11.0, False),
        ("洞天深处", (-190.7, -256.0), 26.0, 12.0, False),
    ]
    for label, fb, ml, md, dbl in nw_others:
        cx, cy = lm_xy(osm, label, fb)
        build_chinese_hall(col_nw, f"YMY_{label}_主殿", cx, cy, LAND_Z, ml, md, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", double_eave=dbl, bays=5)

    out_path = MOD_DIR / "福海与四十景.blend"
    size = save_module(out_path)
    print(f"BUILT Y6 {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_fuhai_module()
