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


GAP = 0.0004


def _add_step_flight(parts, mat, tf, x0, y0, z0, step_w, step_d, total_h, n_steps, dir_y=-1.0, rot_z=0.0):
    """Add a straight flight of n_steps marble steps starting at local (x0, y0), advancing along dir_y.
    Every step rests on z0 with strict GAP (0.5 mm) between consecutive steps (ZERO overlap)."""
    for k in range(n_steps):
        h = total_h * (n_steps - k) / float(n_steps + 0.35)
        cy_loc = y0 + dir_y * (k * (step_d + GAP) + step_d * 0.5)
        pt = tf @ Vector((x0, cy_loc, 0.0))
        add_box(parts[mat], pt.x, pt.y, z0, step_w, step_d, h, rot_z=rot_z)


def build_xieqiqu_main(col, name, cx, cy, z0):
    """谐奇趣主楼 (伊兰泰铜版画第1-2幅《谐奇趣南面》《谐奇趣北面》, 1751年竣工):
    主楼三层(一二层七开间、顶层三开间) + 南北双面大台阶(严格0.5mm步级缝) +
    南侧海棠/扇形喷泉池 + 北侧小型菊花喷泉池 + 东西九间弧形游廊(连向东/西八角音乐亭)."""
    p = new_parts()
    sx, sy = 26.0, 12.0
    h1, h2, h3 = 5.2, 4.2, 3.6
    pod_sx, pod_sy, pod_h = sx + 2.4, sy + 2.4, 1.25
    tf = Matrix.Translation((cx, cy, 0.0))

    # 1. Marble podium + N/S grand stairs (strict 0.5 mm step seams)
    add_box(p["YMY_Marble"], cx, cy, z0, pod_sx, pod_sy, pod_h)
    for sgn in (-1.0, 1.0):
        _add_step_flight(p, "YMY_Marble", tf, 0.0, sgn * (pod_sy * 0.5 + GAP), z0,
                         step_w=10.6, step_d=1.45, total_h=pod_h * 0.92, n_steps=3, dir_y=sgn)

    # 2. Ground floor (7 bays): stone core + projecting 3-bay central avant-corps + flanking windows + pilasters
    z1 = z0 + pod_h + GAP
    add_box(p["YMY_BaroqueStone"], cx, cy, z1, sx, sy, h1)
    av_w, av_d = 9.2, 0.60
    dado_h = 1.05
    win_h1 = h1 - dado_h - 0.55
    wing_w = (sx - av_w) * 0.5 - 1.30
    for sgn in (-1.0, 1.0):
        add_box(p["YMY_Marble"], cx, cy + sgn * (sy * 0.5 + av_d * 0.5 + GAP), z1, av_w, av_d, h1)
        add_box(p["YMY_Window"], cx, cy + sgn * (sy * 0.5 + av_d + 0.08 + 2.0 * GAP), z1, av_w * 0.44, 0.14, h1 * 0.82)
        for sx_s in (-1.0, 1.0):
            wx = sx_s * (av_w * 0.5 + wing_w * 0.5 + 0.55)
            wy = cy + sgn * (sy * 0.5 + 0.12 + GAP)
            add_box(p["YMY_Marble"], cx + wx, wy, z1, wing_w, 0.22, dado_h)
            add_box(p["YMY_Window"], cx + wx, wy, z1 + dado_h + GAP, wing_w * 0.86, 0.14, win_h1)
            # Corner & portal pilasters (strictly outside avant-corps and wing dado)
            for px in (sx_s * (sx * 0.5 - 0.25), sx_s * (av_w * 0.5 + 0.24)):
                add_box(p["YMY_Marble"], cx + px, cy + sgn * (sy * 0.5 + 0.20 + GAP), z1, 0.36, 0.36, h1)

    # 3. Belt cornice 1 + 2nd floor (7 bays, slightly recessed)
    zc1 = z1 + h1 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc1, sx + 1.2, sy + 1.5, 0.44)
    z2 = zc1 + 0.44 + GAP
    u2_sx, u2_sy = sx * 0.96, sy * 0.92
    add_box(p["YMY_BaroqueStone"], cx, cy, z2, u2_sx, u2_sy, h2)
    u2_av_w = av_w * 0.94
    u2_wing_w = (u2_sx - u2_av_w) * 0.5 - 0.70
    for sgn in (-1.0, 1.0):
        add_box(p["YMY_Marble"], cx, cy + sgn * (u2_sy * 0.5 + 0.24 + GAP), z2, u2_av_w, 0.46, h2)
        add_box(p["YMY_Window"], cx, cy + sgn * (u2_sy * 0.5 + 0.47 + 0.08 + 2.0 * GAP), z2, u2_av_w * 0.48, 0.14, h2 * 0.84)
        for sx_s in (-1.0, 1.0):
            wx = sx_s * (u2_av_w * 0.5 + u2_wing_w * 0.5 + 0.32)
            add_box(p["YMY_Window"], cx + wx, cy + sgn * (u2_sy * 0.5 + 0.10 + GAP), z2, u2_wing_w * 0.84, 0.14, h2 * 0.82)

    # 4. Belt cornice 2 + side wing roofs + 3rd floor central 3-bay pavilion (顶层三开间)
    zc2 = z2 + h2 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc2, u2_sx + 0.9, u2_sy + 1.0, 0.38)
    z3 = zc2 + 0.38 + GAP
    u3_sx, u3_sy = 11.4, 9.2
    add_box(p["YMY_BaroqueStone"], cx, cy, z3, u3_sx, u3_sy, h3)
    # Flanking 2nd-floor terrace glazed roof strips left & right of 3rd-floor pavilion
    flank_w = (u2_sx - u3_sx) * 0.5 - 0.35
    for sx_s in (-1.0, 1.0):
        fx = cx + sx_s * (u3_sx * 0.5 + flank_w * 0.5 + 0.20)
        add_box(p["YMY_BlueTile"], fx, cy, z3, flank_w, u2_sy * 0.94, 0.85)
    # 3rd-floor 3-bay windows + crowning cornice + Baroque roof & pediment
    for sgn in (-1.0, 1.0):
        add_box(p["YMY_Window"], cx, cy + sgn * (u3_sy * 0.5 + 0.09 + GAP), z3, u3_sx * 0.72, 0.14, h3 * 0.82)
    zc3 = z3 + h3 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc3, u3_sx + 0.9, u3_sy + 0.9, 0.34)
    zr = zc3 + 0.34 + GAP
    add_box(p["YMY_BlueTile"], cx, cy, zr, u3_sx * 0.96, u3_sy * 0.94, 0.95)
    add_box(p["YMY_BlueTile"], cx, cy, zr + 0.95 + GAP, u3_sx * 0.68, u3_sy * 0.64, 0.78)
    # South Baroque pediment on 3rd floor
    ped_y = cy - (u3_sy * 0.48 + 0.18 + GAP)
    add_box(p["YMY_Marble"], cx, ped_y, zr, 6.8, 0.30, 1.15)
    add_box(p["YMY_Marble"], cx, ped_y, zr + 1.15 + GAP, 4.2, 0.28, 0.70)
    add_box(p["YMY_Gold"], cx, ped_y, zr + 1.85 + 2.0 * GAP, 1.6, 0.24, 0.48)

    # 5. South crescent / begonia fountain pool (南侧大型海棠/扇形喷泉池, 铜版画第1幅)
    py_s = cy - 16.8
    add_box(p["YMY_Marble"], cx, py_s, z0, 19.0, 9.6, 0.55)
    add_box(p["YMY_BlueTile"], cx, py_s, z0 + 0.55 + GAP, 17.4, 8.0, 0.18)
    # Curved flanking marble rim wings (扇形/海棠弧边, 留清净间隙)
    for sx_s in (-1.0, 1.0):
        add_box(p["YMY_Marble"], cx + sx_s * 11.4, py_s + 0.6, z0, 1.8, 5.8, 0.58, rot_z=sx_s * 0.22)
    # Central fountain pedestal & spray basin + flanking fountain pedestals
    add_box(p["YMY_Marble"], cx, py_s, z0 + 0.73 + 2.0 * GAP, 3.4, 3.4, 1.15)
    add_box(p["YMY_Gold"], cx, py_s, z0 + 1.88 + 3.0 * GAP, 1.4, 1.4, 0.95)
    for sx_s in (-1.0, 1.0):
        add_box(p["YMY_Marble"], cx + sx_s * 5.2, py_s, z0 + 0.73 + 2.0 * GAP, 1.6, 1.6, 0.75)

    # 6. North small chrysanthemum fountain pool (北侧小型菊花式喷泉池, 铜版画第2幅)
    py_n = cy + 16.4
    add_cylinder(p["YMY_Marble"], cx, py_n, z0, 4.2, 0.50, segs=8)
    add_cylinder(p["YMY_BlueTile"], cx, py_n, z0 + 0.50 + GAP, 3.5, 0.16, segs=8)
    add_cylinder(p["YMY_Marble"], cx, py_n, z0 + 0.66 + 2.0 * GAP, 1.1, 0.90, segs=8)

    # 7. East & West curved connecting corridors (左右九间弧形游廊, 2段独立弧形折廊连向东/西八角翼楼, 段间与翼楼均留净空)
    for sx_s in (-1.0, 1.0):
        segs = [
            (cx + sx_s * 15.8, cy - 0.7, 2.4, -sx_s * 0.24),
            (cx + sx_s * 18.4, cy - 2.4, 2.2, -sx_s * 0.62),
        ]
        for mx, my, seg_len, ang in segs:
            add_box(p["YMY_Marble"], mx, my, z0, seg_len, 2.6, 0.65, rot_z=ang)
            add_box(p["YMY_BaroqueStone"], mx, my, z0 + 0.65 + GAP, seg_len * 0.90, 2.1, 3.1, rot_z=ang)
            add_box(p["YMY_GreenTile"], mx, my, z0 + 3.75 + 2.0 * GAP, seg_len, 2.8, 0.65, rot_z=ang)

    return merge_part_bmeshes(name, p, col)


