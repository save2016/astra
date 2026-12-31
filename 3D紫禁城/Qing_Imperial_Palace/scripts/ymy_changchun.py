"""Batch Y4: Build 长春园与西洋楼 module (西洋楼全组: 养雀笼/谐奇趣/黄花阵/方外观/海晏堂与锡海/远瀛观/大水法/观水法/线法山与线法画; 长春园中式主体: 含经堂/海岳开襟/思永斋/澹怀堂等)."""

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
    merge_part_bmeshes,
    save_module,
)


def lm_xy(osm, name, fallback):
    lm = osm["landmarks"].get(name)
    return (lm["x"], lm["y"]) if lm else fallback


def build_xieqiqu(col, cx, cy):
    """谐奇趣: 3-story Baroque main palace (1-2F 7 bays, 3F 3 bays) + curved 9-bay galleries + 2 octagonal music pavilions + N/S fountain pools."""
    parts = {
        "YMY_Marble": bmesh.new(),
        "YMY_WesternPlaster": bmesh.new(),
        "YMY_BlueTile": bmesh.new(),
        "YMY_YellowTile": bmesh.new(),
        "YMY_Water": bmesh.new(),
        "YMY_Gold": bmesh.new(),
    }
    # Plinth seated at LAND_Z
    add_box(parts["YMY_Marble"], cx, cy, LAND_Z, 36.0, 16.0, 1.4)
    z1 = LAND_Z + 1.4
    # Floors 1-2 (7 bays, 32 m x 13 m x 7.4 m)
    add_box(parts["YMY_WesternPlaster"], cx, cy, z1, 32.0, 13.0, 7.4)
    # Marble pilasters & cornices
    add_box(parts["YMY_Marble"], cx, cy, z1 + 3.6, 32.6, 13.6, 0.35)
    add_box(parts["YMY_Marble"], cx, cy, z1 + 7.2, 32.8, 13.8, 0.45)
    for ix in range(8):
        px = cx - 15.0 + ix * (30.0 / 7.0)
        add_box(parts["YMY_Marble"], px, cy - 6.6, z1, 0.55, 0.45, 7.4)
        add_box(parts["YMY_Marble"], px, cy + 6.6, z1, 0.55, 0.45, 7.4)
    # Floor 3 (central 3 bays) + glazed Chinese hip roof
    add_box(parts["YMY_WesternPlaster"], cx, cy, z1 + 7.4, 15.0, 11.0, 3.6)
    add_pitched_roof(parts["YMY_BlueTile"], cx, cy, z1 + 11.0, 17.5, 13.5, 3.4, "xieshan")
    add_pitched_roof(parts["YMY_YellowTile"], cx - 11.5, cy, z1 + 7.4, 10.0, 13.8, 2.2, "xieshan")
    add_pitched_roof(parts["YMY_YellowTile"], cx + 11.5, cy, z1 + 7.4, 10.0, 13.8, 2.2, "xieshan")

    # Curved 9-bay side galleries leading to E/W 2-story octagonal music pavilions
    for side in (-1, 1):
        for seg in range(5):
            ang = math.radians(12.0 + seg * 12.0) * side
            gx = cx + side * (15.0 + seg * 2.6)
            gy = cy - 4.0 - seg * 2.6
            add_box(parts["YMY_Marble"], gx, gy, LAND_Z, 4.4, 4.6, 1.0, rot_z=-ang * 0.4)
            add_box(parts["YMY_WesternPlaster"], gx, gy, LAND_Z + 1.0, 4.2, 3.8, 4.0, rot_z=-ang * 0.4)
            add_pitched_roof(parts["YMY_BlueTile"], gx, gy, LAND_Z + 5.0, 4.8, 4.8, 1.4, "yingshan", rot_z=-ang * 0.4)
        # Octagonal 2-story pavilion at tip
        ox = cx + side * 28.0
        oy = cy - 15.0
        add_cylinder(parts["YMY_Marble"], ox, oy, LAND_Z, 6.2, 1.2, segs=8)
        add_cylinder(parts["YMY_WesternPlaster"], ox, oy, LAND_Z + 1.2, 5.4, 6.8, segs=8)
        add_pitched_roof(parts["YMY_YellowTile"], ox, oy, LAND_Z + 8.0, 12.5, 12.5, 4.2, "cuanjian")
        add_cylinder(parts["YMY_Gold"], ox, oy, LAND_Z + 12.2, 0.35, 1.1, segs=8)

    # South & North Baroque fountain basins
    for dy, rx, ry in [(-24.0, 16.0, 10.0), (20.0, 11.0, 7.0)]:
        add_box(parts["YMY_Marble"], cx, cy + dy, LAND_Z, rx * 2.0, ry * 2.0, 0.75)
        add_box(parts["YMY_Water"], cx, cy + dy, LAND_Z + 0.50, rx * 1.85, ry * 1.85, 0.30)
        add_cylinder(parts["YMY_Marble"], cx, cy + dy, LAND_Z + 0.50, 1.8, 1.8, segs=12)

    merge_part_bmeshes("YMY_西洋楼_谐奇趣", parts, col)


