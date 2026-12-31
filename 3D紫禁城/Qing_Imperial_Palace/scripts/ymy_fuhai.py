"""Module 03 (Batch Y8): 福海诸景与西北四十景 (All remaining 40 views).
One building = one object, zero internal self-overlaps, true signature plans:
- 万方安和: 卍字形水上殿
- 澹泊宁静: 真“田”字形十字合院平面
- 汇芳书院: 真“眉月形”弧形书院平面
- 映水兰香 vs 武陵春色: 完全不同布局与形制
- 鸿慈永祜: 归位西北角 (-1135, 584.9)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAKEBED_Z,
    LAND_Z,
    MOD_DIR,
    add_box,
    add_hall_parts,
    add_terrace_balustrade_parts,
    build_arch_bridge,
    build_chinese_hall,
    build_corridor_obj,
    build_courtyard_enclosure,
    build_paifang_obj,
    build_pavilion_obj,
    build_wall_obj,
    clear_scene,
    get_or_create_collection,
    load_osm,
    merge_part_bmeshes,
    new_parts,
    save_module,
)


def lm_xy(osm, name, fallback):
    lm = osm["landmarks"].get(name)
    return (lm["x"], lm["y"]) if lm else fallback


def build_fuhai_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_03_Fuhai_40Views")
    col_fh = get_or_create_collection("YMY_福海诸景", col_root)
    col_nw = get_or_create_collection("YMY_西北诸景", col_root)

    # =========================================================================
    # 1. 蓬岛瑶台 (OSM 福海三岛: 中岛(90.9,340.2), 东岛(144.0,338.1), 西北岛(34.1,371.9))
    # =========================================================================
    # Y19 Stage B: 蓬岛瑶台中岛主殿增设前月台与东西汉白玉栏板（四十景图咏第20景《蓬岛瑶台》）
    p = new_parts()
    # Y22 Stage A 出处标注: 本文件各 front_terrace 月台/平台的具体尺寸均无考古或样式雷实测出处，统一标【示意尺寸】（月台构件本身是否有史料记载另见各批依据文档）。
    add_hall_parts(p, 92.0, 341.0, LAND_Z, 22.0, 11.0, 5.2, 3.8, 1.0, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, xumi=True, front_terrace=(14.4, 3.4), stairs="triple", bays=7, col_r=0.22, dashi_doukou=0.08, dashi_cai=3)
    add_terrace_balustrade_parts(p, 92.0, 341.0, LAND_Z, 22.0, 11.0, 5.2, 1.0, 14.4, 3.4, rail_h=0.86, rail_t=0.29, south_segments=True, side_pedestals=(1.30, 1.30, 1.12, 5.0), dashi_doukou=0.08, dashi_cai=3)
    merge_part_bmeshes("YMY_蓬岛瑶台_中岛主殿", p, col_fh)
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_中岛南殿", 92.0, 323.0, LAND_Z, 15.0, 7.5, 3.9, 2.5, 0.75, "xieshan", "YMY_YellowTile", bays=5, stairs=False, true_xieshan=True, verandah="front", col_r=0.18)
    build_corridor_obj(col_fh, "YMY_蓬岛瑶台_中岛东廊", (106.57, 324.0), (106.57, 333.0), LAND_Z, 2.2, 2.9, "YMY_YellowTile", roof_type="juanpeng", wall_back=True)
    build_corridor_obj(col_fh, "YMY_蓬岛瑶台_中岛西廊", (77.43, 324.0), (77.43, 333.0), LAND_Z, 2.2, 2.9, "YMY_YellowTile", roof_type="juanpeng", bench=True)
    build_pavilion_obj(col_fh, "YMY_蓬岛瑶台_东小岛亭", 143.0, 338.0, LAND_Z, radius=6.2, eave_h=4.4, roof_h=3.4, platform_h=0.9, sides=8, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)
    build_pavilion_obj(col_fh, "YMY_蓬岛瑶台_西小岛主亭", 34.0, 372.0, LAND_Z, radius=5.2, eave_h=3.8, roof_h=2.8, platform_h=0.8, sides=6, tile_mat="YMY_YellowTile", xumi=True, railing=True)
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_西小岛轩", 34.0, 384.0, LAND_Z, 10.0, 5.5, 3.4, 2.1, 0.6, "juanpeng", "YMY_YellowTile", bays=3, xumi=True, verandah="front", stairs=False, col_r=0.16)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_东岛桥", (114.0, 339.0), (132.0, 338.5), width=3.8, arch_h=1.5, z0=LAND_Z)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_西岛桥", (70.0, 353.0), (47.0, 366.0), width=3.8, arch_h=1.6, z0=LAND_Z)

    # =========================================================================
    # 2. 方壶胜境 (OSM: 279.6, 740.0) — 山字三阁 + 临水月台
    # =========================================================================
    fx, fy = lm_xy(osm, "方壶胜境", (279.6, 740.0))
    build_chinese_hall(col_fh, "YMY_方壶胜境_中阁", fx, fy + 8.0, LAND_Z, 24.0, 11.5, 5.4, 3.9, 1.1, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, xumi=True, baosha="front", stairs="triple", bays=7, col_r=0.24, dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_fh, "YMY_方壶胜境_东阁", fx + 24.0, fy + 14.0, LAND_Z, 13.0, 8.0, 4.4, 2.9, 0.9, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, bays=3, col_r=0.18)
    build_chinese_hall(col_fh, "YMY_方壶胜境_西阁", fx - 24.0, fy + 2.0, LAND_Z, 13.0, 8.0, 4.4, 2.9, 0.9, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, bays=3, col_r=0.18)
    build_chinese_hall(col_fh, "YMY_方壶胜境_后殿", fx, fy + 28.0, LAND_Z, 22.0, 10.0, 4.6, 3.1, 0.9, "xieshan", "YMY_YellowTile", bays=5, stairs=False, true_xieshan=True, verandah="front_back", col_r=0.22)
    # 方壶胜境临水大月台 (四十景图咏第22景: 双层须弥临水月台 + 汉白玉石栏板 + 南出三踏跺码头)
    p = new_parts()
    add_box(p["YMY_Marble"], fx, fy - 22.0, LAKEBED_Z, 34.0, 12.0, 0.85)
    add_box(p["YMY_Marble"], fx, fy - 22.0, LAKEBED_Z + 0.8504, 33.2, 11.2, 0.45)
    z_rail = LAKEBED_Z + 1.3008
    # E/W marble balustrades + S balustrades split for triple water-dock landings
    add_box(p["YMY_Marble"], fx - 16.2, fy - 22.0, z_rail, 0.36, 10.6, 0.85)
    add_box(p["YMY_Marble"], fx + 16.2, fy - 22.0, z_rail, 0.36, 10.6, 0.85)
    for sx_s in (-1.0, 1.0):
        add_box(p["YMY_Marble"], fx + sx_s * 10.8, fy - 27.3, z_rail, 9.6, 0.36, 0.85)
    # Central & flanking water-dock steps on south edge (strict 0.5mm clearance)
    add_box(p["YMY_Marble"], fx, fy - 28.8004, LAKEBED_Z, 5.4, 1.6, 0.95)
    add_box(p["YMY_Marble"], fx - 9.0, fy - 28.8004, LAKEBED_Z, 3.2, 1.6, 0.95)
    add_box(p["YMY_Marble"], fx + 9.0, fy - 28.8004, LAKEBED_Z, 3.2, 1.6, 0.95)
    merge_part_bmeshes("YMY_方壶胜境_临水月台", p, col_fh)

    # =========================================================================
    # 3. 福海周边其余诸景 (涵虚朗鉴、接秀山房、别有洞天、夹镜鸣琴、平湖秋月、廓然大公、澡身浴德、四宜书屋、曲院风荷)
    # =========================================================================
    hx, hy = lm_xy(osm, "涵虚朗鉴", (345.0, 380.0))
    # Y19 Stage B: 涵虚朗鉴主殿增设前月台与临湖汉白玉栏板（四十景图咏第19景《涵虚朗鉴》）
    p = new_parts()
    add_hall_parts(p, hx, hy, LAND_Z, 21.0, 10.0, 4.6, 3.1, 0.9, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, xumi=True, baosha="front", front_terrace=(13.6, 3.4), stairs="triple", bays=5, rot_z=math.pi * 0.5, col_r=0.22, dashi_doukou=0.08, dashi_cai=3)
    add_terrace_balustrade_parts(p, hx, hy, LAND_Z, 21.0, 10.0, 4.6, 0.9, 13.6, 3.4, rot_z=math.pi * 0.5, baosha="front", rail_h=0.84, rail_t=0.28, south_segments=True, dashi_doukou=0.08, dashi_cai=3)
    merge_part_bmeshes("YMY_涵虚朗鉴_主殿", p, col_fh)
    build_pavilion_obj(col_fh, "YMY_涵虚朗鉴_南亭", hx + 2.0, hy - 19.0, LAND_Z, radius=4.2, eave_h=3.5, roof_h=2.5, sides=6, tile_mat="YMY_GreyTile", railing=True)
    build_chinese_hall(col_fh, "YMY_涵虚朗鉴_北书轩", hx + 2.0, hy + 19.0, LAND_Z, 11.0, 6.0, 3.4, 2.2, 0.65, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, verandah="front", col_r=0.16)

    jx, jy = lm_xy(osm, "接秀山房", (325.0, 145.0))
    # Y19 Stage B: 接秀山房主殿前月台增设汉白玉石栏板（四十景图咏第24景《接秀山房》）
    p = new_parts()
    add_hall_parts(p, jx, jy, LAND_Z, 18.0, 9.0, 4.2, 2.7, 0.8, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front", front_terrace=(11.5, 3.2), col_r=0.20)
    add_terrace_balustrade_parts(p, jx, jy, LAND_Z, 18.0, 9.0, 4.2, 0.8, 11.5, 3.2, rail_h=0.82, rail_t=0.27, south_segments=True)
    merge_part_bmeshes("YMY_接秀山房_主殿", p, col_fh)
    build_pavilion_obj(col_fh, "YMY_接秀山房_揽翠亭", jx + 16.8, jy + 4.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile", double_eave=True, railing=True)

    byx, byy = lm_xy(osm, "别有洞天", (225.0, 50.0))
    build_chinese_hall(col_fh, "YMY_别有洞天_主殿", byx, byy, LAND_Z, 16.0, 8.5, 4.0, 2.6, 0.75, "juanpeng", "YMY_GreyTile", bays=5, xumi=True, baosha="front", verandah="front", stairs="front_back", col_r=0.18)
    build_chinese_hall(col_fh, "YMY_别有洞天_配房", byx + 19.0, byy + 6.0, LAND_Z, 10.0, 5.8, 3.3, 2.0, 0.6, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, col_r=0.16)

    jjx, jjy = lm_xy(osm, "夹镜鸣琴", (85.0, 38.0))
    build_chinese_hall(col_fh, "YMY_夹镜鸣琴_主楼", jjx, jjy, LAND_Z, 17.0, 8.5, 4.4, 2.8, 0.8, "xieshan", "YMY_GreenTile", two_story=True, true_xieshan=True, xumi=True, baosha="front", bays=5, col_r=0.20, dashi_doukou=0.064, dashi_cai=3)
    build_pavilion_obj(col_fh, "YMY_夹镜鸣琴_鸣琴亭", jjx - 16.0, jjy + 2.0, LAND_Z, radius=4.0, eave_h=3.3, roof_h=2.4, sides=8, tile_mat="YMY_GreenTile", double_eave=True, railing=True)

    phx, phy = lm_xy(osm, "平湖秋月", (-110.0, 625.0))
    # Y19 Stage B: 平湖秋月主殿临湖月台增设观月汉白玉石栏板（四十景图咏第18景《平湖秋月》）
    p = new_parts()
    add_hall_parts(p, phx, phy, LAND_Z, 19.0, 9.5, 4.4, 2.9, 0.85, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front_back", front_terrace=(11.4, 3.0), col_r=0.20)
    add_terrace_balustrade_parts(p, phx, phy, LAND_Z, 19.0, 9.5, 4.4, 0.85, 11.4, 3.0, rail_h=0.80, rail_t=0.26, south_segments=True)
    merge_part_bmeshes("YMY_平湖秋月_主殿", p, col_fh)
    build_pavilion_obj(col_fh, "YMY_平湖秋月_秋月亭", phx + 16.0, phy - 4.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreyTile", railing=True)

    krx, kry = lm_xy(osm, "廓然大公", (15.0, 745.0))
    build_chinese_hall(col_fh, "YMY_廓然大公_双鹤斋", krx, kry, LAND_Z, 22.0, 10.5, 4.6, 3.1, 0.9, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, xumi=True, verandah="front_back", stairs="triple", bays=5, col_r=0.20, dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_fh, "YMY_廓然大公_东配殿", krx + 19.0, kry - 5.0, LAND_Z, 12.0, 6.2, 3.5, 2.2, 0.65, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_chinese_hall(col_fh, "YMY_廓然大公_西配殿", krx - 2.0, kry - 20.0, LAND_Z, 12.0, 6.2, 3.5, 2.2, 0.65, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)

    zsx, zsy = lm_xy(osm, "澡身浴德", (-215.0, 360.0))
    # Y19 Stage B: 澡身浴德澄虚榭临水月台增设汉白玉石栏板（四十景图咏第17景《澡身浴德》）
    p = new_parts()
    add_hall_parts(p, zsx, zsy, LAND_Z, 18.0, 9.0, 4.2, 2.8, 0.8, "juanpeng", "YMY_GreyTile", bays=5, rot_z=math.pi * 0.5, xumi=True, verandah="front", front_terrace=(11.0, 3.0), stairs="triple", col_r=0.18)
    add_terrace_balustrade_parts(p, zsx, zsy, LAND_Z, 18.0, 9.0, 4.2, 0.8, 11.0, 3.0, rot_z=math.pi * 0.5, rail_h=0.78, rail_t=0.26, south_segments=True)
    merge_part_bmeshes("YMY_澡身浴德_澄虚榭", p, col_fh)
    build_pavilion_obj(col_fh, "YMY_澡身浴德_临水亭", zsx - 15.0, zsy + 2.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile", railing=True)

    syx, syy = lm_xy(osm, "四宜书屋", (-215.0, 130.0))
    build_chinese_hall(col_fh, "YMY_四宜书屋_主殿", syx, syy, LAND_Z, 24.0, 11.5, 4.5, 3.2, 0.9, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, baosha="front", verandah="front_back", col_r=0.20)
    build_chinese_hall(col_fh, "YMY_四宜书屋_后轩", syx, syy + 17.0, LAND_Z, 18.0, 9.0, 4.0, 2.7, 0.8, "juanpeng", "YMY_GreyTile", bays=5, stairs=False, verandah="front", col_r=0.16)

    qyx, qyy = (-340.0, -30.0)
    build_chinese_hall(col_fh, "YMY_曲院风荷_主殿", qyx, qyy, LAND_Z, 18.0, 9.0, 4.2, 2.8, 0.8, "xieshan", "YMY_GreenTile", bays=5, true_xieshan=True, verandah="front", front_terrace=(11.2, 3.2), col_r=0.20)
    build_pavilion_obj(col_fh, "YMY_曲院风荷_风荷亭", qyx - 16.0, qyy, LAND_Z, radius=4.0, eave_h=3.3, roof_h=2.4, sides=6, tile_mat="YMY_GreenTile", railing=True)

    # =========================================================================
    # 4. 西北特征诸景 (R4 重点: 万方安和卍字殿、澹泊宁静真田字房、汇芳书院真眉月形、映水兰香≠武陵春色!)
    # =========================================================================
    # 4.1 万方安和 (OSM: -893.4, 54.2) — 标志性水上卍字形殿 (4 臂错落无自交!)
    wfx, wfy = lm_xy(osm, "万方安和", (-893.4, 54.2))
    p = new_parts()
    # Central core 9x9 + 4 swastika arms strictly non-overlapping (1 cm seam!)
    add_box(p["YMY_Marble"], wfx, wfy, LAKEBED_Z, 9.0, 9.0, 1.3)
    add_box(p["YMY_RedWall"], wfx, wfy, LAKEBED_Z + 1.3004, 8.2, 8.2, 4.0)
    add_box(p["YMY_YellowTile"], wfx, wfy, LAKEBED_Z + 5.3008, 8.9, 8.9, 1.25)
    add_box(p["YMY_YellowTile"], wfx, wfy, LAKEBED_Z + 6.5512, 6.2, 6.2, 0.95)
    add_box(p["YMY_YellowTile"], wfx, wfy, LAKEBED_Z + 7.5016, 2.8, 2.8, 0.65)
    # 4 L-shaped swastika wings (N->E, E->S, S->W, W->N)
    wings = [
        (0.0, 9.1, 6.0, 9.0), (5.6, 11.6, 5.0, 4.0),   # N arm + E hook
        (9.1, 0.0, 9.0, 6.0), (11.6, -5.6, 4.0, 5.0),  # E arm + S hook
        (0.0, -9.1, 6.0, 9.0), (-5.6, -11.6, 5.0, 4.0),# S arm + W hook
        (-9.1, 0.0, 9.0, 6.0), (-11.6, 5.6, 4.0, 5.0), # W arm + N hook
    ]
    for ox, oy, sx, sy in wings:
        add_box(p["YMY_Marble"], wfx + ox, wfy + oy, LAKEBED_Z, sx, sy, 1.3)
        add_box(p["YMY_RedWall"], wfx + ox, wfy + oy, LAKEBED_Z + 1.3004, sx - 0.6, sy - 0.6, 3.6)
        add_box(p["YMY_YellowTile"], wfx + ox, wfy + oy, LAKEBED_Z + 4.9008, sx - 0.1, sy - 0.1, 0.95)
        add_box(p["YMY_YellowTile"], wfx + ox, wfy + oy, LAKEBED_Z + 5.8512, sx - 1.6, sy - 1.6, 0.65)
    merge_part_bmeshes("YMY_万方安和_卍字殿", p, col_nw)

    # 4.2 澹泊宁静 (OSM: -583.2, 300.4) — 真“田”字形十字合院大殿 (中心殿 + 十字四翼 + 四角围房!)
    # Y19 Stage A: 同步执行清式无斗栱法则：上出 = 0.30 × eave_h，下出 = 0.80 × 上出，回水 = +0.20 × 上出 > 0
    dbx, dby = lm_xy(osm, "淡泊宁静", (-583.2, 300.4))
    p = new_parts()
    # Central square pavilion (center of 田, eave_h=4.2 -> shangchu=1.26, xiachu=1.008, huishui=+0.252)
    c_sc, c_xc = 0.30 * 4.2, 0.80 * 0.30 * 4.2
    add_box(p["YMY_Marble"], dbx, dby, LAND_Z, 7.4 + 2.0 * c_xc, 7.4 + 2.0 * c_xc, 0.9)
    add_box(p["YMY_RedWall"], dbx, dby, LAND_Z + 0.9004, 7.4, 7.4, 4.2)
    add_box(p["YMY_GreyTile"], dbx, dby, LAND_Z + 5.1008, 7.4 + 2.0 * c_sc, 7.4 + 2.0 * c_sc, 2.6)
    # 4 axial arms of the inner cross (+, eave_h=3.5 -> shangchu=1.05, xiachu=0.84, huishui=+0.21)
    a_sc, a_xc = 0.30 * 3.5, 0.80 * 0.30 * 3.5
    for ox, oy, wx, wy in [(0, 9.3, 4.3, 6.4), (0, -9.3, 4.3, 6.4), (9.3, 0, 6.4, 4.3), (-9.3, 0, 6.4, 4.3)]:
        add_box(p["YMY_Marble"], dbx + ox, dby + oy, LAND_Z, wx + 2.0 * a_xc, wy + 2.0 * a_xc, 0.85)
        add_box(p["YMY_RedWall"], dbx + ox, dby + oy, LAND_Z + 0.8504, wx, wy, 3.5)
        add_box(p["YMY_GreyTile"], dbx + ox, dby + oy, LAND_Z + 4.3508, wx + 2.0 * a_sc, wy + 2.0 * a_sc, 1.6)
    # Outer square frame of 田 (eave_h=3.4 -> shangchu=1.02, xiachu=0.816, huishui=+0.204)
    o_sc, o_xc = 0.30 * 3.4, 0.80 * 0.30 * 3.4
    for ox, oy, wx, wy in [
        (0, 16.5, 34.4, 3.6), (0, -16.5, 34.4, 3.6),
        (16.5, 0, 3.6, 25.0), (-16.5, 0, 3.6, 25.0),
    ]:
        add_box(p["YMY_Marble"], dbx + ox, dby + oy, LAND_Z, wx + 2.0 * o_xc, wy + 2.0 * o_xc, 0.8)
        add_box(p["YMY_RedWall"], dbx + ox, dby + oy, LAND_Z + 0.8004, wx, wy, 3.4)
        add_box(p["YMY_GreyTile"], dbx + ox, dby + oy, LAND_Z + 4.2008, wx + 2.0 * o_sc, wy + 2.0 * o_sc, 1.5)
    merge_part_bmeshes("YMY_淡泊宁静_田字房", p, col_nw)
    build_chinese_hall(col_nw, "YMY_澹泊宁静_后殿", dbx, dby + 30.0, LAND_Z, 18.0, 8.5, 4.0, 2.6, 0.75, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front", stairs=False)

    # 4.3 汇芳书院 (OSM: -982.9, 574.7; 四十景图第36景 + 待核初编档号) — 眉月正轩/东西眉月轩/月角亭/北墙 + 新增后二层翠照楼 (7对象)
    hfx, hfy = lm_xy(osm, "汇芳书院", (-982.9, 574.7))
    build_chinese_hall(col_nw, "YMY_汇芳书院_眉月正轩", hfx, hfy + 6.0, LAND_Z, 18.0, 8.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, baosha="front", verandah="front", col_r=0.20)
    build_chinese_hall(col_nw, "YMY_汇芳书院_翠照楼", hfx, hfy + 25.5, LAND_Z, 21.2, 9.6, 4.9, 3.2, 0.92, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=5, stairs=False, col_r=0.20)
    build_chinese_hall(col_nw, "YMY_汇芳书院_东眉月轩", hfx + 22.0, hfy - 3.0, LAND_Z, 12.4, 6.4, 3.65, 2.35, 0.72, "juanpeng", "YMY_GreyTile", rot_z=-0.48, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_chinese_hall(col_nw, "YMY_汇芳书院_西眉月轩", hfx - 22.0, hfy - 3.0, LAND_Z, 11.6, 6.0, 3.45, 2.2, 0.68, "juanpeng", "YMY_GreyTile", rot_z=0.48, bays=3, stairs=False, col_r=0.16)
    build_pavilion_obj(col_nw, "YMY_汇芳书院_东月角亭", hfx + 33.5, hfy - 12.5, LAND_Z, radius=4.0, eave_h=3.45, roof_h=2.45, sides=6, tile_mat="YMY_GreyTile", railing=True)
    build_pavilion_obj(col_nw, "YMY_汇芳书院_西月角亭", hfx - 33.5, hfy - 12.5, LAND_Z, radius=3.8, eave_h=3.3, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile", railing=True)
    arc_pts = [(hfx + 38.0 * math.cos(math.radians(a)), hfy - 12.0 + 48.0 * math.sin(math.radians(a))) for a in range(15, 166, 25)]
    build_wall_obj(col_nw, "YMY_汇芳书院_眉月北墙", arc_pts, LAND_Z, wall_h=2.8, thick=0.55, closed=False)

    # 4.4 映水兰香 (OSM: -677.6, 224.7; 四十景图第27景) — 兰香轩正殿/水月亭/北画舫斋/东赏荷轩/西竹廊 (5对象)
    ysx, ysy = lm_xy(osm, "映水兰香", (-677.6, 224.7))
    build_chinese_hall(col_nw, "YMY_映水兰香_兰香轩", ysx, ysy, LAND_Z, 16.4, 8.2, 3.9, 2.5, 0.74, "xieshan", "YMY_GreyTile", bays=5, front_terrace=(10.4, 3.4), true_xieshan=True, verandah="front", col_r=0.20)
    build_pavilion_obj(col_nw, "YMY_映水兰香_水月亭", ysx - 16.5, ysy - 4.5, LAND_Z, radius=3.7, eave_h=3.25, roof_h=2.25, sides=6, tile_mat="YMY_GreenTile", xumi=True, railing=True)
    build_chinese_hall(col_nw, "YMY_映水兰香_北画舫斋", ysx + 8.5, ysy + 16.5, LAND_Z, 13.2, 6.4, 3.5, 2.15, 0.64, "juanpeng", "YMY_GreyTile", rot_z=-0.22, bays=3, verandah="front", front_terrace=(8.0, 2.2), stairs=False, col_r=0.16)
    build_chinese_hall(col_nw, "YMY_映水兰香_东赏荷轩", ysx + 16.5, ysy - 3.5, LAND_Z, 10.6, 5.8, 3.35, 2.05, 0.62, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_corridor_obj(col_nw, "YMY_映水兰香_西竹廊", (ysx - 14.31, ysy + 5.0), (ysx - 14.31, ysy + 17.5), LAND_Z, width=2.1, h=2.8, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 4.5 武陵春色 (OSM: -834.6, 137.4; 四十景图第29景) — 壶中天殿/石洞门/东西桃花轩/北山桃花亭/西曲廊 (6对象)
    wlx, wly = lm_xy(osm, "武陵春色", (-834.6, 137.4))
    build_chinese_hall(col_nw, "YMY_武陵春色_壶中天殿", wlx, wly + 2.0, LAND_Z, 17.8, 9.8, 4.55, 3.05, 0.86, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, verandah="front", bays=5, col_r=0.20)
    build_chinese_hall(col_nw, "YMY_武陵春色_石洞门", wlx, wly - 17.5, LAND_Z, 11.4, 6.2, 3.65, 2.25, 0.66, "yingshan", "YMY_GreyTile", bays=3, xumi=True, verandah="front_back", stairs="front_back")
    build_chinese_hall(col_nw, "YMY_武陵春色_东桃花轩", wlx + 18.0, wly - 4.0, LAND_Z, 11.4, 6.1, 3.45, 2.1, 0.64, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_chinese_hall(col_nw, "YMY_武陵春色_西桃花轩", wlx - 18.0, wly - 4.0, LAND_Z, 10.8, 5.8, 3.3, 2.0, 0.60, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)
    build_pavilion_obj(col_nw, "YMY_武陵春色_北山桃花亭", wlx, wly + 20.5, LAND_Z, radius=4.35, eave_h=3.6, roof_h=2.7, sides=8, tile_mat="YMY_GreyTile", railing=True)
    build_corridor_obj(col_nw, "YMY_武陵春色_桃源西廊", (wlx - 18.0, wly + 2.50), (wlx - 18.0, wly + 19.0), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # =========================================================================
    # 5. 西北其余诸景 (Y11 Part 2 精修: 日天琳宇/水木明瑟/鱼跃鸢飞/月地云居/北远山村/多稼如云/洞天深处)
    # =========================================================================
    sgx, sgy = lm_xy(osm, "山高水长", (-918.4, -196.4))
    # Y21 Stage B: 山高水长二层九间主楼既有阅武月台补三面汉白玉栏板、东西灯座与中央阅武御座石台（四十景图咏第13景《山高水长》）
    p = new_parts()
    add_hall_parts(p, sgx, sgy, LAND_Z, 30.0, 12.5, 5.6, 3.6, 1.0, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, xumi=True, verandah="front_back", front_terrace=(18.0, 5.5), stairs="triple", bays=9, dashi_doukou=0.08, dashi_cai=3)
    add_terrace_balustrade_parts(p, sgx, sgy, LAND_Z, 30.0, 12.5, 5.6, 1.0, 18.0, 5.5, rail_h=0.90, rail_t=0.32, south_segments=True, side_pedestals=(1.60, 1.60, 1.38, 6.6), dashi_doukou=0.08, dashi_cai=3)
    _sg_ft_cy = sgy - (0.48 * 12.5 + 0.80 * 24.0 * 0.08 + 2.75 + 0.0004)
    add_box(p["YMY_Marble"], sgx, _sg_ft_cy, LAND_Z + 1.0004, 3.65, 2.45, 0.42)
    merge_part_bmeshes("YMY_山高水长_主楼", p, col_nw)
    build_chinese_hall(col_nw, "YMY_山高水长_东配房", sgx + 25.0, sgy - 8.0, LAND_Z, 14.0, 6.5, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)
    build_chinese_hall(col_nw, "YMY_山高水长_西配房", sgx - 25.0, sgy - 8.0, LAND_Z, 14.0, 6.5, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)

    # 舍卫城（Y21 Stage A 依清《日下旧闻考》与北京市文物局《圆明园舍卫城初探》更名并撤回Y19无依据月台）：
    # 史料载城内中轴由南至北为：南城门 → 寿国寿民殿 → 仁慈殿 → 普福宫 → 最胜阁；无样式雷内部细图，考古仅揭露南城门。
    # 冻结292对象清单下保留城墙及中轴前/主两殿，布局与20m间距标为【示意（无锚点）】，0挪楼、0缩斗口。
    swx, swy = lm_xy(osm, "舍卫城", (-412.8, 520.0))
    build_courtyard_enclosure(col_nw, "YMY_舍卫城_城墙", swx, swy, LAND_Z, 52.0, 56.0, wall_h=4.2, thick=0.9, wall_mat="YMY_GreyWall", gate_south=8.0)
    # 撤回Y19无依据增设的前出月台front_terrace=(14.5, 3.8)及月台栏板，三出陛直接落于须弥座
    build_chinese_hall(col_nw, "YMY_舍卫城_仁慈殿", swx, swy + 4.0, LAND_Z, 22.0, 11.5, 5.0, 3.4, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=6)
    build_chinese_hall(col_nw, "YMY_舍卫城_寿国寿民殿", swx, swy - 16.0, LAND_Z, 16.0, 8.0, 4.0, 2.6, 0.8, "xieshan", "YMY_YellowTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="front_back", dashi_doukou=0.064, dashi_cai=3)

    xfx, xfy = lm_xy(osm, "含韵斋", (-412.8, 636.8))
    build_chinese_hall(col_nw, "YMY_西峰秀色_含韵斋", xfx, xfy, LAND_Z, 19.0, 9.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, baosha="front", verandah="front", stairs="front_back")
    build_pavilion_obj(col_nw, "YMY_西峰秀色_花港亭", xfx + 16.0, xfy - 5.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreyTile", double_eave=True, xumi=True, railing=True)

    # 鸿慈永祜 (安佑宫, 西北角 -1135, 584.9)
    hcx, hcy = (-1135.0, 584.9)
    build_courtyard_enclosure(col_nw, "YMY_鸿慈永祜_宫墙", hcx, hcy, LAND_Z, 68.0, 74.0, wall_h=3.8, thick=0.8, gate_south=10.0)
    # Y19 Stage B: 安佑宫九间重檐庑殿大殿月台增设三面汉白玉栏板与东西焚帛铜鼎须弥座（四十景图咏第26景《鸿慈永祜》）
    p = new_parts()
    add_hall_parts(p, hcx, hcy + 10.0, LAND_Z, 30.0, 15.0, 6.0, 4.2, 1.25, "wudian", "YMY_YellowTile", double_eave=True, bays=9, front_terrace=(22.0, 7.0), xumi=True, verandah="front_back", stairs="triple", dashi_doukou=0.096, dashi_cai=9)
    add_terrace_balustrade_parts(p, hcx, hcy + 10.0, LAND_Z, 30.0, 15.0, 6.0, 1.25, 22.0, 7.0, rail_h=0.94, rail_t=0.33, south_segments=True, side_pedestals=(1.70, 1.70, 1.42, 7.8), dashi_doukou=0.096, dashi_cai=9)
    merge_part_bmeshes("YMY_鸿慈永祜_安佑宫大殿", p, col_nw)
    build_chinese_hall(col_nw, "YMY_鸿慈永祜_大宫门", hcx, hcy - 26.0, LAND_Z, 20.0, 9.5, 4.6, 3.0, 0.9, "xieshan", "YMY_YellowTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=3)
    # 安佑宫御路四柱三间七楼琉璃牌坊 (四十景图咏第26景《鸿慈永祜》+ 遗址现存望柱石雕资料: 须弥石基+四石柱+三明间额枋+七楼重檐黄琉璃庑殿顶)
    p = new_parts()
    GAP = 0.0004
    pf_y = hcy - 44.0
    add_box(p["YMY_Marble"], hcx, pf_y, LAND_Z, 13.6, 2.8, 0.42)
    add_box(p["YMY_Marble"], hcx, pf_y, LAND_Z + 0.42 + GAP, 12.8, 2.2, 0.30)
    z_col = LAND_Z + 0.72 + 2.0 * GAP
    for ox in (-5.4, -2.0, 2.0, 5.4):
        add_box(p["YMY_Marble"], hcx + ox, pf_y, z_col, 0.68, 0.68, 5.1)
    z_b = z_col + 5.1 + GAP
    add_box(p["YMY_RedWood"], hcx, pf_y, z_b, 11.8, 0.60, 0.62)
    # 中明楼(正楼) + 两次楼 + 两边楼 + 两梢楼 (七楼错落重檐)
    z_r1 = z_b + 0.62 + GAP
    add_box(p["YMY_YellowTile"], hcx, pf_y, z_r1, 4.4, 1.55, 0.58)
    add_box(p["YMY_YellowTile"], hcx, pf_y, z_r1 + 0.58 + GAP, 3.6, 0.95, 0.48)
    add_box(p["YMY_Gold"], hcx, pf_y, z_r1 + 1.06 + 2.0 * GAP, 2.8, 0.34, 0.32)
    for sx_s in (-1.0, 1.0):
        add_box(p["YMY_YellowTile"], hcx + sx_s * 3.7, pf_y, z_r1, 2.6, 1.25, 0.46)
        add_box(p["YMY_YellowTile"], hcx + sx_s * 3.7, pf_y, z_r1 + 0.46 + GAP, 2.0, 0.72, 0.34)
        add_box(p["YMY_YellowTile"], hcx + sx_s * 5.65, pf_y, z_r1, 1.15, 1.05, 0.38)
    merge_part_bmeshes("YMY_鸿慈永祜_琉璃牌坊", p, col_nw)

    # 日天琳宇 (OSM 日光琳宇: -989.5, 380.7; 四十景图第33景 + 待核初编档号) — 前后两进重檐佛楼+东西佛堂+南山门+东游廊 (6对象)
    rtx, rty = lm_xy(osm, "日光琳宇", (-989.5, 380.7))
    build_chinese_hall(col_nw, "YMY_日天琳宇_主佛楼", rtx, rty, LAND_Z, 20.8, 10.8, 5.2, 3.5, 0.96, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, xumi=True, stairs="triple", bays=5, front_terrace=(13.0, 4.0), col_r=0.22, dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_nw, "YMY_日天琳宇_后大佛楼", rtx, rty + 22.5, LAND_Z, 24.4, 11.6, 5.6, 3.8, 1.04, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, xumi=True, bays=7, stairs=False, col_r=0.24, dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_nw, "YMY_日天琳宇_南山门", rtx, rty - 21.5, LAND_Z, 13.8, 7.2, 4.0, 2.6, 0.80, "xieshan", "YMY_YellowTile", bays=3, true_xieshan=True, stairs="front_back", col_r=0.20)
    build_chinese_hall(col_nw, "YMY_日天琳宇_东佛堂", rtx + 20.5, rty - 2.0, LAND_Z, 12.6, 6.4, 3.7, 2.35, 0.72, "yingshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.18)
    build_chinese_hall(col_nw, "YMY_日天琳宇_西佛堂", rtx - 20.5, rty - 2.0, LAND_Z, 12.6, 6.4, 3.7, 2.35, 0.72, "yingshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.18)
    build_corridor_obj(col_nw, "YMY_日天琳宇_东经廊", (rtx + 20.5, rty + 5.65), (rtx + 20.5, rty + 20.5), LAND_Z, width=2.3, h=2.95, tile_mat="YMY_YellowTile", roof_type="juanpeng", wall_back=True)

    # 水木明瑟 (干地位置 (-500, 290), 南6m临水故向北/东/西展开; 四十景图第28景 + 待核初编档号) — 风扇殿/水法亭/水车闸房/清音书轩/北曲廊 (5对象)
    build_chinese_hall(col_nw, "YMY_水木明瑟_风扇殿", -500.0, 294.5, LAND_Z, 17.4, 8.8, 4.1, 2.7, 0.78, "xieshan", "YMY_GreyTile", bays=5, front_terrace=(10.5, 3.2), true_xieshan=True, verandah="front", col_r=0.20)
    build_pavilion_obj(col_nw, "YMY_水木明瑟_水法亭", -481.5, 294.5, LAND_Z, radius=3.9, eave_h=3.3, roof_h=2.35, sides=6, tile_mat="YMY_GreenTile", double_eave=True, xumi=True, railing=True)
    build_chinese_hall(col_nw, "YMY_水木明瑟_水车闸房", -500.0, 311.5, LAND_Z, 11.8, 6.2, 3.4, 2.1, 0.65, "yingshan", "YMY_GreyTile", bays=3, xumi=True, verandah="front", stairs=False)
    build_chinese_hall(col_nw, "YMY_水木明瑟_清音书轩", -518.5, 300.0, LAND_Z, 13.4, 6.8, 3.65, 2.3, 0.70, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_corridor_obj(col_nw, "YMY_水木明瑟_北曲廊", (-484.0, 304.14), (-484.0, 316.0), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 鱼跃鸢飞 (干地位置 (-435, 730); 四十景图第31景 + 待核初编档号) — 四面出抱厦方殿+东西翼轩+南临水方亭+北游廊 (5对象)
    yyx, yyy = (-435.0, 730.0)
    build_chinese_hall(col_nw, "YMY_鱼跃鸢飞_主殿", yyx, yyy, LAND_Z, 15.6, 15.6, 4.9, 3.7, 0.88, "cuanjian", "YMY_YellowTile", bays=3, baosha="four", xumi=True, col_r=0.22, dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_nw, "YMY_鱼跃鸢飞_东翼轩", yyx + 18.5, yyy, LAND_Z, 11.6, 6.2, 3.5, 2.2, 0.64, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_chinese_hall(col_nw, "YMY_鱼跃鸢飞_西翼轩", yyx - 18.5, yyy, LAND_Z, 11.6, 6.2, 3.5, 2.2, 0.64, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)
    build_pavilion_obj(col_nw, "YMY_鱼跃鸢飞_南临水亭", yyx, yyy - 22.5, LAND_Z, radius=4.1, eave_h=3.45, roof_h=2.55, sides=4, tile_mat="YMY_YellowTile", railing=True)
    build_corridor_obj(col_nw, "YMY_鱼跃鸢飞_北游廊", (yyx - 10.0, yyy + 17.314), (yyx + 10.0, yyy + 17.314), LAND_Z, width=2.25, h=2.9, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 月地云居 (OSM: -1114.5, 108.1; 四十景图第25景 + 待核初编档号) — 山门/主佛殿/后藏经楼/东西僧房/东钟亭 (6对象)
    ydx, ydy = lm_xy(osm, "月地云居", (-1114.5, 108.1))
    # Y21 Stage B: 月地云居主佛殿既有月台补三面汉白玉栏板、东西香炉座与中央石须弥炉台（四十景图咏第16景《月地云居》）
    p = new_parts()
    add_hall_parts(p, ydx, ydy, LAND_Z, 19.6, 10.2, 4.7, 3.15, 0.88, "xieshan", "YMY_YellowTile", bays=5, front_terrace=(12.2, 3.8), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", col_r=0.22, dashi_doukou=0.08, dashi_cai=3)
    add_terrace_balustrade_parts(p, ydx, ydy, LAND_Z, 19.6, 10.2, 4.7, 0.88, 12.2, 3.8, rail_h=0.84, rail_t=0.27, south_segments=True, side_pedestals=(1.28, 1.28, 1.12, 4.3), dashi_doukou=0.08, dashi_cai=3)
    _yd_ft_cy = ydy - (0.48 * 10.2 + 0.80 * 24.0 * 0.08 + 1.9 + 0.0004)
    add_box(p["YMY_Marble"], ydx, _yd_ft_cy, LAND_Z + 0.8804, 1.75, 1.35, 0.56)
    add_box(p["YMY_Bronze"], ydx, _yd_ft_cy, LAND_Z + 1.4408, 1.18, 0.92, 0.68)
    merge_part_bmeshes("YMY_月地云居_主佛殿", p, col_nw)
    build_chinese_hall(col_nw, "YMY_月地云居_后藏经楼", ydx, ydy + 20.5, LAND_Z, 17.6, 8.6, 4.9, 3.1, 0.84, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, bays=5, stairs=False, col_r=0.20)
    build_chinese_hall(col_nw, "YMY_月地云居_山门殿", ydx, ydy - 21.0, LAND_Z, 13.2, 6.8, 3.9, 2.5, 0.76, "xieshan", "YMY_YellowTile", bays=3, true_xieshan=True, stairs="front_back", col_r=0.20)
    build_chinese_hall(col_nw, "YMY_月地云居_东僧房", ydx + 18.5, ydy - 2.0, LAND_Z, 13.0, 6.2, 3.5, 2.2, 0.66, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_chinese_hall(col_nw, "YMY_月地云居_西僧房", ydx - 18.5, ydy - 2.0, LAND_Z, 12.6, 6.0, 3.4, 2.15, 0.64, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)
    build_pavilion_obj(col_nw, "YMY_月地云居_东钟亭", ydx + 17.5, ydy - 19.5, LAND_Z, radius=3.45, eave_h=3.35, roof_h=2.45, sides=4, tile_mat="YMY_YellowTile", xumi=True, railing=True)

    # 濂溪乐处 (OSM: -811.7, 484.2 — 移至紧邻北侧干地避免压 OSM 湖)
    lxx, lxy = (-811.7, 616.0)
    build_chinese_hall(col_nw, "YMY_濂溪乐处_慎修思永殿", lxx, lxy, LAND_Z, 22.0, 10.5, 4.6, 3.1, 0.9, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front_back", baosha="front")
    build_pavilion_obj(col_nw, "YMY_濂溪乐处_荷风亭", lxx + 18.0, lxy + 3.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreenTile", double_eave=True, xumi=True, railing=True)

    # 北远山村 (OSM: -750.8, 716.8; 四十景图第32景) — 课农轩/水村图南轩/西村舍/东农舍/田家凉亭 (5对象)
    byx2, byy2 = (-750.8, 686.0)
    build_chinese_hall(col_nw, "YMY_北远山村_课农轩", byx2, byy2, LAND_Z, 17.6, 8.6, 3.95, 2.55, 0.72, "juanpeng", "YMY_GreyTile", bays=5, baosha="front", verandah="front")
    build_chinese_hall(col_nw, "YMY_北远山村_西村舍", byx2 - 20.0, byy2 - 3.5, LAND_Z, 11.4, 6.2, 3.35, 2.05, 0.58, "yingshan", "YMY_GreyTile", bays=3, stairs=False)
    build_chinese_hall(col_nw, "YMY_北远山村_东农舍", byx2 + 19.5, byy2 - 4.0, LAND_Z, 10.8, 5.8, 3.25, 2.0, 0.56, "yingshan", "YMY_GreyTile", rot_z=-0.28, bays=3, stairs=False)
    build_chinese_hall(col_nw, "YMY_北远山村_水村南轩", byx2 + 2.0, byy2 - 17.0, LAND_Z, 13.6, 6.8, 3.6, 2.3, 0.66, "juanpeng", "YMY_GreyTile", bays=3, verandah="front", col_r=0.16)
    build_pavilion_obj(col_nw, "YMY_北远山村_田家凉亭", byx2 - 14.5, byy2 + 13.5, LAND_Z, radius=3.55, eave_h=3.15, roof_h=2.2, sides=4, tile_mat="YMY_GreyTile", railing=True)

    # 多稼如云 (OSM: -657.3, 635.0; 四十景图第30景 + 待核初编档号) — 观稼轩/芰荷香后殿/稻香亭/水磨农舍/北游廊 (5对象)
    djx, djy = lm_xy(osm, "多稼如云", (-657.3, 635.0))
    build_chinese_hall(col_nw, "YMY_多稼如云_观稼轩", djx - 10.0, djy + 20.0, LAND_Z, 18.6, 9.2, 4.15, 2.75, 0.78, "xieshan", "YMY_GreyTile", bays=5, front_terrace=(11.0, 3.4), true_xieshan=True, verandah="front", col_r=0.20)
    build_chinese_hall(col_nw, "YMY_多稼如云_芰荷香殿", djx - 10.0, djy + 39.0, LAND_Z, 16.8, 8.2, 4.0, 2.6, 0.74, "juanpeng", "YMY_GreyTile", bays=5, stairs=False, verandah="front", col_r=0.16)
    build_pavilion_obj(col_nw, "YMY_多稼如云_稻香亭", djx - 27.0, djy + 18.5, LAND_Z, radius=3.85, eave_h=3.25, roof_h=2.35, sides=6, tile_mat="YMY_GreyTile", xumi=True, railing=True)
    build_chinese_hall(col_nw, "YMY_多稼如云_水磨农舍", djx + 10.5, djy + 24.0, LAND_Z, 12.2, 6.2, 3.45, 2.15, 0.62, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, verandah="front", stairs=False)
    build_corridor_obj(col_nw, "YMY_多稼如云_西观稻廊", (djx - 23.324, djy + 28.0), (djx - 23.324, djy + 39.5), LAND_Z, width=2.15, h=2.8, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 坐石临流 (OSM: -428.4, 346.1) — 同乐园戏台 + 兰亭
    zlx, zly = lm_xy(osm, "坐石临流", (-428.4, 346.1))
    # Y21 Stage B: 同乐园清音阁大戏台补前出观戏平台与汉白玉石栏板（四十景图咏第33景《坐石临流》）
    # Y22 Stage A 出处标注: 同乐园大戏台前观戏平台13.6×3.4m——戏台与台前平台本身有史料记载，具体尺寸【示意尺寸，未核考古/样式雷实测】。
    p = new_parts()
    add_hall_parts(p, zlx, zly, LAND_Z, 20.0, 12.0, 5.4, 3.6, 1.0, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, xumi=True, front_terrace=(13.6, 3.4), stairs="front", bays=5, dashi_doukou=0.08, dashi_cai=3)
    add_terrace_balustrade_parts(p, zlx, zly, LAND_Z, 20.0, 12.0, 5.4, 1.0, 13.6, 3.4, rail_h=0.82, rail_t=0.26, south_segments=True, dashi_doukou=0.08, dashi_cai=3)
    merge_part_bmeshes("YMY_坐石临流_同乐园大戏台", p, col_nw)
    build_pavilion_obj(col_nw, "YMY_坐石临流_兰亭", zlx - 18.0, zly + 6.0, LAND_Z, radius=4.4, eave_h=3.5, roof_h=2.6, sides=8, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)

    # 洞天深处 (OSM: -190.6, -256.1; 四十景图第40景 + 待核初编档号) — 院墙/主殿/后书房 + 如意馆西画院/东书斋 (5对象)
    dtx, dty = lm_xy(osm, "洞天深处", (-190.6, -256.1))
    build_courtyard_enclosure(col_nw, "YMY_洞天深处_院墙", dtx, dty, LAND_Z, 58.0, 50.0, wall_h=3.2, thick=0.6, gate_south=7.0)
    build_chinese_hall(col_nw, "YMY_洞天深处_主殿", dtx, dty - 6.0, LAND_Z, 22.8, 10.6, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", col_r=0.22)
    build_chinese_hall(col_nw, "YMY_洞天深处_后书房", dtx, dty + 13.5, LAND_Z, 18.0, 8.8, 4.0, 2.7, 0.8, "juanpeng", "YMY_GreyTile", bays=5, stairs=False, verandah="front", col_r=0.16)
    build_chinese_hall(col_nw, "YMY_洞天深处_如意馆西画院", dtx - 19.5, dty + 2.0, LAND_Z, 15.6, 6.6, 3.65, 2.3, 0.70, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False, col_r=0.16)
    build_chinese_hall(col_nw, "YMY_洞天深处_东书斋", dtx + 19.5, dty + 2.0, LAND_Z, 13.6, 6.2, 3.45, 2.15, 0.64, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)

    out_path = MOD_DIR / "福海与四十景.blend"
    size = save_module(out_path)
    print(f"BUILT Y11 {out_path.name}: {size/1024:.1f} KiB, objects={len(col_root.all_objects)}")


if __name__ == "__main__":
    build_fuhai_module()
