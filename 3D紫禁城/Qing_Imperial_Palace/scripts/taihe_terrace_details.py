"""Batch 20: Taihedian chiwen/ridge joints & hexi gold-collar trim, Three Terraces drainage channels & ritual pedestal details."""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin

import bpy
from geometry import Mesh, material
from mathutils import Matrix
from terrace import NORTH, RISE, SOUTH, profile

COL_NAME = "C2_太和三台细部"
GLAZE = "YellowGlazedRidge"
GOLD = "GoldGilding"
BLUE = "CaihuaPaint"
MARBLE = "WhiteMarble"
ASHLAR = "Gate_Ashlar"
BRONZE = "Gate_Bronze"


def _ensure_materials():
    material(GLAZE, (0.76, 0.54, 0.08), 0.28)
    material(GOLD, (0.78, 0.56, 0.14), 0.25, 0.85)
    material(BLUE, (0.08, 0.24, 0.22), 0.48)
    material(MARBLE, (0.78, 0.76, 0.72), 0.52)
    material(ASHLAR, (0.53, 0.49, 0.41), 0.63)
    material(BRONZE, (0.72, 0.425, 0.116), 0.31, 0.79)


def _build_taihe_ridge_and_chiwen(col):
    """Taihedian main ridge (Y=-75, X∈[-14.54, +14.54], Z≈31.65): chiwen joint ribs, sword hilts (剑把), dorsal crests & central ridge pearl."""
    m = Mesh()
    cy = -75.0
    z_ridge = 31.65

    # 1. Glazed ridge tile joint ribs (脊筒拼缝压条, 19 ribs along main ridge) & gilded dragon medallions
    for i in range(-9, 10):
        rx = i * 1.48
        m.box(GLAZE, rx, cy, z_ridge - 0.10, 0.14, 0.78, 0.62)
        if i % 2 == 0 and i != 0:
            m.box(GOLD, rx, cy - 0.40, z_ridge + 0.12, 0.38, 0.06, 0.28)
            m.box(GOLD, rx, cy + 0.40, z_ridge + 0.12, 0.38, 0.06, 0.28)

    # 2. Central gilded ridge lotus-pearl medallion (正脊中宝珠莲座)
    m.box(GLAZE, 0.0, cy, z_ridge + 0.42, 0.92, 0.86, 0.24)
    m.loft(
        GOLD,
        [
            [(r * cos(a * pi / 6), cy + r * sin(a * pi / 6), z) for a in range(12)]
            for z, r in [(z_ridge + 0.66, 0.28), (z_ridge + 0.92, 0.34), (z_ridge + 1.24, 0.18), (z_ridge + 1.48, 0.04)]
        ],
    )

    # 3. East & West Chiwen (正吻) joint seams, dorsal fin crests (背兽/脊鳍), and iconic sword hilts (剑把)
    for sx in (-1, 1):
        cx = sx * 14.54
        # Chiwen base collar & 4 horizontal glazed assembly joint ribs (正吻分块拼缝压条)
        for k, dz in enumerate((0.25, 0.88, 1.52, 2.15)):
            w_rib = 1.65 - k * 0.16
            m.box(GLAZE, cx + sx * 0.12, cy, z_ridge + dz, w_rib, 0.92 - k * 0.06, 0.11)
        # Sword hilt (剑把) rising vertically on outer back of each chiwen
        hx = cx + sx * 0.72
        m.box(GLAZE, hx, cy, z_ridge + 1.85, 0.26, 0.32, 1.45)
        m.box(GOLD, hx, cy, z_ridge + 2.55, 0.56, 0.38, 0.16)  # hilt guard (剑格)
        m.box(GOLD, hx, cy, z_ridge + 3.25, 0.32, 0.36, 0.22)  # pommel (剑首)
        # Dorsal beast (背兽) perched behind chiwen tail
        m.box(GLAZE, cx - sx * 0.78, cy, z_ridge + 0.65, 0.54, 0.42, 0.68)
        m.box(GOLD, cx - sx * 0.78, cy, z_ridge + 1.28, 0.24, 0.24, 0.22)

    return m.finish("太和殿·正吻拼缝与剑把脊饰", col)