def build_xieqiqu_wing(col, name, cx, cy, z0):
    """谐奇趣东/西翼楼 (伊兰泰铜版画第1幅): 二层八角音乐亭(不再使用通用矩形宫殿模板)."""
    p = new_parts()
    r_pod = 6.2
    pod_h = 1.10
    r1, h1 = 5.3, 4.4
    r2, h2 = 4.4, 3.5

    # 1. Octagonal marble podium
    add_cylinder(p["YMY_Marble"], cx, cy, z0, r_pod, pod_h, segs=8)
    # 2. Ground floor octagonal stone pavilion + 8 exterior pilasters on vertex directions
    z1 = z0 + pod_h + GAP
    add_cylinder(p["YMY_BaroqueStone"], cx, cy, z1, r1, h1, segs=8)
    # 3. Belt cornice + 2nd floor octagonal pavilion
    zc1 = z1 + h1 + GAP
    add_cylinder(p["YMY_Marble"], cx, cy, zc1, r1 + 0.55, 0.40, segs=8)
    z2 = zc1 + 0.40 + GAP
    add_cylinder(p["YMY_BaroqueStone"], cx, cy, z2, r2, h2, segs=8)
    # 4. Upper cornice + double-tier green glazed octagonal pavilion roof + gold finial
    zc2 = z2 + h2 + GAP
    add_cylinder(p["YMY_Marble"], cx, cy, zc2, r2 + 0.55, 0.34, segs=8)
    zr = zc2 + 0.34 + GAP
    add_cylinder(p["YMY_GreenTile"], cx, cy, zr, r2 + 0.35, 0.85, segs=8)
    add_cylinder(p["YMY_GreenTile"], cx, cy, zr + 0.85 + GAP, r2 * 0.72, 0.90, segs=8)
    add_cylinder(p["YMY_GreenTile"], cx, cy, zr + 1.75 + 2.0 * GAP, r2 * 0.38, 0.80, segs=8)
    add_cylinder(p["YMY_Gold"], cx, cy, zr + 2.55 + 3.0 * GAP, 0.55, 0.75, segs=8)
    return merge_part_bmeshes(name, p, col)


def build_huanghuazhen_maze(col, name, cx, cy, z0, sx=59.0, sy=89.0):
    """黄花阵(万花阵)外墙与内部曲折迷宫矮墙 (伊兰泰铜版画第4-5幅《花园门北面》《花园正面》;
    1873年奥尔末(Ernst Ohlmer)玻璃干版; 1877年托马斯·查尔德(Thomas Child)历史照片):
    按考古实测与铜版画目录重建东西宽59m×南北长89m历史矩形外围花墙与南侧西式花园门;
    Y22补注: 59×89m出自文献记载的历史尺度(大黄Y15复核引资料)，非本园考古发掘实测，标【文献记载尺度，非考古实测】;
    内部四环曲折迷宫矮墙路网属【简化示意】(无完整原始路径实测图, 墙高1.25m, 避让中心八方亭)."""
    p = new_parts()
    wall_h, thick = 1.80, 0.45
    cap_h = 0.16
    gate_w = 4.6

    def _add_wall_seg(x, y, wx, wy, h, wmat="YMY_GreyWall", cmat="YMY_Marble"):
        add_box(p[wmat], x, y, z0, wx, wy, h)
        add_box(p[cmat], x, y, z0 + h + GAP, wx + 0.08, wy + 0.08, cap_h)

    # Outer perimeter walls (历史尺度 59m EW x 89m NS, 南侧开花园门)
    _add_wall_seg(cx, cy + sy * 0.5, sx, thick, wall_h)
    ew_len = sy - thick - 0.22
    _add_wall_seg(cx - sx * 0.5, cy, thick, ew_len, wall_h)
    _add_wall_seg(cx + sx * 0.5, cy, thick, ew_len, wall_h)
    s_seg = (sx - gate_w) * 0.5 - thick * 0.5 - 0.30
    _add_wall_seg(cx - (gate_w * 0.5 + s_seg * 0.5 + 0.12), cy - sy * 0.5, s_seg, thick, wall_h)
    _add_wall_seg(cx + (gate_w * 0.5 + s_seg * 0.5 + 0.12), cy - sy * 0.5, s_seg, thick, wall_h)
    # Baroque marble south gate piers & lintel (花园门, 铜版画第4幅 + 1873年奥尔末玻璃干版)
    for sx_s in (-1.0, 1.0):
        add_box(p["YMY_Marble"], cx + sx_s * (gate_w * 0.5 - 0.35), cy - sy * 0.5, z0, 0.65, 0.85, 3.6)
    add_box(p["YMY_Marble"], cx, cy - sy * 0.5, z0 + 3.6 + GAP, gate_w + 0.4, 0.90, 0.70)

    # Interior 4-ring rectangular labyrinth walls (【简化示意】路网, wall_h=1.25m, thick=0.38m, 避让中心亭 r>7.6m)
    mz_h, mz_t = 1.25, 0.38
    rings = [
        (47.0, 73.0, "N"),   # Ring 1: opening on North
        (35.0, 55.0, "E"),   # Ring 2: opening on East
        (23.0, 37.0, "W"),   # Ring 3: opening on West
        (16.0, 22.0, "S"),   # Ring 4: opening on South (leading to central pavilion)
    ]
    for rx, ry, open_side in rings:
        gap_w = 3.2
        for side, sy_pos in (("N", cy + ry * 0.5), ("S", cy - ry * 0.5)):
            if side == open_side:
                seg_l = (rx - gap_w) * 0.5 - mz_t * 0.5 - 0.10
                _add_wall_seg(cx - (gap_w * 0.5 + seg_l * 0.5 + 0.06), sy_pos, seg_l, mz_t, mz_h)
                _add_wall_seg(cx + (gap_w * 0.5 + seg_l * 0.5 + 0.06), sy_pos, seg_l, mz_t, mz_h)
            else:
                _add_wall_seg(cx, sy_pos, rx, mz_t, mz_h)
        ew_l = ry - mz_t - 0.30
        for side, sx_pos in (("E", cx + rx * 0.5), ("W", cx - rx * 0.5)):
            if side == open_side:
                seg_l = (ew_l - gap_w) * 0.5 - GAP
                _add_wall_seg(sx_pos, cy - (gap_w * 0.5 + seg_l * 0.5 + GAP), mz_t, seg_l, mz_h)
                _add_wall_seg(sx_pos, cy + (gap_w * 0.5 + seg_l * 0.5 + GAP), mz_t, seg_l, mz_h)
            else:
                _add_wall_seg(sx_pos, cy, mz_t, ew_l, mz_h)

    # Radial baffle walls between rings (【简化示意】, 均留>=0.6m净距避免帽石接触)
    baffles = [
        (cx - 26.5, cy + 14.0, 4.6, mz_t),
        (cx + 26.5, cy - 14.0, 4.6, mz_t),
        (cx - 9.0, cy - 32.0, mz_t, 7.2),
        (cx + 9.0, cy + 32.0, mz_t, 7.2),
        (cx - 14.5, cy - 8.0, 4.6, mz_t),
        (cx + 14.5, cy + 8.0, 4.6, mz_t),
        (cx + 4.5, cy - 14.75, mz_t, 5.8),
        (cx - 4.5, cy + 14.75, mz_t, 5.8),
    ]
    for bx, by, bw, bd in baffles:
        _add_wall_seg(bx, by, bw, bd, mz_h)

    return merge_part_bmeshes(name, p, col)