def build_huanghuazhen(col, cx, cy):
    """黄花阵(万花阵): 88m x 60m rectangular brick labyrinth + central raised circular-base octagonal Western pavilion [文献值]."""
    parts = {
        "YMY_Marble": bmesh.new(),
        "YMY_GreyWall": bmesh.new(),
        "YMY_WesternPlaster": bmesh.new(),
        "YMY_YellowTile": bmesh.new(),
        "YMY_Gold": bmesh.new(),
    }
    # Outer maze wall 88m x 60m (4 gates)
    hx, hy = 28.0, 19.0
    for ring_i, (rx, ry) in enumerate([(28, 19), (23, 15), (18, 12), (14, 9), (10, 6.5)]):
        h = 1.6 if ring_i > 0 else 2.2
        t = 0.55 if ring_i > 0 else 0.75
        gap = 5.0
        # 4 sides with alternating gate openings forming true concentric labyrinth
        add_wall_strip(parts["YMY_GreyWall"], (cx - rx, cy - ry), (cx - gap, cy - ry), LAND_Z, h, t)
        add_wall_strip(parts["YMY_GreyWall"], (cx + gap, cy - ry), (cx + rx, cy - ry), LAND_Z, h, t)
        add_wall_strip(parts["YMY_GreyWall"], (cx - rx, cy + ry), (cx - gap, cy + ry), LAND_Z, h, t)
        add_wall_strip(parts["YMY_GreyWall"], (cx + gap, cy + ry), (cx + rx, cy + ry), LAND_Z, h, t)
        add_wall_strip(parts["YMY_GreyWall"], (cx - rx, cy - ry), (cx - rx, cy - gap), LAND_Z, h, t)
        add_wall_strip(parts["YMY_GreyWall"], (cx - rx, cy + gap), (cx - rx, cy + ry), LAND_Z, h, t)
        add_wall_strip(parts["YMY_GreyWall"], (cx + rx, cy - ry), (cx + rx, cy - gap), LAND_Z, h, t)
        add_wall_strip(parts["YMY_GreyWall"], (cx + rx, cy + gap), (cx + rx, cy + ry), LAND_Z, h, t)

    # Central raised circular marble base + octagonal Western pavilion
    add_cylinder(parts["YMY_Marble"], cx, cy, LAND_Z, 7.5, 1.5, segs=24)
    add_cylinder(parts["YMY_WesternPlaster"], cx, cy, LAND_Z + 1.5, 4.8, 4.6, segs=8)
    add_pitched_roof(parts["YMY_YellowTile"], cx, cy, LAND_Z + 6.1, 11.2, 11.2, 3.8, "cuanjian")
    add_cylinder(parts["YMY_Gold"], cx, cy, LAND_Z + 9.9, 0.35, 1.1, segs=8)
    # South Baroque marble gatehouse (花园门)
    add_box(parts["YMY_Marble"], cx, cy - hy - 2.0, LAND_Z, 12.0, 3.2, 6.2)
    merge_part_bmeshes("YMY_西洋楼_黄花阵", parts, col)


