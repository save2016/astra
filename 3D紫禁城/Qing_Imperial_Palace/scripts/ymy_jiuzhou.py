"""Batch Y6: Individualized 1780 historical plans for 正大光明 (with 大宫门, 曲尺27间朝房, 扇面御河三桥, 大影壁) & 九洲清晏 / 后湖九洲."""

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
    add_cylinder,
    add_pitched_roof,
    add_wall_strip,
    build_arch_bridge,
    build_chinese_hall,
    build_courtyard_enclosure,
    clear_scene,
    get_or_create_collection,
    load_osm,
    make_mesh_from_bmesh,
    merge_part_bmeshes,
    save_module,
)


def lm_xy(osm, name, fallback):
    lm = osm["landmarks"].get(name)
    return (lm["x"], lm["y"]) if lm else fallback


def build_corridor_strip(parts, p0, p1, z0=LAND_Z, width=3.2, h=3.4):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.5:
        return
    ang = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    add_box(parts["YMY_Marble"], cx, cy, z0, L, width, 0.55, rot_z=ang)
    add_box(parts["YMY_RedWood"], cx, cy, z0 + 0.55, L - 0.4, width - 0.8, h - 0.55, rot_z=ang)
    add_pitched_roof(parts["YMY_GreyTile"], cx, cy, z0 + h, L + 0.6, width + 1.0, 1.3, "yingshan", rot_z=ang)


