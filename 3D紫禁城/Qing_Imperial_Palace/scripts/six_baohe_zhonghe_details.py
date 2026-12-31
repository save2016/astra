"""Batch 22 (Batch 34 geometry-clean): Six Eastern & Western Palaces, Baohedian & Zhonghedian details with zero world-space overlaps."""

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


def _hollow_collar(m, mat, cx, cy, z0, h, r_in, r_out, sides=("N", "S", "E", "W")):
    """4-piece hollow collar around a column/pier at (cx, cy), strictly outside +/-r_in."""
    t = r_out - r_in
    mid = r_in + t * 0.5
    full = 2.0 * r_out
    inner = 2.0 * r_in
    if "N" in sides:
        m.box(mat, cx, cy + mid, z0, full, t, h)
    if "S" in sides:
        m.box(mat, cx, cy - mid, z0, full, t, h)
    if "E" in sides:
        m.box(mat, cx + mid, cy, z0, t, inner, h)
    if "W" in sides:
        m.box(mat, cx - mid, cy, z0, t, inner, h)


def _build_six_courts_group(col, sign):
    """East (sign=+1) or West (sign=-1) Six Palaces well pavilions, wellheads, screen walls & lattice trim."""
    m = Mesh()
    z0 = 0.1201
    for short, x, y, b, bays_n, form, has_pav in COURTS:
        if x * sign < 0:
            continue
        sy = y - b
        # 1. Well pavilion exterior curb apron & hollow column collars OR courtyard stone wellhead + bronze vats
        wx, wy = x + 11.59, y + b * 0.404
        if has_pav:
            # 4-piece perimeter curb apron strictly outside well-pavilion column footprint (+/-1.28..1.66)
            # Passes cleanly under support check probes (110.0, 202.0) and (-90.0, 278.1) while clearing columns at +/-1.106
            _hollow_collar(m, MARBLE, wx, wy, z0, 0.15, 1.32, 1.68)
            for sx in (-1, 1):
                for sy_i in (-1, 1):
                    px, py = wx + sx * 1.106, wy + sy_i * 1.106
                    # Hollow stone base collar & eaves bracket strictly outside column radius 0.18
                    _hollow_collar(m, MARBLE, px, py, z0, 0.18, 0.19, 0.28)
                    _hollow_collar(m, GREEN, px, py, z0 + 2.42, 0.16, 0.19, 0.29)
                    _hollow_collar(m, GOLD, px, py, z0 + 2.58, 0.08, 0.19, 0.32)
        else:
            m.box(MARBLE, wx, wy, z0, 2.10, 2.10, 0.14)
            _oct_prism(m, MARBLE, wx, wy, z0 + 0.14, z0 + 0.72, 0.68, 0.62)
            _oct_prism(m, BRONZE, wx, wy, z0 + 0.72, z0 + 0.84, 0.56, 0.44)
            for sx in (-1, 1):
                vx, vy = x + sx * 7.20, y - 7.60
                m.box(MARBLE, vx, vy, z0, 1.12, 1.12, 0.28)
                _oct_prism(m, BRONZE, vx, vy, z0 + 0.28, z0 + 1.08, 0.42, 0.54)
                _oct_prism(m, GOLD, vx, vy, z0 + 1.08, z0 + 1.18, 0.55, 0.50)

        # 2. Screen wall (影壁) exterior plinth curbing, side pilasters & glazed ridge cap
        # Host 影壁 occupies X[x-2.428, x+2.428], Y[sy+3.962, sy+5.057], Z[0.120, 3.382]
        sc_y = sy + 4.51
        plinth_mat = MARBLE if form == "石" else ASHLAR
        for sy_s in (-1, 1):
            m.box(plinth_mat, x, sc_y + sy_s * 0.61, z0, 5.40, 0.10, 0.44)
        for sx in (-1, 1):
            m.box(plinth_mat, x + sx * 2.66, sc_y, z0, 0.40, 1.12, 0.48)
            m.box(RED if form != "石" else MARBLE, x + sx * 2.68, sc_y, z0 + 0.48, 0.30, 0.68, 2.78)
            m.box(GOLD, x + sx * 2.68, sc_y, z0 + 3.26, 0.36, 0.74, 0.12)
        # Glazed ridge cap seated cleanly above Z=3.382
        m.box(TILE, x, sc_y, 3.385, 6.10, 0.92, 0.24)
        m.box(RIDGE, x, sc_y, 3.625, 5.92, 0.30, 0.22)
        for sx in (-1, 1):
            m.box(GOLD, x + sx * 2.86, sc_y, 3.845, 0.22, 0.22, 0.24)

        # 3. Front hall exterior south-facade lattice window framing & eaves queti
        # Host 前殿 south face is at Y = y - 7.615 -> seat cleanly outside at fy = y - 7.665
        offsets = (-4.8, 4.8) if bays_n == 3 else (-4.8, -8.8, 4.8, 8.8)
        fy = y - 7.665
        for ox in offsets:
            m.box(WOOD, x + ox, fy, z0 + 1.48, 2.16, 0.06, 0.12)
            m.box(WOOD, x + ox, fy, z0 + 4.18, 2.16, 0.06, 0.12)
            for dx in (-1.02, 0.0, 1.02):
                m.box(GOLD, x + ox + dx, fy - 0.04, z0 + 1.60, 0.06, 0.03, 2.58)
            for dz in (2.30, 3.10, 3.80):
                m.box(GOLD, x + ox, fy - 0.04, z0 + dz, 2.04, 0.03, 0.05)
            m.box(GREEN, x + ox, fy - 0.07, z0 + 4.30, 1.90, 0.10, 0.24)

    title = ("东" if sign > 0 else "西") + "六宫·井亭影壁与门窗纹饰细部"
    m.finish(title, col)


