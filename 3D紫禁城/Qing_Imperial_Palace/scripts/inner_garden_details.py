"""Batch 21: Rear palaces (Jiaotaidian 25 seals/clock/clepsydra, Kunninggong Suolun pole & ridge), Ningshougong (Nine-Dragon Screen tile joints, Huangjimen splay walls & bronze lions), and Three Gardens tiered finial height hierarchy."""

from math import cos, pi, radians, sin

from geometry import Mesh, material
from mathutils import Matrix

COL_NAME = "C3_后宫宁寿三园细部"
MARBLE = "WhiteMarble"
RED = "PalaceRedWall"
WOOD = "V10_DoorCrimson"
GOLD = "GoldGilding"
BRONZE = "Gate_Bronze"
TILE = "YellowGlazedTile"
RIDGE = "YellowGlazedRidge"
GREEN = "CaihuaPaint"
ASHLAR = "Gate_Ashlar"


def _ensure_materials():
    material(MARBLE, (0.78, 0.76, 0.72), 0.52)
    material(RED, (0.42, 0.085, 0.065), 0.62)
    material(WOOD, (0.30, 0.028, 0.018), 0.43)
    material(GOLD, (0.78, 0.56, 0.14), 0.25, 0.85)
    material(BRONZE, (0.72, 0.425, 0.116), 0.31, 0.79)
    material(TILE, (0.68, 0.46, 0.07), 0.34)
    material(RIDGE, (0.76, 0.54, 0.08), 0.28)
    material(GREEN, (0.08, 0.24, 0.22), 0.48)
    material(ASHLAR, (0.53, 0.49, 0.41), 0.63)


def _build_jiaotai_treasures(col):
    """Jiaotaidian (0, 252, Z=3.062): 25 Imperial Seal Caskets (二十五宝盝), East Grand Chiming Clock (自鸣钟) & West Bronze Clepsydra (铜壶滴漏)."""
    m = Mesh()
    z0 = 3.062
    for side, sx, rows in [("东", 1, (7, 6)), ("西", -1, (6, 6))]:
        for r_idx, cnt in enumerate(rows):
            tx = sx * (3.95 + r_idx * 0.76)
            m.box(WOOD, tx, 249.50, z0, 0.58, 3.80, 0.88)
            m.box(GOLD, tx, 249.50, z0 + 0.88, 0.62, 3.84, 0.06)
            for k in range(cnt):
                py = 247.90 + (3.20 * k / max(1, cnt - 1))
                m.box(WOOD, tx, py, z0 + 0.94, 0.34, 0.34, 0.28)
                m.box(GOLD, tx, py, z0 + 1.22, 0.36, 0.36, 0.09)

    cx, cy = 7.60, 250.20
    m.box(WOOD, cx, cy, z0, 1.35, 1.05, 1.10)
    m.box(WOOD, cx, cy, z0 + 1.10, 1.10, 0.88, 2.35)
    m.box(GOLD, cx, cy - 0.45, z0 + 2.45, 0.68, 0.06, 0.68)
    m.box(WOOD, cx, cy, z0 + 3.45, 0.82, 0.72, 1.05)
    m.box(GOLD, cx, cy, z0 + 4.50, 0.28, 0.28, 0.55)

    wx, wy = -7.60, 250.20
    for tier in range(4):
        tz = z0 + tier * 0.68
        ty = wy + (tier - 1.5) * 0.52
        m.box(WOOD, wx, ty, z0, 1.15, 0.48, tz - z0 + 0.52)
        m.box(BRONZE, wx, ty, tz + 0.52, 0.68 - tier * 0.06, 0.42, 0.52)
    m.box(GOLD, wx, wy - 0.78, z0 + 1.04, 0.06, 0.06, 1.65)

    return m.finish("交泰殿·二十五宝盝与钟漏细部", col)


def _build_kunning_suolun_and_ridge(col):
    """Kunninggong forecourt Manchu Shamanic Suolun sacred pole (索伦杆与汉白玉石座) & Kunninggong ridge trim."""
    m = Mesh()
    px, py, z0 = 14.50, 283.20, 2.60
    m.loft(
        MARBLE,
        [
            [(px + r * cos(a * pi / 4), py + r * sin(a * pi / 4), z) for a in range(8)]
            for z, r in [(z0, 0.78), (z0 + 0.28, 0.74), (z0 + 0.48, 0.58), (z0 + 0.75, 0.64), (z0 + 0.92, 0.48)]
        ],
    )
    m.loft(
        WOOD,
        [
            [(px + r * cos(a * pi / 4), py + r * sin(a * pi / 4), z) for a in range(8)]
            for z, r in [(z0 + 0.92, 0.095), (z0 + 6.00, 0.065)]
        ],
    )
    m.loft(
        MARBLE,
        [
            [(px + r * cos(a * pi / 4), py + r * sin(a * pi / 4), z) for a in range(8)]
            for z, r in [(7.55, 0.14), (7.92, 0.34)]
        ],
    )

    # Seated directly on 坤宁·重檐庑殿与正脊 top Z=21.730 along X in [-11.4, +11.4]
    ky, kz = 296.0, 21.7301
    m.box(RIDGE, 0.0, ky, kz, 21.6, 0.46, 0.28)
    for i in range(-5, 6):
        m.box(GOLD, i * 1.85, ky, kz + 0.28, 0.14, 0.50, 0.12)
    for sx in (-1, 1):
        m.box(GOLD, sx * 10.65, ky, kz + 0.28, 0.24, 0.28, 0.85)

    return m.finish("坤宁宫·索伦杆石座与正脊细部", col)


