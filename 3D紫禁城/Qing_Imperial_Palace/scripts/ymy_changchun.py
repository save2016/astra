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


def build_baroque_palace(col, name, cx, cy, z0, sx, sy, h1=5.2, h2=4.2, rot_z=0.0, roof_mat="YMY_BlueTile"):
    """Standalone Baroque Western Mansion with ZERO internal self-overlaps."""
    GAP = 0.0005
    p = new_parts()
    add_box(p["YMY_Marble"], cx, cy, z0, sx + 2.4, sy + 2.4, 1.2, rot_z=rot_z)
    z1 = z0 + 1.2 + GAP
    add_box(p["YMY_BaroqueStone"], cx, cy, z1, sx, sy, h1, rot_z=rot_z)
    z_cornice = z1 + h1 + GAP
    add_box(p["YMY_Marble"], cx, cy, z_cornice, sx + 0.8, sy + 0.8, 0.45, rot_z=rot_z)
    z2 = z_cornice + 0.45 + GAP
    add_box(p["YMY_WesternPlaster"], cx, cy, z2, sx * 0.88, sy * 0.88, h2, rot_z=rot_z)
    z_roof = z2 + h2 + GAP
    add_box(p[roof_mat], cx, cy, z_roof, sx * 0.92, sy * 0.92, 1.4, rot_z=rot_z)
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
    build_baroque_palace(col_xyl, "YMY_西洋楼_谐奇趣", xq_x, xq_y, LAND_Z, 26.0, 12.0, 5.4, 4.4, roof_mat="YMY_BlueTile")
    build_baroque_palace(col_xyl, "YMY_西洋楼_谐奇趣东翼楼", xq_x + 24.5, xq_y - 8.0, LAND_Z, 10.0, 10.0, 4.4, 3.4, rot_z=-0.35, roof_mat="YMY_GreenTile")
    build_baroque_palace(col_xyl, "YMY_西洋楼_谐奇趣西翼楼", xq_x - 24.5, xq_y - 8.0, LAND_Z, 10.0, 10.0, 4.4, 3.4, rot_z=0.35, roof_mat="YMY_GreenTile")

    # 黄花阵 (万花阵迷宫 + 中心西洋亭)
    hh_x, hh_y = lm_xy(osm, "花园门", (482.2, 728.6))
    build_courtyard_enclosure(col_xyl, "YMY_西洋楼_黄花阵外墙", hh_x + 28.0, hh_y + 28.0, LAND_Z, 44.0, 44.0, wall_h=1.8, thick=0.45, wall_mat="YMY_GreyWall", cap_mat="YMY_Marble", gate_south=4.0)
    build_pavilion_obj(col_xyl, "YMY_西洋楼_黄花阵中心亭", hh_x + 28.0, hh_y + 28.0, LAND_Z, radius=4.2, eave_h=3.6, roof_h=2.5, sides=8, tile_mat="YMY_YellowTile")

    # 养雀笼 + 方外观
    fw_x, fw_y = lm_xy(osm, "方外观", (562.34, 756.84))
    build_baroque_palace(col_xyl, "YMY_西洋楼_养雀笼", fw_x - 12.0, fw_y - 26.0, LAND_Z, 14.0, 9.0, 4.2, 3.0, roof_mat="YMY_BlueTile")
    build_baroque_palace(col_xyl, "YMY_西洋楼_方外观", fw_x, fw_y, LAND_Z, 18.0, 11.0, 4.8, 3.8, roof_mat="YMY_BlueTile")

    # 海晏堂 + 蓄水楼
    hy_x, hy_y = lm_xy(osm, "海晏堂", (663.53, 749.57))
    xs_x, xs_y = lm_xy(osm, "蓄水楼", (713.45, 756.75))
    build_baroque_palace(col_xyl, "YMY_西洋楼_海晏堂", hy_x, hy_y, LAND_Z, 36.0, 16.0, 5.8, 4.8, roof_mat="YMY_BlueTile")
    build_baroque_palace(col_xyl, "YMY_西洋楼_蓄水楼", xs_x, xs_y, LAND_Z, 20.0, 14.0, 5.2, 4.2, roof_mat="YMY_GreenTile")

    # 远瀛观 (1783年竣工, 按大爷爷决定保留并可见!)
    yyg_x, yyg_y = lm_xy(osm, "远瀛观", (804.88, 811.81))
    build_baroque_palace(col_post1780, "YMY_1783_西洋楼_远瀛观", yyg_x, yyg_y, LAND_Z, 28.0, 14.0, 6.0, 5.0, roof_mat="YMY_BlueTile")

    # 大水法 + 观水法
    dsf_x, dsf_y = lm_xy(osm, "大水法", (809.63, 781.05))
    gsf_x, gsf_y = lm_xy(osm, "观水法", (813.35, 750.01))
    p = new_parts()
    add_box(p["YMY_Marble"], dsf_x, dsf_y, LAND_Z, 22.0, 10.0, 1.1)
    add_box(p["YMY_BaroqueStone"], dsf_x, dsf_y + 3.0, LAND_Z + 1.1005, 16.0, 2.2, 7.5)
    merge_part_bmeshes("YMY_西洋楼_大水法", p, col_xyl)

    p = new_parts()
    add_box(p["YMY_Marble"], gsf_x, gsf_y, LAND_Z, 18.0, 9.0, 1.0)
    add_box(p["YMY_BaroqueStone"], gsf_x, gsf_y - 2.5, LAND_Z + 1.0005, 12.0, 2.0, 5.0)
    merge_part_bmeshes("YMY_西洋楼_观水法", p, col_xyl)

    # 线法山顶西洋八角亭 + 湖东线法画
    xfs_x, xfs_y = lm_xy(osm, "线法山", (946.68, 780.92))
    build_pavilion_obj(col_xyl, "YMY_西洋楼_线法山顶西洋八角亭", xfs_x, xfs_y, LAND_Z + 7.18, radius=4.8, eave_h=4.0, roof_h=2.8, platform_h=0.6, sides=8, tile_mat="YMY_BlueTile")
    xfh_x, xfh_y = lm_xy(osm, "线法画", (1020.7, 788.5))
    p = new_parts()
    add_box(p["YMY_Marble"], xfh_x, xfh_y, LAND_Z, 2.2, 24.0, 0.8)
    add_box(p["YMY_BaroqueStone"], xfh_x, xfh_y, LAND_Z + 0.8005, 1.4, 22.0, 7.5)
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
    build_chinese_hall(col_cc, "YMY_含经堂_正殿", hj_x, hj_y - 22.0, LAND_Z, 38.0, 17.0, 5.6, 4.2, 1.3, "xieshan", "YMY_YellowTile", double_eave=True, bays=7, front_terrace=(32.0, 9.0))
    build_chinese_hall(col_cc, "YMY_含经堂_淳化轩", hj_x, hj_y + 48.0, LAND_Z, 32.0, 14.0, 5.0, 3.6, 1.1, "xieshan", "YMY_GreyTile", bays=7)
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
    build_chinese_hall(col_cc, "YMY_澹怀堂_正殿", dh_x, dh_y + 4.0, LAND_Z, 28.0, 13.0, 5.0, 3.5, 1.05, "xieshan", "YMY_GreyTile", bays=7)
    build_chinese_hall(col_cc, "YMY_澹怀堂_宫门", dh_x, dh_y - 22.0, LAND_Z, 20.0, 9.5, 4.4, 3.0, 0.95, "xieshan", "YMY_YellowTile", bays=5)


    # =========================================================================
    # 5. 恢复 Y8 误删的 7 处长春园景区 (思永斋/茜园/泽兰堂/玉玲珑馆/映清斋/如园/鉴园)
    #    每栋独立成对象, 零内部穿插, 零对象间穿插, 全部坐落干地
    # =========================================================================
    cc_restored_specs = [
        ("思永斋",    630.5, 222.9, 24.0, 11.5, 5, 6, True,  0.0),
        ("茜园",      619.0,  30.7, 20.0, 10.0, 5, 8, False, 0.0),
        ("泽兰堂",    795.3, 659.7, 22.0, 11.0, 5, 6, False, 0.0),
        ("玉玲珑馆", 1069.5, 309.2, 22.0, 11.0, 5, 8, True,  0.0),
        ("映清斋",   1147.1, 222.0, 20.0, 10.0, 5, 4, False, 0.0),
        ("如园",     1223.0,  77.8, 24.0, 11.5, 7, 8, True,  0.0),
        ("鉴园",     1307.4, 157.8, 18.0,  9.5, 3, 6, False, 0.0),
    ]
    for idx, (sname, cx, cy, ml, md, bays, pav_sides, dbl, rz) in enumerate(cc_restored_specs):
        build_chinese_hall(col_cc, f"YMY_{sname}_主殿", cx, cy + 7.5, LAND_Z, ml, md, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", rot_z=rz, double_eave=dbl, bays=bays)
        pw = 12.0 + (idx % 3) * 2.0
        build_chinese_hall(col_cc, f"YMY_{sname}_西配殿", cx - 14.5 - idx * 0.3, cy - 11.0, LAND_Z, pw, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
        build_pavilion_obj(col_cc, f"YMY_{sname}_亭", cx + 14.5, cy - 10.5, LAND_Z, radius=3.2 + (idx % 3) * 0.3, eave_h=3.3, roof_h=2.5, sides=pav_sides, tile_mat="YMY_GreenTile")
        corr_x = cx + ml * 0.5 + 3.6
        build_corridor_obj(col_cc, f"YMY_{sname}_游廊", (corr_x, cy + 9.0), (corr_x, cy - 1.5), LAND_Z, width=2.3, h=2.9, tile_mat="YMY_GreyTile")

    out_path = MOD_DIR / "长春园与西洋楼.blend"
    size = save_module(out_path)
    print(f"BUILT Y8 {out_path.name}: {size/1024:.1f} KiB, objects={len(col_root.all_objects)}")


if __name__ == "__main__":
    build_changchun_module()