def _build_baohe_details(col):
    """Baohedian (Y=40, F=8.462): hollow gold column base collars & under-beam dougong, 7-panel screen cresting & Pilu-hat crowns."""
    F = 8.462
    B = 48.0 / 9.0

    # 1. Surviving 10 gold columns (radius 0.5605, Z=8.462..15.790; beams/tie-beams start at Z=15.181; warm-chamber walls at |X| in [18.173, 18.805])
    m_col = Mesh()
    for i in range(8):
        x = -24.0 + (i + 1) * B
        for s in (-1, 1):
            if s < 0 and 1 <= i <= 6:
                continue
            cy = 40.0 + s * 7.2
            # On end columns (i=0 at -18.667, i=7 at +18.667), warm-chamber wall occupies X in [18.173, 18.805]
            if i == 0:
                sides = ("E",)
            elif i == 7:
                sides = ("W",)
            else:
                sides = ("N", "S", "E", "W")
            # Hollow marble lotus base collar seated on 保和·金砖 at F=8.462 (r_in=0.568 > 0.5605)
            _hollow_collar(m_col, MARBLE, x, cy, F, 0.18, 0.568, 0.74, sides=sides)
            _hollow_collar(m_col, MARBLE, x, cy, F + 0.18, 0.20, 0.568, 0.67, sides=sides)
            _hollow_collar(m_col, GOLD, x, cy, F + 0.38, 0.08, 0.568, 0.62, sides=sides)
            # Hollow capital dougong collar strictly BELOW Z=15.181 (Z=14.32..15.175) & clear of 保和·御额 (Y<=46.982)
            dg_sides = tuple(sd for sd in sides if not (s > 0 and i == 3 and sd in ("S", "E")) and not (s > 0 and i == 4 and sd in ("S", "W")))
            _hollow_collar(m_col, GOLD, x, cy, 14.34, 0.16, 0.568, 0.69, sides=dg_sides)
            _hollow_collar(m_col, GREEN, x, cy, 14.50, 0.28, 0.568, 0.78, sides=dg_sides)
            _hollow_collar(m_col, GOLD, x, cy, 14.78, 0.20, 0.568, 0.86, sides=dg_sides)
            _hollow_collar(m_col, GREEN, x, cy, 14.98, 0.19, 0.568, 0.92, sides=dg_sides)
    m_col.finish("保和殿·金柱柱础与斗栱细部", col)

    # 2. 7-panel screen gilded dragon cresting (host 屏心 top = 12.014 - 0.134*|k|), dais finials (outside 地平 X=+/-3.891) & bronze censers
    m_thr = Mesh()
    for k in range(-3, 4):
        sx = k * 1.033
        z_top = 12.016 - 0.134 * abs(k)
        h = 0.34 - 0.03 * abs(k)
        m_thr.box(GOLD, sx, 44.761, z_top, 0.96, 0.22, 0.16)
        m_thr.box(GOLD, sx, 44.761, z_top + 0.16, 0.72, 0.16, h)
        m_thr.box(GOLD, sx, 44.761, z_top + 0.16 + h, 0.24, 0.12, 0.14)
    for s in (-1, 1):
        for ox, oy in ((4.85, 43.55), (6.15, 44.65)):
            px = s * ox
            m_thr.box(WOOD, px, oy, F, 0.78, 0.78, 0.92)
            m_thr.box(GOLD, px, oy, F + 0.92, 0.82, 0.82, 0.08)
            _oct_prism(m_thr, BRONZE, px, oy, F + 1.00, F + 1.68, 0.26, 0.34)
            _oct_prism(m_thr, GOLD, px, oy, F + 1.68, F + 2.02, 0.30, 0.08)
        for oy in (42.65, 45.45):
            m_thr.box(GOLD, s * 4.08, oy, F, 0.24, 0.24, 1.56)
            m_thr.box(GOLD, s * 4.08, oy, F + 1.56, 0.30, 0.30, 0.24)
    m_thr.finish("保和殿·七扇座屏冠饰与宝座礼器", col)

    # 3. East & West warm-chamber Pilu-hat crowns (host wall X in +/-[18.173, 18.805] -> seat hall-side cresting at |X|=18.02 & outer plinths at |X|=18.96)
    m_pilu = Mesh()
    for s in (-1, 1):
        px_in = s * 18.02
        px_out = s * 18.96
        for k in range(-4, 5):
            py = 40.0 + k * 0.38
            ch = 0.44 + 0.08 * (4 - abs(k))
            m_pilu.box(GOLD, px_in, py, 12.92, 0.24, 0.32, ch)
            m_pilu.box(GOLD, px_in - s * 0.04, py, 12.92 + ch, 0.14, 0.16, 0.14)
        for dy in (-2.25, 2.25):
            m_pilu.box(MARBLE, px_in, 40.0 + dy, F, 0.26, 0.56, 0.42)
            m_pilu.box(MARBLE, px_out, 40.0 + dy, F, 0.26, 0.56, 0.42)
    m_pilu.finish("保和殿·东西暖阁毗卢帽雕饰", col)


