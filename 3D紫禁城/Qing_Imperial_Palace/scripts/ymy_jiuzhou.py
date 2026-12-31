"""Module 02 (Batch Y8): 大宫门、正大光明、勤政亲贤、九洲清晏 (234x108m)、后湖九洲与长春仙馆.
One building = one object (no scene-merged blobs), zero internal self-overlaps, exact OSM alignment."""

import math
import sys
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAKEBED_Z,
    LAND_Z,
    MOD_DIR,
    WATER_Z,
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


def build_jiuzhou_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_02_Jiuzhou_Zhengda")
    col_court = get_or_create_collection("YMY_前朝宫廷区", col_root)
    col_jz = get_or_create_collection("YMY_后湖九洲诸景", col_root)
    col_bridges = get_or_create_collection("YMY_九洲石桥", col_root)

    # =========================================================================
    # 1. 大宫门与扇面湖前广场 (Y=-675..-485, 严守文献大影壁 42.6m)
    # =========================================================================
    # 大宫门大影壁 (42.6m; 四十景图咏第1景《正大光明》+ 样式雷《大宫门地盘图》: 须弥座石基+影壁主体+左右端柱+庑殿重脊黄琉璃瓦檐)
    p = new_parts()
    add_box(p["YMY_Marble"], -566.7, -666.0, LAND_Z, 42.6, 2.2, 0.42)
    add_box(p["YMY_Marble"], -566.7, -666.0, LAND_Z + 0.4204, 41.8, 1.8, 0.24)
    add_box(p["YMY_Marble"], -566.7, -666.0, LAND_Z + 0.6608, 42.3, 2.05, 0.24)
    z_w = LAND_Z + 0.9012
    add_box(p["YMY_RedWall"], -566.7, -666.0, z_w, 40.4, 1.35, 5.2)
    for sx_s in (-1.0, 1.0):
        add_box(p["YMY_Marble"], -566.7 + sx_s * 20.6, -666.0, z_w, 0.72, 1.55, 5.2)
    z_r = z_w + 5.2004
    add_box(p["YMY_YellowTile"], -566.7, -666.0, z_r, 42.4, 2.1, 0.52)
    add_box(p["YMY_YellowTile"], -566.7, -666.0, z_r + 0.5204, 41.0, 1.35, 0.42)
    add_box(p["YMY_YellowTile"], -566.7, -666.0, z_r + 0.9408, 39.8, 0.55, 0.36)
    # Y21 Stage B: 影壁正脊中央琉璃宝顶与南向影壁前石阶御道踏步（四十景图咏第1景+样式雷《大宫门地盘图》）
    add_box(p["YMY_YellowTile"], -566.7, -666.0, z_r + 1.3012, 1.85, 0.62, 0.58)
    add_box(p["YMY_Marble"], -566.7, -666.0 - 1.1004 - 0.90, LAND_Z, 16.4, 1.80, 0.34)
    merge_part_bmeshes("YMY_大宫门_大影壁", p, col_court)

    # Y19 Stage B: 大宫门正门增设前月台、东西汉白玉栏板与门前左右石狮须弥座基（四十景图咏第1景+清代宫门通制）
    p = new_parts()
    # Y22 Stage A 出处标注: 本文件各 front_terrace 月台/平台的具体尺寸均无考古或样式雷实测出处，统一标【示意尺寸】（月台构件本身是否有史料记载另见各批依据文档）。
    add_hall_parts(p, -566.7, -532.0, LAND_Z, 26.0, 12.0, 5.4, 3.6, 1.1, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, front_terrace=(16.0, 4.2), xumi=True, true_xieshan=True, verandah="front_back", stairs="front_back", dashi_doukou=0.08, dashi_cai=6)
    add_terrace_balustrade_parts(p, -566.7, -532.0, LAND_Z, 26.0, 12.0, 5.4, 1.1, 16.0, 4.2, rail_h=0.90, rail_t=0.32, south_segments=True, side_pedestals=(1.65, 1.65, 1.35, 5.6), dashi_doukou=0.08, dashi_cai=6)
    # Y21 Stage B: 大宫门正门月台中路御道石板与门额阶石（四十景图咏第1景）
    _dgm_ft_cy = -532.0 - (0.48 * 12.0 + 0.80 * 27.0 * 0.08 + 2.1 + 0.0004)
    add_box(p["YMY_Marble"], -566.7, _dgm_ft_cy, LAND_Z + 1.1004, 3.45, 2.55, 0.30)
    merge_part_bmeshes("YMY_大宫门_正门", p, col_court)
    build_chinese_hall(col_court, "YMY_大宫门_东朝房", -526.0, -520.0, LAND_Z, 28.0, 8.0, 4.0, 2.5, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=7, xumi=True, verandah="front", stairs=False)
    build_chinese_hall(col_court, "YMY_大宫门_西朝房", -607.4, -520.0, LAND_Z, 28.0, 8.0, 4.0, 2.5, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=7, xumi=True, verandah="front", stairs=False)
    build_chinese_hall(col_court, "YMY_大宫门_东奏事门房", -526.0, -482.0, LAND_Z, 18.0, 7.5, 3.8, 2.4, 0.65, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, verandah="front", stairs=False)
    build_chinese_hall(col_court, "YMY_大宫门_西奏事门房", -607.4, -482.0, LAND_Z, 18.0, 7.5, 3.8, 2.4, 0.65, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, verandah="front", stairs=False)
    build_paifang_obj(col_court, "YMY_大宫门_东牌坊", -510.0, -552.0, LAND_Z, width=11.0, h=6.2, tile_mat="YMY_YellowTile")
    build_paifang_obj(col_court, "YMY_大宫门_西牌坊", -623.4, -552.0, LAND_Z, width=11.0, h=6.2, tile_mat="YMY_YellowTile")

    # =========================================================================
    # 2. 正大光明殿院落 (165m x 74m, 北墙在 Y=-337 严格避让前湖南端 Y=-330, 0边跨水!)
    # =========================================================================
    zd_x, zd_y = lm_xy(osm, "正大光明", (-566.7, -354.6))
    build_courtyard_enclosure(col_court, "YMY_正大光明_院墙", zd_x, -374.0, LAND_Z, 165.0, 74.0, wall_h=3.6, thick=0.75, gate_south=28.0, gate_north=10.0)
    # Y19 Stage B: 正大光明殿前丹陛大月台增设三面汉白玉栏板与东西铜鹤/铜炉须弥座（四十景图咏第1景《正大光明》）
    p = new_parts()
    add_hall_parts(p, zd_x, zd_y - 4.0, LAND_Z, 34.0, 16.5, 6.2, 4.2, 1.35, "xieshan", "YMY_YellowTile", double_eave=True, bays=7, front_terrace=(24.0, 8.0), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.096, dashi_cai=6)
    add_terrace_balustrade_parts(p, zd_x, zd_y - 4.0, LAND_Z, 34.0, 16.5, 6.2, 1.35, 24.0, 8.0, rail_h=0.96, rail_t=0.34, south_segments=True, side_pedestals=(1.80, 1.80, 1.48, 8.8), dashi_doukou=0.096, dashi_cai=6)
    # Y21 Stage B: 正大光明殿丹陛中路御路石雕座、东侧日晷须弥座、西侧嘉量须弥座（清代前朝正殿“左日晷右嘉量”通制与四十景图咏第1景）
    # Y22 Stage A 出处标注: 正大光明殿日晷/嘉量【按前朝正殿通制类推（紫禁城太和殿、乾清宫），原设未能核实】；《日下旧闻考》与四十景图咏均无直接记载。
    _zd_ft_cy = (zd_y - 4.0) - (0.48 * 16.5 + 0.80 * 27.0 * 0.096 + 4.0 + 0.0004)
    _zd_ztop = LAND_Z + 1.3504
    add_box(p["YMY_Marble"], zd_x, _zd_ft_cy - 1.2, _zd_ztop, 3.15, 2.75, 0.36)
    add_box(p["YMY_Marble"], zd_x, _zd_ft_cy - 1.2, _zd_ztop + 0.3604, 2.35, 2.05, 0.26)
    add_box(p["YMY_Marble"], zd_x + 5.6, _zd_ft_cy + 0.8, _zd_ztop, 1.55, 1.55, 0.62)
    add_box(p["YMY_Marble"], zd_x + 5.6, _zd_ft_cy + 0.8, _zd_ztop + 0.6204, 1.15, 0.34, 0.92)
    add_box(p["YMY_Marble"], zd_x - 5.6, _zd_ft_cy + 0.8, _zd_ztop, 1.62, 1.48, 0.66)
    add_box(p["YMY_Bronze"], zd_x - 5.6, _zd_ft_cy + 0.8, _zd_ztop + 0.6604, 1.08, 1.08, 0.86)
    merge_part_bmeshes("YMY_正大光明殿", p, col_court)
    # Y19 Stage B: 出入贤良门增设前出月台与东西汉白玉石栏板（四十景图咏第1景二宫门形制）
    p = new_parts()
    add_hall_parts(p, zd_x, -411.0, LAND_Z, 22.0, 10.5, 4.8, 3.2, 0.95, "xieshan", "YMY_YellowTile", bays=5, front_terrace=(14.0, 3.6), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=3)
    add_terrace_balustrade_parts(p, zd_x, -411.0, LAND_Z, 22.0, 10.5, 4.8, 0.95, 14.0, 3.6, rail_h=0.86, rail_t=0.28, south_segments=True, dashi_doukou=0.08, dashi_cai=3)
    # Y21 Stage B: 出入贤良门前月台中路御道踏石（四十景图咏第1景二宫门形制）
    _xlm_ft_cy = -411.0 - (0.48 * 10.5 + 0.80 * 24.0 * 0.08 + 1.8 + 0.0004)
    add_box(p["YMY_Marble"], zd_x, _xlm_ft_cy, LAND_Z + 0.9504, 3.25, 2.25, 0.28)
    merge_part_bmeshes("YMY_正大光明_出入贤良门", p, col_court)
    build_chinese_hall(col_court, "YMY_正大光明_东配殿", zd_x + 48.0, -374.0, LAND_Z, 24.0, 9.0, 4.2, 2.6, 0.75, "xieshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=5, xumi=True, true_xieshan=True, verandah="front", stairs="front", dashi_doukou=0.064, dashi_cai=3)
    build_chinese_hall(col_court, "YMY_正大光明_西配殿", zd_x - 48.0, -374.0, LAND_Z, 24.0, 9.0, 4.2, 2.6, 0.75, "xieshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=5, xumi=True, true_xieshan=True, verandah="front", stairs="front", dashi_doukou=0.064, dashi_cai=3)
    build_chinese_hall(col_court, "YMY_正大光明_东茶膳房", zd_x + 68.0, -390.0, LAND_Z, 16.0, 7.2, 3.6, 2.2, 0.6, "juanpeng", "YMY_GreyTile", bays=5, verandah="front", stairs=False)
    build_chinese_hall(col_court, "YMY_正大光明_西茶膳房", zd_x - 68.0, -390.0, LAND_Z, 16.0, 7.2, 3.6, 2.2, 0.6, "juanpeng", "YMY_GreyTile", bays=5, verandah="front", stairs=False)

    # =========================================================================
    # 3. 勤政亲贤 (OSM: -404.0, -280.7)
    # =========================================================================
    qz_x, qz_y = lm_xy(osm, "勤政亲贤", (-404.0, -280.7))
    build_courtyard_enclosure(col_court, "YMY_勤政亲贤_院墙", qz_x, qz_y - 2.0, LAND_Z, 48.0, 46.0, wall_h=3.2, thick=0.6, gate_south=7.0)
    # Y19 Stage B: 勤政亲贤正殿前月台增设东西汉白玉栏板与铜炉座基（四十景图咏第2景《勤政亲贤》）
    p = new_parts()
    add_hall_parts(p, qz_x, qz_y + 2.0, LAND_Z, 22.0, 11.0, 4.6, 3.1, 0.9, "xieshan", "YMY_YellowTile", bays=5, xumi=True, true_xieshan=True, baosha="front", front_terrace=(14.0, 3.6), verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=3)
    add_terrace_balustrade_parts(p, qz_x, qz_y + 2.0, LAND_Z, 22.0, 11.0, 4.6, 0.9, 14.0, 3.6, baosha="front", rail_h=0.84, rail_t=0.28, south_segments=True, side_pedestals=(1.25, 1.25, 1.10, 4.8), dashi_doukou=0.08, dashi_cai=3)
    merge_part_bmeshes("YMY_勤政亲贤_正殿", p, col_court)
    build_chinese_hall(col_court, "YMY_勤政亲贤_东配殿", qz_x + 18.0, qz_y - 10.0, LAND_Z, 12.0, 6.0, 3.5, 2.2, 0.6, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, verandah="front", stairs=False)
    build_chinese_hall(col_court, "YMY_勤政亲贤_西配殿", qz_x - 18.0, qz_y - 10.0, LAND_Z, 12.0, 6.0, 3.5, 2.2, 0.6, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, verandah="front", stairs=False)
    build_chinese_hall(col_court, "YMY_勤政亲贤_后殿", qz_x, qz_y + 15.0, LAND_Z, 16.0, 7.5, 3.8, 2.4, 0.7, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front", stairs=False)

    # =========================================================================
    # 4. 九洲清晏 (234m x 108m 外院墙【据全图示意尺度，未核样式雷原图实测】, 南缘顺前湖北湾退让, 0入水!)
    # Bounding box: X in [-633.0, -399.0] (dx=234.0m), Y in [-258.0, -150.0] (dy=108.0m)
    # =========================================================================
    jz_x, jz_y = lm_xy(osm, "九洲清晏", (-565.1, -244.9))
    jz_wall_pts = [
        (-633.0, -258.0),  # SW
        (-544.0, -258.0),  # S before 前湖 cove (clear of 圆明园殿)
        (-544.0, -232.0),  # step north around 前湖 cove
        (-494.0, -232.0),  # across north of cove
        (-494.0, -258.0),  # step back south
        (-399.0, -258.0),  # SE (dx = 234.0m exact!)
        (-399.0, -248.0),  # E south garden wall
        (-490.0, -248.0),  # step west cleanly south of cove
        (-490.0, -230.0),  # north past cove (west of east canal)
        (-518.0, -230.0),  # west of east canal
        (-518.0, -150.0),  # N (dy = 108.0m exact!)
        (-606.0, -150.0),  # N before 后湖 SW corner
        (-606.0, -162.0),  # chamfer around 后湖 SW corner
        (-633.0, -162.0),  # NW
    ]
    build_wall_obj(col_jz, "YMY_九洲清晏_外院墙", jz_wall_pts, LAND_Z, wall_h=3.4, thick=0.65, closed=True, gaps={2: 10.0})

    # 中路三进: 圆明园殿 -> 奉三无私殿 (OSM landmark 九洲清晏) -> 九洲清晏殿
    # Y21 Stage B: 圆明园殿补前月台、汉白玉栏板与石狮座基；奉三无私殿既有月台补三面栏板、东西铜鼎座与御路石（四十景图咏第3景《九洲清晏》）
    # Y22 Stage A 出处标注: 圆明园殿前月台15.5×3.6m——月台构件本身有史料记载，具体尺寸【示意尺寸，未核考古/样式雷实测】。
    p = new_parts()
    add_hall_parts(p, -565.1, -236.0, LAND_Z, 26.0, 9.5, 5.2, 3.6, 1.0, "xieshan", "YMY_YellowTile", double_eave=True, bays=7, front_terrace=(15.5, 3.6), xumi=True, true_xieshan=True, verandah="front_back", stairs="front_back", dashi_doukou=0.08, dashi_cai=6)
    add_terrace_balustrade_parts(p, -565.1, -236.0, LAND_Z, 26.0, 9.5, 5.2, 1.0, 15.5, 3.6, rail_h=0.88, rail_t=0.29, south_segments=True, side_pedestals=(1.42, 1.42, 1.22, 5.5), dashi_doukou=0.08, dashi_cai=6)
    merge_part_bmeshes("YMY_圆明园殿", p, col_jz)
    p = new_parts()
    add_hall_parts(p, -565.1, -210.0, LAND_Z, 28.0, 13.5, 5.4, 3.8, 1.05, "xieshan", "YMY_YellowTile", double_eave=True, bays=7, front_terrace=(18.0, 5.0), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=6)
    add_terrace_balustrade_parts(p, -565.1, -210.0, LAND_Z, 28.0, 13.5, 5.4, 1.05, 18.0, 5.0, rail_h=0.92, rail_t=0.31, south_segments=True, side_pedestals=(1.55, 1.55, 1.32, 6.4), dashi_doukou=0.08, dashi_cai=6)
    _fsws_ft_cy = -210.0 - (0.48 * 13.5 + 0.80 * 27.0 * 0.08 + 2.5 + 0.0004)
    add_box(p["YMY_Marble"], -565.1, _fsws_ft_cy, LAND_Z + 1.0504, 3.05, 2.35, 0.34)
    merge_part_bmeshes("YMY_奉三无私殿", p, col_jz)
    build_chinese_hall(col_jz, "YMY_九洲清晏殿", -565.1, -180.0, LAND_Z, 30.0, 14.0, 5.6, 4.0, 1.1, "xieshan", "YMY_YellowTile", double_eave=True, bays=7, xumi=True, true_xieshan=True, verandah="front_back", baosha="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=6)
    build_chinese_hall(col_jz, "YMY_九洲清晏_中路东配殿", -534.0, -206.0, LAND_Z, 18.0, 7.5, 3.8, 2.4, 0.7, "yingshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=5, stairs=False, verandah="front")
    build_chinese_hall(col_jz, "YMY_九洲清晏_中路西配殿", -598.0, -206.0, LAND_Z, 18.0, 7.5, 3.8, 2.4, 0.7, "yingshan", "YMY_YellowTile", rot_z=math.pi * 0.5, bays=5, stairs=False, verandah="front")
    # 西路: 乐安和、清晖阁
    build_chinese_hall(col_jz, "YMY_九洲清晏_乐安和", -618.0, -230.0, LAND_Z, 16.0, 8.5, 4.0, 2.6, 0.75, "juanpeng", "YMY_GreyTile", bays=5, verandah="front_back", stairs="front_back")
    build_chinese_hall(col_jz, "YMY_九洲清晏_清晖阁", -618.0, -184.0, LAND_Z, 14.0, 9.0, 4.8, 3.2, 0.85, "xieshan", "YMY_YellowTile", two_story=True, true_xieshan=True, verandah="front_back", bays=3)
    # 东路: 慎德堂/寝宫群 (位于东半岛 x=-485..-415)
    build_chinese_hall(col_jz, "YMY_九洲清晏_东路前殿", -442.0, -228.0, LAND_Z, 20.0, 9.5, 4.2, 2.8, 0.8, "juanpeng", "YMY_GreyTile", bays=5, verandah="front")
    build_chinese_hall(col_jz, "YMY_九洲清晏_东路正殿", -442.0, -206.0, LAND_Z, 24.0, 11.0, 4.6, 3.1, 0.9, "xieshan", "YMY_YellowTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="front_back", dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_jz, "YMY_九洲清晏_东路后殿", -442.0, -186.0, LAND_Z, 20.0, 9.0, 4.0, 2.6, 0.75, "juanpeng", "YMY_GreyTile", bays=5, verandah="front", stairs=False)
    build_pavilion_obj(col_jz, "YMY_九洲清晏_东路亭", -422.0, -190.0, LAND_Z, radius=4.8, eave_h=3.6, roof_h=2.8, sides=8, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)

    # =========================================================================
    # 5. 后湖其余八洲 (每栋独立对象, 精确对位 OSM 地标)
    # =========================================================================
    # 5.1 镂月开云 (OSM: -445.7, -144.8) — 纪恩堂 + 牡丹台
    lx, ly = lm_xy(osm, "镂月开云", (-445.7, -144.8))
    build_chinese_hall(col_jz, "YMY_镂月开云_主殿", lx, ly, LAND_Z, 18.0, 10.0, 4.6, 3.2, 0.9, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="front_back", dashi_doukou=0.08, dashi_cai=6)
    build_pavilion_obj(col_jz, "YMY_镂月开云_牡丹台亭", lx + 16.0, ly - 5.0, LAND_Z, radius=4.5, eave_h=3.5, roof_h=2.6, sides=6, tile_mat="YMY_GreenTile", railing=True)
    build_chinese_hall(col_jz, "YMY_镂月开云_西书屋", lx, ly - 18.0, LAND_Z, 11.0, 6.2, 3.4, 2.2, 0.6, "juanpeng", "YMY_GreyTile", bays=3, verandah="front", stairs=False)

    # 5.2 天然图画 (OSM: -438.0, -0.8) — 五福堂 + 竹薖楼 + 八角亭
    tx, ty = lm_xy(osm, "天然图画", (-438.0, -0.8))
    build_chinese_hall(col_jz, "YMY_天然图画_主殿", tx, ty, LAND_Z, 20.0, 10.5, 4.6, 3.1, 0.9, "xieshan", "YMY_GreyTile", double_eave=True, bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_jz, "YMY_天然图画_竹薖楼", tx - 14.0, ty + 14.0, LAND_Z, 13.0, 7.0, 4.2, 2.6, 0.7, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, verandah="front", bays=3)
    build_pavilion_obj(col_jz, "YMY_天然图画_朗吟阁亭", tx + 19.0, ty - 12.0, LAND_Z, radius=4.6, eave_h=3.6, roof_h=2.7, sides=8, tile_mat="YMY_GreyTile", double_eave=True, railing=True)

    # 5.3 碧桐书院 (OSM: -488.4, 127.9)
    bx, by = lm_xy(osm, "碧桐书院", (-488.4, 127.9))
    build_chinese_hall(col_jz, "YMY_碧桐书院_主殿", bx, by, LAND_Z, 19.0, 9.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="front_back")
    build_chinese_hall(col_jz, "YMY_碧桐书院_东书斋", bx + 16.0, by - 4.0, LAND_Z, 11.0, 6.0, 3.4, 2.2, 0.6, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, verandah="front", stairs=False)
    build_chinese_hall(col_jz, "YMY_碧桐书院_西书斋", bx - 16.0, by - 4.0, LAND_Z, 11.0, 6.0, 3.4, 2.2, 0.6, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, verandah="front", stairs=False)
    build_pavilion_obj(col_jz, "YMY_碧桐书院_桐荫亭", bx, by - 16.0, LAND_Z, radius=4.2, eave_h=3.4, roof_h=2.4, sides=6, tile_mat="YMY_GreyTile", railing=True)

    # 5.4 慈云普护 (OSM: -573.8, 75.2) — 观音大士殿 + 欢喜佛楼
    cx, cy = lm_xy(osm, "慈云普护", (-573.8, 75.2))
    build_chinese_hall(col_jz, "YMY_慈云普护_主殿", cx, cy, LAND_Z, 17.0, 10.0, 4.8, 3.4, 0.9, "xieshan", "YMY_YellowTile", double_eave=True, bays=5, xumi=True, true_xieshan=True, verandah="front_back", stairs="front_back", dashi_doukou=0.08, dashi_cai=6)
    build_chinese_hall(col_jz, "YMY_慈云普护_东佛堂", cx + 19.0, cy - 2.0, LAND_Z, 10.0, 6.5, 3.6, 2.3, 0.65, "xieshan", "YMY_GreyTile", bays=3, true_xieshan=True, verandah="front", stairs=False)
    build_pavilion_obj(col_jz, "YMY_慈云普护_钟亭", cx - 17.5, cy - 6.0, LAND_Z, radius=3.6, eave_h=3.4, roof_h=2.5, sides=4, tile_mat="YMY_YellowTile", double_eave=True, xumi=True, railing=True)

    # 5.5 上下天光 (OSM: -657.2, 43.4) — 二层主楼 + 临水双亭水榭 (修复 Y7 16.8x8.3x0.4m 内部大穿插!)
    sx, sy = lm_xy(osm, "上下天光", (-657.2, 43.4))
    build_chinese_hall(col_jz, "YMY_上下天光_主殿", sx, sy + 6.0, LAND_Z, 22.0, 10.0, 5.0, 3.4, 0.9, "xieshan", "YMY_GreenTile", two_story=True, true_xieshan=True, xumi=True, verandah="front_back", stairs="triple", bays=5, dashi_doukou=0.08, dashi_cai=3)
    build_pavilion_obj(col_jz, "YMY_上下天光_水榭东亭", sx + 12.0, sy - 10.0, LAKEBED_Z, radius=4.0, eave_h=3.8, roof_h=2.5, platform_h=1.1, sides=6, tile_mat="YMY_GreenTile", xumi=True, railing=True)
    build_pavilion_obj(col_jz, "YMY_上下天光_水榭西亭", sx - 12.0, sy - 10.0, LAKEBED_Z, radius=4.0, eave_h=3.8, roof_h=2.5, platform_h=1.1, sides=6, tile_mat="YMY_GreenTile", xumi=True, railing=True)
    build_corridor_obj(col_jz, "YMY_上下天光_水榭曲廊", (sx - 7.80, sy - 10.0), (sx + 7.80, sy - 10.0), LAKEBED_Z, width=2.4, h=3.2, tile_mat="YMY_GreenTile", platform_h=1.05, roof_type="juanpeng", bench=True)

    # 5.6 杏花春馆 (OSM: -761.7, -42.0)
    ax, ay = lm_xy(osm, "杏花春馆", (-761.7, -42.0))
    build_chinese_hall(col_jz, "YMY_杏花春馆_主殿", ax, ay, LAND_Z, 16.0, 8.5, 3.8, 2.5, 0.7, "juanpeng", "YMY_GreyTile", bays=5, baosha="front", verandah="front")
    build_chinese_hall(col_jz, "YMY_杏花春馆_东村舍", ax + 18.0, ay + 6.0, LAND_Z, 10.0, 6.0, 3.2, 2.0, 0.55, "juanpeng", "YMY_GreyTile", rot_z=0.3, bays=3, stairs=False)
    build_pavilion_obj(col_jz, "YMY_杏花春馆_杏花亭", ax - 16.5, ay + 8.0, LAND_Z, radius=3.8, eave_h=3.2, roof_h=2.3, sides=6, tile_mat="YMY_GreyTile", railing=True)

    # 5.7 坦坦荡荡 (OSM: -758.0, -103.7) — 素心堂 + 半亩方塘金鱼池
    dx, dy = lm_xy(osm, "坦坦荡荡", (-758.0, -103.7))
    p = new_parts()
    # Marble rim around golden-fish pond (centered at OSM landmark 坦坦荡荡)
    add_box(p["YMY_Marble"], dx - 2.0, dy + 1.5, LAND_Z, 8.0, 0.9, 0.65)
    add_box(p["YMY_Marble"], dx - 2.0, dy + 6.5, LAND_Z, 8.0, 0.9, 0.65)
    add_box(p["YMY_Marble"], dx - 5.5, dy + 4.0, LAND_Z, 0.9, 3.8, 0.65)
    add_box(p["YMY_Marble"], dx + 1.5, dy + 4.0, LAND_Z, 0.9, 3.8, 0.65)
    merge_part_bmeshes("YMY_坦坦荡荡_金鱼池", p, col_jz)
    build_chinese_hall(col_jz, "YMY_坦坦荡荡_素心堂", dx + 4.0, dy - 31.0, LAND_Z, 16.0, 8.0, 3.8, 2.5, 0.75, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front", col_r=0.18)
    build_chinese_hall(col_jz, "YMY_坦坦荡荡_观鱼轩", dx - 16.0, dy - 31.0, LAND_Z, 10.0, 6.0, 3.4, 2.1, 0.65, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)

    # 5.8 茹古涵今 (OSM: -739.5, -205.7) — 韶景轩 + 富春楼
    rx, ry = lm_xy(osm, "茹古涵今", (-739.5, -205.7))
    build_chinese_hall(col_jz, "YMY_茹古涵今_主殿", rx, ry, LAND_Z, 18.0, 9.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front", col_r=0.20)
    build_chinese_hall(col_jz, "YMY_茹古涵今_富春楼", rx - 3.0, ry + 14.5, LAND_Z, 15.0, 8.0, 4.6, 2.9, 0.8, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=5, stairs=False, col_r=0.20)
    build_chinese_hall(col_jz, "YMY_茹古涵今_西配房", rx - 17.5, ry + 2.5, LAND_Z, 11.0, 5.8, 3.3, 2.1, 0.55, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs=False, col_r=0.16)

    # =========================================================================
    # 6. 长春仙馆 (OSM: -725.0, -349.4)
    # =========================================================================
    ccx, ccy = lm_xy(osm, "长春仙馆", (-725.0, -349.4))
    build_courtyard_enclosure(col_jz, "YMY_长春仙馆_院墙", ccx, ccy, LAND_Z, 48.0, 46.0, wall_h=3.2, thick=0.6, gate_south=7.0)
    build_chinese_hall(col_jz, "YMY_长春仙馆_主殿", ccx, ccy, LAND_Z, 20.0, 10.0, 4.4, 2.9, 0.85, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, baosha="front", front_terrace=(13.0, 3.6), verandah="front_back", stairs="triple")
    build_chinese_hall(col_jz, "YMY_长春仙馆_后殿", ccx, ccy + 14.0, LAND_Z, 16.0, 7.5, 3.8, 2.4, 0.7, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front_back", stairs="front_back")
    build_chinese_hall(col_jz, "YMY_长春仙馆_东配殿", ccx + 17.5, ccy - 10.0, LAND_Z, 11.0, 5.8, 3.3, 2.1, 0.6, "juanpeng", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, verandah="front", stairs=False)

    # =========================================================================
    # 7. 石桥 (全部实测验证两端落岸、中段跨水; 修复 Y7 坦坦荡荡桥 224/224 全在水里问题!)
    # =========================================================================
    bridge_specs = [
        ("YMY_桥_九洲南主桥",     (-566.0, -335.0), (-566.0, -262.0), 5.2, 2.1),
        ("YMY_桥_扇面御河中桥",   (-567.0, -650.0), (-567.0, -558.0), 6.2, 2.2),
        ("YMY_桥_扇面御河东桥",   (-512.0, -645.0), (-512.0, -565.0), 4.8, 1.9),
        ("YMY_桥_扇面御河西桥",   (-622.0, -645.0), (-622.0, -565.0), 4.8, 1.9),
        ("YMY_桥_清晏西桥",       (-706.0, -205.0), (-658.0, -205.0), 4.4, 1.7),
        ("YMY_桥_镂月开云桥",     (-512.0, -162.0), (-468.0, -156.0), 4.4, 1.7),
        ("YMY_桥_天然图画桥",     (-431.7, -126.6), (-443.9,  -46.3), 4.4, 1.7),
        ("YMY_桥_碧桐书院桥",     (-455.6,   30.4), (-467.8,  110.7), 4.4, 1.7),
        ("YMY_桥_慈云普护桥",     (-565.0,  148.0), (-502.0,  160.0), 4.4, 1.7),
        ("YMY_桥_上下天光桥",     (-748.0,   76.0), (-666.7,   90.5), 4.4, 1.7),
        ("YMY_桥_杏花春馆桥",     (-718.0,  -18.0), (-710.0,  -72.0), 4.4, 1.7),
        ("YMY_桥_坦坦荡荡桥",     (-736.0, -135.0), (-728.0, -185.0), 4.4, 1.7),
        ("YMY_桥_茹古涵今桥",     (-710.0, -268.0), (-656.0, -252.0), 4.4, 1.7),
    ]
    for bname, p0, p1, bw, bh in bridge_specs:
        build_arch_bridge(col_bridges, bname, p0, p1, width=bw, arch_h=bh, z0=LAND_Z)

    out_path = MOD_DIR / "九州与正大光明.blend"
    size = save_module(out_path)
    n_objs = len(col_root.all_objects)
    print(f"BUILT Y8 {out_path.name}: {size/1024:.1f} KiB, objects={n_objs}")


if __name__ == "__main__":
    build_jiuzhou_module()
