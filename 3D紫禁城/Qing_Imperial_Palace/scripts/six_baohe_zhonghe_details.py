"""Batch 22: Six Eastern & Western Palaces (well pavilions, wellheads, screen walls & lattice trim), Baohedian (gold column bases/dougong, 7-panel screen cresting & Pilu-hat crowns), and Zhonghedian (inner column bases/dougong, imperial sedan chairs & plaque dragon frame)."""

from math import cos, pi, sin

from geometry import Mesh, material

COL_NAME = "C4_六宫保和中和细部"
MARBLE = "WhiteMarble"
RED = "PalaceRedWall"
WOOD = "V10_DoorCrimson"
GOLD = "GoldGilding"
BRONZE = "Gate_Bronze"
TILE = "YellowGlazedTile"
RIDGE = "YellowGlazedRidge"
GREEN = "CaihuaPaint"
ASHLAR = "Gate_Ashlar"

COURTS = [
    ("景仁", 100.0, 192.0, 28.0, 5, "石", True),
    ("承乾", 100.0, 258.0, 28.0, 5, "木", False),
    ("钟粹", 100.0, 324.0, 28.0, 5, "屏门", True),
    ("延禧", 166.0, 192.0, 28.0, 5, "木", False),
    ("永和", 166.0, 258.0, 28.0, 5, "木", False),
    ("景阳", 166.0, 324.0, 28.0, 3, "木", True),
    ("永寿", -100.0, 270.0, 24.0, 5, "木", True),
    ("翊坤", -100.0, 326.0, 24.0, 5, "屏门", False),
    ("储秀", -100.0, 382.0, 24.0, 5, "木", False),
    ("启祥", -166.0, 270.0, 24.0, 5, "木", False),
    ("长春", -166.0, 326.0, 24.0, 5, "木", False),
    ("咸福", -166.0, 382.0, 24.0, 3, "屏门", True),
]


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


def _oct_prism(m, mat, cx, cy, z0, z1, r0, r1=None):
    if r1 is None:
        r1 = r0
    ring0 = [(cx + r0 * cos(k * pi / 4 + pi / 8), cy + r0 * sin(k * pi / 4 + pi / 8), z0) for k in range(8)]
    ring1 = [(cx + r1 * cos(k * pi / 4 + pi / 8), cy + r1 * sin(k * pi / 4 + pi / 8), z1) for k in range(8)]
    m.loft(mat, [ring0, ring1])


