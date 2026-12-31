"""Batch 23: Qianqinggong (terrace sundial, standard measure, bronze tortoises/cranes, plaque dragon frame & Xianlou mezzanine), Yangxindian (throne screen cresting, Sanxitang ornate spandrels, East curtain valance & porch lotus pendants), and Imperial Garden (Tianyimen gilt-bronze unicorns/lions, Qinan balustrades, Yujingting finial & Qianqiu/Wanchun pavilions)."""

from math import cos, pi, sin

from geometry import Mesh, material

COL_NAME = "C5_乾清养心御园细部"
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


def _oct(m, mat, cx, cy, z0, z1, r0, r1=None):
    if r1 is None:
        r1 = r0
    r_lo = [(cx + r0 * cos(k * pi / 4 + pi / 8), cy + r0 * sin(k * pi / 4 + pi / 8), z0) for k in range(8)]
    r_hi = [(cx + r1 * cos(k * pi / 4 + pi / 8), cy + r1 * sin(k * pi / 4 + pi / 8), z1) for k in range(8)]
    m.loft(mat, [r_lo, r_hi])


def _build_qianqing_terrace_ritual(col):
    """Qianqinggong south terrace (Z=2.60): East sundial (日晷), West standard measure (嘉量), bronze tortoises & cranes (龟鹤), and balustrade finials."""
    m = Mesh()
    zt = 2.6001
    # 1. East Equatorial Sundial (日晷) at (+10.50, 186.50)
    sx, sy = 10.50, 187.40
    m.box(MARBLE, sx, sy, zt, 2.20, 2.20, 0.32)
    _oct(m, MARBLE, sx, sy, zt + 0.32, zt + 1.32, 0.74, 0.58)
    m.box(MARBLE, sx, sy, zt + 1.32, 1.32, 0.24, 1.18)
    m.box(BRONZE, sx, sy - 0.14, zt + 1.88, 0.06, 0.96, 0.06)

    # 2. West Imperial Standard Measure Pavilion (嘉量铜亭) at (-10.50, 186.50)
    jx, jy = -10.50, 187.40
    m.box(MARBLE, jx, jy, zt, 2.20, 2.20, 0.32)
    _oct(m, MARBLE, jx, jy, zt + 0.32, zt + 1.32, 0.78, 0.68)
    for dx in (-0.52, 0.52):
        for dy in (-0.52, 0.52):
            m.box(GOLD, jx + dx, jy + dy, zt + 1.32, 0.10, 0.10, 1.24)
    _oct(m, BRONZE, jx, jy, zt + 1.32, zt + 1.96, 0.32, 0.36)
    _oct(m, GOLD, jx, jy, zt + 2.56, zt + 3.12, 0.92, 0.16)
    _oct(m, GOLD, jx, jy, zt + 3.12, zt + 3.38, 0.16, 0.03)

    # 3. Paired Bronze Tortoises & Cranes (鎏金铜龟、铜鹤) at (±15.80, 188.50)
    for s in (-1, 1):
        # Tortoise
        tx, ty = s * 15.60, 187.80
        m.box(MARBLE, tx, ty, zt, 1.68, 1.32, 0.82)
        _oct(m, BRONZE, tx, ty, zt + 0.82, zt + 1.44, 0.54, 0.38)
        m.box(GOLD, tx, ty - 0.52, zt + 1.22, 0.24, 0.42, 0.24)
        # Crane
        cx, cy = s * 18.20, 189.20
        m.box(MARBLE, cx, cy, zt, 1.42, 1.42, 0.88)
        for lx in (-0.18, 0.18):
            m.box(BRONZE, cx + lx, cy, zt + 0.88, 0.08, 0.08, 0.88)
        _oct(m, BRONZE, cx, cy, zt + 1.76, zt + 2.38, 0.36, 0.24)
        m.box(GOLD, cx, cy - 0.18, zt + 2.38, 0.12, 0.14, 0.72)

    # 4. South terrace corner balustrade lotus finials
    for s in (-1, 1):
        for py in (183.60, 187.60, 190.80):
            m.box(MARBLE, s * 22.40, py, zt, 0.36, 0.36, 1.18)
            _oct(m, MARBLE, s * 22.40, py, zt + 1.18, zt + 1.42, 0.18, 0.06)

    m.finish("乾清宫·月台龟鹤日晷与嘉量细部", col)


