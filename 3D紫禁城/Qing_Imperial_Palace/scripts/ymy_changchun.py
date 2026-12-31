"""Module 04 (Batch Y8): 长春园与西洋楼 (One building = one object, zero internal self-overlaps).
远瀛观 (1783) stays in collection '1780后添建' and remains 100% VISIBLE per owner's decision."""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAKEBED_Z,
    LAND_Z,
    MOD_DIR,
    add_box,
    add_cylinder,
    build_chinese_hall,
    build_corridor_obj,
    build_courtyard_enclosure,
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


def build_baroque_palace(col, name, cx, cy, z0, sx, sy, h1=5.2, h2=4.2, rot_z=0.0,
                         roof_mat="YMY_BlueTile", bays=5, pediment=True, grand_stair=False):
    """Baroque Western Mansion (伊兰泰《圆明园西洋楼二十景》铜版画 + 遗址考古):
    marble podium, projecting central avant-corps (中央凸出主间), continuous rusticated dado
    and molded belt cornice, distinct central portal & flanking tall window ribbons, giant-order
    corner/portal marble pilasters, second-story recessed pavilion, crowning Baroque pediment,
    stepped glazed mansard roof, and optional front / front_back ceremonial staircases.
    Strict 0.5 mm contact joints: ZERO internal overlap, 100% vertical support."""
    GAP = 0.0005
    p = new_parts()
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")

    # 1. Marble podium
    pod_sx, pod_sy, pod_h = sx + 2.4, sy + 2.4, 1.2
    add_box(p["YMY_Marble"], cx, cy, z0, pod_sx, pod_sy, pod_h, rot_z=rot_z)

    # Optional grand Baroque ceremonial stair(s): "front" or "front_back" (谐奇趣南北双面大台阶)
    stair_sides = []
    if grand_stair == "front_back":
        stair_sides = [-1.0, 1.0]
    elif grand_stair:
        stair_sides = [-1.0]
    for sgn in stair_sides:
        st_w = min(sx * 0.44, 11.2)
        st_d = 2.8
        sc1 = tf @ Vector((0.0, sgn * (pod_sy * 0.5 + st_d * 0.5 + GAP), 0.0))
        add_box(p["YMY_Marble"], sc1.x, sc1.y, z0, st_w, st_d, pod_h * 0.72, rot_z=rot_z)
        sc2 = tf @ Vector((0.0, sgn * (pod_sy * 0.5 + st_d + 1.0 + GAP), 0.0))
        add_box(p["YMY_Marble"], sc2.x, sc2.y, z0, st_w * 0.76, 2.0, pod_h * 0.40, rot_z=rot_z)

    # 2. Ground floor stone core + projecting central avant-corps + continuous dado + portal/wing windows
    z1 = z0 + pod_h + GAP
    add_box(p["YMY_BaroqueStone"], cx, cy, z1, sx, sy, h1, rot_z=rot_z)
    av_w = min(max(3.6, sx * 0.34), 10.4)
    av_d = 0.55
    dado_h = min(1.05, h1 * 0.22)
    win_h1 = h1 - dado_h - 0.55
    wing_w = max(1.2, (sx - av_w) * 0.5 - 0.7)
    for sgn in (-1.0, 1.0):
        # Projecting central avant-corps block
        ac = tf @ Vector((0.0, sgn * (sy * 0.5 + av_d * 0.5 + GAP), 0.0))
        add_box(p["YMY_Marble"], ac.x, ac.y, z1, av_w, av_d, h1, rot_z=rot_z)
        # Central grand Baroque portal panel on avant-corps face
        pc = tf @ Vector((0.0, sgn * (sy * 0.5 + av_d + 0.08 + 2.0 * GAP), 0.0))
        add_box(p["YMY_Window"], pc.x, pc.y, z1, av_w * 0.44, 0.14, h1 * 0.82, rot_z=rot_z)
        # Flanking wing continuous dado + tall window ribbon (left & right of avant-corps)
        for sx_s in (-1.0, 1.0):
            wx = sx_s * (av_w * 0.5 + wing_w * 0.5 + 0.35)
            wc = tf @ Vector((wx, sgn * (sy * 0.5 + 0.12 + GAP), 0.0))
            add_box(p["YMY_Marble"], wc.x, wc.y, z1, wing_w, 0.22, dado_h, rot_z=rot_z)
            add_box(p["YMY_Window"], wc.x, wc.y, z1 + dado_h + GAP, wing_w * 0.86, 0.14, win_h1, rot_z=rot_z)

    # 3. Molded belt cornice
    z_cornice = z1 + h1 + GAP
    corn_sx, corn_sy, corn_h = sx + 1.2, sy + 1.6, 0.46
    add_box(p["YMY_Marble"], cx, cy, z_cornice, corn_sx, corn_sy, corn_h, rot_z=rot_z)

    # 4. Second floor plaster core + upper avant-corps + flanking window ribbons + balustrade
    z2 = z_cornice + corn_h + GAP
    u_sx, u_sy = sx * 0.88, sy * 0.88
    add_box(p["YMY_WesternPlaster"], cx, cy, z2, u_sx, u_sy, h2, rot_z=rot_z)
    u_av_w = av_w * 0.88
    u_wing_w = max(1.0, (u_sx - u_av_w) * 0.5 - 0.5)
    u_dado = min(0.85, h2 * 0.22)
    u_win_h = h2 - u_dado - 0.45
    for sgn in (-1.0, 1.0):
        uac = tf @ Vector((0.0, sgn * (u_sy * 0.5 + 0.22 + GAP), 0.0))
        add_box(p["YMY_Marble"], uac.x, uac.y, z2, u_av_w, 0.42, h2, rot_z=rot_z)
        upc = tf @ Vector((0.0, sgn * (u_sy * 0.5 + 0.44 + 0.07 + 2.0 * GAP), 0.0))
        add_box(p["YMY_Marble"], upc.x, upc.y, z2, u_av_w * 0.50, 0.14, u_dado, rot_z=rot_z)
        add_box(p["YMY_Window"], upc.x, upc.y, z2 + u_dado + GAP, u_av_w * 0.46, 0.12, u_win_h, rot_z=rot_z)
        for sx_s in (-1.0, 1.0):
            wx = sx_s * (u_av_w * 0.5 + u_wing_w * 0.5 + 0.25)
            wc = tf @ Vector((wx, sgn * (u_sy * 0.5 + 0.10 + GAP), 0.0))
            add_box(p["YMY_Marble"], wc.x, wc.y, z2, u_wing_w, 0.18, u_dado, rot_z=rot_z)
            add_box(p["YMY_Window"], wc.x, wc.y, z2 + u_dado + GAP, u_wing_w * 0.84, 0.12, u_win_h, rot_z=rot_z)

    # 5. Upper cornice + stepped glazed mansard roof + optional Baroque front pediment
    z_top_c = z2 + h2 + GAP
    add_box(p["YMY_Marble"], cx, cy, z_top_c, u_sx + 0.9, u_sy + 1.1, 0.36, rot_z=rot_z)
    z_roof = z_top_c + 0.36 + GAP
    add_box(p[roof_mat], cx, cy, z_roof, u_sx * 0.96, u_sy * 0.96, 0.95, rot_z=rot_z)
    add_box(p[roof_mat], cx, cy, z_roof + 0.95 + GAP, u_sx * 0.72, u_sy * 0.66, 0.75, rot_z=rot_z)
    if pediment:
        ped_w = min(u_av_w * 0.92, 8.6)
        ped_y = -(u_sy * 0.48 + 0.18 + GAP)
        pc1 = tf @ Vector((0.0, ped_y, 0.0))
        add_box(p["YMY_Marble"], pc1.x, pc1.y, z_roof, ped_w, 0.32, 1.15, rot_z=rot_z)
        add_box(p["YMY_Marble"], pc1.x, pc1.y, z_roof + 1.15 + GAP, ped_w * 0.62, 0.30, 0.72, rot_z=rot_z)
        add_box(p["YMY_Gold"], pc1.x, pc1.y, z_roof + 1.87 + 2.0 * GAP, ped_w * 0.22, 0.24, 0.48, rot_z=rot_z)
    return merge_part_bmeshes(name, p, col)