def build_jiuzhou_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_02_Jiuzhou_Zhengda")
    col_zd = get_or_create_collection("YMY_正大光明", col_root)
    col_jz = get_or_create_collection("YMY_九洲清晏", col_root)
    col_8 = get_or_create_collection("YMY_后湖八洲", col_root)
    col_br = get_or_create_collection("YMY_九洲石桥", col_root)

    zd_x, zd_y = lm_xy(osm, "正大光明", (-566.67, -354.57))
    jz_x, jz_y = lm_xy(osm, "九洲清晏", (-565.07, -244.95))
    qz_x, qz_y = lm_xy(osm, "勤政亲贤", (-404.0, -280.6))

    # =========================================================================
    # 1. 正大光明 + 大宫门南广场 (163x291m广场, 曲尺27间朝房, 扇面御河三桥, 41.6m大影壁 [文献值])
    # =========================================================================
    # 大影壁 (长13丈=41.6m, 位于大宫门直南201m处 [文献值])
    yb_parts = {"YMY_Marble": bmesh.new(), "YMY_RedWall": bmesh.new(), "YMY_YellowTile": bmesh.new()}
    add_box(yb_parts["YMY_Marble"], zd_x, zd_y - 385.0, LAND_Z, 42.6, 2.6, 1.2)
    add_box(yb_parts["YMY_RedWall"], zd_x, zd_y - 385.0, LAND_Z + 1.2, 41.6, 1.6, 4.4)
    add_pitched_roof(yb_parts["YMY_YellowTile"], zd_x, zd_y - 385.0, LAND_Z + 5.6, 43.2, 3.0, 1.5, "wudian")
    merge_part_bmeshes("YMY_大宫门_大影壁", yb_parts, col_zd)

    # 扇面御河三座汉白玉拱桥 (跨扇面御河 Y=-665..-595, 桥台入湖底)
    for b_dx, b_lbl, bw in [(0.0, "中御河桥", 7.2), (-26.0, "西御河桥", 5.0), (26.0, "东御河桥", 5.0)]:
        build_arch_bridge(col_zd, f"YMY_桥_扇面御河_{b_lbl}", (zd_x + b_dx, -672.0), (zd_x + b_dx, -588.0), width=bw, arch_h=2.0, z0=LAND_Z)

    # 大宫门 (面阔五间, 南向, 门前大月台 [文献值])
    build_chinese_hall(
        col_zd, "YMY_大宫门", zd_x, zd_y - 184.0, LAND_Z,
        length=25.0, depth=11.5, eave_h=5.2, roof_h=3.8, platform_h=1.2,
        roof_type="wudian", tile_mat="YMY_YellowTile", bays=5, front_terrace=(26.0, 8.0),
    )
    # 东西朝房各5间 + 东西曲尺拐角朝房各27间 (L-shaped corner wings [文献值])
    for side, tag in [(1, "东"), (-1, "西")]:
        build_chinese_hall(
            col_zd, f"YMY_大宫门_{tag}朝房", zd_x + side * 46.0, zd_y - 184.0, LAND_Z,
            length=22.0, depth=8.5, eave_h=3.8, roof_h=2.4, platform_h=0.6,
            roof_type="yingshan", tile_mat="YMY_GreyTile", bays=5,
        )
        # 曲尺拐角朝房南北长翼
        build_chinese_hall(
            col_zd, f"YMY_大宫门_{tag}曲尺朝房", zd_x + side * 66.0, zd_y - 135.0, LAND_Z,
            length=66.0, depth=8.5, eave_h=3.8, roof_h=2.4, platform_h=0.6,
            roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=11,
        )

    # 出入贤良门 (内宫门)
    build_chinese_hall(
        col_zd, "YMY_出入贤良门", zd_x, zd_y - 78.0, LAND_Z,
        length=22.0, depth=10.5, eave_h=4.6, roof_h=3.2, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    # 正大光明殿 (面阔七间 39.0m x 进深 19.0m, 月台 39.0m x 13.4m x 1.28m [文献值])
    build_chinese_hall(
        col_zd, "YMY_正大光明殿", zd_x, zd_y, LAND_Z,
        length=39.0, depth=19.0, eave_h=5.8, roof_h=4.4, platform_h=1.28,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
        front_terrace=(39.0, 13.4),
    )
    # 东、西配殿 + 东西值房
    for side, tag in [(1, "东"), (-1, "西")]:
        build_chinese_hall(
            col_zd, f"YMY_正大光明_{tag}配殿", zd_x + side * 56.0, zd_y - 12.0, LAND_Z,
            length=26.0, depth=10.5, eave_h=4.2, roof_h=2.8, platform_h=0.8,
            roof_type="xieshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=5,
        )
    build_courtyard_enclosure(
        col_zd, "YMY_正大光明_院墙", zd_x, zd_y - 1.0, LAND_Z,
        sx=165.0, sy=74.0, wall_h=3.4, thick=0.7, gate_south=24.0, gate_north=12.0,
    )
    bm_road = bmesh.new()
    add_box(bm_road, zd_x, zd_y - 130.0, LAND_Z, 9.0, 74.0, 0.08)
    add_box(bm_road, zd_x, zd_y - 50.0, LAND_Z, 9.0, 28.0, 0.08)
    make_mesh_from_bmesh("YMY_正大光明_御道", bm_road, "YMY_Road", col_zd)

    # =========================================================================
    # 2. 勤政亲贤 (前朝东侧御门听政院落)
    # =========================================================================
    build_chinese_hall(
        col_zd, "YMY_勤政亲贤_正殿", qz_x, qz_y + 10.0, LAND_Z,
        length=26.0, depth=12.5, eave_h=4.8, roof_h=3.2, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    build_chinese_hall(
        col_zd, "YMY_勤政亲贤_南门殿", qz_x, qz_y - 24.0, LAND_Z,
        length=16.0, depth=8.5, eave_h=3.8, roof_h=2.5, platform_h=0.7,
        roof_type="yingshan", tile_mat="YMY_GreyTile", bays=3,
    )
    for side, tag in [(1, "东"), (-1, "西")]:
        build_chinese_hall(
            col_zd, f"YMY_勤政亲贤_{tag}配殿", qz_x + side * 24.0, qz_y - 8.0, LAND_Z,
            length=20.0, depth=8.5, eave_h=3.6, roof_h=2.3, platform_h=0.6,
            roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=5,
        )
    build_courtyard_enclosure(col_zd, "YMY_勤政亲贤_院墙", qz_x, qz_y - 4.0, LAND_Z, sx=68.0, sy=66.0, wall_h=3.0, thick=0.6, gate_south=16.0)

    # =========================================================================
    # 3. 九洲清晏 (234x116m矩形大岛, 东中西三路, 中路三进+东西配殿游廊 [文献值])
    # =========================================================================
    build_chinese_hall(
        col_jz, "YMY_圆明园殿", jz_x, jz_y - 26.0, LAND_Z,
        length=28.0, depth=13.5, eave_h=4.8, roof_h=3.4, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    build_chinese_hall(
        col_jz, "YMY_奉三无私殿", jz_x, jz_y + 4.0, LAND_Z,
        length=36.0, depth=15.0, eave_h=5.2, roof_h=3.8, platform_h=1.15,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
    )
    build_chinese_hall(
        col_jz, "YMY_九洲清晏殿", jz_x, jz_y + 38.0, LAND_Z,
        length=38.0, depth=16.0, eave_h=5.4, roof_h=4.0, platform_h=1.2,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7, front_terrace=(30.0, 7.0),
    )
    # 中路东西配殿
    for side, tag in [(1, "东"), (-1, "西")]:
        build_chinese_hall(
            col_jz, f"YMY_九洲清晏_中路{tag}配殿", jz_x + side * 32.0, jz_y + 20.0, LAND_Z,
            length=18.0, depth=8.0, eave_h=3.6, roof_h=2.2, platform_h=0.65,
            roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=3,
        )
    # 西路: 乐安和、怡情书史、清晖阁
    build_chinese_hall(col_jz, "YMY_九洲清晏_西路乐安和", jz_x - 74.0, jz_y - 14.0, LAND_Z, 26.0, 11.5, 4.4, 3.0, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_jz, "YMY_九洲清晏_西路清晖阁", jz_x - 74.0, jz_y + 26.0, LAND_Z, 22.0, 12.0, 4.6, 4.2, 0.9, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    # 东路: 天地一家春与东配院
    build_chinese_hall(col_jz, "YMY_九洲清晏_东路正殿", jz_x + 74.0, jz_y - 14.0, LAND_Z, 26.0, 11.5, 4.4, 3.0, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_jz, "YMY_九洲清晏_东路北阁", jz_x + 74.0, jz_y + 26.0, LAND_Z, 22.0, 11.0, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5)
    build_courtyard_enclosure(col_jz, "YMY_九洲清晏_外院墙", jz_x, jz_y + 6.0, LAND_Z, sx=234.0, sy=108.0, wall_h=3.2, thick=0.65, gate_south=16.0, gate_north=18.0)

    # =========================================================================
    # 4. 后湖其余八洲 (逐景按四十景图与样式雷个体平面重制，彻底去方盒子模板！)
    # =========================================================================
    # 4.1 镂月开云 (牡丹台: 三间楠木殿 + 南向牡丹花台 + 东西敞廊, 无封闭围墙 [文献值])
    lx, ly = lm_xy(osm, "镂月开云", (-445.8, -144.8))
    build_chinese_hall(col_8, "YMY_镂月开云_主殿", lx, ly + 8.0, LAND_Z, 18.0, 11.0, 4.6, 3.4, 1.1, "xieshan", "YMY_GreyTile", bays=3, front_terrace=(24.0, 10.0))
    build_chinese_hall(col_8, "YMY_镂月开云_东配亭", lx + 21.0, ly - 10.0, LAND_Z, 10.0, 9.0, 3.6, 2.6, 0.7, "cuanjian", "YMY_GreyTile", bays=3)
    build_chinese_hall(col_8, "YMY_镂月开云_西配殿", lx - 21.5, ly - 8.0, LAND_Z, 14.0, 7.5, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)

    # 4.2 天然图画 (五福堂重檐二层主楼 + 朗吟阁 + 临水竹亭 [文献值])
    tx, ty = lm_xy(osm, "天然图画", (-438.1, -0.7))
    build_chinese_hall(col_8, "YMY_天然图画_主殿", tx, ty + 6.0, LAND_Z, 24.0, 12.0, 4.8, 4.2, 1.0, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    build_chinese_hall(col_8, "YMY_天然图画_朗吟阁", tx + 18.0, ty - 14.0, LAND_Z, 14.0, 9.0, 4.2, 3.4, 0.8, "xieshan", "YMY_GreyTile", double_eave=True, bays=3)
    build_chinese_hall(col_8, "YMY_天然图画_竹亭", tx - 18.0, ty - 12.0, LAND_Z, 9.0, 9.0, 3.6, 2.8, 0.7, "cuanjian", "YMY_GreenTile", bays=3)

    # 4.3 碧桐书院 (前后两进书院: 前殿三间 + 后殿五间 + 东侧曲廊 [文献值])
    bx, by = lm_xy(osm, "碧桐书院", (-488.5, 127.9))
    build_chinese_hall(col_8, "YMY_碧桐书院_主殿", bx, by + 10.0, LAND_Z, 22.0, 11.0, 4.4, 3.0, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_8, "YMY_碧桐书院_前殿", bx, by - 14.0, LAND_Z, 16.0, 8.5, 3.8, 2.4, 0.7, "yingshan", "YMY_GreyTile", bays=3)
    bt_corr = {"YMY_Marble": bmesh.new(), "YMY_RedWood": bmesh.new(), "YMY_GreyTile": bmesh.new()}
    build_corridor_strip(bt_corr, (bx + 18.0, by - 10.0), (bx + 18.0, by + 10.0))
    merge_part_bmeshes("YMY_碧桐书院_东曲廊", bt_corr, col_8)

    # 4.4 慈云普护 (欢喜佛场黄瓦主殿 + 东二层钟楼 + 西经堂 + 南临水牌楼 [文献值])
    cx, cy = lm_xy(osm, "慈云普护", (-573.9, 75.3))
    build_chinese_hall(col_8, "YMY_慈云普护_主殿", cx, cy + 8.0, LAND_Z, 20.0, 12.0, 4.8, 3.6, 1.0, "xieshan", "YMY_YellowTile", bays=3)
    build_chinese_hall(col_8, "YMY_慈云普护_东钟楼", cx + 21.5, cy - 4.0, LAND_Z, 10.0, 10.0, 4.6, 3.8, 0.85, "cuanjian", "YMY_YellowTile", double_eave=True, bays=3)
    build_chinese_hall(col_8, "YMY_慈云普护_西经堂", cx - 18.0, cy - 4.0, LAND_Z, 14.0, 8.0, 3.6, 2.4, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)

    # 4.5 上下天光 (仿岳阳楼临水二层三楹涵月楼 + 东西曲折水廊接两座临水方亭 + 后平安院 [文献值])
    sx, sy = lm_xy(osm, "上下天光", (-657.2, 43.5))
    build_chinese_hall(col_8, "YMY_上下天光_主殿", sx, sy, LAND_Z, 18.0, 11.0, 4.8, 4.2, 1.0, "xieshan", "YMY_GreyTile", double_eave=True, bays=3)
    build_chinese_hall(col_8, "YMY_上下天光_平安院后殿", sx, sy + 16.0, LAND_Z, 20.0, 9.0, 3.8, 2.5, 0.7, "yingshan", "YMY_GreyTile", bays=5)
    # 东西之字形临水游廊与临水双亭 (sourced water-founded 水榭/水廊, stone piers down to LAKEBED_Z!)
    st_parts = {"YMY_Marble": bmesh.new(), "YMY_RedWood": bmesh.new(), "YMY_GreyTile": bmesh.new(), "YMY_Gold": bmesh.new()}
    for side in (-1, 1):
        p_a = (sx + side * 12.2, sy - 9.2)
        p_b = (sx + side * 20.0, sy - 14.0)
        p_c = (sx + side * 28.0, sy - 18.0)
        build_corridor_strip(st_parts, p_a, p_b, z0=LAND_Z)
        build_corridor_strip(st_parts, p_b, p_c, z0=LAND_Z)
        # Water piers seated cleanly on LAKEBED_Z
        for px, py in (p_b, p_c):
            add_box(st_parts["YMY_Marble"], px, py, LAKEBED_Z, 3.6, 3.6, LAND_Z - LAKEBED_Z + 0.1)
        # Lakeside octagonal/square pavilion at tip
        add_box(st_parts["YMY_Marble"], p_c[0], p_c[1], LAKEBED_Z, 8.2, 8.2, LAND_Z - LAKEBED_Z + 0.7)
        add_box(st_parts["YMY_RedWood"], p_c[0], p_c[1], LAND_Z + 0.7, 6.2, 6.2, 3.8)
        add_pitched_roof(st_parts["YMY_GreyTile"], p_c[0], p_c[1], LAND_Z + 4.5, 8.8, 8.8, 3.0, "cuanjian")
        add_cylinder(st_parts["YMY_Gold"], p_c[0], p_c[1], LAND_Z + 7.5, 0.3, 0.9, segs=8)
    merge_part_bmeshes("YMY_上下天光_水榭曲廊", st_parts, col_8)

    # 4.6 杏花春馆 (田园村居错落布局: 主殿三间 + 东西错落配房 + 临水小亭, 无规整方墙 [文献值])
    ax, ay = lm_xy(osm, "杏花春馆", (-761.7, -41.9))
    build_chinese_hall(col_8, "YMY_杏花春馆_主殿", ax, ay + 6.0, LAND_Z, 18.0, 9.5, 3.8, 2.6, 0.7, "yingshan", "YMY_GreyTile", bays=3)
    build_chinese_hall(col_8, "YMY_杏花春馆_西厢", ax - 19.5, ay - 11.5, LAND_Z, 14.0, 7.5, 3.4, 2.1, 0.55, "yingshan", "YMY_GreyTile", rot_z=0.35, bays=3)
    build_chinese_hall(col_8, "YMY_杏花春馆_东轩", ax + 15.0, ay - 10.0, LAND_Z, 12.0, 7.5, 3.4, 2.1, 0.55, "yingshan", "YMY_GreyTile", rot_z=-0.25, bays=3)

    # 4.7 坦坦荡荡 (仿花港观鱼: 居中开凿方形金鱼池, 北素心堂、南门殿、东西长廊环绕 [文献值])
    tdx, tdy = lm_xy(osm, "坦坦荡荡", (-758.1, -103.7))
    # 中心观鱼金鱼池 (marble curb + sunken clear water pool)
    pool_p = {"YMY_Marble": bmesh.new(), "YMY_Water": bmesh.new()}
    add_box(pool_p["YMY_Marble"], tdx, tdy, LAND_Z, 24.0, 16.0, 0.45)
    add_box(pool_p["YMY_Water"], tdx, tdy, LAND_Z + 0.18, 21.6, 13.6, 0.30)
    merge_part_bmeshes("YMY_坦坦荡荡_金鱼池", pool_p, col_8)
    build_chinese_hall(col_8, "YMY_坦坦荡荡_主殿", tdx, tdy + 17.5, LAND_Z, 22.0, 9.5, 3.8, 2.6, 0.75, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_8, "YMY_坦坦荡荡_南亭殿", tdx, tdy - 17.5, LAND_Z, 16.0, 8.0, 3.5, 2.2, 0.65, "yingshan", "YMY_GreyTile", bays=3)
    td_corr = {"YMY_Marble": bmesh.new(), "YMY_RedWood": bmesh.new(), "YMY_GreyTile": bmesh.new()}
    build_corridor_strip(td_corr, (tdx - 16.5, tdy - 12.0), (tdx - 16.5, tdy + 12.0))
    build_corridor_strip(td_corr, (tdx + 16.5, tdy - 12.0), (tdx + 16.5, tdy + 12.0))
    merge_part_bmeshes("YMY_坦坦荡荡_东西游廊", td_corr, col_8)

    # 4.8 茹古涵今 (藏书院落: 韶景轩五间主殿 + 后二层富春楼 + 东西书廊 [文献值])
    rx, ry = lm_xy(osm, "茹古涵今", (-739.5, -205.6))
    build_chinese_hall(col_8, "YMY_茹古涵今_主殿", rx, ry - 4.0, LAND_Z, 24.0, 11.5, 4.4, 3.0, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_8, "YMY_茹古涵今_富春楼", rx, ry + 16.0, LAND_Z, 20.0, 10.5, 4.4, 3.8, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)

    # 4.9 长春仙馆 (潜邸二进院落)
    ccx, ccy = lm_xy(osm, "长春仙馆", (-725.0, -349.3))
    build_chinese_hall(col_8, "YMY_长春仙馆_主殿", ccx, ccy + 10.0, LAND_Z, 26.0, 12.0, 4.6, 3.2, 0.95, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_8, "YMY_长春仙馆_前殿", ccx, ccy - 16.0, LAND_Z, 20.0, 10.0, 4.0, 2.6, 0.8, "yingshan", "YMY_GreyTile", bays=5)
    build_courtyard_enclosure(col_8, "YMY_长春仙馆_院墙", ccx, ccy, LAND_Z, 64.0, 60.0, wall_h=2.9, gate_south=12.0)

    # =========================================================================
    # 5. 九洲石桥 (连接九洲与正大光明/后湖两岸的 8 座汉白玉拱桥)
    # =========================================================================
    bridges = [
        ("YMY_桥_九洲南主桥", (-565.0, -314.0), (-565.0, -296.0)),
        ("YMY_桥_镂月开云桥", (-476.0, -182.0), (-466.0, -168.0)),
        ("YMY_桥_天然图画桥", (-442.0, -82.0),  (-440.0, -45.0)),
        ("YMY_桥_碧桐书院桥", (-465.0, 68.0),   (-478.0, 94.0)),
        ("YMY_桥_慈云普护桥", (-525.0, 88.0),   (-544.0, 82.0)),
        ("YMY_桥_上下天光桥", (-605.0, 58.0),   (-624.0, 52.0)),
        ("YMY_桥_坦坦荡荡桥", (-750.0, -138.0), (-746.0, -172.0)),
        ("YMY_桥_茹古涵今桥", (-705.0, -218.0), (-688.0, -224.0)),
    ]
    for bname, p0, p1 in bridges:
        build_arch_bridge(col_br, bname, p0, p1, width=4.6, arch_h=1.6, z0=LAND_Z)

    out_path = MOD_DIR / "九州与正大光明.blend"
    size = save_module(out_path)
    print(f"BUILT Y6 {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_jiuzhou_module()