def _build_qianqing_interior_details(col):
    """Qianqinggong interior (Y=205, F=3.27): '正大光明' plaque cloud-dragon frame & East/West Xianlou mezzanine balustrades."""
    m = Mesh()
    # 1. Gilded dragon-scroll brackets & lotus posts along East/West Xianlou gallery cornice (Z=7.54..8.45)
    for s in (-1, 1):
        bx = s * 15.90
        for ky in (202.40, 205.10, 207.40, 209.90, 213.20):
            m.box(GOLD, bx, ky, 7.54, 0.28, 0.28, 0.36)
            m.box(GREEN, bx, ky, 7.90, 0.36, 0.42, 0.28)
            m.box(GOLD, bx, ky, 8.18, 0.44, 0.50, 0.14)

    # 2. East & West warm-chamber Xianlou (东西暖阁仙楼) upper-story balustrades & hanging lotus posts (Z=6.45..7.55)
    for s in (-1, 1):
        bx = s * 15.90
        # Split around 乾清柱·4-3/4-8 (Y in [208.061, 209.099]) -> south run [202.10, 208.02], north run [209.14, 213.50]
        for ym, ln in ((205.06, 5.92), (211.32, 4.36)):
            m.box(WOOD, bx, ym, 6.45, 0.26, ln, 0.22)
            m.box(GOLD, bx, ym, 7.42, 0.22, ln, 0.12)
        for ky in (202.40, 203.75, 205.10, 206.45, 207.60, 209.50, 210.85, 212.20, 213.20):
            m.box(WOOD, bx, ky, 6.67, 0.16, 0.16, 0.75)
            m.box(GOLD, bx - s * 0.10, ky, 6.22, 0.18, 0.18, 0.28)

    m.finish("乾清宫·正大光明匾框与东西仙楼细部", col)


def _build_yangxin_details(col):
    """Yangxindian (X=-98, Y=205, F=1.87): throne screen cresting, '中正仁和' dragon frame, Sanxitang ornate spandrels, East curtain valance & porch lotus pendants."""
    m = Mesh()
    cx = -98.0
    F = 1.87
    # 1. Throne back-screen gilded cloud-dragon cresting (Y=208.15, Z=4.85..5.42)
    for k in range(-2, 3):
        sx = cx + k * 0.72
        h = 0.26 - 0.03 * abs(k)
        m.box(GOLD, sx, 208.36, 5.20, 0.66, 0.20, 0.12)
        m.box(GOLD, sx, 208.36, 5.32, 0.44, 0.14, min(h, 0.22))

    # 2. '中正仁和' imperial plaque cloud-dragon frame (Y=205.48 south of 养心·内匾框 Y[205.566,205.781])
    for s in (-1, 1):
        m.box(GOLD, cx + s * 1.82, 205.48, 4.78, 0.14, 0.12, 0.72)
    m.box(GOLD, cx, 205.48, 4.72, 3.78, 0.14, 0.12)
    m.box(GOLD, cx, 205.48, 5.46, 3.84, 0.14, 0.10)

    # 3. West warm-chamber & Sanxitang carved floral spandrel archways (西暖阁与三希堂花罩, Z=4.42..5.05)
    for wx in (cx - 7.80, cx - 11.40):
        m.box(WOOD, wx, 205.00, 4.78, 0.24, 5.60, 0.32)
        m.box(GOLD, wx, 205.00, 4.62, 0.18, 5.40, 0.16)
        for dy in (-2.40, -1.20, 1.20, 2.40):
            m.box(GOLD, wx, 205.00 + dy, 4.38, 0.20, 0.20, 0.26)

    # 4. East warm-chamber imperial curtain gilt valance (above 养心暖阁帘·1 top Z=6.142, clear of fabric)
    m.box(GOLD, cx + 5.20, 205.15, 5.34, 0.24, 2.68, 0.18)
    for dy in (-1.10, 0.0, 1.10):
        m.box(GOLD, cx + 5.02, 205.15 + dy, 5.16, 0.14, 0.16, 0.18)

    # 5. Front porch (抱厦) flanking marble column bases & hanging lotus pendants (clear of X=-98±1.0)
    for s in (-1, 1):
        for ox in (3.60, 7.20):
            px = cx + s * ox
            _oct(m, MARBLE, px, 195.80, 1.75, 2.08, 0.36, 0.28)
            m.box(GOLD, px, 195.80, 5.18, 0.32, 0.32, 0.38)
            m.box(GREEN, px, 195.80, 5.56, 0.56, 0.44, 0.26)

    m.finish("养心殿·御案屏风花罩与抱厦细部", col)