def _build_taihe_hexi_trim(col):
    """Taihedian upper & lower eave Hexi caihua gold collar bands (箍头金带) and corner lotus finials."""
    m = Mesh()
    cy = -75.0
    # Lower eave architrave perimeter (w=30.0, d=16.5, z=17.45) & Upper eave (w=26.6, d=13.2, z=21.75)
    for hw, hd, z_band, nx, ny in [(30.1, 16.6, 17.45, 11, 5), (26.6, 13.2, 21.75, 9, 5)]:
        # South & North bay gold collar bands (箍头套环)
        for sy in (-1, 1):
            py = cy + sy * hd
            for i in range(nx + 1):
                px = -hw + (2.0 * hw) * (i / nx)
                m.box(GOLD, px, py, z_band, 0.18, 0.16, 0.64)
                m.box(BLUE, px, py + sy * 0.04, z_band + 0.12, 0.12, 0.10, 0.40)
        # East & West bay gold collar bands
        for sx in (-1, 1):
            px = sx * hw
            for j in range(ny + 1):
                py = cy - hd + (2.0 * hd) * (j / ny)
                m.box(GOLD, px, py, z_band, 0.16, 0.18, 0.64)
                m.box(BLUE, px + sx * 0.04, py, z_band + 0.12, 0.10, 0.12, 0.40)
        # 4 corner gilded eave corner pendants (角科鎏金垂莲宝珠)
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.box(GOLD, sx * (hw + 0.45), cy + sy * (hd + 0.45), z_band - 0.18, 0.24, 0.24, 0.42)

    return m.finish("太和殿·重檐和玺箍头金带", col)


def _build_terrace_drainage(col):
    """Three Terraces perimeter drainage channels (三层排水明沟), 36 corner catch-basins, and ground-level outfall apron drains."""
    m = Mesh()
    # 1. Perimeter drainage channels on all 3 terrace decks (inset 0.72 m inside balustrade post line)
    for level in range(3):
        z_deck = (level + 1) * RISE
        pts = profile(level, -0.72)
        for p, q in pairwise(pts + pts[:1]):
            # Leave opening at Zhonghedian 3rd-terrace side-stair landings (X≈±16, Y∈[-22.8, -20.2])
            if level == 2 and abs(abs(p[0]) - 16.0) < 1.5 and abs(abs(q[0]) - 16.0) < 1.5:
                y_lo, y_hi = min(p[1], q[1]), max(p[1], q[1])
                if y_lo < -20.2 and y_hi > -22.8:
                    sub_segs = []
                    if y_lo < -22.8:
                        sub_segs.append(((p[0], y_lo), (p[0], -22.8)))
                    if y_hi > -20.2:
                        sub_segs.append(((p[0], -20.2), (p[0], y_hi)))
                    if p[1] > q[1]:
                        sub_segs = [(b, a) for a, b in reversed(sub_segs)]
                else:
                    sub_segs = [(p, q)]
            else:
                sub_segs = [(p, q)]
            for p, q in sub_segs:
                dx, dy = q[0] - p[0], q[1] - p[1]
                seg_len = hypot(dx, dy)
                if seg_len < 1.0:
                    continue
                ang = atan2(dy, dx)
                ca, sa = cos(ang), sin(ang)
                nx, ny = -sa, ca
                # Build twin low granite channel curbs (height 0.045 m above deck, channel width 0.26 m)
                for off in (-0.16, 0.16):
                    p0 = (p[0] + nx * off, p[1] + ny * off)
                    q0 = (q[0] + nx * off, q[1] + ny * off)
                    p1 = (p[0] + nx * (off + 0.06), p[1] + ny * (off + 0.06))
                    q1 = (q[0] + nx * (off + 0.06), q[1] + ny * (off + 0.06))
                    m.loft(
                        ASHLAR,
                        [
                            [(p0[0], p0[1], z_deck), (q0[0], q0[1], z_deck), (q1[0], q1[1], z_deck), (p1[0], p1[1], z_deck)],
                            [(p0[0], p0[1], z_deck + 0.045), (q0[0], q0[1], z_deck + 0.045), (q1[0], q1[1], z_deck + 0.045), (p1[0], p1[1], z_deck + 0.045)],
                        ],
                    )
        # 12 corner stone catch-basins (转角沉沙收水口) per tier -> 36 total
        for px, py in pts:
            m.box(ASHLAR, px, py, z_deck, 0.56, 0.56, 0.055)
            m.box(BRONZE, px, py, z_deck + 0.045, 0.34, 0.34, 0.020)

    # 2. Ground-level apron outfall drain covers (台脚散水暗沟石盖板) at Z=0.0 along Level 0 south/east/west base
    # South apron drain runs (avoiding central stair footprint X∈[-30, +30])
    for sx in (-1, 1):
        m.box(ASHLAR, sx * 36.5, SOUTH - 0.65, 0.0, 11.5, 0.90, 0.06)
        # East & West base outfall channels along X = ±42.45
        m.box(ASHLAR, sx * 42.45, -77.0, 0.0, 0.90, 66.0, 0.06)
        m.box(ASHLAR, sx * 38.45, 42.0, 0.0, 0.90, 56.0, 0.06)

    return m.finish("三台·三层排水明沟与台脚散水", col)


