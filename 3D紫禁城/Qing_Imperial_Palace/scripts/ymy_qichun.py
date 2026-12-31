"""Module 05 (Batch Y11): 绮春园与正觉寺 (One building = one object, zero internal self-overlaps,
all dry buildings on OSM dry banks/islands; Y11 Part 2 refines 正觉寺 with 文殊亭+钟鼓楼, plus 敷春堂/春泽斋/展诗应律/生冬室)."""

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
    # 1. 正觉寺 (1773建成; 依据拆分标注: 山门/文殊亭/东西配廊为【原存古建实测】(1773年留存至今原构);
    #    天王殿/三圣殿/最上楼/钟楼/鼓楼为【原存基址+样式雷+2011复建实测】(国图《圆明园卷续编》第十一函页8-12[据凡例细目转载，未核原书] + 老照片):
    #    山门/钟楼/鼓楼/天王殿/三圣殿/文殊亭(八角重檐标志建筑)/最上楼/东西配廊/寺墙, 10对象)
    # =========================================================================
    ss_x, ss_y = lm_xy(osm, "三圣殿", (527.68, -642.18))
    zs_x, zs_y = lm_xy(osm, "最上楼", (518.14, -588.58))
    # Y22 Stage A 出处标注: 本文件各 front_terrace 月台/平台的具体尺寸均无考古或样式雷实测出处，统一标【示意尺寸】（月台构件本身是否有史料记载另见各批依据文档）。
    build_chinese_hall(col_zj, "YMY_正觉寺_山门", ss_x, ss_y - 46.0, LAND_Z, 16.0, 8.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=3, xumi=True, true_xieshan=True, verandah="front", front_terrace=(9.2, 2.6), stairs="front_back", col_r=0.20)
    build_pavilion_obj(col_zj, "YMY_正觉寺_钟楼", ss_x + 19.5, ss_y - 42.0, LAND_Z, radius=3.6, eave_h=4.1, roof_h=2.7, platform_h=0.85, sides=4, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)
    build_pavilion_obj(col_zj, "YMY_正觉寺_鼓楼", ss_x - 19.5, ss_y - 42.0, LAND_Z, radius=3.6, eave_h=4.1, roof_h=2.7, platform_h=0.85, sides=4, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)
    # Y21 Stage A: 依2011复建工程实录（圆明园管理处公开报道：单檐歇山五间，单翘单昂五踩斗栱），补九等五踩大式出檐（原构斗口未能核实）
    # Y22 Stage A 出处标注: 正觉寺天王殿斗栱【2011原址复建实录推定，1780原构斗口未能核实】；与1773年原存部分（山门/文殊亭/东西配廊【原存古建实测】）区分。
    #   正觉寺山门为1773年原存三券式砖石拱门、歇山顶，无木构官式斗栱，维持无斗栱规则（Y18所称“斗栱带”仅为verandah双层额枋示意，非斗栱）。
    build_chinese_hall(col_zj, "YMY_正觉寺_天王殿", ss_x, ss_y - 24.0, LAND_Z, 20.0, 10.5, 4.4, 3.0, 0.9, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", front_terrace=(11.6, 2.8), stairs="front_back", col_r=0.22, dashi_doukou=0.064, dashi_cai=6)
    build_chinese_hall(col_zj, "YMY_正觉寺_三圣殿", ss_x, ss_y, LAND_Z, 26.0, 13.5, 5.0, 3.8, 1.1, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, xumi=True, true_xieshan=True, verandah="all", front_terrace=(18.5, 4.4), stairs="triple", col_r=0.24, dashi_doukou=0.08, dashi_cai=6)
    build_pavilion_obj(col_zj, "YMY_正觉寺_文殊亭", 0.5 * (ss_x + zs_x), 0.5 * (ss_y + zs_y) + 1.0, LAND_Z, radius=5.6, eave_h=4.4, roof_h=3.6, platform_h=1.0, sides=8, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)
    build_chinese_hall(col_zj, "YMY_正觉寺_最上楼", zs_x, zs_y, LAND_Z, 26.0, 12.0, 4.8, 4.0, 1.0, "xieshan", "YMY_GreyTile", two_story=True, xumi=True, true_xieshan=True, verandah="front_back", front_terrace=(16.0, 3.2), stairs="triple", bays=7, col_r=0.22, dashi_doukou=0.08, dashi_cai=3)
    build_corridor_obj(col_zj, "YMY_正觉寺_西配廊", (ss_x - 19.5, ss_y - 20.0), (ss_x - 19.5, ss_y - 4.0), LAND_Z, 2.4, 3.0, roof_type="juanpeng", wall_back=True)
    build_corridor_obj(col_zj, "YMY_正觉寺_东配廊", (ss_x + 19.5, ss_y - 20.0), (ss_x + 19.5, ss_y - 4.0), LAND_Z, 2.4, 3.0, roof_type="juanpeng", wall_back=True)
    build_wall_obj(col_zj, "YMY_正觉寺_寺墙", [
        (ss_x - 32.0, ss_y - 54.0), (ss_x + 28.0, ss_y - 54.0),
        (ss_x + 28.0, zs_y + 16.0), (ss_x - 32.0, zs_y + 16.0),
    ], LAND_Z, wall_h=3.3, thick=0.65, closed=True, gaps={0: 18.0})

    # =========================================================================
    # 2. 绮春园诸景 (全部独立对象, 落座于 OSM 干岸/干岛)
    # =========================================================================
    build_chinese_hall(col_qc, "YMY_绮春园_新宫门", 480.0, -586.0, LAND_Z, 22.0, 10.5, 4.6, 3.4, 1.0, "xieshan", "YMY_YellowTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", front_terrace=(13.0, 3.2), stairs="triple", dashi_doukou=0.08, dashi_cai=3)
    build_paifang_obj(col_qc, "YMY_绮春园_宫门牌坊", 480.0, -604.0, LAND_Z, 14.0, 7.2, rot_z=0.0, tile_mat="YMY_YellowTile")

    build_chinese_hall(col_qc, "YMY_绮春园_迎晖殿", 470.0, -502.0, LAND_Z, 26.0, 12.5, 4.8, 3.5, 1.0, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_qc, "YMY_绮春园_迎晖殿西配殿", 450.0, -514.0, LAND_Z, 12.0, 6.5, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)
    build_chinese_hall(col_qc, "YMY_绮春园_迎晖殿东配殿", 490.0, -514.0, LAND_Z, 12.0, 6.5, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False)

    build_pavilion_obj(col_qc, "YMY_绮春园_鉴碧亭", 650.0, -445.0, LAND_Z, radius=5.2, eave_h=4.0, roof_h=3.4, platform_h=0.85, sides=8, tile_mat="YMY_GreenTile", double_eave=True)

    # 敷春堂 (国图样式雷《绮春园敷春堂地盘图》, 部分依据/示意: 正殿/前殿/东西配殿/南后罩楼/院墙, 6对象)
    build_chinese_hall(col_qc, "YMY_绮春园_敷春堂正殿", 468.0, -416.0, LAND_Z, 25.4, 11.6, 5.0, 3.6, 1.05, "xieshan", "YMY_GreyTile", bays=7, xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", col_r=0.22)
    build_chinese_hall(col_qc, "YMY_绮春园_敷春堂前殿", 468.0, -444.0, LAND_Z, 18.6, 8.6, 4.1, 2.8, 0.85, "xieshan", "YMY_GreyTile", bays=5, stairs="front_back", true_xieshan=True, col_r=0.20)
    build_chinese_hall(col_qc, "YMY_绮春园_敷春堂东配殿", 488.0, -430.0, LAND_Z, 13.8, 6.4, 3.65, 2.3, 0.72, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_chinese_hall(col_qc, "YMY_绮春园_敷春堂西配殿", 448.0, -430.0, LAND_Z, 13.2, 6.2, 3.5, 2.2, 0.68, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)
    build_chinese_hall(col_qc, "YMY_绮春园_敷春堂西侧轩", 427.0, -424.0, LAND_Z, 12.6, 6.8, 3.7, 2.35, 0.70, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, verandah="front", col_r=0.16)
    build_courtyard_enclosure(col_qc, "YMY_绮春园_敷春堂院墙", 468.0, -430.0, LAND_Z, 56.0, 50.0, wall_h=2.8, thick=0.6, gate_south=8.0)

    # 天心水面
    tx_x, tx_y = lm_xy(osm, "天心水面", (578.2, -434.7))
    build_chinese_hall(col_qc, "YMY_天心水面_主殿", tx_x, tx_y, LAND_Z, 18.0, 9.0, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", front_terrace=(11.0, 3.2), stairs="front_back")
    build_pavilion_obj(col_qc, "YMY_天心水面_临水亭", tx_x + 15.0, tx_y - 6.0, LAND_Z, radius=3.5, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreenTile", double_eave=True, xumi=True, railing=True)

    # 春泽斋 (《绮春园全图》四季景区之春, 部分示意: 主殿/荷亭/南迎春轩/西曲廊, 4对象)
    build_chinese_hall(col_qc, "YMY_春泽斋_主殿", 441.8, -198.7, LAND_Z, 20.4, 10.2, 4.35, 3.05, 0.86, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, verandah="front", bays=5, col_r=0.20)
    build_pavilion_obj(col_qc, "YMY_春泽斋_荷亭", 461.0, -208.5, LAND_Z, radius=3.85, eave_h=3.3, roof_h=2.4, sides=8, tile_mat="YMY_GreenTile", railing=True)
    build_chinese_hall(col_qc, "YMY_春泽斋_南迎春轩", 441.8, -217.5, LAND_Z, 13.4, 6.6, 3.6, 2.25, 0.68, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, verandah="front", col_r=0.16)
    build_corridor_obj(col_qc, "YMY_春泽斋_西曲廊", (425.664, -216.0), (425.664, -202.0), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 展诗应律 (《绮春园全图》戏台书斋, 部分示意: 主殿/西配房/东书房/南观戏亭, 4对象)
    build_chinese_hall(col_qc, "YMY_展诗应律_主殿", 538.2, -218.6, LAND_Z, 20.2, 10.0, 4.35, 3.0, 0.85, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, baosha="front", verandah="front", col_r=0.20)
    build_chinese_hall(col_qc, "YMY_展诗应律_配房", 521.0, -225.0, LAND_Z, 11.4, 6.0, 3.45, 2.15, 0.65, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)
    build_chinese_hall(col_qc, "YMY_展诗应律_东书房", 555.5, -225.0, LAND_Z, 12.2, 6.2, 3.55, 2.25, 0.68, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_pavilion_obj(col_qc, "YMY_展诗应律_南观戏亭", 538.2, -236.5, LAND_Z, radius=3.7, eave_h=3.35, roof_h=2.45, sides=4, tile_mat="YMY_GreenTile", railing=True)

    # 庄严法界
    build_chinese_hall(col_qc, "YMY_庄严法界_佛殿", 555.7, -318.7, LAND_Z, 19.0, 10.0, 4.5, 3.1, 0.85, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=6)
    build_pavilion_obj(col_qc, "YMY_庄严法界_钟楼", 574.0, -326.0, LAND_Z, radius=3.6, eave_h=3.4, roof_h=2.5, sides=4, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)

    # 生冬室 (《绮春园全图》四季景区之冬, 部分示意: 主殿/暖阁东轩/西梅亭/南曲廊, 4对象)
    build_chinese_hall(col_qc, "YMY_生冬室_主殿", 424.7, -269.7, LAND_Z, 17.4, 9.2, 4.25, 2.85, 0.82, "xieshan", "YMY_GreyTile", bays=3, true_xieshan=True, verandah="front", col_r=0.20)
    build_chinese_hall(col_qc, "YMY_生冬室_暖阁东轩", 442.5, -274.0, LAND_Z, 11.8, 6.2, 3.5, 2.2, 0.66, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)
    build_pavilion_obj(col_qc, "YMY_生冬室_西梅亭", 407.5, -273.0, LAND_Z, radius=3.65, eave_h=3.25, roof_h=2.3, sides=6, tile_mat="YMY_GreenTile", railing=True)
    build_corridor_obj(col_qc, "YMY_生冬室_南曲廊", (416.0, -284.5), (434.63, -284.5), LAND_Z, width=2.15, h=2.8, tile_mat="YMY_GreyTile", roof_type="juanpeng", wall_back=True)

    # 残桥 (绮春园湖心石桥, OSM实测点位, 跨水且与驳岸0穿插!)
    cq_x, cq_y = lm_xy(osm, "残桥", (629.2, -462.8))
    build_arch_bridge(col_qc, "YMY_桥_绮春园残桥", (cq_x - 14.0, cq_y - 10.0), (cq_x + 14.0, cq_y + 10.0), width=4.6, arch_h=1.6, z0=LAND_Z)

    out_path = MOD_DIR / "绮春园与正觉寺.blend"
    size = save_module(out_path)
    print(f"BUILT Y11 {out_path.name}: {size/1024:.1f} KiB, objects={len(col_root.all_objects)}")


if __name__ == "__main__":
    build_qichun_module()
