"""Batch Y5: Build 绮春园与正觉寺 module (绮春园宫门, 敷春堂, 迎晖殿, 鉴碧亭, 天心水面, 残桥, 春泽斋, 展诗应律, 庄严法界, 正觉寺山门/天王殿/三圣殿/最上楼)."""

import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAND_Z,
    MOD_DIR,
    build_arch_bridge,
    build_chinese_hall,
    build_courtyard_enclosure,
    clear_scene,
    get_or_create_collection,
    load_osm,
    save_module,
)


def lm_xy(osm, name, fallback):
    lm = osm["landmarks"].get(name)
    return (lm["x"], lm["y"]) if lm else fallback


def build_qichun_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_05_Qichun_Zhengjuesi")
    col_qc = get_or_create_collection("YMY_绮春园", col_root)
    col_zj = get_or_create_collection("YMY_正觉寺", col_root)

    # =========================================================================
    # 1. 正觉寺 (绮春园西南侧独成格局, OSM实测三圣殿与最上楼点位)
    # =========================================================================
    ss_x, ss_y = lm_xy(osm, "三圣殿", (527.68, -642.18))
    zs_x, zs_y = lm_xy(osm, "最上楼", (518.14, -588.58))
    # 山门 (south of 三圣殿)
    build_chinese_hall(
        col_zj, "YMY_正觉寺_山门", ss_x, ss_y - 54.0, LAND_Z,
        length=16.0, depth=8.5, eave_h=4.2, roof_h=2.8, platform_h=0.8,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=3,
    )
    # 天王殿
    build_chinese_hall(
        col_zj, "YMY_正觉寺_天王殿", ss_x, ss_y - 28.0, LAND_Z,
        length=20.0, depth=10.5, eave_h=4.4, roof_h=3.0, platform_h=0.9,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    # 三圣殿 (exact OSM position)
    build_chinese_hall(
        col_zj, "YMY_正觉寺_三圣殿", ss_x, ss_y, LAND_Z,
        length=26.0, depth=13.5, eave_h=5.0, roof_h=3.8, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_YellowTile", bays=5,
    )
    # 最上楼 (文殊亭后楼, exact OSM position)
    build_chinese_hall(
        col_zj, "YMY_正觉寺_最上楼", zs_x, zs_y, LAND_Z,
        length=28.0, depth=12.5, eave_h=4.8, roof_h=4.2, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_GreyTile", double_eave=True, bays=7,
    )
    build_courtyard_enclosure(col_zj, "YMY_正觉寺_寺墙", ss_x - 4.0, ss_y + 2.0, LAND_Z, 68.0, 136.0, wall_h=3.4, gate_south=16.0)

    # =========================================================================
    # 2. 绮春园主轴与水系诸景 (全部按 OSM 实测点位归位)
    # =========================================================================
    # 绮春园宫门 & 迎晖殿 (east of 正觉寺, south entrance of 绮春园)
    gm_x, gm_y = 625.0, -690.0
    build_chinese_hall(
        col_qc, "YMY_绮春园宫门", gm_x, gm_y, LAND_Z,
        length=22.0, depth=10.5, eave_h=4.6, roof_h=3.4, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_YellowTile", bays=5,
    )
    build_chinese_hall(
        col_qc, "YMY_绮春园_迎晖殿", gm_x, gm_y + 58.0, LAND_Z,
        length=28.0, depth=13.5, eave_h=4.8, roof_h=3.6, platform_h=1.05,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    build_chinese_hall(
        col_qc, "YMY_绮春园_鉴碧亭", gm_x + 48.0, gm_y + 110.0, LAND_Z,
        length=10.0, depth=10.0, eave_h=3.8, roof_h=3.2, platform_h=0.8,
        roof_type="cuanjian", tile_mat="YMY_GreenTile", bays=3,
    )
    # 敷春堂 (绮春园主殿院落, north of 迎晖殿)
    build_chinese_hall(
        col_qc, "YMY_绮春园_敷春堂正殿", gm_x + 12.0, gm_y + 185.0, LAND_Z,
        length=30.0, depth=14.0, eave_h=5.0, roof_h=3.8, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
    )
    build_courtyard_enclosure(col_qc, "YMY_绮春园_敷春堂院墙", gm_x + 12.0, gm_y + 185.0, LAND_Z, 78.0, 68.0, wall_h=2.8, gate_south=14.0)

    # OSM 实测绮春园诸景
    qc_sites = [
        ("天心水面", (578.16, -434.73), 20.0, 10.0, (48.0, 44.0)),
        ("春泽斋",   (441.80, -198.70), 22.0, 11.0, (56.0, 48.0)),
        ("展诗应律", (540.70, -214.20), 22.0, 11.0, (54.0, 48.0)),
        ("庄严法界", (555.70, -318.70), 20.0, 11.0, (52.0, 48.0)),
        ("生冬室",   (424.70, -269.70), 18.0,  9.5, (46.0, 42.0)),
    ]
    for label, fb, ml, md, csz in qc_sites:
        cx, cy = lm_xy(osm, label, fb)
        build_chinese_hall(
            col_qc, f"YMY_{label}_主殿", cx, cy, LAND_Z,
            length=ml, depth=md, eave_h=4.3, roof_h=3.0, platform_h=0.85,
            roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
        )
        build_courtyard_enclosure(col_qc, f"YMY_{label}_院墙", cx, cy, LAND_Z, csz[0], csz[1], wall_h=2.7, gate_south=10.0)

    # 残桥 (绮春园湖心石桥, OSM实测点位)
    cq_x, cq_y = lm_xy(osm, "残桥", (629.2, -462.8))
    build_arch_bridge(col_qc, "YMY_绮春园_残桥", (cq_x - 14.0, cq_y), (cq_x + 14.0, cq_y), width=4.6, arch_h=1.8, z0=LAND_Z)

    out_path = MOD_DIR / "绮春园与正觉寺.blend"
    size = save_module(out_path)
    print(f"BUILT {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_qichun_module()
