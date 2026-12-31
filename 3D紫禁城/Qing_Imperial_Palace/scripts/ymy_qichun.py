"""Module 05 (Batch Y8): 绮春园与正觉寺 (One building = one object, zero internal self-overlaps,
all dry buildings on OSM dry banks/islands, 残桥 spanning real water with 0 embankment clash)."""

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
    build_corridor_obj,
    build_courtyard_enclosure,
    build_paifang_obj,
    build_pavilion_obj,
    build_wall_obj,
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
    # 1. 正觉寺 (每栋独立对象: 山门、天王殿、三圣殿、最上楼、东西配廊、寺墙)
    # =========================================================================
    ss_x, ss_y = lm_xy(osm, "三圣殿", (527.68, -642.18))
    zs_x, zs_y = lm_xy(osm, "最上楼", (518.14, -588.58))
    build_chinese_hall(col_zj, "YMY_正觉寺_山门", ss_x, ss_y - 46.0, LAND_Z, 16.0, 8.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=3)
    build_chinese_hall(col_zj, "YMY_正觉寺_天王殿", ss_x, ss_y - 24.0, LAND_Z, 20.0, 10.5, 4.4, 3.0, 0.9, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_zj, "YMY_正觉寺_三圣殿", ss_x, ss_y, LAND_Z, 26.0, 13.5, 5.0, 3.8, 1.1, "xieshan", "YMY_YellowTile", bays=5)
    build_chinese_hall(col_zj, "YMY_正觉寺_最上楼", zs_x, zs_y, LAND_Z, 26.0, 12.0, 4.8, 4.0, 1.0, "xieshan", "YMY_GreyTile", double_eave=True, bays=7)
    build_corridor_obj(col_zj, "YMY_正觉寺_西配廊", (ss_x - 18.0, ss_y - 20.0), (ss_x - 18.0, ss_y - 4.0), LAND_Z, 2.4, 3.0)
    build_corridor_obj(col_zj, "YMY_正觉寺_东配廊", (ss_x + 18.0, ss_y - 20.0), (ss_x + 18.0, ss_y - 4.0), LAND_Z, 2.4, 3.0)
    build_wall_obj(col_zj, "YMY_正觉寺_寺墙", [
        (ss_x - 32.0, ss_y - 54.0), (ss_x + 28.0, ss_y - 54.0),
        (ss_x + 28.0, zs_y + 16.0), (ss_x - 32.0, zs_y + 16.0),
    ], LAND_Z, wall_h=3.3, thick=0.65, closed=True, gaps={0: 18.0})

    # =========================================================================
    # 2. 绮春园诸景 (全部独立对象, 落座于 OSM 干岸/干岛)
    # =========================================================================
    build_chinese_hall(col_qc, "YMY_绮春园_新宫门", 480.0, -586.0, LAND_Z, 22.0, 10.5, 4.6, 3.4, 1.0, "xieshan", "YMY_YellowTile", bays=5)
    build_paifang_obj(col_qc, "YMY_绮春园_宫门牌坊", 480.0, -604.0, LAND_Z, 14.0, 7.2, rot_z=0.0, tile_mat="YMY_YellowTile")

    build_chinese_hall(col_qc, "YMY_绮春园_迎晖殿", 470.0, -502.0, LAND_Z, 26.0, 12.5, 4.8, 3.5, 1.0, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_qc, "YMY_绮春园_迎晖殿西配殿", 450.0, -514.0, LAND_Z, 12.0, 6.5, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)
    build_chinese_hall(col_qc, "YMY_绮春园_迎晖殿东配殿", 490.0, -514.0, LAND_Z, 12.0, 6.5, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)

    build_pavilion_obj(col_qc, "YMY_绮春园_鉴碧亭", 650.0, -445.0, LAND_Z, radius=5.2, eave_h=4.0, roof_h=3.4, platform_h=0.85, sides=8, tile_mat="YMY_GreenTile", double_eave=True)

    build_chinese_hall(col_qc, "YMY_绮春园_敷春堂正殿", 468.0, -418.0, LAND_Z, 26.0, 12.0, 5.0, 3.6, 1.05, "xieshan", "YMY_GreyTile", bays=7)
    build_chinese_hall(col_qc, "YMY_绮春园_敷春堂前殿", 468.0, -440.0, LAND_Z, 19.0, 9.0, 4.1, 2.8, 0.85, "yingshan", "YMY_GreyTile", bays=5, stairs=False)
    build_courtyard_enclosure(col_qc, "YMY_绮春园_敷春堂院墙", 468.0, -426.0, LAND_Z, 48.0, 44.0, wall_h=2.8, thick=0.6, gate_south=8.0)

    # 天心水面 + 春泽斋 + 展诗应律 + 庄严法界 + 生冬室 (每栋独立对象)
    tx_x, tx_y = lm_xy(osm, "天心水面", (578.2, -434.7))
    build_chinese_hall(col_qc, "YMY_天心水面_主殿", tx_x, tx_y, LAND_Z, 18.0, 9.0, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", bays=5)
    build_pavilion_obj(col_qc, "YMY_天心水面_临水亭", tx_x + 15.0, tx_y - 6.0, LAND_Z, radius=3.5, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreenTile")

    build_chinese_hall(col_qc, "YMY_春泽斋_主殿", 441.8, -198.7, LAND_Z, 20.0, 10.0, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)
    build_pavilion_obj(col_qc, "YMY_春泽斋_荷亭", 460.0, -208.0, LAND_Z, radius=3.8, eave_h=3.3, roof_h=2.4, sides=8, tile_mat="YMY_GreenTile")

    build_chinese_hall(col_qc, "YMY_展诗应律_主殿", 538.2, -218.6, LAND_Z, 20.0, 10.0, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_qc, "YMY_展诗应律_配房", 522.0, -224.0, LAND_Z, 11.0, 6.0, 3.4, 2.1, 0.65, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)

    build_chinese_hall(col_qc, "YMY_庄严法界_佛殿", 555.7, -318.7, LAND_Z, 19.0, 10.0, 4.5, 3.1, 0.85, "xieshan", "YMY_YellowTile", double_eave=True, bays=5)
    build_pavilion_obj(col_qc, "YMY_庄严法界_钟楼", 574.0, -326.0, LAND_Z, radius=3.6, eave_h=3.4, roof_h=2.5, sides=4, tile_mat="YMY_YellowTile")

    build_chinese_hall(col_qc, "YMY_生冬室_主殿", 424.7, -269.7, LAND_Z, 17.0, 9.0, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=3)

    # 残桥 (绮春园湖心石桥, OSM实测点位, 跨水且与驳岸0穿插!)
    cq_x, cq_y = lm_xy(osm, "残桥", (629.2, -462.8))
    build_arch_bridge(col_qc, "YMY_桥_绮春园残桥", (cq_x - 14.0, cq_y - 10.0), (cq_x + 14.0, cq_y + 10.0), width=4.6, arch_h=1.6, z0=LAND_Z)

    out_path = MOD_DIR / "绮春园与正觉寺.blend"
    size = save_module(out_path)
    print(f"BUILT Y8 {out_path.name}: {size/1024:.1f} KiB, objects={len(col_root.all_objects)}")


if __name__ == "__main__":
    build_qichun_module()