def build_yangquelong(col, name, cx, cy, z0):
    """养雀笼 (伊兰泰铜版画第6-7幅《养雀笼西面》《养雀笼东面》, 1759年竣工):
    单层三开间西洋过街门楼(坐东朝西/东西通透), 明间为东西穿堂拱券门, 南北两翼为单层铁丝鸟笼厢房."""
    p = new_parts()
    # East-west depth sx=6.6m, north-south span sy=15.0m
    sx, sy = 6.6, 15.0
    wing_y = 4.6       # each N/S aviary wing length
    arch_span = 4.0    # central E-W through-passage width (between N/S piers)
    pier_y = 0.90      # pier thickness along Y
    pod_h = 0.65
    wing_h = 3.8
    arch_h = 4.6

    # 1. Split marble podiums under N and S wings (leaving central E-W roadway open at z0)
    wing_offset = arch_span * 0.5 + pier_y + wing_y * 0.5 + GAP
    pier_offset = arch_span * 0.5 + pier_y * 0.5
    for sgn in (-1.0, 1.0):
        # Central gate pier base & shaft (flanking E-W through-passage)
        py = cy + sgn * pier_offset
        add_box(p["YMY_Marble"], cx, py, z0, sx + 0.8, pier_y, pod_h)
        add_box(p["YMY_Marble"], cx, py, z0 + pod_h + GAP, sx, pier_y, arch_h)
        # Flanking single-story aviary wing (单层鸟笼厢房)
        wy = cy + sgn * wing_offset
        add_box(p["YMY_Marble"], cx, wy, z0, sx + 0.4, wing_y, pod_h)
        z_w = z0 + pod_h + GAP
        # Low stone dado + tall aviary grille/window bay + cornice + blue glazed roof
        add_box(p["YMY_BaroqueStone"], cx, wy, z_w, sx - 0.6, wing_y - 0.2, 1.05)
        add_box(p["YMY_Window"], cx, wy, z_w + 1.05 + GAP, sx - 0.8, wing_y - 0.4, wing_h - 1.05 - GAP)
        z_wc = z_w + wing_h + GAP
        add_box(p["YMY_Marble"], cx, wy, z_wc, sx + 0.2, wing_y - 0.04, 0.34)
        add_box(p["YMY_BlueTile"], cx, wy, z_wc + 0.34 + GAP, sx - 0.1, wing_y, 0.80)

    # 2. Central arch lintel, Baroque entablature & high central pediment spanning over the N/S piers
    z_lintel = z0 + pod_h + arch_h + 2.0 * GAP
    span_y = arch_span + 2.0 * pier_y
    add_box(p["YMY_Marble"], cx, cy, z_lintel, sx + 0.5, span_y, 0.95)
    z_ped = z_lintel + 0.95 + GAP
    add_box(p["YMY_BlueTile"], cx, cy, z_ped, sx - 0.2, span_y - 0.3, 0.90)
    # West & East Baroque sculpted pediments (铜版画第6幅西面 & 第7幅东面)
    for xs in (-1.0, 1.0):
        px = cx + xs * (sx * 0.5 + 0.16 + GAP)
        add_box(p["YMY_Marble"], px, cy, z_ped, 0.28, span_y * 0.82, 1.10)
        add_box(p["YMY_Marble"], px, cy, z_ped + 1.10 + GAP, 0.26, span_y * 0.50, 0.68)
        add_box(p["YMY_Gold"], px, cy, z_ped + 1.78 + 2.0 * GAP, 0.22, 1.2, 0.45)

    return merge_part_bmeshes(name, p, col)


def build_fangwaiguan(col, name, cx, cy, z0):
    """方外观 (伊兰泰铜版画第8幅《方外观正面》, 1759年竣工):
    坐北朝南, 二层三开间大理石亭殿 + 南出左右对称弧形双跑石梯(严格0.5mm步级缝)."""
    p = new_parts()
    sx, sy = 15.0, 10.6
    h1, h2 = 4.6, 3.8
    pod_sx, pod_sy, pod_h = sx + 2.2, sy + 2.2, 1.15

    # 1. Marble podium
    add_box(p["YMY_Marble"], cx, cy, z0, pod_sx, pod_sy, pod_h)

    # 2. Curved double-flight south stairs (左右对称弧形双跑楼梯, 4段折线模拟弧形, 严格留缝)
    for sx_s in (-1.0, 1.0):
        # Upper landing flanking center -> curving outward then inward to south axis
        steps = [
            (sx_s * 5.6, -(pod_sy * 0.5 + 1.10), 2.2, 1.8, pod_h * 0.90, sx_s * 0.18),
            (sx_s * 6.4, -(pod_sy * 0.5 + 3.15), 2.1, 1.7, pod_h * 0.68, sx_s * 0.48),
            (sx_s * 5.1, -(pod_sy * 0.5 + 5.10), 2.1, 1.7, pod_h * 0.46, -sx_s * 0.36),
            (sx_s * 2.8, -(pod_sy * 0.5 + 6.45), 2.2, 1.6, pod_h * 0.24, -sx_s * 0.12),
        ]
        for dx, dy, sw, sd, sh, rz in steps:
            add_box(p["YMY_Marble"], cx + dx, cy + dy, z0, sw, sd, sh, rot_z=rz)
    # South central lower landing connecting the two curved flights
    add_box(p["YMY_Marble"], cx, cy - (pod_sy * 0.5 + 6.55), z0, 2.8, 1.7, pod_h * 0.22)

    # 3. Ground floor (3 bays: central portal + 2 flanking marble bays)
    z1 = z0 + pod_h + GAP
    add_box(p["YMY_Marble"], cx, cy, z1, sx, sy, h1)
    for sgn in (-1.0, 1.0):
        # 3-bay windows (central + left/right)
        add_box(p["YMY_Window"], cx, cy + sgn * (sy * 0.5 + 0.09 + GAP), z1, 3.0, 0.14, h1 * 0.86)
        for sx_s in (-1.0, 1.0):
            add_box(p["YMY_Window"], cx + sx_s * 4.5, cy + sgn * (sy * 0.5 + 0.09 + GAP), z1, 2.8, 0.14, h1 * 0.84)
        # 4 marble pilasters defining the 3 bays
        for px in (-6.8, -2.3, 2.3, 6.8):
            add_box(p["YMY_BaroqueStone"], cx + px, cy + sgn * (sy * 0.5 + 0.18 + GAP), z1, 0.44, 0.32, h1)

    # 4. Belt cornice + 2nd floor (3 bays, recessed)
    zc1 = z1 + h1 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc1, sx + 1.1, sy + 1.2, 0.42)
    z2 = zc1 + 0.42 + GAP
    u_sx, u_sy = sx * 0.92, sy * 0.90
    add_box(p["YMY_Marble"], cx, cy, z2, u_sx, u_sy, h2)
    for sgn in (-1.0, 1.0):
        add_box(p["YMY_Window"], cx, cy + sgn * (u_sy * 0.5 + 0.09 + GAP), z2, 2.8, 0.14, h2 * 0.84)
        for sx_s in (-1.0, 1.0):
            add_box(p["YMY_Window"], cx + sx_s * 4.1, cy + sgn * (u_sy * 0.5 + 0.09 + GAP), z2, 2.6, 0.14, h2 * 0.82)

    # 5. Upper cornice + blue glazed roof + south Baroque pediment
    zc2 = z2 + h2 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc2, u_sx + 0.9, u_sy + 1.0, 0.36)
    zr = zc2 + 0.36 + GAP
    add_box(p["YMY_BlueTile"], cx, cy, zr, u_sx * 0.96, u_sy * 0.96, 0.92)
    add_box(p["YMY_BlueTile"], cx, cy, zr + 0.92 + GAP, u_sx * 0.68, u_sy * 0.64, 0.76)
    ped_y = cy - (u_sy * 0.48 + 0.18 + GAP)
    add_box(p["YMY_Marble"], cx, ped_y, zr, 5.4, 0.30, 1.10)
    add_box(p["YMY_Marble"], cx, ped_y, zr + 1.10 + GAP, 3.2, 0.28, 0.66)
    add_box(p["YMY_Gold"], cx, ped_y, zr + 1.76 + 2.0 * GAP, 1.3, 0.24, 0.44)
    return merge_part_bmeshes(name, p, col)


