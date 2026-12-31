"""Batch Y7: Individualized 1780 plans for 正大光明, dense 3-route 样式雷 九洲清晏,
all 8 individualized 后湖八洲 complexes seated on 9 separated islands, and 10 water-spanning stone bridges."""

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
    make_mesh_from_bmesh,
    merge_part_bmeshes,
    new_parts,
    save_module,
)


def lm_xy(osm, name, fallback):
    lm = osm["landmarks"].get(name)
    return (lm["x"], lm["y"]) if lm else fallback


def build_jiuzhou_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_02_Jiuzhou_Zhengda")
    col_zd = get_or_create_collection("YMY_正大光明", col_root)
    col_jz = get_or_create_collection("YMY_九洲清晏", col_root)
    col_8 = get_or_create_collection("YMY_后湖八洲", col_root)
    col_br = get_or_create_collection("YMY_九洲石桥", col_root)

    zd_x, zd_y = lm_xy(osm, "正大光明", (-566.67, -354.57))
    qz_x, qz_y = lm_xy(osm, "勤政亲贤", (-404.0, -280.6))

    # =========================================================================
    # 1. 正大光明 + 大宫门南广场 (163x291m广场, 曲尺朝房, 扇面御河三桥, 41.6m大影壁)
    # =========================================================================
    # 大影壁 (长41.6m, 位于大宫门直南)
    yb = new_parts()
    add_box(yb["YMY_Marble"], zd_x, zd_y - 385.0, LAND_Z, 42.6, 2.6, 1.2)
    add_box(yb["YMY_RedWall"], zd_x, zd_y - 385.0, LAND_Z + 1.2, 41.6, 1.6, 4.4)
    add_pitched_roof(yb["YMY_YellowTile"], zd_x, zd_y - 385.0, LAND_Z + 5.6, 43.2, 3.0, 1.5, "wudian")
    merge_part_bmeshes("YMY_大宫门_大影壁", yb, col_zd)

    # 扇面御河三座汉白玉拱桥 (真正跨水 Y=-660..-595)
    for tag, dx in [("中", 0.0), ("东", 26.0), ("西", -26.0)]:
        build_arch_bridge(col_br, f"YMY_桥_扇面御河{tag}桥", (zd_x + dx, -666.0), (zd_x + dx, -588.0), width=6.2 if dx == 0 else 4.8, arch_h=2.0, z0=LAND_Z)

    # 大宫门 + 东西曲尺朝房 (L-shaped court offices flanking the forecourt)
    dgm = new_parts()
    add_hall_parts(dgm, zd_x, zd_y - 184.0, LAND_Z, 26.0, 12.5, 5.2, 3.8, 1.1, "wudian", "YMY_YellowTile", bays=5)
    for side in (-1, 1):
        # 曲尺朝房 (north-south wing + east-west wing)
        add_hall_parts(dgm, zd_x + side * 66.0, zd_y - 210.0, LAND_Z, 52.0, 9.5, 3.8, 2.4, 0.75, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=9, stairs=False)
        add_hall_parts(dgm, zd_x + side * 42.0, zd_y - 184.0, LAND_Z, 36.0, 9.0, 3.8, 2.4, 0.75, "yingshan", "YMY_GreyTile", bays=7, stairs=False)
    add_paifang_parts(dgm, zd_x - 52.0, zd_y - 315.0, LAND_Z, 13.0, 7.2, rot_z=0.0, tile_mat="YMY_YellowTile")
    add_paifang_parts(dgm, zd_x + 52.0, zd_y - 315.0, LAND_Z, 13.0, 7.2, rot_z=0.0, tile_mat="YMY_YellowTile")
    merge_part_bmeshes("YMY_大宫门及东西朝房", dgm, col_zd)

    # 正大光明殿核心院落 (出入贤良门 + 正大光明殿面阔7间 + 东西配殿 + 东茶膳房 + 宫墙)
    zd = new_parts()
    add_hall_parts(zd, zd_x, zd_y - 78.0, LAND_Z, 22.0, 10.5, 4.5, 3.2, 0.95, "xieshan", "YMY_GreyTile", bays=5)  # 出入贤良门
    add_hall_parts(zd, zd_x, zd_y, LAND_Z, 39.0, 19.0, 5.8, 4.4, 1.28, "xieshan", "YMY_GreyTile", bays=7, front_terrace=(39.0, 13.4))
    add_hall_parts(zd, zd_x + 50.0, zd_y - 12.0, LAND_Z, 26.0, 10.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=5)
    add_hall_parts(zd, zd_x - 50.0, zd_y - 12.0, LAND_Z, 26.0, 10.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=5)
    add_corridor_parts(zd, (zd_x - 22.0, zd_y), (zd_x - 44.0, zd_y), LAND_Z, 3.0, 3.4)
    add_corridor_parts(zd, (zd_x + 22.0, zd_y), (zd_x + 44.0, zd_y), LAND_Z, 3.0, 3.4)
    # South, east, west courtyard walls (keeping clear of 前湖 on north!)
    add_wall_loop_parts(zd, [
        (zd_x - 74.0, zd_y - 78.0), (zd_x - 14.0, zd_y - 78.0)
    ], LAND_Z, 3.3, 0.7, "YMY_RedWall", closed=False)
    add_wall_loop_parts(zd, [
        (zd_x + 14.0, zd_y - 78.0), (zd_x + 74.0, zd_y - 78.0), (zd_x + 74.0, zd_y + 22.0), (zd_x + 12.0, zd_y + 22.0)
    ], LAND_Z, 3.3, 0.7, "YMY_RedWall", closed=False)
    add_wall_loop_parts(zd, [
        (zd_x - 12.0, zd_y + 22.0), (zd_x - 74.0, zd_y + 22.0), (zd_x - 74.0, zd_y - 78.0)
    ], LAND_Z, 3.3, 0.7, "YMY_RedWall", closed=False)
    # 御道 (from 大宫门 to 出入贤良门)
    add_box(zd["YMY_Marble"], zd_x, zd_y - 131.0, LAND_Z, 11.0, 82.0, 0.14)
    merge_part_bmeshes("YMY_正大光明殿院落", zd, col_zd)

    # 勤政亲贤 (理政东院: 勤政殿 + 亲贤殿 + 东西庑廊 + 院墙)
    qz = new_parts()
    add_hall_parts(qz, qz_x, qz_y + 6.0, LAND_Z, 24.0, 12.0, 4.6, 3.2, 0.95, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(qz, qz_x, qz_y - 18.0, LAND_Z, 18.0, 9.5, 4.0, 2.7, 0.8, "yingshan", "YMY_GreyTile", bays=5)
    add_hall_parts(qz, qz_x + 22.0, qz_y - 4.0, LAND_Z, 18.0, 8.0, 3.8, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_corridor_parts(qz, (qz_x - 14.0, qz_y + 6.0), (qz_x - 14.0, qz_y - 18.0), LAND_Z, 2.6, 3.2)
    add_wall_loop_parts(qz, [
        (qz_x - 32.0, qz_y - 32.0), (qz_x + 32.0, qz_y - 32.0), (qz_x + 32.0, qz_y + 26.0), (qz_x - 32.0, qz_y + 26.0)
    ], LAND_Z, 2.9, 0.6, "YMY_RedWall", closed=True)
    merge_part_bmeshes("YMY_勤政亲贤院落", qz, col_zd)

    # =========================================================================
    # 2. 九洲清晏 (样式雷三路密集寝宫群, 100% 落座于前湖与后湖之间的实测九洲清晏干岛!)
    # Dry island span: x = -630..-505, y = -246..-152 (center -566, -196)
    # =========================================================================
    jcx, jcy = -568.0, -193.0
    # 2.1 中路三进主殿群 (圆明园殿 -> 奉三无私殿 -> 九洲清晏殿 + 穿堂游廊 + 东西配殿)
    jz_mid = new_parts()
    add_hall_parts(jz_mid, jcx, jcy - 27.0, LAND_Z, 24.0, 11.5, 4.8, 3.4, 1.0, "xieshan", "YMY_YellowTile", bays=5)  # 圆明园殿
    add_hall_parts(jz_mid, jcx, jcy - 2.0, LAND_Z, 30.0, 13.5, 5.2, 3.8, 1.15, "xieshan", "YMY_YellowTile", bays=7)  # 奉三无私殿
    add_hall_parts(jz_mid, jcx, jcy + 26.0, LAND_Z, 28.0, 13.0, 5.0, 3.6, 1.1, "xieshan", "YMY_YellowTile", bays=7)  # 九洲清晏殿
    # 穿堂游廊 connecting the 3 central halls
    add_corridor_parts(jz_mid, (jcx - 12.0, jcy - 24.0), (jcx - 12.0, jcy + 20.0), LAND_Z, 2.8, 3.3, "YMY_YellowTile")
    add_corridor_parts(jz_mid, (jcx + 12.0, jcy - 24.0), (jcx + 12.0, jcy + 20.0), LAND_Z, 2.8, 3.3, "YMY_YellowTile")
    # 中路东西配殿
    add_hall_parts(jz_mid, jcx - 21.0, jcy - 14.0, LAND_Z, 16.0, 7.5, 3.8, 2.4, 0.75, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(jz_mid, jcx + 21.0, jcy - 14.0, LAND_Z, 16.0, 7.5, 3.8, 2.4, 0.75, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    merge_part_bmeshes("YMY_九洲清晏_中路三进殿群", jz_mid, col_jz)

    # 2.2 西路密集寝宫 (乐安和 + 清晖阁重檐楼 + 露香斋 + 曲廊)
    jz_w = new_parts()
    add_hall_parts(jz_w, jcx - 42.0, jcy - 22.0, LAND_Z, 20.0, 10.0, 4.2, 2.9, 0.85, "xieshan", "YMY_GreyTile", bays=5)  # 乐安和
    add_hall_parts(jz_w, jcx - 42.0, jcy + 4.0, LAND_Z, 18.0, 10.0, 4.4, 3.6, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)  # 清晖阁
    add_hall_parts(jz_w, jcx - 42.0, jcy + 26.0, LAND_Z, 16.0, 8.5, 3.8, 2.5, 0.75, "yingshan", "YMY_GreyTile", bays=3)  # 露香斋
    add_corridor_parts(jz_w, (jcx - 50.0, jcy - 20.0), (jcx - 50.0, jcy + 24.0), LAND_Z, 2.4, 3.1)
    add_corridor_parts(jz_w, (jcx - 30.0, jcy + 4.0), (jcx - 18.0, jcy + 4.0), LAND_Z, 2.6, 3.1)
    add_pavilion_parts(jz_w, jcx - 46.0, jcy + 30.0, LAND_Z, radius=3.2, eave_h=3.4, roof_h=2.6, sides=6, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_九洲清晏_西路乐安和清晖阁", jz_w, col_jz)

    # 2.3 东路密集寝宫 (天地一家春 + 东佛堂 + 重檐北阁 + 游廊)
    jz_e = new_parts()
    add_hall_parts(jz_e, jcx + 42.0, jcy - 22.0, LAND_Z, 20.0, 10.0, 4.2, 2.9, 0.85, "xieshan", "YMY_GreyTile", bays=5)  # 天地一家春
    add_hall_parts(jz_e, jcx + 42.0, jcy + 4.0, LAND_Z, 18.0, 9.5, 4.4, 3.5, 0.85, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)  # 东佛堂
    add_hall_parts(jz_e, jcx + 34.0, jcy + 24.0, LAND_Z, 15.0, 8.0, 3.9, 2.6, 0.75, "xieshan", "YMY_GreyTile", bays=3)  # 东路北阁
    add_corridor_parts(jz_e, (jcx + 50.0, jcy - 20.0), (jcx + 50.0, jcy + 12.0), LAND_Z, 2.4, 3.1)
    add_corridor_parts(jz_e, (jcx + 30.0, jcy + 4.0), (jcx + 18.0, jcy + 4.0), LAND_Z, 2.6, 3.1)
    # Compact perimeter palace wall hugging the dry island (NO giant bare 235x109m rectangle!)
    add_wall_loop_parts(jz_e, [
        (jcx - 54.0, jcy - 37.5), (jcx - 10.0, jcy - 37.5)
    ], LAND_Z, 3.0, 0.6, "YMY_RedWall", closed=False)
    add_wall_loop_parts(jz_e, [
        (jcx + 10.0, jcy - 37.5), (jcx + 54.0, jcy - 37.5), (jcx + 54.0, jcy + 16.0),
        (jcx + 38.0, jcy + 35.0), (jcx - 54.0, jcy + 35.0), (jcx - 54.0, jcy - 37.5)
    ], LAND_Z, 3.0, 0.6, "YMY_RedWall", closed=False)
    merge_part_bmeshes("YMY_九洲清晏_东路寝宫及岛墙", jz_e, col_jz)

    # =========================================================================
    # 3. 后湖其余八洲 (各居独立岛屿, 按四十景图逐景独立建模, 零模板重复!)
    # =========================================================================
    # 3.1 镂月开云 (牡丹台重檐纪恩堂 + 东西竹廊 + 曲尺配轩)
    lx, ly = lm_xy(osm, "镂月开云", (-445.7, -144.8))
    p = new_parts()
    add_hall_parts(p, lx, ly + 4.0, LAND_Z, 20.0, 11.0, 4.4, 3.6, 1.0, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    add_hall_parts(p, lx + 16.0, ly - 10.0, LAND_Z, 12.0, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, lx - 16.0, ly - 10.0, LAND_Z, 12.0, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_corridor_parts(p, (lx - 14.0, ly + 4.0), (lx - 16.0, ly - 4.0), LAND_Z, 2.4, 3.0)
    add_pavilion_parts(p, lx, ly - 16.0, LAND_Z, radius=3.8, eave_h=3.4, roof_h=2.5, sides=6, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_镂月开云_纪恩堂牡丹台群", p, col_8)

    # 3.2 天然图画 (五福堂主殿 + 竹薖重檐楼 + 东西廊 + 朗吟阁八角亭)
    tx, ty = lm_xy(osm, "天然图画", (-438.0, -0.8))
    p = new_parts()
    add_hall_parts(p, tx, ty + 6.0, LAND_Z, 22.0, 11.0, 4.5, 3.2, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, tx, ty - 14.0, LAND_Z, 18.0, 9.5, 4.2, 3.5, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    add_corridor_parts(p, (tx - 14.0, ty - 14.0), (tx - 14.0, ty + 6.0), LAND_Z, 2.5, 3.0)
    add_corridor_parts(p, (tx + 14.0, ty - 14.0), (tx + 14.0, ty + 6.0), LAND_Z, 2.5, 3.0)
    add_pavilion_parts(p, tx + 20.0, ty + 14.0, LAND_Z, radius=4.0, eave_h=3.6, roof_h=2.8, sides=8, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_天然图画_五福堂竹薖群", p, col_8)

    # 3.3 碧桐书院 (书院正殿 + 梧桐轩 + 曲廊 + 翠微亭)
    bx, by = lm_xy(osm, "碧桐书院", (-488.4, 127.9))
    p = new_parts()
    add_hall_parts(p, bx, by + 4.0, LAND_Z, 22.0, 11.0, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, bx - 16.0, by - 10.0, LAND_Z, 14.0, 8.0, 3.8, 2.5, 0.75, "yingshan", "YMY_GreyTile", rot_z=0.35, bays=3)
    add_hall_parts(p, bx + 16.0, by - 10.0, LAND_Z, 14.0, 8.0, 3.8, 2.5, 0.75, "yingshan", "YMY_GreyTile", rot_z=-0.35, bays=3)
    add_corridor_parts(p, (bx - 12.0, by + 4.0), (bx - 16.0, by - 4.0), LAND_Z, 2.4, 3.0)
    add_pavilion_parts(p, bx, by - 16.0, LAND_Z, radius=3.6, eave_h=3.4, roof_h=2.6, sides=8, tile_mat="YMY_GreyTile")
    merge_part_bmeshes("YMY_碧桐书院_书院群", p, col_8)

    # 3.4 慈云普护 (佛楼重檐 + 欢喜佛场配殿 + 钟鼓双亭 + 山门)
    cx, cy = lm_xy(osm, "慈云普护", (-573.8, 75.2))
    p = new_parts()
    add_hall_parts(p, cx, cy + 8.0, LAND_Z, 20.0, 11.0, 4.8, 3.9, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    add_hall_parts(p, cx, cy - 12.0, LAND_Z, 15.0, 8.0, 3.9, 2.6, 0.8, "xieshan", "YMY_YellowTile", bays=3)
    add_pavilion_parts(p, cx - 15.0, cy - 2.0, LAND_Z, radius=3.2, eave_h=3.6, roof_h=2.6, sides=4, tile_mat="YMY_YellowTile")
    add_pavilion_parts(p, cx + 15.0, cy - 2.0, LAND_Z, radius=3.2, eave_h=3.6, roof_h=2.6, sides=4, tile_mat="YMY_YellowTile")
    merge_part_bmeshes("YMY_慈云普护_佛楼群", p, col_8)

    # 3.5 上下天光 (北岸二层主楼seated on dry island + 跨水曲折水榭游廊与双亭seated on lakebed piers!)
    sx, sy = -652.0, 52.0
    p = new_parts()
    add_hall_parts(p, sx, sy + 6.0, LAND_Z, 18.0, 9.5, 4.4, 3.6, 0.9, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    add_hall_parts(p, sx - 13.0, sy + 4.0, LAND_Z, 10.0, 6.5, 3.5, 2.2, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    merge_part_bmeshes("YMY_上下天光_主楼", p, col_8)
    # 临水曲廊与方亭 (documented water pavilion over 后湖, piers seated at LAKEBED_Z!)
    wl = new_parts()
    add_box(wl["YMY_Marble"], sx, sy - 12.5, LAKEBED_Z, 3.2, 14.0, LAND_Z - LAKEBED_Z + 0.35)
    add_box(wl["YMY_RedWood"], sx, sy - 12.5, LAND_Z + 0.35, 2.4, 13.6, 3.0)
    add_pitched_roof(wl["YMY_GreyTile"], sx, sy - 12.5, LAND_Z + 3.35, 3.6, 14.4, 1.1, "yingshan", rot_z=math.pi / 2)
    add_box(wl["YMY_Marble"], sx, sy - 20.0, LAKEBED_Z, 7.6, 7.6, LAND_Z - LAKEBED_Z + 0.45)
    add_pavilion_parts(wl, sx, sy - 20.0, LAND_Z + 0.45, radius=3.5, eave_h=3.4, roof_h=2.7, platform_h=0.2, sides=6, tile_mat="YMY_GreenTile")
    merge_part_bmeshes("YMY_上下天光_水榭曲廊", wl, col_8)

    # 3.6 杏花春馆 (村舍格局 + 杏花轩 + 曲廊 + 矮墙)
    ax, ay = lm_xy(osm, "杏花春馆", (-761.7, -42.0))
    p = new_parts()
    add_hall_parts(p, ax, ay + 4.0, LAND_Z, 18.0, 9.5, 3.9, 2.7, 0.75, "yingshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, ax + 14.0, ay - 6.0, LAND_Z, 12.0, 7.0, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, ax - 14.0, ay - 6.0, LAND_Z, 11.0, 6.5, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_corridor_parts(p, (ax - 12.0, ay + 4.0), (ax - 14.0, ay - 2.0), LAND_Z, 2.2, 2.9)
    merge_part_bmeshes("YMY_杏花春馆_村舍群", p, col_8)

    # 3.7 坦坦荡荡 (compact on its real dry island -758,-134: 素心堂 + 观鱼轩 + 玉泉金鱼池石栏)
    ttx, tty = -768.0, -133.5
    p = new_parts()
    add_hall_parts(p, ttx, tty + 3.5, LAND_Z, 15.0, 7.5, 4.1, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, ttx, tty - 6.5, LAND_Z, 12.0, 6.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", bays=3)
    add_corridor_parts(p, (ttx - 8.5, tty - 6.5), (ttx - 8.5, tty + 3.5), LAND_Z, 2.0, 2.9)
    add_corridor_parts(p, (ttx + 8.5, tty - 6.5), (ttx + 8.5, tty + 3.5), LAND_Z, 2.0, 2.9)
    merge_part_bmeshes("YMY_坦坦荡荡_素心堂观鱼轩", p, col_8)

    # 3.8 茹古涵今 (主殿 + 富春楼重檐阁 + 东西配轩 + 游廊)
    rx, ry = lm_xy(osm, "茹古涵今", (-739.5, -205.7))
    p = new_parts()
    add_hall_parts(p, rx, ry - 4.0, LAND_Z, 20.0, 10.5, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, rx, ry + 14.0, LAND_Z, 18.0, 9.5, 4.4, 3.6, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    add_corridor_parts(p, (rx - 13.0, ry - 4.0), (rx - 13.0, ry + 14.0), LAND_Z, 2.4, 3.0)
    add_corridor_parts(p, (rx + 13.0, ry - 4.0), (rx + 13.0, ry + 14.0), LAND_Z, 2.4, 3.0)
    merge_part_bmeshes("YMY_茹古涵今_富春楼群", p, col_8)

    # 3.9 长春仙馆 (潜邸二进院落 + 东西配殿 + 游廊 + 宫墙)
    ccx, ccy = lm_xy(osm, "长春仙馆", (-725.0, -349.3))
    p = new_parts()
    add_hall_parts(p, ccx, ccy + 12.0, LAND_Z, 24.0, 11.5, 4.5, 3.2, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, ccx, ccy - 14.0, LAND_Z, 19.0, 9.5, 4.0, 2.7, 0.8, "yingshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, ccx - 20.0, ccy - 1.0, LAND_Z, 14.0, 7.5, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, ccx + 20.0, ccy - 1.0, LAND_Z, 14.0, 7.5, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_wall_loop_parts(p, [
        (ccx - 28.0, ccy - 26.0), (ccx + 28.0, ccy - 26.0), (ccx + 28.0, ccy + 26.0), (ccx - 28.0, ccy + 26.0)
    ], LAND_Z, 2.8, 0.6, "YMY_RedWall", closed=True)
    merge_part_bmeshes("YMY_长春仙馆_二进院落", p, col_8)

    # =========================================================================
    # 4. 后湖九洲 10 座真正跨水的汉白玉石桥 (逐一跨过前湖与9条辐射河道!)
    # =========================================================================
    bridges = [
        ("YMY_桥_九洲南主桥",   (-566.0, -328.0), (-566.0, -254.0)),  # 跨前湖 (正大光明 -> 九洲清晏)
        ("YMY_桥_镂月开云桥",   (-509.0, -196.0), (-480.0, -186.0)),  # 跨SE河道 (九洲清晏 -> 镂月开云)
        ("YMY_桥_天然图画桥",   (-442.0,  -92.0), (-442.0,  -64.0)),  # 跨ESE河道 (镂月开云 -> 天然图画)
        ("YMY_桥_碧桐书院桥",   (-458.0,   44.0), (-478.0,   72.0)),  # 跨ENE河道 (天然图画 -> 碧桐书院)
        ("YMY_桥_慈云普护桥",   (-520.0,  102.0), (-548.0,  102.0)),  # 跨NNE河道 (碧桐书院 -> 慈云普护)
        ("YMY_桥_上下天光桥",   (-602.0,   82.0), (-632.0,   82.0)),  # 跨NNW河道 (慈云普护 -> 上下天光)
        ("YMY_桥_杏花春馆桥",   (-716.0,   32.0), (-732.0,    6.0)),  # 跨WNW河道 (上下天光 -> 杏花春馆)
        ("YMY_桥_坦坦荡荡桥",   (-752.0,  -62.0), (-752.0,  -90.0)),  # 跨W河道 (杏花春馆 -> 坦坦荡荡)
        ("YMY_桥_茹古涵今桥",   (-744.0, -142.0), (-724.0, -166.0)),  # 跨WSW河道 (坦坦荡荡 -> 茹古涵今)
        ("YMY_桥_清晏西桥",     (-678.0, -205.0), (-646.0, -205.0)),  # 跨SSW河道 (茹古涵今 -> 九洲清晏)
    ]
    for bname, p0, p1 in bridges:
        build_arch_bridge(col_br, bname, p0, p1, width=4.5, arch_h=1.6, z0=LAND_Z)

    out_path = MOD_DIR / "九州与正大光明.blend"
    size = save_module(out_path)
    print(f"BUILT Y7 {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_jiuzhou_module()