def _build_six_courts_group(col, sign):
    """East (sign=+1) or West (sign=-1) Six Palaces well pavilions, wellheads, screen walls & lattice trim."""
    m = Mesh()
    z0 = 0.1201
    for short, x, y, b, bays_n, form, has_pav in COURTS:
        if x * sign < 0:
            continue
        sy = y - b
        # 1. Well pavilion apron/bases/dougong OR courtyard stone wellhead + bronze vats
        wx, wy = x + 11.59, y + b * 0.404
        if has_pav:
            m.box(MARBLE, wx, wy, z0, 3.24, 3.24, 0.16)
            for sx in (-1, 1):
                for sy_i in (-1, 1):
                    px, py = wx + sx * 1.106, wy + sy_i * 1.106
                    _oct_prism(m, MARBLE, px, py, z0 + 0.16, z0 + 0.34, 0.22, 0.16)
                    m.box(GREEN, px, py, z0 + 2.58, 0.34, 0.34, 0.22)
                    m.box(GOLD, px, py, z0 + 2.80, 0.42, 0.42, 0.08)
        else:
            m.box(MARBLE, wx, wy, z0, 2.10, 2.10, 0.14)
            _oct_prism(m, MARBLE, wx, wy, z0 + 0.14, z0 + 0.72, 0.68, 0.62)
            _oct_prism(m, BRONZE, wx, wy, z0 + 0.72, z0 + 0.84, 0.56, 0.44)
            # Paired courtyard bronze water vats (太平缸) clear of steps & side walkways
            for sx in (-1, 1):
                vx, vy = x + sx * 7.20, y - 7.60
                m.box(MARBLE, vx, vy, z0, 1.12, 1.12, 0.28)
                _oct_prism(m, BRONZE, vx, vy, z0 + 0.28, z0 + 1.08, 0.42, 0.54)
                _oct_prism(m, GOLD, vx, vy, z0 + 1.08, z0 + 1.18, 0.55, 0.50)

        # 2. Screen wall (影壁) plinth skirting, side pilasters & glazed ridge cap
        # Strictly preserves center ray at (x, sy + 2..6, z=1.65) hitting original 影壁 first!
        sc_y = sy + 4.51
        plinth_mat = MARBLE if form == "石" else ASHLAR
        m.box(plinth_mat, x, sc_y, z0, 6.20, 0.96, 0.48)
        for sx in (-1, 1):
            m.box(RED if form != "石" else MARBLE, x + sx * 3.06, sc_y, z0 + 0.48, 0.32, 0.68, 2.82)
            m.box(GOLD, x + sx * 3.06, sc_y, z0 + 3.30, 0.38, 0.74, 0.14)
        m.box(TILE, x, sc_y, z0 + 3.32, 6.50, 0.92, 0.26)
        m.box(RIDGE, x, sc_y, z0 + 3.58, 6.32, 0.30, 0.24)
        for sx in (-1, 1):
            m.box(GOLD, x + sx * 3.08, sc_y, z0 + 3.82, 0.22, 0.22, 0.26)

        # 3. Front hall flanking bay lattice window framing & eaves queti (三交六椀菱花纹饰与雀替)
        offsets = (-4.8, 4.8) if bays_n == 3 else (-4.8, -8.8, 4.8, 8.8)
        fy = y - 4.82
        for ox in offsets:
            m.box(WOOD, x + ox, fy, z0 + 1.48, 2.16, 0.08, 0.12)
            m.box(WOOD, x + ox, fy, z0 + 4.18, 2.16, 0.08, 0.12)
            for dx in (-1.02, 0.0, 1.02):
                m.box(GOLD, x + ox + dx, fy - 0.03, z0 + 1.60, 0.06, 0.04, 2.58)
            for dz in (2.30, 3.10, 3.80):
                m.box(GOLD, x + ox, fy - 0.03, z0 + dz, 2.04, 0.04, 0.05)
            m.box(GREEN, x + ox, fy - 0.06, z0 + 4.30, 1.90, 0.14, 0.24)

    title = ("东" if sign > 0 else "西") + "六宫·井亭影壁与门窗纹饰细部"
    m.finish(title, col)