def build_haiyantang(col, name, cx, cy, z0):
    """海晏堂正楼 (伊兰泰铜版画第10-13幅《海晏堂西面/北面/东面/南面》; 故宫博物院档案):
    坐东朝西(保持原登记点位), 南北面阔十一间二层大殿 + 西向标志性八字形叠落大石阶 +
    西侧大型十二生肖兽首水力喷泉池(中央喷水台 + 南北各6座共12座生肖石台)."""
    p = new_parts()
    # Oriented facing WEST: E-W depth sx=15.0m, N-S frontage sy=34.0m
    sx, sy = 15.0, 34.0
    h1, h2 = 5.6, 4.6
    pod_sx, pod_sy, pod_h = sx + 2.4, sy + 2.4, 1.35

    # 1. Marble podium
    add_box(p["YMY_Marble"], cx, cy, z0, pod_sx, pod_sy, pod_h)

    # 2. Ground floor (11 bays N-S, central 3-bay avant-corps projecting WEST)
    z1 = z0 + pod_h + GAP
    add_box(p["YMY_BaroqueStone"], cx, cy, z1, sx, sy, h1)
    av_w = 10.6
    av_d = 0.70
    wing_l = (sy - av_w) * 0.5 - 1.40
    for xs in (-1.0, 1.0):
        # Central 3-bay avant-corps on West (primary) and East faces
        add_box(p["YMY_Marble"], cx + xs * (sx * 0.5 + av_d * 0.5 + GAP), cy, z1, av_d, av_w, h1)
        add_box(p["YMY_Window"], cx + xs * (sx * 0.5 + av_d + 0.08 + 2.0 * GAP), cy, z1, 0.14, av_w * 0.48, h1 * 0.80)
        # Flanking 4+4 wing bays
        for sy_s in (-1.0, 1.0):
            wy = cy + sy_s * (av_w * 0.5 + wing_l * 0.5 + 0.60)
            wx = cx + xs * (sx * 0.5 + 0.12 + GAP)
            add_box(p["YMY_Marble"], wx, wy, z1, 0.22, wing_l, 1.10)
            add_box(p["YMY_Window"], wx, wy, z1 + 1.10 + GAP, 0.14, wing_l * 0.88, h1 - 1.65)
            # Corner & portal pilasters (strictly clear of avant-corps and wing dado)
            for py_off in (sy_s * (sy * 0.5 - 0.28), sy_s * (av_w * 0.5 + 0.25)):
                add_box(p["YMY_Marble"], cx + xs * (sx * 0.5 + 0.22 + GAP), cy + py_off, z1, 0.36, 0.38, h1)

    # 3. Belt cornice + 2nd floor
    zc1 = z1 + h1 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc1, sx + 1.4, sy + 1.4, 0.48)
    z2 = zc1 + 0.48 + GAP
    u_sx, u_sy = sx * 0.94, sy * 0.96
    add_box(p["YMY_BaroqueStone"], cx, cy, z2, u_sx, u_sy, h2)
    for xs in (-1.0, 1.0):
        add_box(p["YMY_Marble"], cx + xs * (u_sx * 0.5 + 0.26 + GAP), cy, z2, 0.48, av_w * 0.94, h2)
        add_box(p["YMY_Window"], cx + xs * (u_sx * 0.5 + 0.50 + 0.08 + 2.0 * GAP), cy, z2, 0.14, av_w * 0.48, h2 * 0.84)
        for sy_s in (-1.0, 1.0):
            wy = cy + sy_s * (av_w * 0.5 + wing_l * 0.48 + 0.35)
            add_box(p["YMY_Window"], cx + xs * (u_sx * 0.5 + 0.10 + GAP), wy, z2, 0.14, wing_l * 0.84, h2 * 0.82)

    # 4. Upper cornice + blue glazed mansard roof + WEST-facing grand Baroque pediment
    zc2 = z2 + h2 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc2, u_sx + 1.0, u_sy + 1.0, 0.40)
    zr = zc2 + 0.40 + GAP
    add_box(p["YMY_BlueTile"], cx, cy, zr, u_sx * 0.96, u_sy * 0.96, 1.05)
    add_box(p["YMY_BlueTile"], cx, cy, zr + 1.05 + GAP, u_sx * 0.70, u_sy * 0.76, 0.85)
    ped_x = cx - (u_sx * 0.48 + 0.20 + GAP)
    add_box(p["YMY_Marble"], ped_x, cy, zr, 0.34, 9.2, 1.30)
    add_box(p["YMY_Marble"], ped_x, cy, zr + 1.30 + GAP, 0.30, 5.8, 0.82)
    add_box(p["YMY_Gold"], ped_x, cy, zr + 2.12 + 2.0 * GAP, 0.26, 2.2, 0.56)

    # 5. West-facing splayed cascading double grand stairs (西立面八字形叠落大石阶, 铜版画第10幅)
    # Upper terrace projecting west from 2nd-floor portal, then two splayed flights fanning N/S and descending west
    west_face = cx - pod_sx * 0.5
    add_box(p["YMY_Marble"], west_face - 1.50 - GAP, cy, z0, 3.0, 6.2, pod_h + h1 * 0.62)
    for sy_s in (-1.0, 1.0):
        # 4 cascading splayed stair landings descending from upper terrace toward west pool flanks (axis-aligned stepped diag -> 0 overlap)
        cascades = [
            (-4.35, sy_s * 4.55, 2.6, 2.6, pod_h + h1 * 0.44),
            (-7.05, sy_s * 7.25, 2.6, 2.6, pod_h + h1 * 0.26),
            (-9.75, sy_s * 9.85, 2.6, 2.5, pod_h + h1 * 0.10),
            (-12.45, sy_s * 10.20, 2.5, 2.4, pod_h * 0.55),
        ]
        for dx, dy, sw, sd, sh in cascades:
            add_box(p["YMY_Marble"], west_face + dx, cy + dy, z0, sw, sd, sh)

    # 6. West 12-Zodiac Water-Clock Fountain Pool (十二生肖兽首水力喷泉池, 铜版画第10幅 & 故宫博物院档案)
    # Pool centered west of the splayed stairs, strictly clear of stair wings (pool Y in +-6.6, stairs at +-7.25..11.4)
    pool_cx = west_face - 14.2
    pool_sx, pool_sy = 11.2, 13.0
    add_box(p["YMY_Marble"], pool_cx, cy, z0, pool_sx, pool_sy, 0.55)
    add_box(p["YMY_BlueTile"], pool_cx, cy, z0 + 0.55 + GAP, pool_sx - 1.4, pool_sy - 1.4, 0.18)
    # Central stepped shell-fountain pedestal (池正中喷水台)
    z_pool = z0 + 0.73 + 2.0 * GAP
    add_box(p["YMY_Marble"], pool_cx, cy, z_pool, 3.2, 3.6, 1.10)
    add_box(p["YMY_Gold"], pool_cx, cy, z_pool + 1.10 + GAP, 1.4, 1.4, 0.90)
    # 12 Zodiac stone pedestals: 6 on South side (子寅辰午申戌), 6 on North side (丑卯巳未酉亥)
    for sy_s in (-1.0, 1.0):
        py_z = cy + sy_s * (pool_sy * 0.5 - 0.85)
        for k in range(6):
            px_z = pool_cx - 3.75 + k * 1.50
            add_box(p["YMY_Marble"], px_z, py_z, z_pool, 0.72, 0.72, 1.05)

    return merge_part_bmeshes(name, p, col)