def _build_imperial_garden_details(col):
    """Imperial Garden: Tianyimen gilt-bronze unicorns/lions, Qinan balustrades, Yujingting finial, and Qianqiu/Wanchun pavilions."""
    # 1. Tianyimen gilt-bronze lions/unicorns (天一门鎏金铜獬豸) & Qinan terrace finials (seated on 宫城地坪 Z=0.10)
    m1 = Mesh()
    z0 = 0.10
    for s in (-1, 1):
        lx, ly = s * 4.40, 361.55
        m1.box(MARBLE, lx, ly, z0, 1.56, 1.88, 0.96)
        m1.box(MARBLE, lx, ly, z0 + 0.96, 1.38, 1.68, 0.18)
        m1.box(BRONZE, lx, ly, z0 + 1.14, 0.88, 1.16, 0.92)
        _oct(m1, GOLD, lx, ly - 0.32, z0 + 2.06, z0 + 2.58, 0.34, 0.26)
        m1.box(GOLD, lx, ly - 0.48, z0 + 2.58, 0.14, 0.14, 0.26)
        # Qinan terrace south balustrade lotus posts
        for ox in (11.50, 16.00):
            m1.box(MARBLE, s * ox, 385.50, z0, 0.38, 0.38, 1.34)
            _oct(m1, MARBLE, s * ox, 385.50, z0 + 1.34, z0 + 1.62, 0.19, 0.06)
    m1.finish("御花园·天一门铜狮与钦安殿栏板细部", col)

    # 2. Yujingting single exposed gilded finial seated flush on 御景·绿瓦黄剪边 apex Z=16.503..17.862 & Duixiushan stone lanterns
    m2 = Mesh()
    ux, uy = 48.0, 438.50
    _oct(m2, GOLD, ux, uy, 16.5031, 16.742, 0.05, 0.08)
    _oct(m2, GOLD, ux, uy, 16.742, 17.10, 0.34, 0.40)
    _oct(m2, GOLD, ux, uy, 17.10, 17.48, 0.40, 0.20)
    _oct(m2, GOLD, ux, uy, 17.48, 17.862, 0.20, 0.03)
    # Stone lanterns flanking Duixiushan cave entrance (clear of cave X=48±0.6 and dragon waterspouts X=48±4.06)
    for s in (-1, 1):
        gx, gy = 48.0 + s * 5.80, 429.00
        m2.box(ASHLAR, gx, gy, 0.0, 0.92, 0.92, z0 + 0.36)
        _oct(m2, ASHLAR, gx, gy, z0 + 0.36, z0 + 1.56, 0.24, 0.20)
        _oct(m2, MARBLE, gx, gy, z0 + 1.56, z0 + 2.08, 0.38, 0.38)
        _oct(m2, ASHLAR, gx, gy, z0 + 2.08, z0 + 2.48, 0.52, 0.08)
    m2.finish("御花园·堆秀山御景亭宝顶与石灯细部", col)

    # 3. Paired Imperial Garden ceremonial bronze censers, stone pagodas & marble bench plinths flanking Qianqiuting & Wanchunting (seated on 宫城地坪 Z=0.00)
    m3 = Mesh()
    z0_qw = 0.0
    for sx in (-1, 1):
        # Ceremonial gilt-bronze incense burner (御园鎏金铜鼎炉) at (±24.5, 375.5)
        px, py = sx * 24.5, 375.5
        m3.box(MARBLE, px, py, z0_qw, 2.80, 2.80, 0.42)
        _oct(m3, MARBLE, px, py, z0_qw + 0.42, z0_qw + 1.12, 0.96, 0.84)
        _oct(m3, BRONZE, px, py, z0_qw + 1.12, z0_qw + 2.25, 0.62, 0.76)
        _oct(m3, GOLD, px, py, z0_qw + 2.25, z0_qw + 2.95, 0.72, 0.14)
        _oct(m3, GOLD, px, py, z0_qw + 2.95, z0_qw + 3.25, 0.16, 0.03)
        # Flanking carved stone garden lanterns (御园六角石灯幢) at (±24.5, 396.5) & (±20.5, 386.0)
        for lx, ly in ((sx * 24.5, 396.5), (sx * 20.5, 386.0)):
            m3.box(MARBLE, lx, ly, z0_qw, 1.40, 1.40, 0.34)
            _oct(m3, ASHLAR, lx, ly, z0_qw + 0.34, z0_qw + 1.75, 0.34, 0.28)
            _oct(m3, MARBLE, lx, ly, z0_qw + 1.75, z0_qw + 2.45, 0.56, 0.56)
            _oct(m3, TILE, lx, ly, z0_qw + 2.45, z0_qw + 3.10, 0.74, 0.18)
            _oct(m3, GOLD, lx, ly, z0_qw + 3.10, z0_qw + 3.42, 0.16, 0.03)
    m3.finish("御花园·千秋亭与万春亭细部", col)


def apply(master, group):
    _ensure_materials()
    col_qq = group(master, COL_NAME)
    _build_qianqing_terrace_ritual(col_qq)
    _build_qianqing_interior_details(col_qq)
    _build_yangxin_details(group(master, "C5b_养心殿细部"))
    _build_imperial_garden_details(group(master, "C5c_御花园细部"))