def build_haiyantang(col, cx, cy, xushui_x, xushui_y):
    """海晏堂 + 十二生肖水力钟喷水池 + 工字形蓄水楼（锡海 27.36m x 5.72m x 1.44m [文献值]）."""
    parts = {
        "YMY_Marble": bmesh.new(),
        "YMY_WesternPlaster": bmesh.new(),
        "YMY_BlueTile": bmesh.new(),
        "YMY_YellowTile": bmesh.new(),
        "YMY_Water": bmesh.new(),
        "YMY_Bronze": bmesh.new(),
    }
    # 1. 海晏堂西立面正楼 (2 stories + grand plinth)
    add_box(parts["YMY_Marble"], cx, cy, LAND_Z, 26.0, 22.0, 1.6)
    z1 = LAND_Z + 1.6
    add_box(parts["YMY_WesternPlaster"], cx, cy, z1, 24.0, 19.0, 9.2)
    add_box(parts["YMY_Marble"], cx, cy, z1 + 4.5, 24.6, 19.6, 0.45)
    add_box(parts["YMY_Marble"], cx, cy, z1 + 9.0, 25.0, 20.0, 0.55)
    add_pitched_roof(parts["YMY_BlueTile"], cx, cy, z1 + 9.2, 26.5, 21.5, 4.2, "xieshan")

    # Double exterior Baroque staircases flanking the west fountain
    for side in (-1, 1):
        add_box(parts["YMY_Marble"], cx - 16.5, cy + side * 7.8, LAND_Z, 8.5, 3.2, 4.2)
        add_box(parts["YMY_Marble"], cx - 22.0, cy + side * 7.8, LAND_Z, 4.0, 3.2, 2.2)

    # 2. 十二生肖水力钟喷水池 (west of 海晏堂)
    fx, fy = cx - 21.0, cy
    add_box(parts["YMY_Marble"], fx, fy, LAND_Z, 16.0, 11.0, 0.9)
    add_box(parts["YMY_Water"], fx, fy, LAND_Z + 0.65, 14.4, 9.4, 0.30)
    # 12 bronze zodiac pedestals (6 north, 6 south) + central shell jet
    add_cylinder(parts["YMY_Marble"], fx + 4.0, fy, LAND_Z + 0.65, 1.6, 1.8, segs=12)
    for side in (-1, 1):
        for i in range(6):
            zx = fx - 5.2 + i * 2.1
            zy = fy + side * 3.8
            add_box(parts["YMY_Marble"], zx, zy, LAND_Z + 0.9, 0.8, 0.8, 1.1)
            add_cylinder(parts["YMY_Bronze"], zx, zy, LAND_Z + 2.0, 0.32, 0.95, segs=8)

    # 3. 后工字形蓄水楼（锡海）at exact OSM position (xushui_x, xushui_y)
    #    13 bays N/S (~48m E-W), rooftop 锡海 reservoir: 27.36m x 5.72m x 1.44m [文献值]
    add_box(parts["YMY_Marble"], xushui_x, xushui_y, LAND_Z, 48.0, 16.0, 1.4)
    add_box(parts["YMY_WesternPlaster"], xushui_x, xushui_y, LAND_Z + 1.4, 46.0, 13.5, 8.2)
    # I-shaped end pavilions (east & west water-wheel houses)
    for end_s in (-1, 1):
        ex = xushui_x + end_s * 20.0
        add_box(parts["YMY_WesternPlaster"], ex, xushui_y, LAND_Z + 1.4, 10.0, 19.0, 9.0)
        add_pitched_roof(parts["YMY_YellowTile"], ex, xushui_y, LAND_Z + 10.4, 12.0, 21.0, 3.0, "xieshan")
    # Rooftop 锡海 (Tin Sea reservoir): exact 27.36 m x 5.72 m x 1.44 m [文献值]
    add_box(parts["YMY_Marble"], xushui_x, xushui_y, LAND_Z + 9.6, 28.6, 6.9, 1.55)
    add_box(parts["YMY_Water"], xushui_x, xushui_y, LAND_Z + 9.75, 27.36, 5.72, 1.44)
    # 4 corner octagonal fountain basins [文献值]
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_cylinder(parts["YMY_Marble"], xushui_x + sx * 26.0, xushui_y + sy * 11.5, LAND_Z, 2.8, 0.85, segs=8)
            add_cylinder(parts["YMY_Water"], xushui_x + sx * 26.0, xushui_y + sy * 11.5, LAND_Z + 0.65, 2.3, 0.25, segs=8)

    merge_part_bmeshes("YMY_西洋楼_海晏堂与蓄水楼", parts, col)