def build_xushuilou(col, name, cx, cy, z0):
    """海晏堂东侧工字蓄水楼 (伊兰泰铜版画第12幅《海晏堂东面》; 2016蓄水楼遗址考古):
    二层工字形蓄水池楼(南北水车房翼 + 中央顶层'锡海'蓄水池包边池壁), 独立于通用宫殿模板."""
    p = new_parts()
    # H/工-shaped plan: central reservoir block (12x16m) + West & East pump-house wings (5.5x20m)
    pod_h = 1.10
    h1, h2 = 4.8, 3.8
    # Central block
    add_box(p["YMY_Marble"], cx, cy, z0, 12.0, 14.0, pod_h)
    z1 = z0 + pod_h + GAP
    add_box(p["YMY_BaroqueStone"], cx, cy, z1, 11.0, 12.8, h1)
    zc1 = z1 + h1 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc1, 11.6, 13.4, 0.42)
    z2 = zc1 + 0.42 + GAP
    add_box(p["YMY_BaroqueStone"], cx, cy, z2, 10.6, 12.4, h2)
    # Upper "锡海" water-tank parapet walls & basin on roof of central block
    zt = z2 + h2 + GAP
    add_box(p["YMY_Marble"], cx, cy, zt, 10.8, 12.6, 0.40)
    add_box(p["YMY_BlueTile"], cx, cy, zt + 0.40 + GAP, 9.2, 11.0, 0.28)
    # West & East projecting H-plan waterwheel pump-house wings (strict GAP from central block)
    for xs in (-1.0, 1.0):
        wx = cx + xs * (6.0 + 2.8 + GAP)
        add_box(p["YMY_Marble"], wx, cy, z0, 5.6, 19.6, pod_h)
        add_box(p["YMY_BaroqueStone"], wx, cy, z1, 5.0, 18.4, zt - z1 - GAP)
        add_box(p["YMY_GreenTile"], wx, cy, zt, 5.6, 19.0, 1.15)
        add_box(p["YMY_GreenTile"], wx, cy, zt + 1.15 + GAP, 3.6, 16.4, 0.85)
    return merge_part_bmeshes(name, p, col)


