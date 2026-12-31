"""Batch Y2: Build 九州与正大光明 module (大宫门, 正大光明, 勤政亲贤, 九洲清晏三路三进, 后湖八洲, 长春仙馆 & 石桥)."""

import math
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAND_Z,
    MOD_DIR,
    add_box,
    build_arch_bridge,
    build_chinese_hall,
    build_courtyard_enclosure,
    clear_scene,
    get_or_create_collection,
    load_osm,
    make_mesh_from_bmesh,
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

    # Exact OSM control coordinates
    zd_x, zd_y = lm_xy(osm, "正大光明", (-566.67, -354.57))
    jz_x, jz_y = lm_xy(osm, "九洲清晏", (-565.07, -244.95))
    qz_x, qz_y = lm_xy(osm, "勤政亲贤", (-404.0, -280.6))

    # =========================================================================
    # 1. 大宫门 & 正大光明景区 (165 m E-W x 160 m N-S [文献值])
    # =========================================================================
    # 大宫门 (Grand Palace Gate, south of 正大光明)
    build_chinese_hall(
        col_zd, "YMY_大宫门", zd_x, zd_y - 185.0, LAND_Z,
        length=24.0, depth=11.0, eave_h=5.2, roof_h=3.8, platform_h=1.2,
        roof_type="wudian", tile_mat="YMY_YellowTile", bays=5,
    )
    # 东西朝房 (flanking 大宫门 outer plaza)
    build_chinese_hall(
        col_zd, "YMY_大宫门_东朝房", zd_x + 42.0, zd_y - 142.0, LAND_Z,
        length=34.0, depth=9.0, eave_h=3.8, roof_h=2.4, platform_h=0.6,
        roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=7,
    )
    build_chinese_hall(
        col_zd, "YMY_大宫门_西朝房", zd_x - 42.0, zd_y - 142.0, LAND_Z,
        length=34.0, depth=9.0, eave_h=3.8, roof_h=2.4, platform_h=0.6,
        roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=7,
    )
    # 出入贤良门 (Inner Palace Gate)
    build_chinese_hall(
        col_zd, "YMY_出入贤良门", zd_x, zd_y - 78.0, LAND_Z,
        length=22.0, depth=10.5, eave_h=4.6, roof_h=3.2, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    # 正大光明殿: 面阔七间 39.0 m x 进深 19.0 m, 月台 39.0 m x 13.4 m x 1.28 m [文献值]
    build_chinese_hall(
        col_zd, "YMY_正大光明殿", zd_x, zd_y, LAND_Z,
        length=39.0, depth=19.0, eave_h=5.8, roof_h=4.4, platform_h=1.28,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
        front_terrace=(39.0, 13.4),
    )
    # 正大光明东、西配殿
    build_chinese_hall(
        col_zd, "YMY_正大光明_东配殿", zd_x + 56.0, zd_y - 12.0, LAND_Z,
        length=26.0, depth=10.5, eave_h=4.2, roof_h=2.8, platform_h=0.8,
        roof_type="xieshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=5,
    )
    build_chinese_hall(
        col_zd, "YMY_正大光明_西配殿", zd_x - 56.0, zd_y - 12.0, LAND_Z,
        length=26.0, depth=10.5, eave_h=4.2, roof_h=2.8, platform_h=0.8,
        roof_type="xieshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=5,
    )
    # 正大光明院墙 (165 m x 160 m [文献值])
    build_courtyard_enclosure(
        col_zd, "YMY_正大光明_院墙", zd_x, zd_y - 1.0, LAND_Z,
        sx=165.0, sy=74.0, wall_h=3.4, thick=0.7, gate_south=24.0, gate_north=12.0,
    )
    # 宫门至正大光明御道
    bm_road = bmesh.new()
    add_box(bm_road, zd_x, zd_y - 130.0, LAND_Z, 9.0, 80.0, 0.08)
    add_box(bm_road, zd_x, zd_y - 50.0, LAND_Z, 9.0, 32.0, 0.08)
    make_mesh_from_bmesh("YMY_正大光明_御道", bm_road, "YMY_Road", col_zd)

    # =========================================================================
    # 2. 勤政亲贤 (East of 正大光明, OSM实测点位)
    # =========================================================================
    build_chinese_hall(
        col_zd, "YMY_勤政亲贤_正殿", qz_x, qz_y + 10.0, LAND_Z,
        length=26.0, depth=12.5, eave_h=4.8, roof_h=3.2, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    build_chinese_hall(
        col_zd, "YMY_勤政亲贤_南门殿", qz_x, qz_y - 26.0, LAND_Z,
        length=16.0, depth=8.5, eave_h=3.8, roof_h=2.5, platform_h=0.7,
        roof_type="yingshan", tile_mat="YMY_GreyTile", bays=3,
    )
    build_chinese_hall(
        col_zd, "YMY_勤政亲贤_东配殿", qz_x + 24.0, qz_y - 8.0, LAND_Z,
        length=20.0, depth=8.5, eave_h=3.6, roof_h=2.3, platform_h=0.6,
        roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=5,
    )
    build_chinese_hall(
        col_zd, "YMY_勤政亲贤_西配殿", qz_x - 24.0, qz_y - 8.0, LAND_Z,
        length=20.0, depth=8.5, eave_h=3.6, roof_h=2.3, platform_h=0.6,
        roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=5,
    )
    build_courtyard_enclosure(
        col_zd, "YMY_勤政亲贤_院墙", qz_x, qz_y - 4.0, LAND_Z,
        sx=68.0, sy=66.0, wall_h=3.0, thick=0.6, gate_south=16.0,
    )

    # =========================================================================
    # 3. 九洲清晏 (东西 234 m x 南北 116 m, 东中西三路, 中路三进 [文献值])
    # =========================================================================
    # 中路一进: 圆明园殿
    build_chinese_hall(
        col_jz, "YMY_圆明园殿", jz_x, jz_y - 26.0, LAND_Z,
        length=28.0, depth=13.5, eave_h=4.8, roof_h=3.4, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    # 中路二进: 奉三无私殿
    build_chinese_hall(
        col_jz, "YMY_奉三无私殿", jz_x, jz_y, LAND_Z,
        length=36.0, depth=15.0, eave_h=5.2, roof_h=3.8, platform_h=1.15,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
    )
    # 中路三进: 九洲清晏殿 (临后湖南岸)
    build_chinese_hall(
        col_jz, "YMY_九洲清晏殿", jz_x, jz_y + 36.0, LAND_Z,
        length=38.0, depth=16.0, eave_h=5.4, roof_h=4.0, platform_h=1.2,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
        front_terrace=(30.0, 8.0),
    )
    # 西路: 乐安和 & 清晖阁 (二层重檐楼阁)
    build_chinese_hall(
        col_jz, "YMY_九洲清晏_西路乐安和", jz_x - 68.0, jz_y - 12.0, LAND_Z,
        length=26.0, depth=12.0, eave_h=4.4, roof_h=3.0, platform_h=0.9,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    build_chinese_hall(
        col_jz, "YMY_九洲清晏_西路清晖阁", jz_x - 68.0, jz_y + 26.0, LAND_Z,
        length=22.0, depth=12.0, eave_h=4.6, roof_h=4.2, platform_h=0.9,
        roof_type="xieshan", tile_mat="YMY_GreyTile", double_eave=True, bays=5,
    )
    # 东路: 东配殿与天地一家春院落
    build_chinese_hall(
        col_jz, "YMY_九洲清晏_东路正殿", jz_x + 68.0, jz_y - 10.0, LAND_Z,
        length=26.0, depth=12.0, eave_h=4.4, roof_h=3.0, platform_h=0.9,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    build_chinese_hall(
        col_jz, "YMY_九洲清晏_东路北阁", jz_x + 68.0, jz_y + 28.0, LAND_Z,
        length=22.0, depth=11.0, eave_h=4.2, roof_h=2.8, platform_h=0.8,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    # 九洲清晏外围院墙 (234 m x 116 m [文献值])
    build_courtyard_enclosure(
        col_jz, "YMY_九洲清晏_外院墙", jz_x, jz_y + 8.0, LAND_Z,
        sx=234.0, sy=102.0, wall_h=3.2, thick=0.65, gate_south=16.0, gate_north=18.0,
    )

    # =========================================================================
    # 4. 后湖其余八洲 + 长春仙馆 (全部按 OSM 实测控制点归位)
    # =========================================================================
    def build_island_complex(label, fallback_xy, main_l, main_d, double=False, tile="YMY_GreyTile",
                             roof="xieshan", side_wings=True, court_sz=(58.0, 52.0)):
        cx, cy = lm_xy(osm, label, fallback_xy)
        build_chinese_hall(
            col_8, f"YMY_{label}_主殿", cx, cy + 6.0, LAND_Z,
            length=main_l, depth=main_d, eave_h=4.5, roof_h=3.4 if not double else 4.2,
            platform_h=0.9, roof_type=roof, tile_mat=tile, double_eave=double, bays=5,
        )
        if side_wings:
            build_chinese_hall(
                col_8, f"YMY_{label}_东配房", cx + court_sz[0] * 0.34, cy - 8.0, LAND_Z,
                length=16.0, depth=7.5, eave_h=3.4, roof_h=2.1, platform_h=0.55,
                roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=3,
            )
            build_chinese_hall(
                col_8, f"YMY_{label}_西配房", cx - court_sz[0] * 0.34, cy - 8.0, LAND_Z,
                length=16.0, depth=7.5, eave_h=3.4, roof_h=2.1, platform_h=0.55,
                roof_type="yingshan", tile_mat="YMY_GreyTile", rot_z=math.pi / 2, bays=3,
            )
        build_courtyard_enclosure(
            col_8, f"YMY_{label}_院墙", cx, cy, LAND_Z,
            sx=court_sz[0], sy=court_sz[1], wall_h=2.8, thick=0.55, gate_south=10.0,
        )

    build_island_complex("镂月开云", (-445.8, -144.8), 22.0, 11.0, double=False, court_sz=(54.0, 48.0))
    build_island_complex("天然图画", (-438.1, -0.7),   24.0, 12.0, double=True,  court_sz=(58.0, 52.0))
    build_island_complex("碧桐书院", (-488.5, 127.9),  22.0, 11.0, double=False, court_sz=(56.0, 50.0))
    build_island_complex("慈云普护", (-573.9, 75.3),   20.0, 12.0, double=False, tile="YMY_YellowTile", court_sz=(52.0, 48.0))
    build_island_complex("上下天光", (-657.2, 43.5),   22.0, 11.5, double=True,  court_sz=(54.0, 48.0))
    build_island_complex("杏花春馆", (-761.7, -41.9),  20.0, 10.5, double=False, court_sz=(52.0, 46.0))
    build_island_complex("坦坦荡荡", (-758.1, -103.7), 22.0, 10.5, double=False, court_sz=(56.0, 48.0))
    build_island_complex("茹古涵今", (-739.5, -205.6), 24.0, 12.0, double=False, court_sz=(58.0, 52.0))
    build_island_complex("长春仙馆", (-725.0, -349.3), 26.0, 12.5, double=False, court_sz=(66.0, 62.0))

    # =========================================================================
    # 5. 九洲石桥 (连接九洲与正大光明/后湖两岸的 8 座汉白玉拱桥)
    # =========================================================================
    bridges = [
        ("YMY_桥_九洲南主桥", (-565.0, -314.0), (-565.0, -292.0)),
        ("YMY_桥_镂月开云桥", (-476.0, -182.0), (-468.0, -172.0)),
        ("YMY_桥_天然图画桥", (-442.0, -78.0),  (-440.0, -45.0)),
        ("YMY_桥_碧桐书院桥", (-465.0, 68.0),   (-478.0, 94.0)),
        ("YMY_桥_慈云普护桥", (-525.0, 88.0),   (-544.0, 82.0)),
        ("YMY_桥_上下天光桥", (-605.0, 58.0),   (-624.0, 52.0)),
        ("YMY_桥_坦坦荡荡桥", (-750.0, -135.0), (-746.0, -172.0)),
        ("YMY_桥_茹古涵今桥", (-705.0, -218.0), (-688.0, -224.0)),
    ]
    for bname, p0, p1 in bridges:
        build_arch_bridge(col_br, bname, p0, p1, width=4.6, arch_h=1.6, z0=LAND_Z)

    out_path = MOD_DIR / "九州与正大光明.blend"
    size = save_module(out_path)
    print(f"BUILT {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_jiuzhou_module()
