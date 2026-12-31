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
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_中岛主殿", 92.0, 341.0, LAND_Z, 22.0, 11.0, 5.2, 3.8, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=7)
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_中岛南殿", 92.0, 323.0, LAND_Z, 15.0, 7.5, 3.9, 2.5, 0.75, "xieshan", "YMY_YellowTile", bays=5, stairs=False)
    build_corridor_obj(col_fh, "YMY_蓬岛瑶台_中岛东廊", (107.0, 324.0), (107.0, 333.0), LAND_Z, 2.2, 2.9, "YMY_YellowTile")
    build_corridor_obj(col_fh, "YMY_蓬岛瑶台_中岛西廊", (77.0, 324.0), (77.0, 333.0), LAND_Z, 2.2, 2.9, "YMY_YellowTile")
    build_pavilion_obj(col_fh, "YMY_蓬岛瑶台_东小岛亭", 143.0, 338.0, LAND_Z, radius=6.2, eave_h=4.4, roof_h=3.4, platform_h=0.9, sides=8, tile_mat="YMY_YellowTile", double_eave=True)
    build_pavilion_obj(col_fh, "YMY_蓬岛瑶台_西小岛主亭", 34.0, 372.0, LAND_Z, radius=5.2, eave_h=3.8, roof_h=2.8, platform_h=0.8, sides=6, tile_mat="YMY_YellowTile")
    build_chinese_hall(col_fh, "YMY_蓬岛瑶台_西小岛轩", 34.0, 384.0, LAND_Z, 10.0, 5.5, 3.4, 2.1, 0.6, "yingshan", "YMY_YellowTile", bays=3, stairs=False)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_东岛桥", (114.0, 339.0), (132.0, 338.5), width=3.8, arch_h=1.5, z0=LAND_Z)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_西岛桥", (70.0, 353.0), (47.0, 366.0), width=3.8, arch_h=1.6, z0=LAND_Z)

    # =========================================================================
    # 2. 方壶胜境 (OSM: 279.6, 740.0) — 山字三阁 + 临水月台
    # =========================================================================
    fx, fy = lm_xy(osm, "方壶胜境", (279.6, 740.0))
    build_chinese_hall(col_fh, "YMY_方壶胜境_中阁", fx, fy + 8.0, LAND_Z, 24.0, 11.5, 5.4, 3.9, 1.1, "xieshan", "YMY_YellowTile", double_eave=True, bays=7)
    build_chinese_hall(col_fh, "YMY_方壶胜境_东阁", fx + 24.0, fy + 14.0, LAND_Z, 13.0, 8.0, 4.4, 2.9, 0.9, "xieshan", "YMY_YellowTile", bays=3)
    build_chinese_hall(col_fh, "YMY_方壶胜境_西阁", fx - 24.0, fy + 2.0, LAND_Z, 13.0, 8.0, 4.4, 2.9, 0.9, "xieshan", "YMY_YellowTile", bays=3)
    build_chinese_hall(col_fh, "YMY_方壶胜境_后殿", fx, fy + 28.0, LAND_Z, 22.0, 10.0, 4.6, 3.1, 0.9, "xieshan", "YMY_YellowTile", bays=5, stairs=False)
    p = new_parts()
    add_box(p["YMY_Marble"], fx, fy - 22.0, LAKEBED_Z, 34.0, 12.0, 1.25)
    merge_part_bmeshes("YMY_方壶胜境_临水月台", p, col_fh)

    # =========================================================================
    # 3. 福海周边其余诸景 (涵虚朗鉴、接秀山房、别有洞天、夹镜鸣琴、平湖秋月、廓然大公、澡身浴德、四宜书屋、曲院风荷)
    # =========================================================================
    hx, hy = lm_xy(osm, "涵虚朗鉴", (345.0, 380.0))
    build_chinese_hall(col_fh, "YMY_涵虚朗鉴_主殿", hx, hy, LAND_Z, 21.0, 10.0, 4.6, 3.1, 0.9, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, rot_z=math.pi * 0.5)
    build_pavilion_obj(col_fh, "YMY_涵虚朗鉴_南亭", hx + 2.0, hy - 19.0, LAND_Z, radius=4.2, eave_h=3.5, roof_h=2.5, sides=6, tile_mat="YMY_GreyTile")
    build_chinese_hall(col_fh, "YMY_涵虚朗鉴_北书轩", hx + 2.0, hy + 19.0, LAND_Z, 11.0, 6.0, 3.4, 2.2, 0.65, "yingshan", "YMY_GreyTile", bays=3, stairs=False)

    jx, jy = lm_xy(osm, "接秀山房", (325.0, 145.0))
    build_chinese_hall(col_fh, "YMY_接秀山房_主殿", jx, jy, LAND_Z, 18.0, 9.0, 4.2, 2.7, 0.8, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_fh, "YMY_接秀山房_揽翠亭", jx + 15.0, jy + 4.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile")

    byx, byy = lm_xy(osm, "别有洞天", (225.0, 50.0))
    build_chinese_hall(col_fh, "YMY_别有洞天_主殿", byx, byy, LAND_Z, 16.0, 8.5, 4.0, 2.6, 0.75, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_fh, "YMY_别有洞天_配房", byx + 19.0, byy + 6.0, LAND_Z, 10.0, 5.8, 3.3, 2.0, 0.6, "yingshan", "YMY_GreyTile", bays=3, stairs=False)

    jjx, jjy = lm_xy(osm, "夹镜鸣琴", (85.0, 38.0))
    build_chinese_hall(col_fh, "YMY_夹镜鸣琴_主楼", jjx, jjy, LAND_Z, 17.0, 8.5, 4.4, 2.8, 0.8, "xieshan", "YMY_GreenTile", double_eave=True, bays=5)
    build_pavilion_obj(col_fh, "YMY_夹镜鸣琴_鸣琴亭", jjx - 16.0, jjy + 2.0, LAND_Z, radius=4.0, eave_h=3.3, roof_h=2.4, sides=8, tile_mat="YMY_GreenTile")

    phx, phy = lm_xy(osm, "平湖秋月", (-110.0, 625.0))
    build_chinese_hall(col_fh, "YMY_平湖秋月_主殿", phx, phy, LAND_Z, 19.0, 9.5, 4.4, 2.9, 0.85, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_fh, "YMY_平湖秋月_秋月亭", phx + 16.0, phy - 4.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreyTile")

    krx, kry = lm_xy(osm, "廓然大公", (15.0, 745.0))
    build_chinese_hall(col_fh, "YMY_廓然大公_双鹤斋", krx, kry, LAND_Z, 22.0, 10.5, 4.6, 3.1, 0.9, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    build_chinese_hall(col_fh, "YMY_廓然大公_东配殿", krx + 19.0, kry - 5.0, LAND_Z, 12.0, 6.2, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)
    build_chinese_hall(col_fh, "YMY_廓然大公_西配殿", krx - 2.0, kry - 20.0, LAND_Z, 12.0, 6.2, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)

    zsx, zsy = lm_xy(osm, "澡身浴德", (-215.0, 360.0))
    build_chinese_hall(col_fh, "YMY_澡身浴德_澄虚榭", zsx, zsy, LAND_Z, 18.0, 9.0, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5, rot_z=math.pi * 0.5)
    build_pavilion_obj(col_fh, "YMY_澡身浴德_临水亭", zsx - 15.0, zsy + 2.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile")

    syx, syy = lm_xy(osm, "四宜书屋", (-215.0, 130.0))
    build_chinese_hall(col_fh, "YMY_四宜书屋_主殿", syx, syy, LAND_Z, 17.0, 8.8, 4.1, 2.7, 0.75, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_fh, "YMY_四宜书屋_后轩", syx, syy + 15.0, LAND_Z, 13.0, 6.5, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", bays=3, stairs=False)

    qyx, qyy = (-340.0, -30.0)
    build_chinese_hall(col_fh, "YMY_曲院风荷_主殿", qyx, qyy, LAND_Z, 18.0, 9.0, 4.2, 2.8, 0.8, "xieshan", "YMY_GreenTile", bays=5)
    build_pavilion_obj(col_fh, "YMY_曲院风荷_风荷亭", qyx - 16.0, qyy, LAND_Z, radius=4.0, eave_h=3.3, roof_h=2.4, sides=6, tile_mat="YMY_GreenTile")

    # =========================================================================
    # 4. 西北特征诸景 (R4 重点: 万方安和卍字殿、澹泊宁静真田字房、汇芳书院真眉月形、映水兰香≠武陵春色!)
    # =========================================================================
    # 4.1 万方安和 (OSM: -893.4, 54.2) — 标志性水上卍字形殿 (4 臂错落无自交!)
    wfx, wfy = lm_xy(osm, "万方安和", (-893.4, 54.2))
    p = new_parts()
    # Central core 9x9 + 4 swastika arms strictly non-overlapping (1 cm seam!)
    add_box(p["YMY_Marble"], wfx, wfy, LAKEBED_Z, 9.0, 9.0, 1.3)
    add_box(p["YMY_RedWall"], wfx, wfy, LAKEBED_Z + 1.3005, 8.2, 8.2, 4.0)
    add_box(p["YMY_YellowTile"], wfx, wfy, LAKEBED_Z + 5.3010, 8.9, 8.9, 2.0)
    # 4 L-shaped swastika wings (N->E, E->S, S->W, W->N)
    wings = [
        (0.0, 9.1, 6.0, 9.0), (5.6, 11.6, 5.0, 4.0),   # N arm + E hook
        (9.1, 0.0, 9.0, 6.0), (11.6, -5.6, 4.0, 5.0),  # E arm + S hook
        (0.0, -9.1, 6.0, 9.0), (-5.6, -11.6, 5.0, 4.0),# S arm + W hook
        (-9.1, 0.0, 9.0, 6.0), (-11.6, 5.6, 4.0, 5.0), # W arm + N hook
    ]
    for ox, oy, sx, sy in wings:
        add_box(p["YMY_Marble"], wfx + ox, wfy + oy, LAKEBED_Z, sx, sy, 1.3)
        add_box(p["YMY_RedWall"], wfx + ox, wfy + oy, LAKEBED_Z + 1.3005, sx - 0.6, sy - 0.6, 3.6)
        add_box(p["YMY_YellowTile"], wfx + ox, wfy + oy, LAKEBED_Z + 4.9010, sx - 0.1, sy - 0.1, 1.5)
    merge_part_bmeshes("YMY_万方安和_卍字殿", p, col_nw)

    # 4.2 澹泊宁静 (OSM: -583.2, 300.4) — 真“田”字形十字合院大殿 (中心殿 + 十字四翼 + 四角围房!)
    dbx, dby = lm_xy(osm, "淡泊宁静", (-583.2, 300.4))
    p = new_parts()
    # Central square pavilion (center of 田)
    add_box(p["YMY_Marble"], dbx, dby, LAND_Z, 10.0, 10.0, 0.9)
    add_box(p["YMY_RedWall"], dbx, dby, LAND_Z + 0.9005, 8.8, 8.8, 4.2)
    add_box(p["YMY_GreyTile"], dbx, dby, LAND_Z + 5.1010, 9.8, 9.8, 2.6)
    # 4 axial arms of the inner cross (+)
    for ox, oy, sx, sy in [(0, 9.2, 6.4, 8.2), (0, -9.2, 6.4, 8.2), (9.2, 0, 8.2, 6.4), (-9.2, 0, 8.2, 6.4)]:
        add_box(p["YMY_Marble"], dbx + ox, dby + oy, LAND_Z, sx, sy, 0.85)
        add_box(p["YMY_RedWall"], dbx + ox, dby + oy, LAND_Z + 0.8505, sx - 0.6, sy - 0.6, 3.5)
        add_box(p["YMY_GreyTile"], dbx + ox, dby + oy, LAND_Z + 4.3510, sx - 0.1, sy - 0.1, 1.6)
    # Outer square frame of 田 (4 sides separated cleanly from axial arms by 0.05m)
    for ox, oy, sx, sy in [
        (0, 16.5, 36.0, 5.6), (0, -16.5, 36.0, 5.6),
        (16.5, 0, 5.6, 27.0), (-16.5, 0, 5.6, 27.0),
    ]:
        add_box(p["YMY_Marble"], dbx + ox, dby + oy, LAND_Z, sx, sy, 0.8)
        add_box(p["YMY_RedWall"], dbx + ox, dby + oy, LAND_Z + 0.8005, sx - 0.6, sy - 0.6, 3.4)
        add_box(p["YMY_GreyTile"], dbx + ox, dby + oy, LAND_Z + 4.2010, sx - 0.1, sy - 0.1, 1.5)
    merge_part_bmeshes("YMY_淡泊宁静_田字房", p, col_nw)
    build_chinese_hall(col_nw, "YMY_澹泊宁静_后殿", dbx, dby + 30.0, LAND_Z, 18.0, 8.5, 4.0, 2.6, 0.75, "xieshan", "YMY_GreyTile", bays=5, stairs=False)

    # 4.3 汇芳书院 (OSM: -982.9, 574.7) — 真“眉月形”弧形建筑群 (沿南池北岸呈弯月展开!)
    hfx, hfy = lm_xy(osm, "汇芳书院", (-982.9, 574.7))
    build_chinese_hall(col_nw, "YMY_汇芳书院_眉月正轩", hfx, hfy + 6.0, LAND_Z, 18.0, 8.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5)
    # Curved crescent wings angled inward around the south crescent pool
    build_chinese_hall(col_nw, "YMY_汇芳书院_东眉月轩", hfx + 19.0, hfy - 1.0, LAND_Z, 12.0, 6.2, 3.6, 2.3, 0.7, "xieshan", "YMY_GreyTile", rot_z=-0.48, bays=3, stairs=False)
    build_chinese_hall(col_nw, "YMY_汇芳书院_西眉月轩", hfx - 19.0, hfy - 1.0, LAND_Z, 12.0, 6.2, 3.6, 2.3, 0.7, "xieshan", "YMY_GreyTile", rot_z=0.48, bays=3, stairs=False)
    build_pavilion_obj(col_nw, "YMY_汇芳书院_东月角亭", hfx + 31.0, hfy - 11.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreyTile")
    build_pavilion_obj(col_nw, "YMY_汇芳书院_西月角亭", hfx - 31.0, hfy - 11.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreyTile")
    # Crescent north garden wall (7-point arc)
    arc_pts = [(hfx + 36.0 * math.cos(math.radians(a)), hfy - 14.0 + 34.0 * math.sin(math.radians(a))) for a in range(15, 166, 25)]
    build_wall_obj(col_nw, "YMY_汇芳书院_眉月北墙", arc_pts, LAND_Z, wall_h=2.8, thick=0.55, closed=False)

    # 4.4 映水兰香 (OSM: -677.6, 224.7) — 水岸兰香轩 + 独立西六角亭 + 北书房 (与武陵春色完全不同!)
    ysx, ysy = lm_xy(osm, "映水兰香", (-677.6, 224.7))
    build_chinese_hall(col_nw, "YMY_映水兰香_兰香轩", ysx, ysy, LAND_Z, 15.0, 7.6, 3.8, 2.4, 0.7, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_nw, "YMY_映水兰香_水月亭", ysx - 15.0, ysy - 4.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.2, sides=6, tile_mat="YMY_GreenTile")
    build_chinese_hall(col_nw, "YMY_映水兰香_北画舫斋", ysx + 10.0, ysy + 14.0, LAND_Z, 12.0, 6.0, 3.4, 2.1, 0.6, "yingshan", "YMY_GreyTile", rot_z=-0.25, bays=3, stairs=False)

    # 4.5 武陵春色 (OSM: -834.6, 137.4) — 桃花源式封闭院落: 南石洞门 + 重檐壶中天 + 东西翼轩 + 北八角桃花亭
    wlx, wly = lm_xy(osm, "武陵春色", (-834.6, 137.4))
    build_chinese_hall(col_nw, "YMY_武陵春色_壶中天殿", wlx, wly + 2.0, LAND_Z, 17.5, 9.8, 4.5, 3.0, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    build_chinese_hall(col_nw, "YMY_武陵春色_石洞门", wlx, wly - 16.0, LAND_Z, 11.0, 6.0, 3.6, 2.2, 0.65, "yingshan", "YMY_GreyTile", bays=3)
    build_chinese_hall(col_nw, "YMY_武陵春色_东桃花轩", wlx + 17.0, wly - 4.0, LAND_Z, 10.5, 5.8, 3.3, 2.0, 0.6, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)
    build_chinese_hall(col_nw, "YMY_武陵春色_西桃花轩", wlx - 17.0, wly - 4.0, LAND_Z, 10.5, 5.8, 3.3, 2.0, 0.6, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)
    build_pavilion_obj(col_nw, "YMY_武陵春色_北山桃花亭", wlx, wly + 19.0, LAND_Z, radius=4.3, eave_h=3.6, roof_h=2.7, sides=8, tile_mat="YMY_GreyTile")

    # =========================================================================
    # 5. 西北其余诸景 (山高水长、舍卫城、西峰秀色、鸿慈永祜、日天琳宇、水木明瑟、鱼跃鸢飞、月地云居、濂溪乐处、北远山村、多稼如云、坐石临流、洞天深处)
    # =========================================================================
    sgx, sgy = lm_xy(osm, "山高水长", (-918.4, -196.4))
    build_chinese_hall(col_nw, "YMY_山高水长_主楼", sgx, sgy, LAND_Z, 30.0, 12.5, 5.6, 3.6, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=9)
    build_chinese_hall(col_nw, "YMY_山高水长_东配房", sgx + 25.0, sgy - 8.0, LAND_Z, 14.0, 6.5, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)
    build_chinese_hall(col_nw, "YMY_山高水长_西配房", sgx - 25.0, sgy - 8.0, LAND_Z, 14.0, 6.5, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)

    swx, swy = lm_xy(osm, "舍卫城", (-412.8, 520.0))
    build_courtyard_enclosure(col_nw, "YMY_舍卫城_城墙", swx, swy, LAND_Z, 52.0, 56.0, wall_h=4.2, thick=0.9, wall_mat="YMY_GreyWall", gate_south=8.0)
    build_chinese_hall(col_nw, "YMY_舍卫城_三世佛殿", swx, swy + 4.0, LAND_Z, 22.0, 11.5, 5.0, 3.4, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    build_chinese_hall(col_nw, "YMY_舍卫城_天王殿", swx, swy - 16.0, LAND_Z, 16.0, 8.0, 4.0, 2.6, 0.8, "xieshan", "YMY_YellowTile", bays=5)

    xfx, xfy = lm_xy(osm, "含韵斋", (-412.8, 636.8))
    build_chinese_hall(col_nw, "YMY_西峰秀色_含韵斋", xfx, xfy, LAND_Z, 19.0, 9.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_nw, "YMY_西峰秀色_花港亭", xfx + 16.0, xfy - 5.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreyTile")

    # 鸿慈永祜 (安佑宫, 西北角 -1135, 584.9)
    hcx, hcy = (-1135.0, 584.9)
    build_courtyard_enclosure(col_nw, "YMY_鸿慈永祜_宫墙", hcx, hcy, LAND_Z, 68.0, 74.0, wall_h=3.8, thick=0.8, gate_south=10.0)
    build_chinese_hall(col_nw, "YMY_鸿慈永祜_安佑宫大殿", hcx, hcy + 10.0, LAND_Z, 30.0, 15.0, 6.0, 4.2, 1.25, "wudian", "YMY_YellowTile", double_eave=True, bays=9, front_terrace=(22.0, 7.0))
    build_chinese_hall(col_nw, "YMY_鸿慈永祜_大宫门", hcx, hcy - 26.0, LAND_Z, 20.0, 9.5, 4.6, 3.0, 0.9, "xieshan", "YMY_YellowTile", bays=5)
    build_paifang_obj(col_nw, "YMY_鸿慈永祜_琉璃牌坊", hcx, hcy - 44.0, LAND_Z, width=12.0, h=6.8, tile_mat="YMY_YellowTile")

    # 日天琳宇 (OSM 日光琳宇: -989.5, 380.7)
    rtx, rty = lm_xy(osm, "日光琳宇", (-989.5, 380.7))
    build_chinese_hall(col_nw, "YMY_日天琳宇_主佛楼", rtx, rty, LAND_Z, 20.0, 10.5, 5.2, 3.5, 0.95, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    build_chinese_hall(col_nw, "YMY_日天琳宇_东佛堂", rtx + 17.0, rty - 4.0, LAND_Z, 11.0, 6.2, 3.6, 2.3, 0.7, "yingshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=3, stairs=False)
    build_chinese_hall(col_nw, "YMY_日天琳宇_西佛堂", rtx - 17.0, rty - 4.0, LAND_Z, 11.0, 6.2, 3.6, 2.3, 0.7, "yingshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=3, stairs=False)

    # 水木明瑟 (干地位置 (-500, 290))
    build_chinese_hall(col_nw, "YMY_水木明瑟_风扇殿", -500.0, 290.0, LAND_Z, 16.0, 8.5, 4.0, 2.6, 0.75, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_nw, "YMY_水木明瑟_水法亭", -484.0, 290.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile")

    # 鱼跃鸢飞 (干地位置 (-435, 730))
    build_chinese_hall(col_nw, "YMY_鱼跃鸢飞_主殿", -435.0, 730.0, LAND_Z, 15.0, 15.0, 4.8, 3.6, 0.85, "cuanjian", "YMY_YellowTile", bays=3)
    build_chinese_hall(col_nw, "YMY_鱼跃鸢飞_东翼轩", -418.0, 730.0, LAND_Z, 10.0, 5.8, 3.4, 2.1, 0.6, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)

    # 月地云居 (OSM: -1114.5, 108.1)
    ydx, ydy = lm_xy(osm, "月地云居", (-1114.5, 108.1))
    build_chinese_hall(col_nw, "YMY_月地云居_主佛殿", ydx, ydy, LAND_Z, 19.0, 10.0, 4.6, 3.1, 0.85, "xieshan", "YMY_YellowTile", bays=5)
    build_chinese_hall(col_nw, "YMY_月地云居_后藏经楼", ydx, ydy + 17.0, LAND_Z, 16.0, 8.0, 4.8, 3.0, 0.8, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, stairs=False)

    # 濂溪乐处 (OSM: -811.7, 484.2 — 移至紧邻北侧干地避免压 OSM 湖)
    lxx, lxy = (-811.7, 616.0)
    build_chinese_hall(col_nw, "YMY_濂溪乐处_慎修思永殿", lxx, lxy, LAND_Z, 22.0, 10.5, 4.6, 3.1, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_nw, "YMY_濂溪乐处_荷风亭", lxx + 18.0, lxy + 3.0, LAND_Z, radius=4.0, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreenTile")

    # 北远山村 (OSM: -750.8, 716.8)
    byx2, byy2 = (-750.8, 686.0)
    build_chinese_hall(col_nw, "YMY_北远山村_课农轩", byx2, byy2, LAND_Z, 17.0, 8.5, 3.9, 2.5, 0.7, "yingshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_nw, "YMY_北远山村_西村舍", byx2 - 19.0, byy2 - 3.0, LAND_Z, 11.0, 6.0, 3.3, 2.0, 0.55, "yingshan", "YMY_GreyTile", bays=3, stairs=False)

    # 多稼如云 (OSM: -657.3, 635.0)
    djx, djy = lm_xy(osm, "多稼如云", (-657.3, 635.0))
    build_chinese_hall(col_nw, "YMY_多稼如云_观稼轩", djx - 10.0, djy + 20.0, LAND_Z, 18.0, 9.0, 4.1, 2.7, 0.75, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_nw, "YMY_多稼如云_稻香亭", djx - 16.0, djy + 8.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile")

    # 坐石临流 (OSM: -428.4, 346.1) — 同乐园戏台 + 兰亭
    zlx, zly = lm_xy(osm, "坐石临流", (-428.4, 346.1))
    build_chinese_hall(col_nw, "YMY_坐石临流_同乐园大戏台", zlx, zly, LAND_Z, 20.0, 12.0, 5.4, 3.6, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    build_pavilion_obj(col_nw, "YMY_坐石临流_兰亭", zlx - 18.0, zly + 6.0, LAND_Z, radius=4.4, eave_h=3.5, roof_h=2.6, sides=8, tile_mat="YMY_YellowTile")

    # 洞天深处 (OSM: -190.6, -256.1)
    dtx, dty = lm_xy(osm, "洞天深处", (-190.6, -256.1))
    build_courtyard_enclosure(col_nw, "YMY_洞天深处_院墙", dtx, dty, LAND_Z, 44.0, 40.0, wall_h=3.2, thick=0.6, gate_south=7.0)
    build_chinese_hall(col_nw, "YMY_洞天深处_主殿", dtx, dty + 2.0, LAND_Z, 18.0, 9.0, 4.2, 2.7, 0.8, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_nw, "YMY_洞天深处_后书房", dtx, dty + 14.0, LAND_Z, 14.0, 6.8, 3.6, 2.2, 0.65, "yingshan", "YMY_GreyTile", bays=3, stairs=False)

    out_path = MOD_DIR / "福海与四十景.blend"
    size = save_module(out_path)
    print(f"BUILT Y8 {out_path.name}: {size/1024:.1f} KiB, objects={len(col_root.all_objects)}")


if __name__ == "__main__":
    build_fuhai_module()