def build_yuanyingguan(col, name, cx, cy, z0):
    """远瀛观 (乾隆四十八年/1783年添建, 保留并100%可见; 伊兰泰铜版画第14幅《远瀛观正面》;
    2016北京市文物研究所远瀛观遗址考古, 《中国文物报》2017.5.5):
    高台单层五开间大殿(倒凹字形平面), 2.4m高汉白玉须弥高台, 高耸巴洛克雕花山花, 南出双石阶对大水法."""
    p = new_parts()
    # High marble platform (高台单层, 2.4m)
    sx, sy = 26.0, 13.6
    pod_sx, pod_sy, pod_h = sx + 3.6, sy + 6.4, 2.40
    h1 = 6.8  # tall single-story grand hall (单层大殿, 非二层楼)
    tf = Matrix.Translation((cx, cy, 0.0))

    # 1. Stepped high marble platform
    add_box(p["YMY_Marble"], cx, cy, z0, pod_sx, pod_sy, pod_h * 0.52)
    add_box(p["YMY_Marble"], cx, cy, z0 + pod_h * 0.52 + GAP, pod_sx - 1.0, pod_sy - 1.0, pod_h * 0.48 - GAP)

    # 2. South double ceremonial staircases facing 大水法 (南出双石阶, 严格0.5mm步级缝)
    for sx_s in (-1.0, 1.0):
        _add_step_flight(p, "YMY_Marble", tf, sx_s * 6.2, -(pod_sy * 0.5 + GAP), z0,
                         step_w=5.2, step_d=1.55, total_h=pod_h * 0.94, n_steps=4, dir_y=-1.0)

    # 3. Single-story 5-bay inverted-U hall core (倒凹字形单层五开间大殿)
    z1 = z0 + pod_h + GAP
    add_box(p["YMY_BaroqueStone"], cx, cy, z1, sx, sy, h1)
    # Inverted-U rear/side projecting wings on East & West ends (向南微出, 形成倒凹形轮廓)
    for sx_s in (-1.0, 1.0):
        add_box(p["YMY_BaroqueStone"], cx + sx_s * (sx * 0.5 - 2.6), cy - (sy * 0.5 + 0.90 + GAP), z1, 5.2, 1.80, h1)

    # 4. Five-bay sculpted marble columns & tall arched windows on South (and North) facade
    bay_xs = (-10.0, -5.0, 0.0, 5.0, 10.0)
    col_xs = (-12.4, -7.5, -2.5, 2.5, 7.5, 12.4)
    for sgn in (-1.0, 1.0):
        wy = cy + sgn * (sy * 0.5 + 0.14 + GAP)
        for bx in bay_xs:
            # Skip south outer bays where inverted-U wings project; place windows on wing front instead
            if sgn < 0 and abs(bx) > 7.5:
                add_box(p["YMY_Window"], cx + bx, cy - (sy * 0.5 + 1.80 + 0.12 + 2.0 * GAP), z1, 3.2, 0.16, h1 - 0.60)
            else:
                add_box(p["YMY_Window"], cx + bx, wy, z1, 3.4, 0.16, h1 - 0.60)
        for px in col_xs:
            if sgn < 0 and abs(px) > 7.4:
                add_cylinder(p["YMY_Marble"], cx + px, cy - (sy * 0.5 + 1.80 + 0.45 + 2.0 * GAP), z1, 0.36, h1, segs=12)
            else:
                add_cylinder(p["YMY_Marble"], cx + px, cy + sgn * (sy * 0.5 + 0.45 + GAP), z1, 0.36, h1, segs=12)

    # 5. Grand cornice + towering Baroque pediment + blue glazed roof (高耸巴洛克山花 + 琉璃瓦顶)
    zc = z1 + h1 + GAP
    add_box(p["YMY_Marble"], cx, cy, zc, sx + 1.4, sy + 1.8, 0.55)
    zr = zc + 0.55 + GAP
    add_box(p["YMY_BlueTile"], cx, cy, zr, sx * 0.96, sy * 0.94, 1.25)
    add_box(p["YMY_BlueTile"], cx, cy, zr + 1.25 + GAP, sx * 0.72, sy * 0.64, 1.05)
    # Towering south Baroque sculpted pediment (铜版画第14幅核心视觉特征)
    ped_y = cy - (sy * 0.5 + 0.25 + GAP)
    add_box(p["YMY_Marble"], cx, ped_y, zr, 12.6, 0.42, 1.85)
    add_box(p["YMY_Marble"], cx, ped_y, zr + 1.85 + GAP, 8.2, 0.38, 1.35)
    add_box(p["YMY_Marble"], cx, ped_y, zr + 3.20 + 2.0 * GAP, 4.2, 0.34, 0.95)
    add_box(p["YMY_Gold"], cx, ped_y, zr + 4.15 + 3.0 * GAP, 1.6, 0.28, 0.70)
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
    # 1. 西洋楼 (Y14: 废除单一通用build_baroque_palace模板, 8栋主楼逐栋按伊兰泰二十景铜版画与遗址考古重建)
    # =========================================================================
    xq_x, xq_y = lm_xy(osm, "谐奇趣", (445.42, 723.77))
    build_xieqiqu_main(col_xyl, "YMY_西洋楼_谐奇趣", xq_x, xq_y, LAND_Z)
    build_xieqiqu_wing(col_xyl, "YMY_西洋楼_谐奇趣东翼楼", xq_x + 24.5, xq_y - 8.0, LAND_Z)
    build_xieqiqu_wing(col_xyl, "YMY_西洋楼_谐奇趣西翼楼", xq_x - 24.5, xq_y - 8.0, LAND_Z)

    # 黄花阵 (万花阵 59x89m 历史矩形外墙 + 内部四环【简化示意】迷宫 + 中心高台圆基八方西式琉璃顶亭, 铜版画第4-5幅 + 1873年奥尔末玻璃干版 + 1877年查尔德照片)
    hh_x, hh_y = lm_xy(osm, "花园门", (482.2, 728.6))
    build_huanghuazhen_maze(col_xyl, "YMY_西洋楼_黄花阵外墙", hh_x + 28.0, hh_y + 28.0, LAND_Z, 59.0, 89.0)
    build_pavilion_obj(col_xyl, "YMY_西洋楼_黄花阵中心亭", hh_x + 28.0, hh_y + 28.0, LAND_Z, radius=4.2, eave_h=3.6, roof_h=2.5, platform_h=1.15, sides=8, tile_mat="YMY_YellowTile", railing=True)

    # 养雀笼 (单层三间东西向穿堂拱门鸟笼, 铜版画第6-7幅) + 方外观 (二层三间配弧形双跑楼梯, 铜版画第8幅)
    fw_x, fw_y = lm_xy(osm, "方外观", (562.34, 756.84))
    build_yangquelong(col_xyl, "YMY_西洋楼_养雀笼", fw_x - 12.0, fw_y - 26.0, LAND_Z)
    build_fangwaiguan(col_xyl, "YMY_西洋楼_方外观", fw_x, fw_y, LAND_Z)

    # 海晏堂 (坐东朝西, 八字形叠落大石阶 + 十二生肖水力喷泉池, 铜版画第10-13幅) + 蓄水楼 (工字形二层锡海蓄水楼)
    hy_x, hy_y = lm_xy(osm, "海晏堂", (663.53, 749.57))
    xs_x, xs_y = lm_xy(osm, "蓄水楼", (713.45, 756.75))
    build_haiyantang(col_xyl, "YMY_西洋楼_海晏堂", hy_x, hy_y, LAND_Z)
    build_xushuilou(col_xyl, "YMY_西洋楼_蓄水楼", xs_x, xs_y, LAND_Z)

    # 远瀛观 (1783年竣工, 按大爷爷决定保留并可见; 高台单层五开间倒凹字大殿, 铜版画第14幅 + 2016考古)
    yyg_x, yyg_y = lm_xy(osm, "远瀛观", (804.88, 811.81))
    build_yuanyingguan(col_post1780, "YMY_1783_西洋楼_远瀛观", yyg_x, yyg_y, LAND_Z)

    # 大水法 + 观水法
    dsf_x, dsf_y = lm_xy(osm, "大水法", (809.63, 781.05))
    gsf_x, gsf_y = lm_xy(osm, "观水法", (813.35, 750.01))
    # 大水法 (Y18 Stage B, 伊兰泰铜版画第15幅《大水法正面》: 汉白玉喷水池台基与围栏 + 三间巴洛克凯旋门石龛立面 + 冠顶山花 + 左右十三层收分方形喷水塔 + 狮子林喷水池座)
    p = new_parts()
    add_box(p["YMY_Marble"], dsf_x, dsf_y, LAND_Z, 22.0, 10.0, 1.1)
    z_d = LAND_Z + 1.1004
    # 三间凯旋门石龛主体
    add_box(p["YMY_BaroqueStone"], dsf_x, dsf_y + 3.0, z_d, 7.2, 2.2, 7.6)
    add_box(p["YMY_BaroqueStone"], dsf_x - 6.2, dsf_y + 2.8, z_d, 4.4, 1.8, 5.8)
    add_box(p["YMY_BaroqueStone"], dsf_x + 6.2, dsf_y + 2.8, z_d, 4.4, 1.8, 5.8)
    # 凯旋门雕花壁柱(明间较粗、次间较细, 避免4根同尺寸)
    for ox, pw in ((-3.2, 0.52), (-1.5, 0.44), (1.5, 0.44), (3.2, 0.52)):
        add_box(p["YMY_Marble"], dsf_x + ox, dsf_y + 1.72, z_d, pw, 0.34, 7.6)
    # 中央巴洛克檐口、山花与冠顶
    add_box(p["YMY_Marble"], dsf_x, dsf_y + 3.0, z_d + 7.6004, 8.0, 2.6, 0.55)
    add_box(p["YMY_Marble"], dsf_x, dsf_y + 3.0, z_d + 8.1508, 5.4, 2.2, 1.25)
    add_box(p["YMY_Marble"], dsf_x, dsf_y + 3.0, z_d + 9.4012, 3.0, 1.6, 0.85)
    add_box(p["YMY_Gold"], dsf_x, dsf_y + 3.0, z_d + 10.2516, 1.1, 1.1, 0.65)
    add_box(p["YMY_Marble"], dsf_x - 6.2, dsf_y + 2.8, z_d + 5.8004, 4.9, 2.1, 0.45)
    add_box(p["YMY_Marble"], dsf_x + 6.2, dsf_y + 2.8, z_d + 5.8004, 4.9, 2.1, 0.45)
    # 中央猎狗逐鹿椭圆/阶梯喷水池座
    add_box(p["YMY_Marble"], dsf_x, dsf_y - 1.5, z_d, 5.6, 3.8, 0.55)
    add_box(p["YMY_Marble"], dsf_x, dsf_y - 1.5, z_d + 0.5504, 3.8, 2.4, 0.45)
    # 东西两座方形阶梯收分喷水塔 (铜版画第15幅左右喷水方塔, 4级收分+顶饰)
    for sx_s in (-1.0, 1.0):
        tx = dsf_x + sx_s * 6.8
        ty = dsf_y - 1.5
        add_box(p["YMY_Marble"], tx, ty, z_d, 2.6, 2.6, 0.90)
        add_box(p["YMY_BaroqueStone"], tx, ty, z_d + 0.9004, 2.0, 2.0, 1.25)
        add_box(p["YMY_Marble"], tx, ty, z_d + 2.1508, 1.45, 1.45, 1.15)
        add_box(p["YMY_BaroqueStone"], tx, ty, z_d + 3.3012, 0.95, 0.95, 0.95)
        add_box(p["YMY_Gold"], tx, ty, z_d + 4.2516, 0.50, 0.50, 0.55)
    # 喷水池南缘及东西侧围池石栏板 (严格非重叠)
    add_box(p["YMY_Marble"], dsf_x, dsf_y - 4.75, z_d, 21.2, 0.45, 0.75)
    add_box(p["YMY_Marble"], dsf_x - 10.75, dsf_y - 0.8, z_d, 0.45, 7.2, 0.75)
    add_box(p["YMY_Marble"], dsf_x + 10.75, dsf_y - 0.8, z_d, 0.45, 7.2, 0.75)
    merge_part_bmeshes("YMY_西洋楼_大水法", p, col_xyl)

    # 观水法 (Y18 Stage B, 伊兰泰铜版画第16幅《观水法正面》: 须弥座御榻台 + 宝座靠背石屏 + 东西巴洛克水盆座 + 五扇巴洛克石屏风)
    p = new_parts()
    add_box(p["YMY_Marble"], gsf_x, gsf_y, LAND_Z, 18.0, 9.0, 1.0)
    z_g = LAND_Z + 1.0004
    # 御榻高台与三级收分宝座靠背石屏 (坐南朝北观水)
    add_box(p["YMY_Marble"], gsf_x, gsf_y + 1.0, z_g, 5.6, 3.8, 0.65)
    add_box(p["YMY_Marble"], gsf_x, gsf_y + 0.4, z_g + 0.6504, 3.4, 1.6, 0.48)
    add_box(p["YMY_BaroqueStone"], gsf_x, gsf_y - 0.25, z_g + 1.1308, 2.8, 0.50, 1.55)
    add_box(p["YMY_Gold"], gsf_x, gsf_y - 0.25, z_g + 2.6812, 1.5, 0.42, 0.55)
    # 东西两侧巴洛克雕花石水盆座 (铜版画第16幅左右石柱/水盆)
    for sx_s in (-1.0, 1.0):
        bx = gsf_x + sx_s * 6.2
        add_box(p["YMY_Marble"], bx, gsf_y + 1.6, z_g, 2.1, 2.1, 0.72)
        add_box(p["YMY_BaroqueStone"], bx, gsf_y + 1.6, z_g + 0.7204, 1.35, 1.35, 1.10)
        add_box(p["YMY_Marble"], bx, gsf_y + 1.6, z_g + 1.8208, 1.85, 1.85, 0.42)
    # 五扇弧列巴洛克石屏风
    add_box(p["YMY_BaroqueStone"], gsf_x, gsf_y - 2.6, z_g, 4.2, 1.6, 5.4)
    add_box(p["YMY_BaroqueStone"], gsf_x - 3.6, gsf_y - 2.3, z_g, 2.6, 1.3, 4.5)
    add_box(p["YMY_BaroqueStone"], gsf_x + 3.6, gsf_y - 2.3, z_g, 2.6, 1.3, 4.5)
    add_box(p["YMY_BaroqueStone"], gsf_x - 6.4, gsf_y - 1.9, z_g, 2.4, 1.1, 3.6)
    add_box(p["YMY_BaroqueStone"], gsf_x + 6.4, gsf_y - 1.9, z_g, 2.4, 1.1, 3.6)
    add_box(p["YMY_Marble"], gsf_x, gsf_y - 2.6, z_g + 5.4004, 4.6, 1.9, 0.50)
    add_box(p["YMY_Marble"], gsf_x - 3.6, gsf_y - 2.3, z_g + 4.5004, 2.9, 1.5, 0.40)
    add_box(p["YMY_Marble"], gsf_x + 3.6, gsf_y - 2.3, z_g + 4.5004, 2.9, 1.5, 0.40)
    add_box(p["YMY_Marble"], gsf_x - 6.4, gsf_y - 1.9, z_g + 3.6004, 2.7, 1.3, 0.35)
    add_box(p["YMY_Marble"], gsf_x + 6.4, gsf_y - 1.9, z_g + 3.6004, 2.7, 1.3, 0.35)
    merge_part_bmeshes("YMY_西洋楼_观水法", p, col_xyl)

    # 线法山顶西洋八角亭 + 湖东线法画
    xfs_x, xfs_y = lm_xy(osm, "线法山", (946.68, 780.92))
    build_pavilion_obj(col_xyl, "YMY_西洋楼_线法山顶西洋八角亭", xfs_x, xfs_y, LAND_Z + 7.18, radius=4.8, eave_h=4.0, roof_h=2.8, platform_h=0.6, sides=8, tile_mat="YMY_BlueTile", double_eave=True, xumi=True, railing=True)
    xfh_x, xfh_y = lm_xy(osm, "线法画", (1020.7, 788.5))
    # 湖东线法画 (Y18 Stage B, 伊兰泰铜版画第20幅《湖东线法画》: 五段高低错落欧洲市镇透视画壁 + 分段压顶与壁柱)
    p = new_parts()
    add_box(p["YMY_Marble"], xfh_x, xfh_y, LAND_Z, 2.6, 24.4, 0.8)
    z_x = LAND_Z + 0.8004
    # 五段错落画壁: (偏移Y, 段长, 段高, 压顶高) — 严格留0.15m垂直缝避免相邻段自交
    seg_specs = [
        (0.0, 5.2, 7.8, 0.60),
        (-5.1, 4.6, 6.4, 0.50),
        (5.1, 4.6, 6.4, 0.50),
        (-9.6, 4.0, 5.0, 0.42),
        (9.6, 4.0, 5.0, 0.42),
    ]
    for oy, slen, sh, ch in seg_specs:
        add_box(p["YMY_BaroqueStone"], xfh_x, xfh_y + oy, z_x, 1.4, slen, sh)
        add_box(p["YMY_Marble"], xfh_x - 0.88, xfh_y + oy, z_x, 0.34, 0.58, sh)
        add_box(p["YMY_Marble"], xfh_x, xfh_y + oy, z_x + sh + GAP, 1.85, slen + 0.25, ch)
    add_box(p["YMY_Gold"], xfh_x, xfh_y, z_x + 7.8 + 0.60 + 2.0 * GAP, 0.9, 2.2, 0.70)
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
    # Y22 Stage A 出处标注: 本文件各 front_terrace 月台/平台的具体尺寸均无考古或样式雷实测出处，统一标【示意尺寸】（月台构件本身是否有史料记载另见各批依据文档）。
    build_chinese_hall(col_cc, "YMY_含经堂_正殿", hj_x, hj_y - 22.0, LAND_Z, 38.0, 17.0, 5.6, 4.2, 1.3, "xieshan", "YMY_YellowTile", double_eave=True, bays=7, front_terrace=(32.0, 9.0), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=6)
    build_chinese_hall(col_cc, "YMY_含经堂_淳化轩", hj_x, hj_y + 48.0, LAND_Z, 32.0, 14.0, 5.0, 3.6, 1.1, "xieshan", "YMY_GreyTile", bays=7, true_xieshan=True, verandah="front_back", stairs="front_back")
    build_chinese_hall(col_cc, "YMY_含经堂_蕴真斋", hj_x, hj_y + 94.0, LAND_Z, 26.0, 12.0, 4.6, 3.4, 0.95, "xieshan", "YMY_GreyTile", double_eave=True, bays=5, stairs=False, dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_cc, "YMY_含经堂_西配殿", hj_x - 38.0, hj_y - 22.0, LAND_Z, 26.0, 9.5, 4.2, 2.8, 0.8, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)
    build_chinese_hall(col_cc, "YMY_含经堂_东配殿", hj_x + 38.0, hj_y - 22.0, LAND_Z, 26.0, 9.5, 4.2, 2.8, 0.8, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=5, stairs=False)

    # =========================================================================
    # 3. 海岳开襟 (圆形石岛台 + 独立重檐主阁)
    # =========================================================================
    hyk_x, hyk_y = lm_xy(osm, "海岳开襟", (609.86, 434.77))
    p = new_parts()
    add_cylinder(p["YMY_Marble"], hyk_x, hyk_y, LAKEBED_Z, 26.0, 1.85, segs=32)
    merge_part_bmeshes("YMY_海岳开襟_圆形石岛台", p, col_cc)
    build_chinese_hall(col_cc, "YMY_海岳开襟_主阁", hyk_x, hyk_y, LAKEBED_Z + 1.8504, 18.0, 18.0, 5.2, 4.2, 0.6, "cuanjian", "YMY_YellowTile", double_eave=True, bays=5, stairs=False, dashi_doukou=0.08, dashi_cai=6)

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
    # - 宫门位于西墙最西部、坐东朝西(考古实测6.7x5.25m)；明漪楼二层七间(考古仅载上下两层、面阔七间，18.2x8.6m为【示意尺寸】)；新赏室10.7x6.55m, 8对象)
    rx, ry = 1223.0, 77.8
    build_chinese_hall(col_cc, "YMY_如园_敦素堂", rx - 19.5, ry + 7.0, LAND_Z, 24.2, 12.6, 4.95, 3.45, 1.08, "xieshan", "YMY_GreyTile", bays=5, front_terrace=(15.4, 4.6), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", col_r=0.22)
    build_chinese_hall(col_cc, "YMY_如园_深宁堂", rx + 13.0, ry + 8.5, LAND_Z, 19.4, 16.6, 4.45, 3.05, 1.10, "xieshan", "YMY_GreyTile", bays=5, front_terrace=(12.2, 3.8), true_xieshan=True, verandah="front", col_r=0.20)
    build_chinese_hall(col_cc, "YMY_如园_如园宫门", rx - 33.5, ry - 11.5, LAND_Z, 6.7, 5.25, 3.65, 2.35, 0.76, "yingshan", "YMY_GreyTile", rot_z=math.pi * 0.5, bays=3, stairs="front_back", col_r=0.18)
    build_chinese_hall(col_cc, "YMY_如园_明漪楼", rx + 11.5, ry - 26.5, LAND_Z, 18.2, 8.6, 4.35, 3.05, 0.86, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=7, stairs=False, col_r=0.20)
    build_chinese_hall(col_cc, "YMY_如园_新赏室", rx - 15.0, ry - 16.0, LAND_Z, 10.7, 6.55, 3.55, 2.25, 0.68, "juanpeng", "YMY_GreyTile", bays=3, stairs=False, col_r=0.16)
    build_chinese_hall(col_cc, "YMY_如园_东院书轩", rx + 26.0, ry - 13.0, LAND_Z, 10.4, 6.2, 3.45, 2.15, 0.66, "juanpeng", "YMY_GreenTile", rot_z=math.pi * 0.5, bays=3, stairs=False, verandah="front", col_r=0.16)
    build_corridor_obj(col_cc, "YMY_如园_西院曲廊", (rx - 25.5, ry - 22.0), (rx - 25.5, ry - 7.10), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)
    p_ru = new_parts()
    add_box(p_ru["YMY_Marble"], rx - 2.2, ry + 6.5, LAND_Z, 3.4, 8.4, 0.65)
    add_box(p_ru["YMY_BaroqueStone"], rx - 2.2, ry + 4.8, LAND_Z + 0.6504, 2.4, 3.4, 2.8)
    add_box(p_ru["YMY_BaroqueStone"], rx - 2.2, ry + 8.6, LAND_Z + 0.6504, 2.2, 2.4, 3.6)
    merge_part_bmeshes("YMY_如园_叠山石景", p_ru, col_cc)

    # 5.2 玉玲珑馆 (1754, 仿江南名石园 + 遗址考古: 正殿/映翠楼南厅/凝辉堂东殿/烟霞阁西斋/翠微亭/赏石台/西游廊, 7对象)
    yx, yy = 1069.5, 309.2
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_正殿", yx, yy + 14.5, LAND_Z, 24.8, 11.8, 4.8, 3.5, 0.98, "xieshan", "YMY_GreyTile", double_eave=True, bays=5, front_terrace=(15.0, 5.0), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=3)
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_映翠楼南厅", yx, yy - 21.0, LAND_Z, 15.2, 7.8, 4.0, 2.6, 0.78, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=3)
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_凝辉堂东殿", yx + 21.5, yy - 3.5, LAND_Z, 18.4, 7.8, 3.9, 2.5, 0.75, "juanpeng", "YMY_GreyTile", rot_z=math.pi / 2, bays=5, stairs=False, verandah="front")
    build_chinese_hall(col_cc, "YMY_玉玲珑馆_烟霞阁西斋", yx - 21.5, yy - 3.5, LAND_Z, 14.6, 7.4, 3.7, 2.4, 0.72, "juanpeng", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_pavilion_obj(col_cc, "YMY_玉玲珑馆_翠微亭", yx + 20.5, yy - 21.5, LAND_Z, radius=3.8, eave_h=3.6, roof_h=2.7, sides=8, tile_mat="YMY_GreenTile", xumi=True, railing=True)
    p = new_parts()
    add_box(p["YMY_Marble"], yx, yy - 6.0, LAND_Z, 6.2, 4.6, 0.65)
    add_box(p["YMY_Marble"], yx, yy - 6.0, LAND_Z + 0.6504, 4.2, 3.0, 0.55)
    add_box(p["YMY_BaroqueStone"], yx, yy - 6.0, LAND_Z + 1.2008, 2.2, 1.5, 3.4)
    merge_part_bmeshes("YMY_玉玲珑馆_赏石台", p, col_cc)
    build_corridor_obj(col_cc, "YMY_玉玲珑馆_西游廊", (yx - 21.5, yy + 4.46), (yx - 21.5, yy + 16.0), LAND_Z, width=2.4, h=2.95, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 5.3 思永斋 (1747, 样式雷《思永斋地盘图》二进寝宫书斋: 宫门/正殿/后照楼/东西配殿/镜水亭/东游廊, 7对象)
    sx, sy = 630.5, 222.9
    build_chinese_hall(col_cc, "YMY_思永斋_宫门", sx, sy - 27.0, LAND_Z, 14.4, 7.4, 4.0, 2.6, 0.85, "xieshan", "YMY_GreyTile", bays=3, true_xieshan=True, stairs="front_back")
    build_chinese_hall(col_cc, "YMY_思永斋_正殿", sx, sy - 2.0, LAND_Z, 25.4, 12.2, 4.9, 3.6, 1.02, "xieshan", "YMY_GreyTile", double_eave=True, bays=5, front_terrace=(16.0, 4.8), xumi=True, true_xieshan=True, verandah="front_back", stairs="triple", dashi_doukou=0.08, dashi_cai=3)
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
    build_corridor_obj(col_cc, "YMY_泽兰堂_西游廊", (zx - 19.0, zy + 4.46), (zx - 19.0, zy + 14.5), LAND_Z, width=2.1, h=2.8, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

    # 5.5 茜园 (乾隆御题《茜园八景》奇石池馆: 朗润堂正殿/清音榭/朗吟阁/西配轩/八角亭/东游廊, 6对象)
    qx, qy = 619.0, 30.7
    build_chinese_hall(col_cc, "YMY_茜园_朗润堂正殿", qx, qy + 4.5, LAND_Z, 20.8, 10.4, 4.4, 3.0, 0.86, "xieshan", "YMY_GreyTile", bays=5, xumi=True, true_xieshan=True, verandah="front_back")
    build_chinese_hall(col_cc, "YMY_茜园_清音榭", qx - 10.5, qy - 18.5, LAND_Z, 12.4, 6.8, 3.5, 2.2, 0.68, "juanpeng", "YMY_GreenTile", bays=3, stairs=False, verandah="front")
    build_chinese_hall(col_cc, "YMY_茜园_朗吟阁", qx + 17.5, qy - 10.5, LAND_Z, 13.4, 8.4, 4.1, 2.8, 0.78, "xieshan", "YMY_GreyTile", two_story=True, true_xieshan=True, bays=3, stairs=False)
    build_chinese_hall(col_cc, "YMY_茜园_西配轩", qx - 19.5, qy - 3.5, LAND_Z, 11.8, 6.6, 3.5, 2.2, 0.66, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3, stairs=False)
    build_pavilion_obj(col_cc, "YMY_茜园_茜园八角亭", qx + 12.5, qy - 24.5, LAND_Z, radius=3.6, eave_h=3.5, roof_h=2.6, sides=8, tile_mat="YMY_GreenTile", railing=True)
    build_corridor_obj(col_cc, "YMY_茜园_东游廊", (qx + 17.5, qy - 5.42), (qx + 17.5, qy + 6.5), LAND_Z, width=2.2, h=2.85, tile_mat="YMY_GreyTile", roof_type="juanpeng", bench=True)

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