def build_dashuifa_triad(col, col_post1780, yyg_xy, dsf_xy, gsf_xy):
    """大水法 + 观水法 (1759年建成, 归入1780基线) 与 远瀛观 (1783年添建, 独立归入 1780后添建 集合)."""
    # 1. 远瀛观 (1783年添建 -> 独立对象存入 1780后添建 集合, 1780基线视图默认隐藏!)
    p_yyg = {
        "YMY_Marble": bmesh.new(),
        "YMY_WesternPlaster": bmesh.new(),
        "YMY_BlueTile": bmesh.new(),
        "YMY_YellowTile": bmesh.new(),
    }
    yx, yy = yyg_xy
    add_box(p_yyg["YMY_Marble"], yx, yy, LAND_Z, 38.0, 20.0, 3.2)
    z_t = LAND_Z + 3.2
    add_box(p_yyg["YMY_WesternPlaster"], yx, yy + 2.0, z_t, 14.4, 10.4, 8.8)
    for side in (-1, 1):
        add_box(p_yyg["YMY_WesternPlaster"], yx + side * 12.2, yy - 1.5, z_t, 9.6, 13.0, 7.6)
        add_pitched_roof(p_yyg["YMY_YellowTile"], yx + side * 12.2, yy - 1.5, z_t + 7.6, 11.2, 14.6, 2.8, "xieshan")
    add_pitched_roof(p_yyg["YMY_BlueTile"], yx, yy + 2.0, z_t + 8.8, 16.5, 12.5, 3.8, "xieshan")
    for ix in (-4.8, -1.6, 1.6, 4.8):
        add_cylinder(p_yyg["YMY_Marble"], yx + ix, yy - 4.0, z_t, 0.55, 8.6, segs=12)
    merge_part_bmeshes("YMY_1783_西洋楼_远瀛观", p_yyg, col_post1780)

    parts = {
        "YMY_Marble": bmesh.new(),
        "YMY_WesternPlaster": bmesh.new(),
        "YMY_Water": bmesh.new(),
        "YMY_Bronze": bmesh.new(),
    }
    # 2. 大水法 (1759: Baroque arch grotto + oval fountain basin + twin 13-tier water pagodas)
    dx, dy = dsf_xy
    # Iconic arched stone backdrop grotto (north side of basin)
    add_box(parts["YMY_Marble"], dx, dy + 9.5, LAND_Z, 22.0, 4.2, 10.5)
    add_box(parts["YMY_Marble"], dx, dy + 9.5, LAND_Z + 10.5, 12.0, 3.8, 3.2)
    # Oval fountain basin
    add_box(parts["YMY_Marble"], dx, dy - 2.0, LAND_Z, 24.0, 14.0, 1.0)
    add_box(parts["YMY_Water"], dx, dy - 2.0, LAND_Z + 0.72, 22.0, 12.0, 0.32)
    add_cylinder(parts["YMY_Bronze"], dx, dy - 2.0, LAND_Z + 0.75, 1.2, 2.2, segs=10)  # 猎犬逐鹿主喷
    # Twin 13-tier square water-pagodas (十三级方形喷水塔)
    for side in (-1, 1):
        tx = dx + side * 14.5
        ty = dy - 2.0
        for tier in range(6):
            w = 3.6 - tier * 0.42
            add_box(parts["YMY_Marble"], tx, ty, LAND_Z + tier * 1.15, w, w, 1.15)

    # 3. 观水法 (South: Imperial throne platform + 5-panel semicircular Baroque stone screen)
    gx, gy = gsf_xy
    add_box(parts["YMY_Marble"], gx, gy, LAND_Z, 18.0, 12.0, 1.2)
    # 5-panel curved stone screen behind throne (south side)
    for i, ang_deg in enumerate([-44, -22, 0, 22, 44]):
        rad = math.radians(ang_deg)
        sx = gx + math.sin(rad) * 8.2
        sy = gy - 2.0 - math.cos(rad) * 3.0
        add_box(parts["YMY_Marble"], sx, sy, LAND_Z + 1.2, 3.6, 0.9, 5.4 if i == 2 else 4.6, rot_z=rad * 0.7)
    # Imperial marble throne
    add_box(parts["YMY_Marble"], gx, gy + 1.2, LAND_Z + 1.2, 3.2, 2.4, 1.4)

    merge_part_bmeshes("YMY_西洋楼_大水法与观水法", parts, col)