def _build_baohe_details(col):
    """Baohedian (Y=40, F=8.462): surviving gold column bases & dougong, 7-panel screen cresting & censers, East/West Pilu-hat crowns."""
    F = 8.462
    B = 48.0 / 9.0

    # 1. Surviving 10 gold columns: marble lotus bases (below z=9.2) & capital dougong (above z=13.73)
    m_col = Mesh()
    for i in range(8):
        x = -24.0 + (i + 1) * B
        for s in (-1, 1):
            if s < 0 and 1 <= i <= 6:
                continue
            cy = 40.0 + s * 7.2
            _oct_prism(m_col, MARBLE, x, cy, F, F + 0.18, 0.62, 0.56)
            _oct_prism(m_col, MARBLE, x, cy, F + 0.18, F + 0.42, 0.52, 0.44)
            _oct_prism(m_col, GOLD, x, cy, F + 0.42, F + 0.50, 0.43, 0.41)
            # Capital dougong & cloud queti (Z = 14.65..15.72); shift clear of 保和·御额 (Y<=46.982) on central north pair
            dy_c = 0.28 if (s > 0 and i in (3, 4)) else 0.0
            d_scale = 0.72 if (s > 0 and i in (3, 4)) else 1.0
            m_col.box(GOLD, x, cy + dy_c, 14.68, 0.96, 0.96 * d_scale, 0.16)
            m_col.box(GREEN, x, cy + dy_c, 14.84, 1.24, 1.10 * d_scale, 0.34)
            m_col.box(GOLD, x, cy + dy_c, 15.18, 1.48, 1.24 * d_scale, 0.24)
            m_col.box(GREEN, x, cy + dy_c, 15.42, 1.66, 1.32 * d_scale, 0.26)
    m_col.finish("保和殿·金柱柱础与斗栱细部", col)

    # 2. 7-panel screen gilded dragon cresting, dais finials & flanking bronze censers (all Y >= 42.6, clear of banquet zone Y<=40.75)
    m_thr = Mesh()
    for k in range(-3, 4):
        sx = k * 1.033
        z_top = 11.972 - 0.134 * abs(k)
        h = 0.34 - 0.03 * abs(k)
        m_thr.box(GOLD, sx, 44.761, z_top - 0.02, 0.96, 0.22, 0.16)
        m_thr.box(GOLD, sx, 44.761, z_top + 0.14, 0.72, 0.16, h)
        m_thr.box(GOLD, sx, 44.761, z_top + 0.14 + h, 0.24, 0.12, 0.14)
    # Flanking bronze ritual censers & incense tables (香几与鎏金鼎炉)
    for s in (-1, 1):
        for ox, oy in ((4.85, 43.55), (6.15, 44.65)):
            px = s * ox
            m_thr.box(WOOD, px, oy, F, 0.78, 0.78, 0.92)
            m_thr.box(GOLD, px, oy, F + 0.92, 0.82, 0.82, 0.08)
            _oct_prism(m_thr, BRONZE, px, oy, F + 1.00, F + 1.68, 0.26, 0.34)
            _oct_prism(m_thr, GOLD, px, oy, F + 1.68, F + 2.02, 0.30, 0.08)
        # Throne dais balustrade corner finials
        for oy in (42.65, 45.45):
            m_thr.box(GOLD, s * 3.85, oy, F, 0.24, 0.24, 1.56)
            m_thr.box(GOLD, s * 3.85, oy, F + 1.56, 0.30, 0.30, 0.24)
    m_thr.finish("保和殿·七扇座屏冠饰与宝座礼器", col)

    # 3. East & West warm-chamber Pilu-hat crowns (Z >= 12.90, strictly above clearance probe z=11.83)
    m_pilu = Mesh()
    for s in (-1, 1):
        px = s * 3.5 * B
        # Multi-tier lotus-scroll cresting on Pilu-hat crown facing hall interior
        for k in range(-4, 5):
            py = 40.0 + k * 0.38
            ch = 0.44 + 0.08 * (4 - abs(k))
            m_pilu.box(GOLD, px - s * 0.22, py, 12.92, 0.24, 0.32, ch)
            m_pilu.box(GOLD, px - s * 0.26, py, 12.92 + ch, 0.14, 0.16, 0.14)
        # Marble plinth blocks flanking warm-chamber doorway (Y = 40 ± 2.2, clear of Y=40)
        for dy in (-2.25, 2.25):
            m_pilu.box(MARBLE, px, 40.0 + dy, F, 0.46, 0.56, 0.42)
    m_pilu.finish("保和殿·东西暖阁毗卢帽雕饰", col)