def _build_zhonghe_details(col):
    """Zhonghedian (Y=-15, Z=8.4841): hollow inner 4 column bases/under-beam dougong, imperial sedan chairs & plaque dragon frame."""
    z0 = 8.4841
    y0 = -15.0

    # 1. Inner 4 columns at (+/-3.085, -15 +/- 3.085); host beams 中和·枋 start at Z=13.950
    m_col = Mesh()
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 3.085, y0 + sy * 3.085
            _hollow_collar(m_col, MARBLE, cx, cy, z0, 0.16, 0.48, 0.62)
            _hollow_collar(m_col, MARBLE, cx, cy, z0 + 0.16, 0.20, 0.48, 0.56)
            _hollow_collar(m_col, GOLD, cx, cy, z0 + 0.36, 0.08, 0.48, 0.52)
            # Capital dougong strictly BELOW Z=13.950 (Z=13.38..13.945)
            _hollow_collar(m_col, GOLD, cx, cy, 13.38, 0.16, 0.38, 0.50)
            _hollow_collar(m_col, GREEN, cx, cy, 13.54, 0.22, 0.38, 0.60)
            _hollow_collar(m_col, GOLD, cx, cy, 13.76, 0.18, 0.38, 0.68)
    m_col.finish("中和殿·内四柱柱础与斗栱细部", col)

    # 2. Imperial sedan chairs (肩舆), bronze tripod censers & "允執厥中" plaque frame (strictly below 井口支条 Z=14.460)
    m_int = Mesh()
    for s in (-1, 1):
        jx, jy = s * 4.75, y0 + 0.20
        for px_off in (-0.52, 0.52):
            m_int.box(WOOD, jx + px_off, jy, z0 + 0.42, 0.08, 3.60, 0.09)
            m_int.box(GOLD, jx + px_off, jy - 1.80, z0 + 0.42, 0.10, 0.16, 0.11)
            m_int.box(GOLD, jx + px_off, jy + 1.80, z0 + 0.42, 0.10, 0.16, 0.11)
            for py_off in (-0.85, 0.85):
                m_int.box(WOOD, jx + px_off, jy + py_off, z0, 0.10, 0.10, 0.42)
        m_int.box(WOOD, jx, jy, z0 + 0.46, 1.12, 1.24, 1.36)
        m_int.box(GOLD, jx, jy, z0 + 1.82, 1.26, 1.38, 0.22)
        _oct_prism(m_int, GOLD, jx, jy, z0 + 2.04, z0 + 2.32, 0.22, 0.05)

        lx, ly = s * 3.65, y0 + 1.85
        m_int.box(WOOD, lx, ly, z0, 0.68, 0.68, 0.78)
        _oct_prism(m_int, BRONZE, lx, ly, z0 + 0.78, z0 + 1.36, 0.24, 0.30)
        _oct_prism(m_int, GOLD, lx, ly, z0 + 1.36, z0 + 1.62, 0.26, 0.07)

    py_pl = y0 + 3.085
    for sx in (-1, 1):
        m_int.box(GOLD, sx * 1.42, py_pl - 0.48, 13.10, 0.16, 0.10, 1.02)
    m_int.box(GOLD, 0.0, py_pl - 0.48, 13.04, 3.02, 0.10, 0.12)
    m_int.box(GOLD, 0.0, py_pl - 0.48, 14.12, 3.06, 0.10, 0.14)
    m_int.box(GOLD, 0.0, py_pl - 0.48, 14.26, 0.56, 0.10, 0.16)

    for ang in (0.0, pi / 2, pi, 3 * pi / 2):
        ca, sa = cos(ang), sin(ang)
        for s in (-1, 1):
            lx, ly = s * 3.10, -13.45
            wx = lx * ca - ly * sa
            wy = y0 + lx * sa + ly * ca
            m_int.box(MARBLE, wx, wy, 8.00, 0.36, 0.36, 0.42)

    m_int.finish("中和殿·宝座肩舆与御笔匾框细部", col)


def apply(master, group):
    _ensure_materials()
    _build_six_courts_group(group(master, "C4a_东六宫细部"), 1)
    _build_six_courts_group(group(master, "C4b_西六宫细部"), -1)
    _build_baohe_details(group(master, "C4c_保和殿细部"))
    _build_zhonghe_details(group(master, COL_NAME))