def build_changchun_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_04_Changchun_Xiyanglou")
    col_xyl = get_or_create_collection("YMY_西洋楼", col_root)
    col_cc = get_or_create_collection("YMY_长春园中式诸景", col_root)
    col_post1780 = get_or_create_collection("1780后添建", col_root)
    col_post1780.hide_viewport = False
    col_post1780.hide_render = False

    # =========================================================================
    # 1. 西洋楼 (每栋独立对象, 零内部自交)
    # =========================================================================
    xq_x, xq_y = lm_xy(osm, "谐奇趣", (445.42, 723.77))
    build_baroque_palace(col_xyl, "YMY_西洋楼_谐奇趣", xq_x, xq_y, LAND_Z, 26.0, 12.0, 5.4, 4.4, roof_mat="YMY_BlueTile", bays=7, pediment=True, grand_stair="front_back")
    build_baroque_palace(col_xyl, "YMY_西洋楼_谐奇趣东翼楼", xq_x + 24.5, xq_y - 8.0, LAND_Z, 10.0, 10.0, 4.4, 3.4, rot_z=-0.35, roof_mat="YMY_GreenTile", bays=3, pediment=False, grand_stair=False)
    build_baroque_palace(col_xyl, "YMY_西洋楼_谐奇趣西翼楼", xq_x - 24.5, xq_y - 8.0, LAND_Z, 10.0, 10.0, 4.4, 3.4, rot_z=0.35, roof_mat="YMY_GreenTile", bays=3, pediment=False, grand_stair=False)

    # 黄花阵 (万花阵迷宫 + 中心西洋亭)
    hh_x, hh_y = lm_xy(osm, "花园门", (482.2, 728.6))
    build_courtyard_enclosure(col_xyl, "YMY_西洋楼_黄花阵外墙", hh_x + 28.0, hh_y + 28.0, LAND_Z, 44.0, 44.0, wall_h=1.8, thick=0.45, wall_mat="YMY_GreyWall", cap_mat="YMY_Marble", gate_south=4.0)
    build_pavilion_obj(col_xyl, "YMY_西洋楼_黄花阵中心亭", hh_x + 28.0, hh_y + 28.0, LAND_Z, radius=4.2, eave_h=3.6, roof_h=2.5, sides=8, tile_mat="YMY_YellowTile")

    # 养雀笼 + 方外观
    fw_x, fw_y = lm_xy(osm, "方外观", (562.34, 756.84))
    build_baroque_palace(col_xyl, "YMY_西洋楼_养雀笼", fw_x - 12.0, fw_y - 26.0, LAND_Z, 14.0, 9.0, 4.2, 3.0, roof_mat="YMY_BlueTile", bays=5, pediment=True, grand_stair=False)
    build_baroque_palace(col_xyl, "YMY_西洋楼_方外观", fw_x, fw_y, LAND_Z, 18.0, 11.0, 4.8, 3.8, roof_mat="YMY_BlueTile", bays=5, pediment=True, grand_stair=True)

    # 海晏堂 + 蓄水楼
    hy_x, hy_y = lm_xy(osm, "海晏堂", (663.53, 749.57))
    xs_x, xs_y = lm_xy(osm, "蓄水楼", (713.45, 756.75))
    build_baroque_palace(col_xyl, "YMY_西洋楼_海晏堂", hy_x, hy_y, LAND_Z, 36.0, 16.0, 5.8, 4.8, roof_mat="YMY_BlueTile", bays=9, pediment=True, grand_stair=True)
    build_baroque_palace(col_xyl, "YMY_西洋楼_蓄水楼", xs_x, xs_y, LAND_Z, 20.0, 14.0, 5.2, 4.2, roof_mat="YMY_GreenTile", bays=5, pediment=False, grand_stair=False)

    # 远瀛观 (1783年竣工, 按大爷爷决定保留并可见!)
    yyg_x, yyg_y = lm_xy(osm, "远瀛观", (804.88, 811.81))
    build_baroque_palace(col_post1780, "YMY_1783_西洋楼_远瀛观", yyg_x, yyg_y, LAND_Z, 28.0, 14.0, 6.0, 5.0, roof_mat="YMY_BlueTile", bays=7, pediment=True, grand_stair=True)

    # 大水法 + 观水法
    dsf_x, dsf_y = lm_xy(osm, "大水法", (809.63, 781.05))
    gsf_x, gsf_y = lm_xy(osm, "观水法", (813.35, 750.01))
    # 大水法 (伊兰泰铜版画第15景: 汉白玉水池台基 + 三间巴洛克凯旋门石龛立面 + 雕花壁柱与山花 + 喷泉底座)
    p = new_parts()
    add_box(p["YMY_Marble"], dsf_x, dsf_y, LAND_Z, 22.0, 10.0, 1.1)
    z_d = LAND_Z + 1.1005
    add_box(p["YMY_BaroqueStone"], dsf_x, dsf_y + 3.0, z_d, 7.2, 2.2, 7.6)
    add_box(p["YMY_BaroqueStone"], dsf_x - 6.2, dsf_y + 2.8, z_d, 4.4, 1.8, 5.8)
    add_box(p["YMY_BaroqueStone"], dsf_x + 6.2, dsf_y + 2.8, z_d, 4.4, 1.8, 5.8)
    for ox in (-3.2, -1.6, 1.6, 3.2):
        add_box(p["YMY_Marble"], dsf_x + ox, dsf_y + 1.72, z_d, 0.45, 0.34, 7.6)
    add_box(p["YMY_Marble"], dsf_x, dsf_y + 3.0, z_d + 7.6005, 8.0, 2.6, 0.55)
    add_box(p["YMY_Marble"], dsf_x, dsf_y + 3.0, z_d + 8.1510, 5.0, 2.2, 1.25)
    add_box(p["YMY_Marble"], dsf_x - 6.2, dsf_y + 2.8, z_d + 5.8005, 4.9, 2.1, 0.45)
    add_box(p["YMY_Marble"], dsf_x + 6.2, dsf_y + 2.8, z_d + 5.8005, 4.9, 2.1, 0.45)
    add_box(p["YMY_Marble"], dsf_x, dsf_y - 1.5, z_d, 5.4, 3.6, 0.85)
    add_box(p["YMY_Marble"], dsf_x - 6.0, dsf_y - 1.5, z_d, 2.2, 2.2, 0.65)
    add_box(p["YMY_Marble"], dsf_x + 6.0, dsf_y - 1.5, z_d, 2.2, 2.2, 0.65)
    merge_part_bmeshes("YMY_西洋楼_大水法", p, col_xyl)

    # 观水法 (伊兰泰铜版画第16景: 须弥座御榻台 + 五扇巴洛克石屏风 + 左右雕花石柱)
    p = new_parts()
    add_box(p["YMY_Marble"], gsf_x, gsf_y, LAND_Z, 18.0, 9.0, 1.0)
    z_g = LAND_Z + 1.0005
    add_box(p["YMY_Marble"], gsf_x, gsf_y + 1.0, z_g, 5.6, 3.8, 0.65)
    add_box(p["YMY_BaroqueStone"], gsf_x, gsf_y - 2.6, z_g, 4.2, 1.6, 5.4)
    add_box(p["YMY_BaroqueStone"], gsf_x - 3.6, gsf_y - 2.3, z_g, 2.6, 1.3, 4.5)
    add_box(p["YMY_BaroqueStone"], gsf_x + 3.6, gsf_y - 2.3, z_g, 2.6, 1.3, 4.5)
    add_box(p["YMY_BaroqueStone"], gsf_x - 6.4, gsf_y - 1.9, z_g, 2.4, 1.1, 3.6)
    add_box(p["YMY_BaroqueStone"], gsf_x + 6.4, gsf_y - 1.9, z_g, 2.4, 1.1, 3.6)
    add_box(p["YMY_Marble"], gsf_x, gsf_y - 2.6, z_g + 5.4005, 4.6, 1.9, 0.50)
    add_box(p["YMY_Marble"], gsf_x - 3.6, gsf_y - 2.3, z_g + 4.5005, 2.9, 1.5, 0.40)
    add_box(p["YMY_Marble"], gsf_x + 3.6, gsf_y - 2.3, z_g + 4.5005, 2.9, 1.5, 0.40)
    add_box(p["YMY_Marble"], gsf_x - 6.4, gsf_y - 1.9, z_g + 3.6005, 2.7, 1.3, 0.35)
    add_box(p["YMY_Marble"], gsf_x + 6.4, gsf_y - 1.9, z_g + 3.6005, 2.7, 1.3, 0.35)
    merge_part_bmeshes("YMY_西洋楼_观水法", p, col_xyl)

    # 线法山顶西洋八角亭 + 湖东线法画
    xfs_x, xfs_y = lm_xy(osm, "线法山", (946.68, 780.92))
    build_pavilion_obj(col_xyl, "YMY_西洋楼_线法山顶西洋八角亭", xfs_x, xfs_y, LAND_Z + 7.18, radius=4.8, eave_h=4.0, roof_h=2.8, platform_h=0.6, sides=8, tile_mat="YMY_BlueTile")
    xfh_x, xfh_y = lm_xy(osm, "线法画", (1020.7, 788.5))
    # 湖东线法画 (伊兰泰铜版画第19景: 五段透视画壁 + 汉白玉壁柱与压顶)
    p = new_parts()
    add_box(p["YMY_Marble"], xfh_x, xfh_y, LAND_Z, 2.4, 24.0, 0.8)
    z_x = LAND_Z + 0.8005
    add_box(p["YMY_BaroqueStone"], xfh_x, xfh_y, z_x, 1.4, 22.0, 7.4)
    for oy in (-10.0, -5.0, 0.0, 5.0, 10.0):
        add_box(p["YMY_Marble"], xfh_x - 0.88, xfh_y + oy, z_x, 0.35, 0.55, 7.4)
    add_box(p["YMY_Marble"], xfh_x, xfh_y, z_x + 7.4005, 1.9, 22.8, 0.45)
    merge_part_bmeshes("YMY_西洋楼_湖东线法画", p, col_xyl)

    # =========================================================================
    # 2. 含经堂 (150m x 300m 大院墙 + 各进独立殿宇, 匹配历史平面尺寸门禁!)
    # =========================================================================
    hj_x, hj_y = lm_xy(osm, "含经堂", (866.72, 338.93))
    build_wall_obj(col_cc, "YMY_含经堂_大院墙", [
        (hj_x - 75.0, hj_y - 159.0), (hj_x + 75.0, hj_y - 159.0),
        (hj_x + 75.0, hj_y + 124.0), (hj_x - 6.0,  hj_y + 124.0),
        (hj_x - 6.0,  hj_y + 141.0), (hj_x - 25.0, hj_y + 141.0),
        (hj_x - 25.0, hj_y + 124.0), (hj_x - 75.0, hj_y + 124.0),
        (hj_x - 75.0, hj_y + 72.0),  (hj_x - 54.0, hj_y + 72.0),
        (hj_x - 54.0, hj_y - 138.0), (hj_x - 75.0, hj_y - 138.0),
    ], LAND_Z, wall_h=3.6, thick=0.75, closed=True, gaps={0: 12.0})
    build_chinese_hall(col_cc, "YMY_含经堂_南门殿", hj_x, hj_y - 96.0, LAND_Z, 24.0, 11.0, 4.6, 3.2, 1.0, "xieshan", "YMY_GreyTile", bays=5)
    build_chinese_hall(col_cc, "YMY_含经堂_正殿", hj_x, hj_y - 22.0, LAND_Z, 38.0, 17.0, 5.6, 4.2, 1.3, "xieshan", "YMY_YellowTile", double_eave=True, bays=7, front_terrace=(32.0, 9.0), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple")
    build_chinese_hall(col_cc, "YMY_含经堂_淳化轩", hj_x, hj_y + 48.0, LAND_Z, 32.0, 14.0, 5.0, 3.6, 1.1, "xieshan", "YMY_GreyTile", bays=7, true_xieshan=True, verandah="front_back", stairs="front_back")
    build_chinese_hall(col_cc, "YMY_含经堂_蕴真斋", hj_x, hj_y + 94.0, LAND_Z, 26.0, 12.0, 4.6, 3.4, 0.95, "xieshan", "YMY_GreyTile", double_eave=True, bays=5, stairs=False)
    build_chinese_hall(col_cc, "YMY_含经堂_西配殿", hj_x - 38.0, hj_y - 22.0, LAND_Z, 26.0, 9.5, 4.2, 2.8, 0.8, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)
    build_chinese_hall(col_cc, "YMY_含经堂_东配殿", hj_x + 38.0, hj_y - 22.0, LAND_Z, 26.0, 9.5, 4.2, 2.8, 0.8, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)

    # =========================================================================
    # 3. 海岳开襟 (圆形石岛台 + 独立重檐主阁)
    # =========================================================================
    hyk_x, hyk_y = lm_xy(osm, "海岳开襟", (609.86, 434.77))
    p = new_parts()
    add_cylinder(p["YMY_Marble"], hyk_x, hyk_y, LAKEBED_Z, 26.0, 1.85, segs=32)
    merge_part_bmeshes("YMY_海岳开襟_圆形石岛台", p, col_cc)
    build_chinese_hall(col_cc, "YMY_海岳开襟_主阁", hyk_x, hyk_y, LAKEBED_Z + 1.8505, 18.0, 18.0, 5.2, 4.2, 0.6, "cuanjian", "YMY_YellowTile", double_eave=True, bays=5, stairs=False)

    # =========================================================================
    # 4. 澹怀堂 (长春园正门宫区)
    # =========================================================================
    dh_x, dh_y = lm_xy(osm, "澹怀堂", (1009.52, 66.26))
    build_courtyard_enclosure(col_cc, "YMY_澹怀堂_院墙", dh_x, dh_y - 4.0, LAND_Z, 56.0, 56.0, wall_h=3.4, thick=0.65, gate_south=10.0)
    build_chinese_hall(col_cc, "YMY_澹怀堂_正殿", dh_x, dh_y + 4.0, LAND_Z, 28.0, 13.0, 5.0, 3.5, 1.05, "xieshan", "YMY_GreyTile", bays=7, xumi=True, true_xieshan=True, verandah="front_back", stairs="triple")
    build_chinese_hall(col_cc, "YMY_澹怀堂_宫门", dh_x, dh_y - 22.0, LAND_Z, 20.0, 9.5, 4.4, 3.0, 0.95, "xieshan", "YMY_YellowTile", bays=5)


    # =========================================================================
    # 5. Y10 Part 2 精修：按样式雷/遗址考古/文献平面重建长春园 7 景 (共 44 栋独立建筑)
    #    彻底废除通用 4 栋院落模板，每景独立平面、独特建筑尺度与真实构筑物，零穿插零压水
    # =========================================================================

    # 5.1 如园 (1767建成, 1780乾隆盛期状态; Y13据周秋彤《如园延清堂建筑复原研究》2024、
    # 《国家图书馆藏样式雷图档·圆明园卷续编》第八函页25/26/35(据凡例细目转载，未核原书)、
    # 北京市文物研究所2016-2017如园遗址考古发掘报告校正:
    # - 敦素堂主体地位高于深宁堂属文献定性解读，其24.2x12.6m尺度无直接考古实测、标为[推算](约305m²)；
    # - 深宁堂(嘉庆后易名延清堂)按考古实测五间19.4x16.6m、台基高1.10m(约322m²，大于敦素堂推算面积，不人为放大敦素堂)；
    # - 宫门位于西墙最西部、坐东朝西(考古实测6.7x5.25m)；明漪楼二层七间；新赏室10.7x6.55m, 8对象)
    rx, ry = 1223.0, 77.8
    build_chinese_hall(col_cc, "YMY_如园_敦素堂", rx - 19.5, ry + 7.0, LAND_Z, 24.2, 12.6, 4.95, 3.45, 1.08, "xieshan", "YMY_GreyTile", bays=5, front_terrace=(15.4, 4.6), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", col_r=0.22)
    build_chinese_hall(col_cc, "YMY_如园_深宁堂", rx + 13.0, ry + 8.5, LAND_Z, 19.4, 16.6, 4.45, 3.05, 1.10, "xieshan", "YMY_GreyTile", bays=5, front_terrace=(12.2, 3.8), true_xieshan=True, verandah="front", col_r=0.20)
    build_chinese_hall(col_cc, "YMY_如园_如园宫门", rx - 33.5, ry - 11.5, LAND_Z, 6.7, 5.25, 3.65, 2.35, 0.76, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs="front_back", col_r=0.18)
    build_chinese_hall(col_cc, "YMY_如园_明漪楼", rx + 11.5, ry - 26.5, LAND_Z, 18.2, 8.6, 4.35, 3.05, 0.86, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=7, stairs=False, col_r=0.20)
    build_chinese_hall(col_cc, "YMY_如园_新赏室", rx - 15.0, ry - 16.0, LAND_Z, 10.7, 6.55, 3.55, 2.25, 0.68, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, col_r=0.16)
    build_chinese_hall(col_cc, "YMY_如园_东院书轩", rx + 26.0, ry - 13.0, LAND_Z, 10.4, 6.2, 3.45, 2.15, 0.66, "juanpeng", "YMY_GreenTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_corridor_obj(col_cc, "YMY_如园_西院曲廊", (rx - 25.5, ry - 22.0), (rx - 25.5, ry - 9.0), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)
    p_ru = new_parts()
    add_box(p_ru["YMY_Marble"], rx - 2.2, ry + 6.5, LAND_Z, 3.4, 8.4, 0.65)
    add_box(p_ru["YMY_BaroqueStone"], rx - 2.2, ry + 4.8, LAND_Z + 0.6505, 2.4, 3.4, 2.8)
    add_box(p_ru["YMY_BaroqueStone"], rx - 2.2, ry + 8.6, LAND_Z + 0.6505, 2.2, 2.4, 3.6)
    merge_part_bmeshes("YMY_如园_叠山石景", p_ru, col_cc)

    # 5.2 玉玲珑馆 (1754, 仿江南名石园 + 遗址考古: 正殿/映翠楼南厅/凝辉堂东殿/烟霞阁西斋/翠微亭/赏石台/西游廊, 7对象)
    yx, yy = 1069.5, 309.2
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_正殿", yx, yy + 14.5, LAND_Z, 24.8, 11.8, 4.8, 3.5, 0.98, "xieshan", "YMY_GreyTile", double_eave=True, bays=5, front_terrace=(15.0, 5.0), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple")
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_映翠楼南厅", yx, yy - 21.0, LAND_Z, 15.2, 7.8, 4.0, 2.6, 0.78, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=3)
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_凝辉堂东殿", yx + 21.5, yy - 3.5, LAND_Z, 18.4, 7.8, 3.9, 2.5, 0.75, "juanpeng", "YMY_GreyTile", rot_z=math.pi / 2, bays=5, stairs=False, verandah="front")
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_烟霞阁西斋", yx - 21.5, yy - 3.5, LAND_Z, 14.6, 7.4, 3.7, 2.4, 0.72, "juanpeng", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_pavilion_obj(col_cc, "YMY_玉玲珑馆_翠微亭", yx + 20.5, yy - 21.5, LAND_Z, radius=3.8, eave_h=3.6, roof_h=2.7, sides=8, tile_mat="YMY_GreenTile", xumi=True, railing=True)
    p = new_parts()
    add_box(p["YMY_Marble"], yx, yy - 6.0, LAND_Z, 6.2, 4.6, 0.65)
    add_box(p["YMY_Marble"], yx, yy - 6.0, LAND_Z + 0.6505, 4.2, 3.0, 0.55)
    add_box(p["YMY_BaroqueStone"], yx, yy - 6.0, LAND_Z + 1.2010, 2.2, 1.5, 3.4)
    merge_part_bmeshes("YMY_玉玲珑馆_赏石台", p, col_cc)
    build_corridor_obj(col_cc, "YMY_玉玲珑馆_西游廊", (yx - 21.5, yy + 7.5), (yx - 21.5, yy + 16.0), LAND_Z, width=2.4, h=2.95, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 5.3 思永斋 (1747, 样式雷《思永斋地盘图》二进寝宫书斋: 宫门/正殿/后照楼/东西配殿/镜水亭/东游廊, 7对象)
    sx, sy = 630.5, 222.9
    build_chinese_hall(col_cc, "YMY_思永斋_宫门", sx, sy - 27.0, LAND_Z, 14.4, 7.4, 4.0, 2.6, 0.85, "xieshan", "YMY_GreyTile", bays=3, true_xieshan=True, stairs="front_back")
    build_chinese_hall(col_cc, "YMY_思永斋_正殿", sx, sy - 2.0, LAND_Z, 25.4, 12.2, 4.9, 3.6, 1.02, "xieshan", "YMY_GreyTile", double_eave=True, bays=5, front_terrace=(16.0, 4.8), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple")
    build_chinese_hall(col_cc, "YMY_思永斋_后照楼", sx, sy + 19.0, LAND_Z, 22.6, 10.4, 4.5, 3.2, 0.90, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=5, stairs=False)
    build_chinese_hall(col_cc, "YMY_思永斋_东配殿", sx + 21.0, sy - 14.0, LAND_Z, 14.2, 7.2, 3.7, 2.3, 0.72, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False, verandah="front")
    build_chinese_hall(col_cc, "YMY_思永斋_西配殿", sx - 21.0, sy - 14.0, LAND_Z, 14.2, 7.2, 3.7, 2.3, 0.72, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_pavilion_obj(col_cc, "YMY_思永斋_镜水亭", sx + 22.5, sy + 12.0, LAND_Z, radius=3.4, eave_h=3.4, roof_h=2.5, sides=6, tile_mat="YMY_GreenTile", railing=True)
    build_corridor_obj(col_cc, "YMY_思永斋_东游廊", (sx + 21.0, sy - 3.0), (sx + 21.0, sy + 5.5), LAND_Z, width=2.3, h=2.9, tile_mat="YMY_GreyTile", roof_type="juanpeng", wall_back=True)

    # 5.4 泽兰堂 (乾隆临水书堂: 正殿/东水轩/西书斋/南敞厅/兰香亭/西游廊, 6对象)
    zx, zy = 795.3, 659.7
    build_chinese_hall(col_cc, "YMY_泽兰堂_正殿", zx, zy + 13.5, LAND_Z, 21.6, 10.8, 4.4, 3.1, 0.88, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front_back", stairs="front_back")
    build_chinese_hall(col_cc, "YMY_泽兰堂_东水轩", zx + 19.0, zy - 3.0, LAND_Z, 13.2, 7.0, 3.6, 2.3, 0.70, "juanpeng", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False, verandah="front")
    build_chinese_hall(col_cc, "YMY_泽兰堂_西书斋", zx - 19.0, zy - 3.0, LAND_Z, 13.6, 6.8, 3.6, 2.2, 0.68, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_chinese_hall(col_cc, "YMY_泽兰堂_南敞厅", zx, zy - 17.0, LAND_Z, 12.8, 6.6, 3.5, 2.2, 0.68, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, verandah="front")
    build_pavilion_obj(col_cc, "YMY_泽兰堂_兰香亭", zx + 18.5, zy - 18.5, LAND_Z, radius=3.1, eave_h=3.2, roof_h=2.4, sides=4, tile_mat="YMY_GreenTile", railing=True)
    build_corridor_obj(col_cc, "YMY_泽兰堂_西游廊", (zx - 19.0, zy + 6.5), (zx - 19.0, zy + 14.5), LAND_Z, width=2.1, h=2.8, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 5.5 茜园 (乾隆御题《茜园八景》奇石池馆: 朗润堂正殿/清音榭/朗吟阁/西配轩/八角亭/东游廊, 6对象)
    qx, qy = 619.0, 30.7
    build_chinese_hall(col_cc, "YMY_茜园_朗润堂正殿", qx, qy + 4.5, LAND_Z, 20.8, 10.4, 4.4, 3.0, 0.86, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back")
    build_chinese_hall(col_cc, "YMY_茜园_清音榭", qx - 10.5, qy - 18.5, LAND_Z, 12.4, 6.8, 3.5, 2.2, 0.68, "juanpeng", "YMY_GreenTile", bays=3, stairs=False, verandah="front")
    build_chinese_hall(col_cc, "YMY_茜园_朗吟阁", qx + 17.5, qy - 10.5, LAND_Z, 13.4, 8.4, 4.1, 2.8, 0.78, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=3, stairs=False)
    build_chinese_hall(col_cc, "YMY_茜园_西配轩", qx - 19.5, qy - 3.5, LAND_Z, 11.8, 6.6, 3.5, 2.2, 0.66, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_pavilion_obj(col_cc, "YMY_茜园_茜园八角亭", qx + 12.5, qy - 24.5, LAND_Z, radius=3.6, eave_h=3.5, roof_h=2.6, sides=8, tile_mat="YMY_GreenTile", railing=True)
    build_corridor_obj(col_cc, "YMY_茜园_东游廊", (qx + 17.5, qy - 1.5), (qx + 17.5, qy + 6.5), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 5.6 映清斋 (长春园东部临池读书处: 正斋/南敞轩/西配轩/清漪方亭/东游廊, 5对象)
    ex, ey = 1147.1, 222.0
    build_chinese_hall(col_cc, "YMY_映清斋_正斋", ex, ey + 9.5, LAND_Z, 19.6, 10.2, 4.3, 3.0, 0.85, "xieshan", "YMY_GreyTile", bays=5, true_xieshan=True, verandah="front_back")
    build_chinese_hall(col_cc, "YMY_映清斋_南敞轩", ex, ey - 13.0, LAND_Z, 13.0, 6.6, 3.5, 2.2, 0.68, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, verandah="front")
    build_chinese_hall(col_cc, "YMY_映清斋_西配轩", ex - 18.5, ey - 3.0, LAND_Z, 12.6, 6.8, 3.5, 2.2, 0.68, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_pavilion_obj(col_cc, "YMY_映清斋_清漪方亭", ex + 16.5, ey - 11.5, LAND_Z, radius=3.2, eave_h=3.3, roof_h=2.4, sides=4, tile_mat="YMY_GreenTile", railing=True)
    build_corridor_obj(col_cc, "YMY_映清斋_东游廊", (ex + 17.0, ey - 4.0), (ex + 17.0, ey + 7.5), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", wall_back=True)

    # 5.7 鉴园 (长春园最东端园中园: 园墙/正殿/西书房/东六角亭/南门厅, 5对象; 东移避开西侧水岸)
    jx, jy = 1307.4, 157.8
    build_courtyard_enclosure(col_cc, "YMY_鉴园_园墙", jx + 11.0, jy - 1.0, LAND_Z, 44.0, 42.0, wall_h=2.9, thick=0.55, wall_mat="YMY_GreyWall", gate_south=6.0)
    build_chinese_hall(col_cc, "YMY_鉴园_正殿", jx + 11.0, jy + 10.5, LAND_Z, 16.4, 8.6, 4.0, 2.7, 0.78, "xieshan", "YMY_GreyTile", bays=3, true_xieshan=True, verandah="front")
    build_chinese_hall(col_cc, "YMY_鉴园_西书房", jx - 3.5, jy - 2.0, LAND_Z, 11.2, 6.2, 3.4, 2.1, 0.65, "juanpeng", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_pavilion_obj(col_cc, "YMY_鉴园_东六角亭", jx + 23.0, jy - 4.0, LAND_Z, radius=2.9, eave_h=3.1, roof_h=2.3, sides=6, tile_mat="YMY_GreenTile", railing=True)
    build_chinese_hall(col_cc, "YMY_鉴园_南门厅", jx + 11.0, jy - 15.0, LAND_Z, 11.6, 6.0, 3.5, 2.2, 0.68, "yingshan", "YMY_GreyTile", bays=3, stairs=False)

    out_path = MOD_DIR / "长春园与西洋楼.blend"
    size = save_module(out_path)
    print(f"BUILT Y10 {out_path.name}: {size/1024:.1f} KiB, objects={len(col_root.all_objects)}")


if __name__ == "__main__":
    build_changchun_module()
