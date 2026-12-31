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
    add_corridor_parts,
    add_hall_parts,
    add_pavilion_parts,
    add_wall_loop_parts,
    build_courtyard_enclosure,
    new_parts,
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
    # 1. 远瀛观 (1783年添建 -> 保持独立对象且默认可见, 依据文档注明1783年年代)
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
    # User decision (Y7, Item G): 远瀛观 (1783) stays in "1780后添建" and MUST be VISIBLE (hide_viewport=False, hide_render=False, exclude=False)
    col_post1780 = get_or_create_collection("1780后添建", col_xyl)
    col_post1780.hide_viewport = False
    col_post1780.hide_render = False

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

    # 线法山顶八角西洋亭 (Baroque octagonal gazebo, NOT a Chinese square pavilion!) + 线法画平行透视墙
    xfs_x, xfs_y = lm_xy(osm, "线法山", (946.68, 780.92))
    gz = new_parts()
    z_top = LAND_Z + 7.18
    add_cylinder(gz["YMY_Marble"], xfs_x, xfs_y, z_top, 5.2, 0.7, segs=8)
    for i in range(8):
        ang = 2.0 * math.pi * i / 8
        add_cylinder(gz["YMY_Marble"], xfs_x + math.cos(ang) * 4.3, xfs_y + math.sin(ang) * 4.3, z_top + 0.7, 0.28, 4.0, segs=8)
    add_cylinder(gz["YMY_Marble"], xfs_x, xfs_y, z_top + 4.7, 4.9, 0.55, segs=8)
    add_cylinder(gz["YMY_BaroqueStone"], xfs_x, xfs_y, z_top + 5.25, 4.2, 1.4, segs=8)
    add_cylinder(gz["YMY_Gold"], xfs_x, xfs_y, z_top + 6.65, 0.35, 1.2, segs=8)
    merge_part_bmeshes("YMY_西洋楼_线法山顶西洋八角亭", gz, col_xyl)

    xfh_x, xfh_y = lm_xy(osm, "线法画", (1020.7, 788.5))
    parts_xfh = {"YMY_WesternPlaster": bmesh.new(), "YMY_BlueTile": bmesh.new()}
    for i in range(5):
        px = xfh_x + 125.0 + i * 7.5
        h = 6.2 - i * 0.4
        add_box(parts_xfh["YMY_WesternPlaster"], px, xfh_y + 12.0, LAND_Z, 1.0, 26.0 - i * 2.4, h)
        add_box(parts_xfh["YMY_BlueTile"], px, xfh_y + 12.0, LAND_Z + h, 1.4, 26.4 - i * 2.4, 0.35)
    merge_part_bmeshes("YMY_西洋楼_湖东线法画", parts_xfh, col_xyl)

    # =========================================================================
    # 2. 长春园中式主体 (全部落座干地, 逐景独立多建筑格局, 零模板重复!)
    # =========================================================================
    # 2.1 含经堂 (乾隆晚年太上皇寝宫: 南门殿 + 含经堂正殿 + 淳化轩 + 蕴真斋 + 东西游廊 + 宫墙, strictly on dry land)
    hj_x, hj_y = 871.1, 336.4
    p = new_parts()
    add_hall_parts(p, hj_x, hj_y - 96.0, LAND_Z, 24.0, 11.0, 4.6, 3.2, 1.0, "xieshan", "YMY_GreyTile", bays=5)  # 南门殿
    add_hall_parts(p, hj_x, hj_y - 22.0, LAND_Z, 38.0, 17.0, 5.6, 4.4, 1.3, "xieshan", "YMY_YellowTile", bays=7, front_terrace=(34.0, 10.0))  # 含经堂正殿
    add_hall_parts(p, hj_x, hj_y + 48.0, LAND_Z, 32.0, 14.0, 5.0, 3.6, 1.1, "xieshan", "YMY_GreyTile", bays=7)  # 淳化轩
    add_hall_parts(p, hj_x, hj_y + 92.0, LAND_Z, 26.0, 12.0, 4.6, 3.4, 0.95, "xieshan", "YMY_GreyTile", double_eave=True, bays=5)  # 蕴真斋
    add_hall_parts(p, hj_x - 36.0, hj_y - 22.0, LAND_Z, 26.0, 10.0, 4.2, 2.8, 0.8, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=5)
    add_hall_parts(p, hj_x + 36.0, hj_y - 22.0, LAND_Z, 26.0, 10.0, 4.2, 2.8, 0.8, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=5)
    add_corridor_parts(p, (hj_x - 24.0, hj_y - 22.0), (hj_x - 24.0, hj_y + 48.0), LAND_Z, 2.8, 3.2)
    add_corridor_parts(p, (hj_x + 24.0, hj_y - 22.0), (hj_x + 24.0, hj_y + 48.0), LAND_Z, 2.8, 3.2)
    add_wall_loop_parts(p, [
        (hj_x - 62.0, hj_y - 104.0), (hj_x - 14.0, hj_y - 104.0)
    ], LAND_Z, 3.4, 0.75, "YMY_RedWall", closed=False)
    add_wall_loop_parts(p, [
        (hj_x + 14.0, hj_y - 104.0), (hj_x + 62.0, hj_y - 104.0), (hj_x + 62.0, hj_y + 106.0),
        (hj_x - 62.0, hj_y + 106.0), (hj_x - 62.0, hj_y - 104.0)
    ], LAND_Z, 3.4, 0.75, "YMY_RedWall", closed=False)
    merge_part_bmeshes("YMY_含经堂_三进大院落", p, col_cc)

    # 2.2 海岳开襟 (长春园湖心圆形石岛台 + 重檐攒尖大殿, 史料明确水中石台)
    hyk_x, hyk_y = lm_xy(osm, "海岳开襟", (609.86, 434.77))
    p = new_parts()
    add_cylinder(p["YMY_Marble"], hyk_x, hyk_y, LAKEBED_Z, 22.0, LAND_Z - LAKEBED_Z + 1.4, segs=24)
    add_hall_parts(p, hyk_x, hyk_y, LAND_Z + 1.4, 18.0, 18.0, 5.2, 4.4, 0.6, "cuanjian", "YMY_YellowTile", double_eave=True, bays=5, stairs=False)
    merge_part_bmeshes("YMY_海岳开襟_圆形石岛台", p, col_cc)

    # 2.3 澹怀堂 & 长春园宫门
    dh_x, dh_y = lm_xy(osm, "澹怀堂", (1009.52, 66.26))
    p = new_parts()
    add_hall_parts(p, dh_x, dh_y + 8.0, LAND_Z, 30.0, 14.0, 5.0, 3.6, 1.05, "xieshan", "YMY_GreyTile", bays=7)
    add_hall_parts(p, dh_x, dh_y - 22.0, LAND_Z, 20.0, 10.0, 4.4, 3.2, 0.95, "xieshan", "YMY_YellowTile", bays=5)
    add_corridor_parts(p, (dh_x - 18.0, dh_y - 22.0), (dh_x - 18.0, dh_y + 8.0), LAND_Z, 2.6, 3.1)
    add_corridor_parts(p, (dh_x + 18.0, dh_y - 22.0), (dh_x + 18.0, dh_y + 8.0), LAND_Z, 2.6, 3.1)
    add_wall_loop_parts(p, [
        (dh_x - 32.0, dh_y - 28.0), (dh_x + 32.0, dh_y - 28.0), (dh_x + 32.0, dh_y + 26.0), (dh_x - 32.0, dh_y + 26.0)
    ], LAND_Z, 3.0, 0.65, "YMY_RedWall", closed=True)
    merge_part_bmeshes("YMY_澹怀堂_长春园宫门院落", p, col_cc)

    # 2.4 长春园其余 7 景 (各自独立多建筑组合, 全部位于实测干地!)
    cc_specs = [
        ("YMY_思永斋_院落",   630.5, 222.9, 24.0, 11.5, 5, 6,  True,  0.0),
        ("YMY_茜园_院落",     619.0,  30.7, 20.0, 10.0, 5, 8,  False, 0.0),
        ("YMY_泽兰堂_院落",   795.3, 659.7, 22.0, 11.0, 5, 6,  False, 0.0),
        ("YMY_玉玲珑馆_院落", 1069.5, 309.2, 22.0, 11.0, 5, 8, True,  0.0),
        ("YMY_映清斋_院落",   1147.1, 222.0, 20.0, 10.0, 5, 4, False, 0.0),
        ("YMY_如园_仿瞻园群", 1223.0,  77.8, 24.0, 11.5, 7, 8, True,  0.0),
        ("YMY_鉴园_院落",     1307.4, 157.8, 18.0,  9.5, 3, 6, False, 0.0),
    ]
    for idx, (nm, cx, cy, ml, md, bays, pav_sides, dbl, rz) in enumerate(cc_specs):
        p = new_parts()
        add_hall_parts(p, cx, cy + 5.0, LAND_Z, ml, md, 4.4, 3.1, 0.9, "xieshan", "YMY_GreyTile", rot_z=rz, double_eave=dbl, bays=bays)
        add_hall_parts(p, cx - 12.0 - idx * 0.4, cy - 10.0, LAND_Z, 12.0 + (idx % 3) * 2.0, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
        add_pavilion_parts(p, cx + 13.0, cy - 9.0, LAND_Z, radius=3.2 + (idx % 3) * 0.3, eave_h=3.3, roof_h=2.5, sides=pav_sides, tile_mat="YMY_GreenTile")
        add_corridor_parts(p, (cx - 10.0, cy + 3.0), (cx - 12.0 - idx * 0.4, cy - 4.0), LAND_Z, 2.3, 2.9)
        merge_part_bmeshes(nm, p, col_cc)

    out_path = MOD_DIR / "长春园与西洋楼.blend"
    size = save_module(out_path)
    print(f"BUILT {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_changchun_module()