def build_changchun_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_04_Changchun_Xiyanglou")
    col_xyl = get_or_create_collection("YMY_西洋楼", col_root)
    col_cc = get_or_create_collection("YMY_长春园中式主体", col_root)
    col_post1780 = get_or_create_collection("1780后添建", col_root)
    col_post1780.hide_viewport = True
    col_post1780.hide_render = True

    # =========================================================================
    # 1. 西洋楼全组 (765 m 东西轴线, 全部按 OSM 实测点位归位)
    # =========================================================================
    # 养雀笼
    yq_x, yq_y = (394.0, 717.1)
    build_chinese_hall(
        col_xyl, "YMY_西洋楼_养雀笼", yq_x, yq_y, LAND_Z,
        length=18.0, depth=10.0, eave_h=4.6, roof_h=2.8, platform_h=0.9,
        roof_type="xieshan", tile_mat="YMY_BlueTile", wall_mat="YMY_WesternPlaster", bays=3,
    )

    # 谐奇趣
    xq_x, xq_y = lm_xy(osm, "谐奇趣", (445.42, 723.77))
    build_xieqiqu(col_xyl, xq_x, xq_y)

    # 黄花阵 (north-east of 谐奇趣, at 花园门)
    hh_x, hh_y = lm_xy(osm, "花园门", (482.2, 728.6))
    build_huanghuazhen(col_xyl, hh_x + 34.0, hh_y + 40.0)

    # 方外观
    fw_x, fw_y = lm_xy(osm, "方外观", (562.34, 756.84))
    build_chinese_hall(
        col_xyl, "YMY_西洋楼_方外观", fw_x, fw_y, LAND_Z,
        length=22.0, depth=12.0, eave_h=6.2, roof_h=3.2, platform_h=1.4,
        roof_type="xieshan", tile_mat="YMY_BlueTile", wall_mat="YMY_WesternPlaster", bays=5,
        front_terrace=(18.0, 6.0),
    )

    # 海晏堂 + 十二生肖水力钟 + 蓄水楼（锡海）
    hy_x, hy_y = lm_xy(osm, "海晏堂", (663.53, 749.57))
    xs_x, xs_y = lm_xy(osm, "蓄水楼", (713.45, 756.75))
    build_haiyantang(col_xyl, hy_x, hy_y, xs_x, xs_y)

    # 远瀛观 + 大水法 + 观水法 (exact N-S triad!)
    yyg_xy = lm_xy(osm, "远瀛观", (804.88, 811.81))
    dsf_xy = lm_xy(osm, "大水法", (809.63, 781.05))
    gsf_xy = lm_xy(osm, "观水法", (813.35, 750.01))
    build_dashuifa_triad(col_xyl, col_post1780, yyg_xy, dsf_xy, gsf_xy)

    # 线法山顶八角亭 + 线法画平行透视墙
    xfs_x, xfs_y = lm_xy(osm, "线法山", (946.68, 780.92))
    build_chinese_hall(
        col_xyl, "YMY_西洋楼_线法山顶亭", xfs_x, xfs_y, LAND_Z + 7.2,
        length=9.0, depth=9.0, eave_h=4.0, roof_h=3.2, platform_h=0.6,
        roof_type="cuanjian", tile_mat="YMY_YellowTile", wall_mat="YMY_WesternPlaster", bays=3,
    )
    xfh_x, xfh_y = lm_xy(osm, "线法画", (1020.7, 788.5))
    parts_xfh = {"YMY_WesternPlaster": bmesh.new(), "YMY_BlueTile": bmesh.new()}
    for i in range(5):
        px = xfh_x + 125.0 + i * 7.5  # East of 方河 (perspective screen walls)
        h = 6.2 - i * 0.4
        add_box(parts_xfh["YMY_WesternPlaster"], px, xfh_y + 12.0, LAND_Z, 1.0, 26.0 - i * 2.4, h)
        add_box(parts_xfh["YMY_BlueTile"], px, xfh_y + 12.0, LAND_Z + h, 1.4, 26.4 - i * 2.4, 0.35)
    merge_part_bmeshes("YMY_西洋楼_湖东线法画", parts_xfh, col_xyl)

    # =========================================================================
    # 2. 长春园中式主体 (含经堂 150m x 300m, 海岳开襟, 澹怀堂, 思永斋等)
    # =========================================================================
    # 含经堂 (主体东西150m x 南北300m, 三路三进 [文献值])
    hj_x, hj_y = lm_xy(osm, "含经堂", (866.72, 338.93))
    build_chinese_hall(
        col_cc, "YMY_含经堂_南门殿", hj_x, hj_y - 115.0, LAND_Z,
        length=24.0, depth=11.0, eave_h=4.6, roof_h=3.2, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
    )
    build_chinese_hall(
        col_cc, "YMY_含经堂_正殿", hj_x, hj_y - 25.0, LAND_Z,
        length=38.0, depth=17.0, eave_h=5.6, roof_h=4.4, platform_h=1.3,
        roof_type="xieshan", tile_mat="YMY_YellowTile", bays=7,
        front_terrace=(34.0, 10.0),
    )
    build_chinese_hall(
        col_cc, "YMY_含经堂_淳化轩", hj_x, hj_y + 52.0, LAND_Z,
        length=32.0, depth=14.0, eave_h=5.0, roof_h=3.6, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
    )
    build_chinese_hall(
        col_cc, "YMY_含经堂_梵香楼", hj_x, hj_y + 115.0, LAND_Z,
        length=28.0, depth=13.0, eave_h=5.0, roof_h=4.2, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_GreyTile", double_eave=True, bays=5,
    )
    # 东、西两路配殿
    for side, tag in [(-1, "西路"), (1, "东路")]:
        build_chinese_hall(
            col_cc, f"YMY_含经堂_{tag}殿", hj_x + side * 48.0, hj_y, LAND_Z,
            length=22.0, depth=11.0, eave_h=4.2, roof_h=2.8, platform_h=0.8,
            roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
        )
    build_courtyard_enclosure(col_cc, "YMY_含经堂_大院墙", hj_x, hj_y, LAND_Z, 150.0, 300.0, wall_h=3.4, gate_south=24.0)

    # 海岳开襟 (长春园西湖中心圆形石岛 + 重檐黄瓦三层方阁)
    hk_x, hk_y = lm_xy(osm, "海岳开襟", (609.86, 434.77))
    parts_hk = {"YMY_Marble": bmesh.new()}
    add_cylinder(parts_hk["YMY_Marble"], hk_x, hk_y, LAKEBED_Z, 26.0, LAND_Z - LAKEBED_Z + 0.8, segs=32)
    merge_part_bmeshes("YMY_海岳开襟_圆形石岛台", parts_hk, col_cc)
    build_chinese_hall(
        col_cc, "YMY_海岳开襟_主阁", hk_x, hk_y, LAND_Z + 0.8,
        length=20.0, depth=20.0, eave_h=5.4, roof_h=5.0, platform_h=1.2,
        roof_type="cuanjian", tile_mat="YMY_YellowTile", double_eave=True, bays=5,
    )

    # 澹怀堂 & 长春园宫门
    dh_x, dh_y = lm_xy(osm, "澹怀堂", (1009.52, 66.26))
    build_chinese_hall(
        col_cc, "YMY_澹怀堂_正殿", dh_x, dh_y, LAND_Z,
        length=32.0, depth=15.0, eave_h=5.2, roof_h=3.8, platform_h=1.1,
        roof_type="xieshan", tile_mat="YMY_GreyTile", bays=7,
    )
    build_chinese_hall(
        col_cc, "YMY_长春园宫门", dh_x, dh_y - 46.0, LAND_Z,
        length=22.0, depth=10.5, eave_h=4.6, roof_h=3.4, platform_h=1.0,
        roof_type="xieshan", tile_mat="YMY_YellowTile", bays=5,
    )
    build_courtyard_enclosure(col_cc, "YMY_澹怀堂_院墙", dh_x, dh_y - 16.0, LAND_Z, 88.0, 76.0, wall_h=3.2, gate_south=22.0)

    # 长春园其余景区
    cc_others = [
        ("思永斋", (630.5, 222.9), 26.0, 12.5, (68.0, 62.0)),
        ("茜园",   (619.0,  30.7), 22.0, 11.0, (56.0, 50.0)),
        ("泽兰堂", (791.0, 657.3), 24.0, 11.5, (60.0, 52.0)),
        ("玉玲珑馆", (1069.5, 309.2), 24.0, 12.0, (62.0, 54.0)),
        ("映清斋", (1147.1, 222.0), 22.0, 11.0, (56.0, 50.0)),
        ("如园",   (1223.0,  77.8), 26.0, 12.5, (68.0, 60.0)),
        ("鉴园",   (1287.5, 157.9), 20.0, 10.5, (42.0, 44.0)),
    ]
    for label, fb, ml, md, csz in cc_others:
        cx, cy = lm_xy(osm, label, fb)
        build_chinese_hall(
            col_cc, f"YMY_{label}_主殿", cx, cy, LAND_Z,
            length=ml, depth=md, eave_h=4.4, roof_h=3.1, platform_h=0.9,
            roof_type="xieshan", tile_mat="YMY_GreyTile", bays=5,
        )
        build_courtyard_enclosure(col_cc, f"YMY_{label}_院墙", cx, cy, LAND_Z, csz[0], csz[1], wall_h=2.8, gate_south=12.0)

    out_path = MOD_DIR / "长春园与西洋楼.blend"
    size = save_module(out_path)
    print(f"BUILT {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_changchun_module()
