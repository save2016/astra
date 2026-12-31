"""Batch Y7: All remaining 40-Views scenes (40/40 complete!) in 福海与西北景区:
- 蓬岛瑶台 seated on 3 real organic OSM islands with water-spanning east/west bridges
- 福海 shore scenes rotated to face 福海 with individualized multi-building plans
- 西北 10 景 rebuilt from individual historical plans (ZERO single-box templates)
- 鸿慈永祜 relocated to true NW corner (-1135, 585); 日天琳宇, 水木明瑟, 鱼跃鸢飞 added (40/40!)
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAKEBED_Z,
    LAND_Z,
    MOD_DIR,
    WATER_Z,
    add_box,
    add_corridor_parts,
    add_cylinder,
    add_hall_parts,
    add_paifang_parts,
    add_pavilion_parts,
    add_pitched_roof,
    add_wall_loop_parts,
    build_arch_bridge,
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


def tf_pt(cx, cy, rot_z, lx, ly):
    p = (Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")) @ Vector((lx, ly, 0.0))
    return (p.x, p.y)


def build_fuhai_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_03_Fuhai_40Views")
    col_fh = get_or_create_collection("YMY_福海诸景", col_root)
    col_nw = get_or_create_collection("YMY_西北诸景", col_root)

    # =========================================================================
    # 1. 蓬岛瑶台 (福海三岛: 严格落座于 OSM 真实三岛内, 东西双桥真正跨水!)
    # OSM Islands: NW=(34.1, 371.9), Main=(90.9, 340.2), East=(144.0, 338.1)
    # =========================================================================
    p = new_parts()
    # Main central island (90.9, 340.2)
    add_hall_parts(p, 91.0, 343.0, LAND_Z, 24.0, 11.5, 5.2, 4.0, 1.05, "xieshan", "YMY_YellowTile", double_eave=True, bays=7)
    add_hall_parts(p, 91.0, 326.0, LAND_Z, 16.0, 8.0, 4.0, 2.7, 0.8, "xieshan", "YMY_YellowTile", bays=5)
    add_corridor_parts(p, (77.0, 326.0), (77.0, 343.0), LAND_Z, 2.4, 3.0, "YMY_YellowTile")
    add_corridor_parts(p, (105.0, 326.0), (105.0, 343.0), LAND_Z, 2.4, 3.0, "YMY_YellowTile")
    merge_part_bmeshes("YMY_蓬岛瑶台_中岛主殿群", p, col_fh)

    # East islet (144.0, 338.1) — 瀛海仙山重檐八角亭
    p = new_parts()
    add_pavilion_parts(p, 143.0, 338.0, LAND_Z, radius=6.5, eave_h=4.4, roof_h=3.6, platform_h=0.9, sides=8, tile_mat="YMY_YellowTile", double_eave=True)
    merge_part_bmeshes("YMY_蓬岛瑶台_东小岛亭", p, col_fh)

    # NW islet (34.1, 371.9) — 北岛畅襟楼与小亭
    p = new_parts()
    add_hall_parts(p, 35.0, 373.0, LAND_Z, 14.0, 8.0, 3.9, 2.8, 0.8, "xieshan", "YMY_GreenTile", bays=3)
    add_pavilion_parts(p, 35.0, 360.0, LAND_Z, radius=3.5, eave_h=3.2, roof_h=2.4, platform_h=0.6, sides=6, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_蓬岛瑶台_西小岛亭群", p, col_fh)

    # East & West bridges strictly spanning the real water channels between the 3 OSM islands!
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_东岛桥", (116.0, 339.0), (130.0, 339.0), width=3.8, arch_h=1.4, z0=LAND_Z)
    build_arch_bridge(col_fh, "YMY_蓬岛瑶台_西岛桥", (47.0, 363.0),  (66.0, 354.0),  width=3.8, arch_h=1.4, z0=LAND_Z)

    # =========================================================================
    # 2. 福海环岸诸景 (全部面向福海湖心, 逐景独立平面, 零模板重复!)
    # =========================================================================
    # 2.1 方壶胜境 (北岸面南, 山字形三殿 + 琉璃牌坊 + 临水月台)
    fhx, fhy = 279.6, 765.0
    p = new_parts()
    add_hall_parts(p, fhx, fhy + 6.0, LAND_Z, 28.0, 13.0, 5.4, 4.2, 1.15, "wudian", "YMY_YellowTile", double_eave=True, bays=7)
    add_hall_parts(p, fhx - 24.0, fhy - 2.0, LAND_Z, 15.0, 9.0, 4.3, 3.2, 0.95, "xieshan", "YMY_YellowTile", bays=5)
    add_hall_parts(p, fhx + 24.0, fhy - 2.0, LAND_Z, 15.0, 9.0, 4.3, 3.2, 0.95, "xieshan", "YMY_YellowTile", bays=5)
    add_corridor_parts(p, (fhx - 16.0, fhy + 6.0), (fhx - 24.0, fhy + 2.0), LAND_Z, 2.8, 3.2, "YMY_YellowTile")
    add_corridor_parts(p, (fhx + 16.0, fhy + 6.0), (fhx + 24.0, fhy + 2.0), LAND_Z, 2.8, 3.2, "YMY_YellowTile")
    add_paifang_parts(p, fhx, fhy - 18.0, LAND_Z, 16.0, 8.2, rot_z=0.0, tile_mat="YMY_YellowTile")
    merge_part_bmeshes("YMY_方壶胜境_山字三殿群", p, col_fh)
    # 临水月台 (documented water-facing marble terrace protruding into 福海北岸)
    yt = new_parts()
    add_box(yt["YMY_Marble"], fhx, 720.0, LAKEBED_Z, 38.0, 18.0, LAND_Z - LAKEBED_Z + 0.9)
    add_pavilion_parts(yt, fhx - 14.0, 718.0, LAND_Z + 0.9, radius=3.5, eave_h=3.4, roof_h=2.6, platform_h=0.2, sides=6, tile_mat="YMY_YellowTile")
    add_pavilion_parts(yt, fhx + 14.0, 718.0, LAND_Z + 0.9, radius=3.5, eave_h=3.4, roof_h=2.6, platform_h=0.2, sides=6, tile_mat="YMY_YellowTile")
    merge_part_bmeshes("YMY_方壶胜境_临水月台", yt, col_fh)

    # 2.2 涵虚朗鉴 (东岸面西朝福海 rot_z=-pi/2: 雷峰夕照主殿 + 南北翼亭 + 曲廊)
    cx, cy, rz = 352.1, 539.2, -math.pi / 2
    p = new_parts()
    add_hall_parts(p, cx, cy, LAND_Z, 24.0, 11.5, 4.8, 3.6, 1.0, "xieshan", "YMY_GreyTile", rot_z=rz, double_eave=True, bays=5)
    p1 = tf_pt(cx, cy, rz, -18.0, -8.0)
    p2 = tf_pt(cx, cy, rz,  18.0, -8.0)
    add_pavilion_parts(p, p1[0], p1[1], LAND_Z, radius=4.2, eave_h=3.6, roof_h=2.8, sides=8, tile_mat="YMY_GreenTile")
    add_pavilion_parts(p, p2[0], p2[1], LAND_Z, radius=4.2, eave_h=3.6, roof_h=2.8, sides=8, tile_mat="YMY_GreenTile")
    add_corridor_parts(p, tf_pt(cx, cy, rz, -12.0, -2.0), p1, LAND_Z, 2.5, 3.0)
    add_corridor_parts(p, tf_pt(cx, cy, rz,  12.0, -2.0), p2, LAND_Z, 2.5, 3.0)
    merge_part_bmeshes("YMY_涵虚朗鉴_面湖殿亭群", p, col_fh)

    # 2.3 接秀山房 (东岸面西朝福海 rot_z=-pi/2: 山房主殿 + 揽翠轩 + 观湖亭 + 院廊)
    cx, cy, rz = 390.9, 227.1, -math.pi / 2
    p = new_parts()
    add_hall_parts(p, cx, cy, LAND_Z, 22.0, 11.0, 4.5, 3.2, 0.9, "xieshan", "YMY_GreyTile", rot_z=rz, bays=5)
    q1 = tf_pt(cx, cy, rz, 0.0, 16.0)
    add_hall_parts(p, q1[0], q1[1], LAND_Z, 16.0, 8.5, 3.9, 2.6, 0.75, "yingshan", "YMY_GreyTile", rot_z=rz, bays=3)
    q2 = tf_pt(cx, cy, rz, 16.0, -6.0)
    add_pavilion_parts(p, q2[0], q2[1], LAND_Z, radius=3.8, eave_h=3.4, roof_h=2.6, sides=6, tile_mat="YMY_GreyTile")
    add_corridor_parts(p, tf_pt(cx, cy, rz, 10.0, 0.0), q2, LAND_Z, 2.4, 3.0)
    merge_part_bmeshes("YMY_接秀山房_面湖书房群", p, col_fh)

    # 2.4 别有洞天 (东南岸面西北朝福海 rot_z=-2.35: 秀清村舍 + 时赏斋 + 曲廊)
    cx, cy, rz = 348.8, 86.1, -2.35
    p = new_parts()
    add_hall_parts(p, cx, cy, LAND_Z, 20.0, 10.0, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", rot_z=rz, bays=5)
    q1 = tf_pt(cx, cy, rz, -15.0, 8.0)
    add_hall_parts(p, q1[0], q1[1], LAND_Z, 14.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=rz + math.pi / 2, bays=3)
    q2 = tf_pt(cx, cy, rz, 14.0, 10.0)
    add_pavilion_parts(p, q2[0], q2[1], LAND_Z, radius=3.6, eave_h=3.3, roof_h=2.5, sides=8, tile_mat="YMY_GreenTile")
    add_corridor_parts(p, tf_pt(cx, cy, rz, -10.0, 2.0), q1, LAND_Z, 2.3, 2.9)
    merge_part_bmeshes("YMY_别有洞天_面湖院落", p, col_fh)

    # 2.5 夹镜鸣琴 (南岸面北朝福海 rot_z=pi: 聚远楼重檐 + 鸣琴亭 + 游廊)
    cx, cy, rz = 179.3, 33.6, math.pi
    p = new_parts()
    add_hall_parts(p, cx, cy, LAND_Z, 22.0, 10.5, 4.6, 3.7, 0.95, "xieshan", "YMY_GreyTile", rot_z=rz, double_eave=True, bays=5)
    q1 = tf_pt(cx, cy, rz, -16.0, -6.0)
    q2 = tf_pt(cx, cy, rz,  16.0, -6.0)
    add_pavilion_parts(p, q1[0], q1[1], LAND_Z, radius=3.8, eave_h=3.4, roof_h=2.6, sides=6, tile_mat="YMY_GreenTile")
    add_hall_parts(p, q2[0], q2[1], LAND_Z, 13.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=rz, bays=3)
    add_corridor_parts(p, tf_pt(cx, cy, rz, -11.0, 0.0), q1, LAND_Z, 2.4, 3.0)
    merge_part_bmeshes("YMY_夹镜鸣琴_面湖楼亭群", p, col_fh)

    # 2.6 平湖秋月 (西北岸面东南朝福海 rot_z=0.78: 主殿 + 两峰插云亭 + 观月廊)
    cx, cy, rz = -103.9, 634.0, 0.78
    p = new_parts()
    add_hall_parts(p, cx, cy, LAND_Z, 22.0, 11.0, 4.5, 3.2, 0.9, "xieshan", "YMY_GreyTile", rot_z=rz, bays=5)
    q1 = tf_pt(cx, cy, rz, 16.0, -8.0)
    add_pavilion_parts(p, q1[0], q1[1], LAND_Z, radius=4.0, eave_h=3.5, roof_h=2.7, sides=8, tile_mat="YMY_GreenTile")
    q2 = tf_pt(cx, cy, rz, -15.0, 8.0)
    add_hall_parts(p, q2[0], q2[1], LAND_Z, 14.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=rz + math.pi / 2, bays=3)
    add_corridor_parts(p, tf_pt(cx, cy, rz, 10.0, -2.0), q1, LAND_Z, 2.4, 3.0)
    merge_part_bmeshes("YMY_平湖秋月_面湖殿亭群", p, col_fh)

    # 2.7 廓然大公 (双鹤斋二进院落 + 披云楼 + 东西配殿 + 廊庑)
    cx, cy = -230.9, 542.1
    p = new_parts()
    add_hall_parts(p, cx, cy + 12.0, LAND_Z, 26.0, 12.0, 4.7, 3.4, 0.95, "xieshan", "YMY_GreyTile", bays=7)
    add_hall_parts(p, cx, cy - 14.0, LAND_Z, 20.0, 10.0, 4.3, 3.5, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    add_hall_parts(p, cx - 22.0, cy - 1.0, LAND_Z, 16.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, cx + 22.0, cy - 1.0, LAND_Z, 16.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_corridor_parts(p, (cx - 14.0, cy - 14.0), (cx - 14.0, cy + 12.0), LAND_Z, 2.5, 3.0)
    add_corridor_parts(p, (cx + 14.0, cy - 14.0), (cx + 14.0, cy + 12.0), LAND_Z, 2.5, 3.0)
    merge_part_bmeshes("YMY_廓然大公_双鹤斋院落", p, col_fh)

    # 2.8 澡身浴德 (西岸面东朝福海 rot_z=pi/2: 澄虚榭主殿 + 望瀛洲亭 + 曲廊)
    cx, cy, rz = -200.8, 443.4, math.pi / 2
    p = new_parts()
    add_hall_parts(p, cx, cy, LAND_Z, 20.0, 10.0, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", rot_z=rz, bays=5)
    q1 = tf_pt(cx, cy, rz, -14.0, -6.0)
    add_pavilion_parts(p, q1[0], q1[1], LAND_Z, radius=3.6, eave_h=3.4, roof_h=2.6, sides=6, tile_mat="YMY_GreenTile")
    add_corridor_parts(p, tf_pt(cx, cy, rz, -9.0, 0.0), q1, LAND_Z, 2.3, 2.9)
    merge_part_bmeshes("YMY_澡身浴德_澄虚榭面湖群", p, col_fh)

    # 2.9 四宜书屋 (安澜园正殿 + 四宜书屋 + 蘧然书屋 + 游廊)
    cx, cy = -49.7, 782.0
    p = new_parts()
    add_hall_parts(p, cx, cy + 10.0, LAND_Z, 24.0, 11.5, 4.5, 3.2, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, cx, cy - 12.0, LAND_Z, 18.0, 9.0, 4.0, 2.7, 0.8, "yingshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, cx + 18.0, cy - 1.0, LAND_Z, 14.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_corridor_parts(p, (cx - 14.0, cy - 12.0), (cx - 14.0, cy + 10.0), LAND_Z, 2.4, 3.0)
    merge_part_bmeshes("YMY_四宜书屋_安澜园院落", p, col_fh)

    # =========================================================================
    # 3. 西北特色名景 (万方安和/澹泊宁静/山高水长/舍卫城/西峰秀色) + Item F 新增与归位!
    # =========================================================================
    # 3.1 万方安和 (著名的水中卍字殿, 建筑基座直入湖底 LAKEBED_Z, 史料明确水中建筑)
    wx, wy = lm_xy(osm, "万方安和", (-893.4, 54.2))
    p = new_parts()
    add_box(p["YMY_Marble"], wx, wy, LAKEBED_Z, 28.0, 28.0, LAND_Z - LAKEBED_Z + 0.95)
    for ox, oy, sx, sy, rz in [
        (0.0, 0.0, 24.0, 7.5, 0.0), (0.0, 0.0, 24.0, 7.5, math.pi / 2),
        (9.0, 9.0, 12.0, 6.0, 0.0), (-9.0, -9.0, 12.0, 6.0, 0.0),
        (-9.0, 9.0, 12.0, 6.0, math.pi / 2), (9.0, -9.0, 12.0, 6.0, math.pi / 2),
    ]:
        add_box(p["YMY_RedWall"], wx + ox, wy + oy, LAND_Z + 0.95, sx - 0.8, sy - 0.8, 4.0, rot_z=rz)
        add_pitched_roof(p["YMY_YellowTile"], wx + ox, wy + oy, LAND_Z + 4.95, sx + 1.2, sy + 1.2, 2.4, "xieshan", rot_z=rz)
    merge_part_bmeshes("YMY_万方安和_卍字殿", p, col_nw)

    # 3.2 澹泊宁静 (田字形大殿 + 东西配轩 + 游廊)
    dx, dy = lm_xy(osm, "淡泊宁静", (-583.2, 300.6))
    p = new_parts()
    add_hall_parts(p, dx, dy, LAND_Z, 26.0, 10.0, 4.6, 3.2, 0.95, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, dx, dy, LAND_Z, 26.0, 10.0, 4.6, 3.2, 0.95, "xieshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=5, stairs=False)
    add_pavilion_parts(p, dx - 18.0, dy - 18.0, LAND_Z, radius=3.5, eave_h=3.3, roof_h=2.5, sides=6, tile_mat="YMY_GreyTile")
    add_pavilion_parts(p, dx + 18.0, dy - 18.0, LAND_Z, radius=3.5, eave_h=3.3, roof_h=2.5, sides=6, tile_mat="YMY_GreyTile")
    merge_part_bmeshes("YMY_澹泊宁静_田字殿群", p, col_nw)

    # 3.3 山高水长 (重檐五开间阅武楼 + 东西演武亭 + 检阅台)
    sx, sy = lm_xy(osm, "山高水长", (-918.5, -196.3))
    p = new_parts()
    add_hall_parts(p, sx, sy, LAND_Z, 36.0, 13.5, 5.4, 4.2, 1.15, "xieshan", "YMY_GreyTile", double_eave=True, bays=9, front_terrace=(32.0, 8.0))
    add_pavilion_parts(p, sx - 24.0, sy - 10.0, LAND_Z, radius=3.6, eave_h=3.5, roof_h=2.6, sides=8, tile_mat="YMY_GreyTile")
    add_pavilion_parts(p, sx + 24.0, sy - 10.0, LAND_Z, radius=3.6, eave_h=3.5, roof_h=2.6, sides=8, tile_mat="YMY_GreyTile")
    merge_part_bmeshes("YMY_山高水长_阅武楼群", p, col_nw)

    # 3.4 舍卫城 (方形佛城城墙四门 + 三世佛重檐大殿 + 城楼)
    shx, shy = lm_xy(osm, "舍卫城", (-385.5, 410.5))
    p = new_parts()
    add_hall_parts(p, shx, shy + 4.0, LAND_Z, 24.0, 12.5, 5.0, 3.8, 1.05, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    add_hall_parts(p, shx, shy - 22.0, LAND_Z, 14.0, 8.0, 4.0, 2.7, 0.85, "xieshan", "YMY_YellowTile", bays=3)
    add_wall_loop_parts(p, [
        (shx - 27.0, shy - 26.0), (shx + 27.0, shy - 26.0), (shx + 27.0, shy + 26.0), (shx - 27.0, shy + 26.0)
    ], LAND_Z, 4.2, 1.3, "YMY_GreyWall", closed=True)
    merge_part_bmeshes("YMY_舍卫城_佛城及三世佛殿", p, col_nw)

    # 3.5 西峰秀色 (含韵斋主殿 + 自得轩 + 东西廊 + 观山亭)
    xfx, xfy = -380.0, 565.0
    p = new_parts()
    add_hall_parts(p, xfx, xfy + 6.0, LAND_Z, 24.0, 11.5, 4.5, 3.2, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, xfx - 18.0, xfy - 10.0, LAND_Z, 15.0, 8.0, 3.8, 2.5, 0.75, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, xfx + 18.0, xfy - 10.0, LAND_Z, 15.0, 8.0, 3.8, 2.5, 0.75, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_pavilion_parts(p, xfx, xfy - 18.0, LAND_Z, radius=3.8, eave_h=3.4, roof_h=2.6, sides=6, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_西峰秀色_含韵斋院落", p, col_nw)

    # 3.6 ITEM F FIX: 鸿慈永祜·安佑宫 (归位至历史西北角 -1135, 585, 不再误用日光琳宇坐标!)
    hyx, hyy = -1135.0, 585.0
    p = new_parts()
    add_hall_parts(p, hyx, hyy + 16.0, LAND_Z, 38.0, 19.0, 6.2, 4.8, 1.35, "wudian", "YMY_YellowTile", double_eave=True, bays=9, front_terrace=(34.0, 10.0))
    add_hall_parts(p, hyx - 28.0, hyy - 8.0, LAND_Z, 22.0, 9.5, 4.3, 3.0, 0.9, "xieshan", "YMY_YellowTile", rot_z=math.pi / 2, bays=5)
    add_hall_parts(p, hyx + 28.0, hyy - 8.0, LAND_Z, 22.0, 9.5, 4.3, 3.0, 0.9, "xieshan", "YMY_YellowTile", rot_z=math.pi / 2, bays=5)
    add_paifang_parts(p, hyx, hyy - 34.0, LAND_Z, 18.0, 8.8, rot_z=0.0, tile_mat="YMY_YellowTile")
    # 华表双柱
    add_cylinder(p["YMY_Marble"], hyx - 14.0, hyy - 42.0, LAND_Z, 0.65, 9.5, segs=10)
    add_cylinder(p["YMY_Marble"], hyx + 14.0, hyy - 42.0, LAND_Z, 0.65, 9.5, segs=10)
    add_wall_loop_parts(p, [
        (hyx - 39.0, hyy - 34.0), (hyx - 12.0, hyy - 34.0)
    ], LAND_Z, 3.6, 0.8, "YMY_RedWall", closed=False)
    add_wall_loop_parts(p, [
        (hyx + 12.0, hyy - 34.0), (hyx + 39.0, hyy - 34.0), (hyx + 39.0, hyy + 42.0),
        (hyx - 39.0, hyy + 42.0), (hyx - 39.0, hyy - 34.0)
    ], LAND_Z, 3.6, 0.8, "YMY_RedWall", closed=False)
    merge_part_bmeshes("YMY_鸿慈永祜_安佑宫群", p, col_nw)

    # 3.7 ITEM F NEW (38/40): 日天琳宇 (归位至 OSM 实测"日光琳宇"坐标 -989.6, 380.8: 重檐佛楼 + 牌坊 + 东西配殿 + 经阁)
    rtx, rty = lm_xy(osm, "日光琳宇", (-989.6, 380.8))
    p = new_parts()
    add_hall_parts(p, rtx, rty + 10.0, LAND_Z, 26.0, 13.0, 5.2, 4.0, 1.05, "xieshan", "YMY_YellowTile", double_eave=True, bays=7)
    add_hall_parts(p, rtx, rty - 14.0, LAND_Z, 20.0, 10.0, 4.3, 3.0, 0.85, "xieshan", "YMY_YellowTile", bays=5)
    add_hall_parts(p, rtx - 22.0, rty - 2.0, LAND_Z, 16.0, 8.0, 3.9, 2.5, 0.75, "yingshan", "YMY_YellowTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, rtx + 22.0, rty - 2.0, LAND_Z, 16.0, 8.0, 3.9, 2.5, 0.75, "yingshan", "YMY_YellowTile", rot_z=math.pi / 2, bays=3)
    add_paifang_parts(p, rtx, rty - 26.0, LAND_Z, 14.0, 7.6, rot_z=0.0, tile_mat="YMY_YellowTile")
    merge_part_bmeshes("YMY_日天琳宇_佛楼群", p, col_nw)

    # 3.8 ITEM F NEW (39/40): 水木明瑟 (澹泊宁静西北 -600, 345: 著名的西洋水法风扇殿 + 东西曲廊 + 引水亭)
    smx, smy = -600.0, 345.0
    p = new_parts()
    add_hall_parts(p, smx, smy + 4.0, LAND_Z, 20.0, 11.0, 4.6, 3.2, 0.95, "xieshan", "YMY_GreyTile", bays=5)
    # 西洋水车机房翼轩 (west wing housing the hydraulic water-wheel fan mechanism)
    add_box(p["YMY_BaroqueStone"], smx - 14.5, smy + 4.0, LAND_Z, 7.5, 9.5, 4.8)
    add_cylinder(p["YMY_RedWood"], smx - 18.8, smy + 4.0, LAND_Z + 1.8, 1.6, 1.0, segs=12)  # 水轮意象
    add_corridor_parts(p, (smx + 11.0, smy + 4.0), (smx + 18.0, smy - 10.0), LAND_Z, 2.4, 3.0)
    add_pavilion_parts(p, smx + 18.0, smy - 12.0, LAND_Z, radius=3.8, eave_h=3.4, roof_h=2.6, sides=6, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_水木明瑟_西洋水法风扇殿群", p, col_nw)

    # 3.9 ITEM F NEW (40/40): 鱼跃鸢飞 (多稼如云东北 -555, 705: 四方攒尖顶方殿 + 四向抱厦 + 四门牌坊)
    yyx, yyy = -555.0, 705.0
    p = new_parts()
    add_hall_parts(p, yyx, yyy, LAND_Z, 16.0, 16.0, 5.0, 4.2, 1.0, "cuanjian", "YMY_YellowTile", double_eave=True, bays=5, stairs=False)
    # Four-sided radiating verandas (四向抱厦)
    for dx, dy, rz in [(0, -11.5, 0), (0, 11.5, math.pi), (-11.5, 0, -math.pi / 2), (11.5, 0, math.pi / 2)]:
        add_hall_parts(p, yyx + dx, yyy + dy, LAND_Z, 9.0, 5.5, 3.6, 2.2, 0.85, "xieshan", "YMY_YellowTile", rot_z=rz, bays=3, stairs=False)
    add_paifang_parts(p, yyx, yyy - 21.0, LAND_Z, 12.0, 6.8, rot_z=0.0, tile_mat="YMY_YellowTile")
    merge_part_bmeshes("YMY_鱼跃鸢飞_四方攒尖殿群", p, col_nw)

    # =========================================================================
    # 4. 西北 10 景 (逐景按四十景图独立多建筑格局重制, 彻底消除单盒模板!)
    # =========================================================================
    # 4.1 武陵春色 (桃花源格局: 壶中天正殿 + 桃花坞草堂 + 曲廊 + 石门)
    cx, cy = lm_xy(osm, "武陵春色", (-834.7, 137.5))
    p = new_parts()
    add_hall_parts(p, cx, cy + 6.0, LAND_Z, 20.0, 10.0, 4.2, 2.9, 0.85, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, cx - 16.0, cy - 10.0, LAND_Z, 13.0, 7.5, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=0.3, bays=3)
    add_pavilion_parts(p, cx + 16.0, cy - 10.0, LAND_Z, radius=3.6, eave_h=3.3, roof_h=2.5, sides=6, tile_mat="YMY_GreyTile")
    add_corridor_parts(p, (cx - 10.0, cy + 2.0), (cx - 15.0, cy - 5.0), LAND_Z, 2.3, 2.9)
    merge_part_bmeshes("YMY_武陵春色_壶中天院落", p, col_nw)

    # 4.2 月地云居 (佛寺格局: 重檐正殿 + 东西配殿 + 钟鼓亭 + 山门)
    cx, cy = -1118.0, 111.7
    p = new_parts()
    add_hall_parts(p, cx, cy + 8.0, LAND_Z, 22.0, 11.5, 4.8, 3.8, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    add_hall_parts(p, cx, cy - 14.0, LAND_Z, 15.0, 8.0, 3.9, 2.6, 0.8, "xieshan", "YMY_YellowTile", bays=3)
    add_hall_parts(p, cx - 18.0, cy - 3.0, LAND_Z, 14.0, 7.0, 3.7, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, cx + 18.0, cy - 3.0, LAND_Z, 14.0, 7.0, 3.7, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    merge_part_bmeshes("YMY_月地云居_佛寺群", p, col_nw)

    # 4.3 汇芳书院 (眉月形书院: 正殿 + 涵远斋 + 断桥残雪亭 + 东西廊)
    cx, cy = -985.4, 579.0
    p = new_parts()
    add_hall_parts(p, cx, cy + 8.0, LAND_Z, 24.0, 11.0, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", bays=7)
    add_hall_parts(p, cx - 18.0, cy - 8.0, LAND_Z, 14.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=-0.45, bays=3)
    add_hall_parts(p, cx + 18.0, cy - 8.0, LAND_Z, 14.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=0.45, bays=3)
    add_pavilion_parts(p, cx, cy - 16.0, LAND_Z, radius=3.8, eave_h=3.4, roof_h=2.6, sides=8, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_汇芳书院_眉月书院群", p, col_nw)

    # 4.4 濂溪乐处 (干地主殿群慎修思永落座于干岸 -882, 400 + 临水荷风亭水中建筑于 -812, 484!)
    cx, cy = -882.4, 399.9
    p = new_parts()
    add_hall_parts(p, cx, cy + 6.0, LAND_Z, 26.0, 12.5, 4.7, 3.4, 0.95, "xieshan", "YMY_GreyTile", bays=7)
    add_hall_parts(p, cx, cy - 14.0, LAND_Z, 18.0, 9.0, 4.0, 2.7, 0.8, "yingshan", "YMY_GreyTile", bays=5)
    add_corridor_parts(p, (cx - 15.0, cy - 14.0), (cx - 15.0, cy + 6.0), LAND_Z, 2.5, 3.0)
    add_corridor_parts(p, (cx + 15.0, cy - 14.0), (cx + 15.0, cy + 6.0), LAND_Z, 2.5, 3.0)
    merge_part_bmeshes("YMY_濂溪乐处_慎修思永主殿群", p, col_nw)
    # 临水荷风亭 (sourced water pavilion on lakebed piers at OSM 濂溪乐处 lotus pool!)
    wp = new_parts()
    add_box(wp["YMY_Marble"], -811.8, 484.3, LAKEBED_Z, 11.0, 11.0, LAND_Z - LAKEBED_Z + 0.6)
    add_pavilion_parts(wp, -811.8, 484.3, LAND_Z + 0.6, radius=4.8, eave_h=3.8, roof_h=3.0, platform_h=0.2, sides=8, tile_mat="YMY_GreenTile", double_eave=True)
    merge_part_bmeshes("YMY_濂溪乐处_临水荷风亭", wp, col_nw)

    # 4.5 北远山村 (田园村舍: 课农轩 + 稻凉楼重檐 + 东西村舍 + 曲廊)
    cx, cy = lm_xy(osm, "北远山村", (-750.9, 716.8))
    p = new_parts()
    add_hall_parts(p, cx, cy + 8.0, LAND_Z, 22.0, 10.5, 4.4, 3.5, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    add_hall_parts(p, cx - 18.0, cy - 8.0, LAND_Z, 15.0, 7.5, 3.6, 2.3, 0.65, "yingshan", "YMY_GreyTile", bays=3)
    add_hall_parts(p, cx + 18.0, cy - 8.0, LAND_Z, 14.0, 7.5, 3.6, 2.3, 0.65, "yingshan", "YMY_GreyTile", bays=3)
    add_corridor_parts(p, (cx - 12.0, cy + 4.0), (cx - 18.0, cy - 3.0), LAND_Z, 2.2, 2.9)
    merge_part_bmeshes("YMY_北远山村_课农轩村舍群", p, col_nw)

    # 4.6 多稼如云 (重檐观稼主殿 + 东西配轩 + 游廊 + 八角亭)
    cx, cy = lm_xy(osm, "多稼如云", (-657.3, 635.1))
    p = new_parts()
    add_hall_parts(p, cx, cy + 6.0, LAND_Z, 24.0, 11.5, 4.6, 3.6, 0.9, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    add_hall_parts(p, cx - 18.0, cy - 10.0, LAND_Z, 14.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, cx + 18.0, cy - 10.0, LAND_Z, 14.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_pavilion_parts(p, cx, cy - 16.0, LAND_Z, radius=3.6, eave_h=3.4, roof_h=2.5, sides=8, tile_mat="YMY_GreyTile")
    merge_part_bmeshes("YMY_多稼如云_观稼轩群", p, col_nw)

    # 4.7 映水兰香 (dry bank -717, 218: 正殿 + 织染轩 + 东西廊 + 兰香亭)
    cx, cy = -717.0, 217.8
    p = new_parts()
    add_hall_parts(p, cx, cy + 4.0, LAND_Z, 20.0, 10.0, 4.2, 2.9, 0.85, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, cx - 15.0, cy - 10.0, LAND_Z, 12.0, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", bays=3)
    add_pavilion_parts(p, cx + 14.0, cy - 10.0, LAND_Z, radius=3.5, eave_h=3.3, roof_h=2.5, sides=6, tile_mat="YMY_GreenTile")
    add_corridor_parts(p, (cx + 10.0, cy + 2.0), (cx + 14.0, cy - 6.0), LAND_Z, 2.3, 2.9)
    merge_part_bmeshes("YMY_映水兰香_兰香轩群", p, col_nw)

    # 4.8 坐石临流 (同乐园清音阁三层大戏台 + 兰亭八柱重檐亭 + 买卖街东西廊房!)
    cx, cy = lm_xy(osm, "坐石临流", (-428.5, 346.2))
    p = new_parts()
    # 清音阁大戏楼 (high double-eave opera stage)
    add_hall_parts(p, cx, cy + 10.0, LAND_Z, 18.0, 14.0, 6.2, 4.5, 1.1, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    # 观戏正殿
    add_hall_parts(p, cx, cy - 14.0, LAND_Z, 22.0, 10.5, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    # 东西看楼廊房
    add_corridor_parts(p, (cx - 16.0, cy - 14.0), (cx - 16.0, cy + 10.0), LAND_Z, 3.2, 3.6)
    add_corridor_parts(p, (cx + 16.0, cy - 14.0), (cx + 16.0, cy + 10.0), LAND_Z, 3.2, 3.6)
    # 兰亭八柱亭
    add_pavilion_parts(p, cx + 22.0, cy - 18.0, LAND_Z, radius=4.2, eave_h=3.6, roof_h=2.9, sides=8, tile_mat="YMY_GreenTile", double_eave=True)
    merge_part_bmeshes("YMY_坐石临流_同乐园戏台兰亭群", p, col_nw)

    # 4.9 曲院风荷 (干岸主院落 -353.6, 29.9 + 荷池临水风荷亭水中建筑于 -280.8, -31.2!)
    cx, cy = -353.6, 29.9
    p = new_parts()
    add_hall_parts(p, cx, cy + 4.0, LAND_Z, 20.0, 10.0, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, cx - 14.0, cy - 10.0, LAND_Z, 12.0, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_pavilion_parts(p, cx + 14.0, cy - 8.0, LAND_Z, radius=3.5, eave_h=3.3, roof_h=2.5, sides=6, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_曲院风荷_干岸主院落", p, col_nw)
    # 临水风荷亭 (sourced water pavilion on lakebed piers at OSM 曲院风荷 lotus lake!)
    wp = new_parts()
    add_box(wp["YMY_Marble"], -280.8, -31.2, LAKEBED_Z, 10.0, 10.0, LAND_Z - LAKEBED_Z + 0.6)
    add_pavilion_parts(wp, -280.8, -31.2, LAND_Z + 0.6, radius=4.5, eave_h=3.7, roof_h=2.9, platform_h=0.2, sides=8, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_曲院风荷_临水风荷亭", wp, col_nw)

    # 4.10 洞天深处 (皇子读书处四组院落 + 福园门 + 东西配殿 + 宫墙)
    cx, cy = lm_xy(osm, "洞天深处", (-190.7, -256.0))
    p = new_parts()
    add_hall_parts(p, cx, cy + 12.0, LAND_Z, 24.0, 11.0, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, cx, cy - 14.0, LAND_Z, 18.0, 9.0, 4.0, 2.7, 0.8, "yingshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, cx - 22.0, cy - 1.0, LAND_Z, 16.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, cx + 22.0, cy - 1.0, LAND_Z, 16.0, 7.5, 3.7, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_wall_loop_parts(p, [
        (cx - 28.0, cy - 24.0), (cx + 28.0, cy - 24.0), (cx + 28.0, cy + 24.0), (cx - 28.0, cy + 24.0)
    ], LAND_Z, 2.8, 0.6, "YMY_GreyWall", closed=True)
    merge_part_bmeshes("YMY_洞天深处_皇子院落群", p, col_nw)

    out_path = MOD_DIR / "福海与四十景.blend"
    size = save_module(out_path)
    print(f"BUILT Y7 {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_fuhai_module()