def _build_zhonghe_details(col):
    """Zhonghedian (Y=-15, Z=8.484): inner 4 column bases/dougong, imperial sedan chairs (肩舆), censers & dragon plaque frame."""
    z0 = 8.484
    y0 = -15.0

    # 1. Inner 4 columns at (±3.085, -15 ± 3.085)
    m_col = Mesh()
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 3.085, y0 + sy * 3.085
            _oct_prism(m_col, MARBLE, cx, cy, z0, z0 + 0.16, 0.54, 0.48)
            _oct_prism(m_col, MARBLE, cx, cy, z0 + 0.16, z0 + 0.38, 0.44, 0.38)
            _oct_prism(m_col, GOLD, cx, cy, z0 + 0.38, z0 + 0.44, 0.37, 0.35)
            # Capital dougong (Z = 13.65..14.48)
            m_col.box(GOLD, cx, cy, 13.65, 0.86, 0.86, 0.16)
            m_col.box(GREEN, cx, cy, 13.81, 1.12, 1.12, 0.32)
            m_col.box(GOLD, cx, cy, 14.13, 1.32, 1.32, 0.28)
    m_col.finish("中和殿·内四柱柱础与斗栱细部", col)

    # 2. Imperial sedan chairs (肩舆), bronze tripod censers & "允執厥中" plaque cloud-dragon frame
    m_int = Mesh()
    for s in (-1, 1):
        # Imperial sedan chair (肩舆) flanking throne at X = ±4.75, Y = -14.80
        jx, jy = s * 4.75, y0 + 0.20
        # Carrying poles (轿杠) & trestles
        for px_off in (-0.52, 0.52):
            m_int.box(WOOD, jx + px_off, jy, z0 + 0.42, 0.08, 3.60, 0.09)
            m_int.box(GOLD, jx + px_off, jy - 1.80, z0 + 0.42, 0.10, 0.16, 0.11)
            m_int.box(GOLD, jx + px_off, jy + 1.80, z0 + 0.42, 0.10, 0.16, 0.11)
            for py_off in (-0.85, 0.85):
                m_int.box(WOOD, jx + px_off, jy + py_off, z0, 0.10, 0.10, 0.42)
        # Sedan cabin & gilded finial roof
        m_int.box(WOOD, jx, jy, z0 + 0.46, 1.12, 1.24, 1.36)
        m_int.box(GOLD, jx, jy, z0 + 1.82, 1.26, 1.38, 0.22)
        _oct_prism(m_int, GOLD, jx, jy, z0 + 2.04, z0 + 2.32, 0.22, 0.05)

        # Flanking bronze tripod censers (鎏金铜鼎炉)
        lx, ly = s * 3.65, y0 + 1.85
        m_int.box(WOOD, lx, ly, z0, 0.68, 0.68, 0.78)
        _oct_prism(m_int, BRONZE, lx, ly, z0 + 0.78, z0 + 1.36, 0.24, 0.30)
        _oct_prism(m_int, GOLD, lx, ly, z0 + 1.36, z0 + 1.62, 0.26, 0.07)

    # Ornate gilded cloud-dragon frame around "允執厥中" imperial plaque (Y = -11.915)
    py_pl = y0 + 3.085
    for sx in (-1, 1):
        m_int.box(GOLD, sx * 1.42, py_pl - 0.14, 13.30, 0.16, 0.14, 1.10)
    m_int.box(GOLD, 0.0, py_pl - 0.14, 13.24, 3.02, 0.16, 0.14)
    m_int.box(GOLD, 0.0, py_pl - 0.14, 14.34, 3.06, 0.18, 0.16)
    m_int.box(GOLD, 0.0, py_pl - 0.18, 14.48, 0.56, 0.14, 0.18)

    # Four exterior spandrel (象眼) floral stone relief bosses (flush on outer flanks, Z=8.10..8.42)
    for ang in (0.0, pi / 2, pi, 3 * pi / 2):
        ca, sa = cos(ang), sin(ang)
        for s in (-1, 1):
            lx, ly = s * 3.10, -12.75
            wx = lx * ca - ly * sa
            wy = y0 + lx * sa + ly * ca
            m_int.box(MARBLE, wx, wy, 8.10, 0.36, 0.36, 0.32)

    m_int.finish("中和殿·宝座肩舆与御笔匾框细部", col)


def apply(master, group):
    _ensure_materials()
    _build_six_courts_group(group(master, "C4a_东六宫细部"), 1)
    _build_six_courts_group(group(master, "C4b_西六宫细部"), -1)
    _build_baohe_details(group(master, "C4c_保和殿细部"))
    _build_zhonghe_details(group(master, COL_NAME))