def _build_ningshou_screen_and_gate_details(col):
    """Ningshougong Nine-Dragon Screen glazed tile grid joints (X=295, Y=117) + Huangjimen splay walls (八字琉璃影壁) & gilded bronze lions."""
    m = Mesh()
    nx = 295.0
    z0 = 0.1201

    for i in range(28):
        tx = nx - 13.8 + i * (27.6 / 27.0)
        m.box(GOLD, tx, 117.785, z0 + 0.85, 0.035, 0.03, 1.70)
    for hz in (z0 + 0.85, z0 + 1.42, z0 + 1.98, z0 + 2.55):
        m.box(GOLD, nx, 117.785, hz, 28.4, 0.035, 0.04)
    for sx in (-1, 1):
        m.box(MARBLE, nx + sx * 14.92, 117.20, z0, 0.42, 0.64, 0.52)

    for sx in (-1, 1):
        ang = radians(-28.0 * sx)
        wx = nx + sx * 17.8
        wy = 128.5
        T = Matrix.Translation((wx, wy, z0)) @ Matrix.Rotation(ang, 4, "Z")
        wm = Mesh()
        wm.box(MARBLE, 0.0, 0.0, 0.0, 7.6, 1.05, 0.65)
        wm.box(RED, 0.0, 0.0, 0.65, 7.2, 0.82, 3.15)
        wm.box(GREEN, 0.0, -0.42, 1.10, 5.8, 0.08, 2.25)
        wm.box(GOLD, 0.0, -0.45, 1.35, 4.6, 0.06, 1.75)
        wm.box(TILE, 0.0, 0.0, 3.80, 7.9, 1.38, 0.68)
        wm.box(RIDGE, 0.0, 0.0, 4.48, 7.5, 0.28, 0.28)
        wm.finish(f"皇极门·{'东' if sx > 0 else '西'}八字琉璃影壁", col, T)

    for sx in (-1, 1):
        lx, ly = nx + sx * 5.40, 128.80
        m.box(MARBLE, lx, ly, z0, 1.65, 2.10, 0.35)
        m.box(MARBLE, lx, ly, z0 + 0.35, 1.35, 1.75, 0.72)
        m.box(MARBLE, lx, ly, z0 + 1.07, 1.62, 2.05, 0.33)
        m.box(BRONZE, lx, ly + 0.15, z0 + 1.40, 0.92, 1.25, 0.85)
        m.box(GOLD, lx, ly - 0.22, z0 + 2.05, 0.86, 0.78, 0.88)
        m.box(GOLD, lx, ly - 0.38, z0 + 2.78, 0.68, 0.68, 0.56)

    return m.finish("宁寿宫·九龙壁框线与皇极门铜狮", col)


def _build_three_gardens_hierarchy(col_cn, col_jf, col_ql):
    """Single exposed finials seated on real roof apices across the Three Gardens (临溪亭 10.60 m < 延春阁 17.50 m < 符望阁 19.40 m) + stone steps."""
    m1 = Mesh()
    cx, cy = -342.0, 41.0
    m1.loft(
        GOLD,
        [
            [(cx + r * cos(a * pi / 4), cy + r * sin(a * pi / 4), z) for a in range(8)]
            for z, r in [(8.8071, 0.05), (9.052, 0.08), (9.060, 0.32), (9.45, 0.38), (9.98, 0.22), (10.60, 0.03)]
        ],
    )
    for sy in (-1, 1):
        for sx in (-1, 1):
            m1.box(MARBLE, cx + sx * 5.60, cy + sy * 5.60, 1.366, 0.48, 0.48, 1.15)
    m1.finish("慈宁宫花园·临溪亭宝顶与桥墩", col_cn)

    m2 = Mesh()
    yx, yy = -296.0, 409.0
    m2.loft(
        GOLD,
        [
            [(yx + r * cos(a * pi / 6), yy + r * sin(a * pi / 6), z) for a in range(12)]
            for z, r in [(16.1201, 0.05), (16.366, 0.08), (16.374, 0.40), (16.68, 0.48), (17.02, 0.30), (17.28, 0.16), (17.50, 0.03)]
        ],
    )
    for s in range(4):
        m2.box(ASHLAR, yx, yy - 9.85 - s * 0.36, 0.1201, 3.40, 0.36, 0.60 - s * 0.14)
    m2.finish("建福宫花园·延春阁宝顶与石磴", col_jf)

    m3 = Mesh()
    fx, fy = 246.0, 417.0
    m3.loft(
        GOLD,
        [
            [(fx + r * cos(a * pi / 6), fy + r * sin(a * pi / 6), z) for a in range(12)]
            for z, r in [(17.9201, 0.05), (18.162, 0.08), (18.170, 0.44), (18.50, 0.54), (18.88, 0.34), (19.16, 0.18), (19.40, 0.03)]
        ],
    )
    for s in range(5):
        m3.box(ASHLAR, fx, fy + 8.35 + s * 0.36, 0.1201, 3.80, 0.36, 0.70 - s * 0.13)
    m3.finish("乾隆花园·符望阁高顶与石磴", col_ql)


def apply(master, group):
    _ensure_materials()
    _build_jiaotai_treasures(group(master, "C3a_交泰殿细部"))
    _build_kunning_suolun_and_ridge(group(master, "C3b_坤宁宫细部"))
    _build_ningshou_screen_and_gate_details(group(master, "C3c_宁寿前区细部"))
    _build_three_gardens_hierarchy(
        group(master, "C3d_慈宁园细部"),
        group(master, "C3e_建福园细部"),
        group(master, "C3f_乾隆园细部"),
    )