def _build_ritual_pedestal_details(col):
    """Carved marble base collars for Sundial, Grain Measure, Bronze Tortoises/Cranes & winter fire-pit stone bases for Bronze Vats."""
    m = Mesh()
    # 1. Sundial (日晷·东) & Grain Measure (嘉量·西) upper-terrace marble corner guards (Z=8.0)
    for sx in (-1, 1):
        cx, cy = sx * 14.15, -95.42
        m.box(MARBLE, cx, cy, 8.0, 2.72, 2.72, 0.14)
        for dx in (-1.24, 1.24):
            for dy in (-1.24, 1.24):
                m.box(MARBLE, cx + dx, cy + dy, 8.0, 0.28, 0.28, 0.42)

    # 2. Bronze Tortoise & Crane plinth stone base pads (Z=8.0)
    for sx in (-1, 1):
        m.box(MARBLE, sx * 4.05, -96.62, 8.0, 2.15, 2.15, 0.12)
        m.box(MARBLE, sx * 7.04, -94.24, 8.0, 1.95, 1.95, 0.12)

    # 3. Four ground-level Bronze Fire Vats (铜缸) at Z=0.0: octagonal granite fire-pit base & bronze door hatch
    for sx in (-1, 1):
        for vx in (19.81, 32.10):
            cx, cy = sx * vx, -115.47
            m.loft(
                ASHLAR,
                [
                    [(cx + r * cos(a * pi / 4), cy + r * sin(a * pi / 4), z) for a in range(8)]
                    for z, r in [(0.0, 1.18), (0.34, 1.12)]
                ],
            )
            # Winter charcoal-heating hatch door on south side of stone pedestal
            m.box(BRONZE, cx, cy - 1.12, 0.04, 0.36, 0.08, 0.26)

    return m.finish("月台·礼器承座与铜缸炭坑石墩", col)




def _build_hidden_drains_to_river(col):
    """Item 4: Connect all 36 Three-Terraces catch-basins via vertical risers & subterranean stone box-culverts (暗沟) to Inner Golden Water River (Y=-379.16, Z=-0.95 m)."""
    m = Mesh()
    # Exact 36 outlets matching logs/三台分层排水25.csv (12 per tier)
    tier_specs = [
        (34.0,  [-110.5, -90.0, -70.0, -45.0, -14.0, 20.0], 3.56),
        (31.36, [-107.0, -88.0, -68.0, -42.0, -14.0, 22.0], 5.76),
        (28.72, [-104,-85,-65,-38,-14,24], 7.96),
    ]
    y_north = 24.0
    y_outfall = -379.16  # north bank of 内金水河水体 at X=±35.0 (Z_water=-0.83, Z_bed=-1.49)
    z_main_n = -0.60
    z_main_s = -0.95

    def z_main(y):
        t = (y_north - y) / (y_north - y_outfall)
        return z_main_n + t * (z_main_s - z_main_n)

    for sx in (-1, 1):
        mx = sx * 35.0
        # 1. All 36 vertical risers + lateral feeder culverts into East/West collector main at X=±35.0
        for x_abs, ys, z_top in tier_specs:
            ox = sx * x_abs
            for oy in ys:
                zm = z_main(oy)
                # Vertical stone riser inside terrace body
                m.box(ASHLAR, ox, oy, zm, 0.36, 0.36, z_top - zm)
                # Horizontal lateral stone feeder to main collector X=±35.0
                lx0, lx1 = min(ox, mx), max(ox, mx)
                m.box(ASHLAR, (lx0 + lx1) / 2.0, oy, zm, (lx1 - lx0) + 0.36, 0.42, 0.42)

        # 2. Continuous subterranean longitudinal box-culvert main (12 sloped segments from Y=+24 to Y=-379.16)
        n_seg = 12
        for k in range(n_seg):
            y0 = y_north - (y_north - y_outfall) * (k / n_seg)
            y1 = y_north - (y_north - y_outfall) * ((k + 1) / n_seg)
            ym = (y0 + y1) / 2.0
            zm = (z_main(y0) + z_main(y1)) / 2.0
            m.box(ASHLAR, mx, ym, zm - 0.25, 0.90, abs(y0 - y1) + 0.15, 0.65)

        # 3. Arched masonry outfall headwall & bronze grate at north bank of 内金水河 (Y=-379.16)
        m.box(MARBLE, mx, y_outfall, -1.25, 1.80, 0.60, 0.85)
        for gx in (-0.30, 0.0, 0.30):
            m.box(BRONZE, mx + gx, y_outfall - 0.32, -1.15, 0.06, 0.06, 0.52)

    return m.finish("三台·暗沟排水主干与金水河出口", col)


def apply(master, group):
    _ensure_materials()
    col_eave = group(master, "C2a_太和殿外檐细部")
    col = group(master, COL_NAME)
    _build_taihe_ridge_and_chiwen(col_eave)
    _build_taihe_hexi_trim(col_eave)
    _build_terrace_drainage(col)
    _build_ritual_pedestal_details(col)
    _build_hidden_drains_to_river(col)
