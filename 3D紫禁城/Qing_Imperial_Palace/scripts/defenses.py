"""Batch 15: Palace curtain walls, battlements, ramps, asymmetric corner towers, moat & bridges."""

from math import cos, pi, sin

import bpy
from geometry import Mesh, edit, material
from mathutils import Matrix

RED = "PalaceRedWall"
TILE = "YellowGlazedTile"
RIDGE = "YellowGlazedRidge"
STONE = "WhiteMarble"
ASHLAR = "Gate_Ashlar"
WATER = "Moat_Water"
WOOD = "V10_DoorCrimson"
GOLD = "GoldGilding"
CAIHUA = "CaihuaPaint"
PAPER = "WindowPaper"

# Wall centerline coordinates (m): X = ±376.5 (753 m), Y = ±476.5 (953 m)
WX = 376.5
WY = 476.5
WALL_H = 10.0
BASE_HALF = 4.20   # bottom width 8.40 m (matches 10_城门与接墙)
TOP_HALF = 3.20    # top width 6.40 m (1.00 m batter each side, 10%)
MOAT_IN_X = 398.0
MOAT_IN_Y = 502.0
MOAT_OUT_X = 450.0
MOAT_OUT_Y = 554.0
MOAT_Z = -0.75
MOAT_BED_Z = -1.50

# 8 curtain wall runs: (name, axis, coord, start, end, out_sign)
# axis 'Y' -> runs along Y at X=coord; out_sign = +1 (East) or -1 (West)
# axis 'X' -> runs along X at Y=coord; out_sign = +1 (North) or -1 (South)
WALL_RUNS = [
    ("东墙北段", "Y",  WX, -198.498,  466.5,  1),
    ("西墙北段", "Y", -WX, -198.498,  466.5, -1),
    ("东墙南段", "Y",  WX, -466.5, -242.0,  1),
    ("西墙南段", "Y", -WX, -466.5, -242.0, -1),
    ("北墙西段", "X",  WY, -366.5,  -23.5,  1),
    ("北墙东段", "X",  WY,   23.5,  366.5,  1),
    ("南墙西段", "X", -WY, -366.5,  -61.5, -1),
    ("南墙东段", "X", -WY,   61.602,  366.5, -1),
]


def _ensure_materials():
    material(WATER, (0.022, 0.105, 0.118), 0.16)
    material("Wall_Brick_Top", (0.40, 0.39, 0.37), 0.78)
    material("Moat_Stone", (0.48, 0.45, 0.40), 0.72)
    material(CAIHUA, (0.08, 0.24, 0.22), 0.48)
    material(GOLD, (0.78, 0.56, 0.14), 0.25, 0.85)
    material(PAPER, (0.86, 0.82, 0.72), 0.75)
    material(RIDGE, (0.76, 0.54, 0.08), 0.28)


def _wall_pt(axis, coord, u, v, z):
    """Map local wall coords (u along run, v across wall, z up) to world (x, y, z)."""
    if axis == "Y":
        return (coord + v, u, z)
    return (u, coord + v, z)


def _build_wall_run(group, name, axis, coord, start, end, out_sign):
    z_base = 0.0 if name in ("南墙东段", "南墙西段") else 0.0001
    m = Mesh()
    length = end - start
    # 1. Granite footing stone (衬脚石, 0.15 m high, slightly proud of wall base)
    for side in (-1, 1):
        v0 = side * (BASE_HALF + 0.08)
        v1 = side * (BASE_HALF - 0.12)
        va, vb = (v0, v1) if v0 < v1 else (v1, v0)
        m.loft(
            ASHLAR,
            [
                [_wall_pt(axis, coord, u, v, z) for u, v in [(start, va), (end, va), (end, vb), (start, vb)]]
                for z in (z_base, 0.15)
            ],
        )

    # 2. Main battered wall body (Z=0..10.0, bottom 8.40 m -> top 6.40 m, 10% batter)
    # Top surface slopes outward-high (10.12) to inward-low (10.00) for drainage
    z_out = WALL_H + 0.12
    z_in = WALL_H
    v_out_b = out_sign * BASE_HALF
    v_in_b = -out_sign * BASE_HALF
    v_out_t = out_sign * TOP_HALF
    v_in_t = -out_sign * TOP_HALF
    ring_start = [
        _wall_pt(axis, coord, start, v_in_b, z_base),
        _wall_pt(axis, coord, start, v_out_b, z_base),
        _wall_pt(axis, coord, start, v_out_t, z_out),
        _wall_pt(axis, coord, start, v_in_t, z_in),
    ]
    ring_end = [
        _wall_pt(axis, coord, end, v_in_b, z_base),
        _wall_pt(axis, coord, end, v_out_b, z_base),
        _wall_pt(axis, coord, end, v_out_t, z_out),
        _wall_pt(axis, coord, end, v_in_t, z_in),
    ]
    if out_sign < 0:
        ring_start.reverse()
        ring_end.reverse()
    m.loft(RED, [ring_start, ring_end])

    # 3. Brick paving cap on sloped wall top (thickness 0.08 m)
    pave_s = [
        _wall_pt(axis, coord, start, v_in_t, z_in),
        _wall_pt(axis, coord, start, v_out_t, z_out),
        _wall_pt(axis, coord, start, v_out_t, z_out + 0.08),
        _wall_pt(axis, coord, start, v_in_t, z_in + 0.08),
    ]
    pave_e = [
        _wall_pt(axis, coord, end, v_in_t, z_in),
        _wall_pt(axis, coord, end, v_out_t, z_out),
        _wall_pt(axis, coord, end, v_out_t, z_out + 0.08),
        _wall_pt(axis, coord, end, v_in_t, z_in + 0.08),
    ]
    if out_sign < 0:
        pave_s.reverse()
        pave_e.reverse()
    m.loft("Wall_Brick_Top", [pave_s, pave_e])

    # 4. Outer crenellated parapet (堞墙 + 品字形垛口, total H = 1.34 m, thick = 0.37 m)
    out_v0 = out_sign * (TOP_HALF - 0.37)
    out_v1 = out_sign * TOP_HALF
    ova, ovb = (out_v0, out_v1) if out_v0 < out_v1 else (out_v1, out_v0)
    z_base_o = z_out + 0.08
    # Continuous lower breast wall (0.74 m)
    m.loft(
        RED,
        [
            [_wall_pt(axis, coord, u, v, z) for u, v in [(start, ova), (end, ova), (end, ovb), (start, ovb)]]
            for z in (z_base_o, z_base_o + 0.74)
        ],
    )
    # Merlons (品字垛口, 0.60 m high, 1.10 m wide, pitch 1.80 m, embrasure 0.70 m)
    pitch = 1.80
    n_merlons = max(1, int(length // pitch))
    margin = (length - n_merlons * pitch) / 2.0
    for i in range(n_merlons):
        u0 = start + margin + i * pitch + 0.35
        u1 = u0 + 1.10
        if u1 > end - 0.1:
            break
        m.loft(
            RED,
            [
                [_wall_pt(axis, coord, u, v, z) for u, v in [(u0, ova), (u1, ova), (u1, ovb), (u0, ovb)]]
                for z in (z_base_o + 0.74, z_base_o + 1.30)
            ],
        )
        # Coping brick on top of merlon (0.04 m)
        m.loft(
            ASHLAR,
            [
                [_wall_pt(axis, coord, u, v, z) for u, v in [(u0 - 0.03, ova - 0.03), (u1 + 0.03, ova - 0.03), (u1 + 0.03, ovb + 0.03), (u0 - 0.03, ovb + 0.03)]]
                for z in (z_base_o + 1.30, z_base_o + 1.34)
            ],
        )

    # 5. Inner parapet / Yuqiang (宇墙/女儿墙, lower than outer parapet: H = 1.05 m, thick = 0.45 m)
    in_v0 = -out_sign * (TOP_HALF - 0.45)
    in_v1 = -out_sign * TOP_HALF
    iva, ivb = (in_v0, in_v1) if in_v0 < in_v1 else (in_v1, in_v0)
    z_base_i = z_in + 0.08
    m.loft(
        RED,
        [
            [_wall_pt(axis, coord, u, v, z) for u, v in [(start, iva), (end, iva), (end, ivb), (start, ivb)]]
            for z in (z_base_i, z_base_i + 0.90)
        ],
    )
    # Glazed tile coping ("囤"形墙顶)
    m.loft(
        TILE,
        [
            [_wall_pt(axis, coord, u, v, z) for u, v in [(start, iva - 0.06), (end, iva - 0.06), (end, ivb + 0.06), (start, ivb + 0.06)]]
            for z in (z_base_i + 0.90, z_base_i + 1.05)
        ],
    )

    # 6. Inner drainage spouts (宇墙下部排水沟眼与吐水石嘴, every 18 m)
    n_spouts = max(1, int(length // 18.0))
    for i in range(n_spouts):
        u = start + (i + 0.5) * (length / n_spouts)
        sv0 = -out_sign * (TOP_HALF - 0.10)
        sv1 = -out_sign * (TOP_HALF + 0.55)
        sa, sb = (sv0, sv1) if sv0 < sv1 else (sv1, sv0)
        m.loft(
            STONE,
            [
                [_wall_pt(axis, coord, uu, vv, z) for uu, vv in [(u - 0.14, sa), (u + 0.14, sa), (u + 0.14, sb), (u - 0.14, sb)]]
                for z in (z_in - 0.12, z_in + 0.04)
            ],
        )

    m.finish(name, group)


def _build_corner_bastions(group):
    """4 battered corner bastions at (±376.5, ±476.5), base 20x20 m -> top 18x18 m at Z=10.5."""
    for tag, sx, sy in [("SW", -1, -1), ("SE", 1, -1), ("NW", -1, 1), ("NE", 1, 1)]:
        cx, cy = sx * WX, sy * WY
        m = Mesh()
        # Footing stone
        m.loft(
            ASHLAR,
            [
                [(cx - r, cy - r, z), (cx + r, cy - r, z), (cx + r, cy + r, z), (cx - r, cy + r, z)]
                for z, r in [(0.0, 10.08), (0.15, 10.08)]
            ],
        )
        # Battered brick bastion body
        m.loft(
            RED,
            [
                [(cx - r, cy - r, z), (cx + r, cy - r, z), (cx + r, cy + r, z), (cx - r, cy + r, z)]
                for z, r in [(0.15, 10.0), (10.5, 9.0)]
            ],
        )
        m.finish(f"角楼墩台_{tag}", group)


def _build_ramps(group):
    """Four inner horse ramps (马道) at historical Qianlong gate-adjacent positions with 礓蹉 treads & top landings."""
    # (name, axis, wall_coord, u0, u1, in_sign, climb_dir)
    # 东/西墙内马道位于东华门/西华门南侧(Y=-302..-250，南低北高登门侧)；
    # 北墙内马道位于神武门东侧(X=42..94，东低西高登门侧)；
    # 南墙内马道位于午门东翼楼外侧(X=82..134，东低西高登门侧)。
    ramps = [
        ("东墙内马道", "Y",  WX, -302.0, -250.0, -1,  1),
        ("西墙内马道", "Y", -WX, -302.0, -250.0,  1,  1),
        ("北墙内马道", "X",  WY,   42.0,   94.0, -1, -1),
        ("南墙内马道", "X", -WY,   82.0,  134.0,  1, -1),
    ]
    w_ramp = 4.20
    landing_len = 4.0  # flat top landing joining wall-top walkway at Z=10.00
    for name, axis, coord, u0, u1, in_sign, climb_dir in ramps:
        m = Mesh()
        v_near = in_sign * (BASE_HALF - 0.15)
        v_far = in_sign * (BASE_HALF + w_ramp)
        va, vb = (v_near, v_far) if v_near < v_far else (v_far, v_near)

        # Slope run vs flat top landing
        if climb_dir > 0:
            u_low, u_top_start, u_top_end = u0, u1 - landing_len, u1
        else:
            u_low, u_top_start, u_top_end = u1, u0 + landing_len, u0

        # 1. Main sloped ramp wedge + flat top landing body
        us_body = sorted([(u_low, 0.25), (u_top_start, WALL_H), (u_top_end, WALL_H)], key=lambda t: t[0])
        for idx in range(len(us_body) - 1):
            ua, za = us_body[idx]
            ub, zb = us_body[idx + 1]
            r0 = [
                _wall_pt(axis, coord, ua, va, 0.0),
                _wall_pt(axis, coord, ub, va, 0.0),
                _wall_pt(axis, coord, ub, va, zb),
                _wall_pt(axis, coord, ua, va, za),
            ]
            r1 = [
                _wall_pt(axis, coord, ua, vb, 0.0),
                _wall_pt(axis, coord, ub, vb, 0.0),
                _wall_pt(axis, coord, ub, vb, zb),
                _wall_pt(axis, coord, ua, vb, za),
            ]
            m.loft(RED, [r0, r1])
            pv0 = [
                _wall_pt(axis, coord, ua, va, za),
                _wall_pt(axis, coord, ub, va, zb),
                _wall_pt(axis, coord, ub, va, zb + 0.08),
                _wall_pt(axis, coord, ua, va, za + 0.08),
            ]
            pv1 = [
                _wall_pt(axis, coord, ua, vb, za),
                _wall_pt(axis, coord, ub, vb, zb),
                _wall_pt(axis, coord, ub, vb, zb + 0.08),
                _wall_pt(axis, coord, ua, vb, za + 0.08),
            ]
            m.loft("Wall_Brick_Top", [pv0, pv1])
            # Inner safety parapet along far edge of ramp + glazed tile coping
            pv_a = v_far - in_sign * 0.38
            pv_b = v_far
            pa, pb = (pv_a, pv_b) if pv_a < pv_b else (pv_b, pv_a)
            pr0 = [
                _wall_pt(axis, coord, ua, pa, za + 0.08),
                _wall_pt(axis, coord, ub, pa, zb + 0.08),
                _wall_pt(axis, coord, ub, pa, zb + 0.98),
                _wall_pt(axis, coord, ua, pa, za + 0.98),
            ]
            pr1 = [
                _wall_pt(axis, coord, ua, pb, za + 0.08),
                _wall_pt(axis, coord, ub, pb, zb + 0.08),
                _wall_pt(axis, coord, ub, pb, zb + 0.98),
                _wall_pt(axis, coord, ua, pb, za + 0.98),
            ]
            m.loft(RED, [pr0, pr1])
            cp0 = [
                _wall_pt(axis, coord, ua, pa - 0.04, za + 0.98),
                _wall_pt(axis, coord, ub, pa - 0.04, zb + 0.98),
                _wall_pt(axis, coord, ub, pa - 0.04, zb + 1.12),
                _wall_pt(axis, coord, ua, pa - 0.04, za + 1.12),
            ]
            cp1 = [
                _wall_pt(axis, coord, ua, pb + 0.04, za + 0.98),
                _wall_pt(axis, coord, ub, pb + 0.04, zb + 0.98),
                _wall_pt(axis, coord, ub, pb + 0.04, zb + 1.12),
                _wall_pt(axis, coord, ua, pb + 0.04, za + 1.12),
            ]
            m.loft(TILE, [cp0, cp1])

        # 2. Anti-slip stone treads (礓蹉石阶, 32 transverse stone ribs along slope)
        n_treads = 32
        v_t_in = min(va, vb) + 0.42
        v_t_out = max(va, vb) - 0.42
        for k in range(n_treads):
            t0 = (k + 0.25) / n_treads
            t1 = (k + 0.65) / n_treads
            u_a = u_low + (u_top_start - u_low) * t0
            u_b = u_low + (u_top_start - u_low) * t1
            z_a = 0.25 + (WALL_H - 0.25) * t0 + 0.06
            z_b = 0.25 + (WALL_H - 0.25) * t1 + 0.06
            ua_s, ub_s = (u_a, u_b) if u_a < u_b else (u_b, u_a)
            za_s, zb_s = (z_a, z_b) if u_a < u_b else (z_b, z_a)
            m.loft(
                ASHLAR,
                [
                    [_wall_pt(axis, coord, ua_s, v_t_in, za_s), _wall_pt(axis, coord, ub_s, v_t_in, zb_s),
                     _wall_pt(axis, coord, ub_s, v_t_in, zb_s + 0.08), _wall_pt(axis, coord, ua_s, v_t_in, za_s + 0.08)],
                    [_wall_pt(axis, coord, ua_s, v_t_out, za_s), _wall_pt(axis, coord, ub_s, v_t_out, zb_s),
                     _wall_pt(axis, coord, ub_s, v_t_out, zb_s + 0.08), _wall_pt(axis, coord, ua_s, v_t_out, za_s + 0.08)],
                ],
            )

        # 3. Granite entrance curb piers at ramp foot (底端石砌挡墩)
        for v_pier in (va + 0.22, vb - 0.22):
            px, py, _ = _wall_pt(axis, coord, u_low, v_pier, 0.0)
            m.box(ASHLAR, px, py, 0.0, 0.56, 0.56, 1.15)

        m.finish(name, group)


def _add_dougong_ring(m, x0, x1, y0, y1, z_base, step=0.95, scale=1.0):
    """Place individual dougong bracket clusters (逐攒斗栱: 坐斗、下翘/泥道栱、上昂/瓜子栱、耍头) around rectangle."""
    w_d = 0.22 * scale
    h_d = 0.13 * scale
    proj1 = 0.22 * scale
    proj2 = 0.38 * scale
    proj3 = 0.48 * scale

    def _cluster(px, py, nx, ny):
        # 1. 坐斗 (cap block)
        m.box(WOOD, px, py, z_base, w_d, w_d, h_d)
        # 2. 下翘 + 泥道栱 (lower bracket arm + transverse gong)
        m.box(CAIHUA, px + nx * proj1 * 0.5, py + ny * proj1 * 0.5, z_base + h_d,
              w_d + abs(nx) * proj1 + abs(ny) * 0.26 * scale,
              w_d + abs(ny) * proj1 + abs(nx) * 0.26 * scale, h_d * 0.95)
        # 3. 上昂 + 瓜子栱 (upper canted arm + outer gong)
        m.box(CAIHUA, px + nx * proj2 * 0.55, py + ny * proj2 * 0.55, z_base + h_d * 1.95,
              w_d + abs(nx) * proj2 + abs(ny) * 0.34 * scale,
              w_d + abs(ny) * proj2 + abs(nx) * 0.34 * scale, h_d * 0.95)
        # 4. 耍头 + 金饰头 (projecting finial tip supporting eave purlin)
        m.box(GOLD, px + nx * proj3, py + ny * proj3, z_base + h_d * 2.85,
              0.12 * scale + abs(nx) * 0.14 * scale,
              0.12 * scale + abs(ny) * 0.14 * scale, h_d * 0.85)

    nx_cnt = max(2, int(round((x1 - x0) / step)))
    ny_cnt = max(2, int(round((y1 - y0) / step)))
    # South (y=y0, ny=-1) & North (y=y1, ny=+1)
    for i in range(nx_cnt + 1):
        px = x0 + (x1 - x0) * (i / nx_cnt)
        _cluster(px, y0, 0.0, -1.0)
        _cluster(px, y1, 0.0,  1.0)
    # West (x=x0, nx=-1) & East (x=x1, nx=+1), skip corners already placed
    for j in range(1, ny_cnt):
        py = y0 + (y1 - y0) * (j / ny_cnt)
        _cluster(x0, py, -1.0, 0.0)
        _cluster(x1, py,  1.0, 0.0)


def _gable_roof(m, x0, x1, y0, y1, z_eave, z_ridge, along="X", ridge_inset=0.8):
    """Build a clean xieshan/gable roof volume with tile slopes, ridge beam, and red gable triangles."""
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    if along == "X":
        rx0, rx1 = x0 + ridge_inset, x1 - ridge_inset
        # Tile roof body (hip-gable prism)
        m.loft(
            TILE,
            [
                [(x0, y0, z_eave), (x1, y0, z_eave), (x1, y1, z_eave), (x0, y1, z_eave)],
                [(rx0, cy - 0.16, z_ridge), (rx1, cy - 0.16, z_ridge), (rx1, cy + 0.16, z_ridge), (rx0, cy + 0.16, z_ridge)],
            ],
        )
        # Main ridge beam
        m.box(RIDGE, cx, cy, z_ridge - 0.04, max(0.4, rx1 - rx0 + 0.2), 0.34, 0.34)
        # Gable end recessed boards (no white artifacts)
        for gx in (rx0, rx1):
            m.box(RED, gx, cy, z_eave + 0.05, 0.14, (y1 - y0) * 0.52, (z_ridge - z_eave) * 0.72)
    else:
        ry0, ry1 = y0 + ridge_inset, y1 - ridge_inset
        m.loft(
            TILE,
            [
                [(x0, y0, z_eave), (x1, y0, z_eave), (x1, y1, z_eave), (x0, y1, z_eave)],
                [(cx - 0.16, ry0, z_ridge), (cx + 0.16, ry0, z_ridge), (cx + 0.16, ry1, z_ridge), (cx - 0.16, ry1, z_ridge)],
            ],
        )
        m.box(RIDGE, cx, cy, z_ridge - 0.04, 0.34, max(0.4, ry1 - ry0 + 0.2), 0.34)
        for gy in (ry0, ry1):
            m.box(RED, cx, gy, z_eave + 0.05, (x1 - x0) * 0.52, 0.14, (z_ridge - z_eave) * 0.72)


def _rebuild_corner_towers(group):
    """Rebuild all 4 corner towers per DPM 236522:
    - Base on bastion top Z=11.00 m (Sumeru marble plinth + stone balustrade)
    - Central square pavilion 8.73 x 8.73 m
    - Asymmetric projections (抱厦): outer sides 1.60 m, inner sides 3.98 m
    - Three-tier compound xieshan roof, finial top Z=27.50 m
    """
    # Remove old symmetric V10_CornerTowers objects
    for obj in list(group.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    half_c = 8.73 / 2.0  # 4.365 m
    w_proj = 3.60        # projection width (central bay)
    d_out = 1.60         # outer projection depth (城垣外侧抱厦 1.60 m)
    d_in = 3.98          # inner projection depth (城垣内侧抱厦 3.98 m)

    for tag, sx, sy in [("SW", -1, -1), ("SE", 1, -1), ("NW", -1, 1), ("NE", 1, 1)]:
        # Build in local tower frame where +X = outward X, +Y = outward Y, then mirror by (sx, sy)
        # Wait: mirror changes winding! Better: place directly in world coords relative to (cx, cy).
        cx, cy = sx * WX, sy * WY
        m = Mesh()

        # Extents along X and Y from center:
        # outward side has sign sx (in X) and sy (in Y) -> depth d_out = 1.60
        # inward side has sign -sx (in X) and -sy (in Y) -> depth d_in = 3.98
        x_lo = -(half_c + (d_out if sx < 0 else d_in))
        x_hi = +(half_c + (d_out if sx > 0 else d_in))
        y_lo = -(half_c + (d_out if sy < 0 else d_in))
        y_hi = +(half_c + (d_out if sy > 0 else d_in))

        # 1. Sumeru marble plinth (须弥座 Z=11.00..12.10) following asymmetric cross plan
        # Central square
        m.box(STONE, cx, cy, 11.00, 8.73 + 1.10, 8.73 + 1.10, 1.10)
        # X-arm plinth
        m.box(STONE, cx + (x_lo + x_hi) / 2.0, cy, 11.00, x_hi - x_lo + 1.10, w_proj + 1.10, 1.10)
        # Y-arm plinth
        m.box(STONE, cx, cy + (y_lo + y_hi) / 2.0, 11.00, w_proj + 1.10, y_hi - y_lo + 1.10, 1.10)

        # Stone balustrade around perimeter (Z=12.10..13.05) on bastion top
        for r_bx in (-8.45, 8.45):
            m.box(STONE, cx + r_bx, cy, 11.00, 0.24, 17.14, 1.05)
        for r_by in (-8.45, 8.45):
            m.box(STONE, cx, cy + r_by, 11.00, 17.14, 0.24, 1.05)

        # 2. Single-storey wall body + timber columns & lattice doors (Z=12.10..16.20)
        # Central square body
        m.box(RED, cx, cy, 12.10, 8.73, 8.73, 4.10)
        # X-arm projection (outer 1.60 m, inner 3.98 m)
        m.box(RED, cx + (x_lo + x_hi) / 2.0, cy, 12.10, x_hi - x_lo, w_proj, 4.10)
        # Y-arm projection (outer 1.60 m, inner 3.98 m)
        m.box(RED, cx, cy + (y_lo + y_hi) / 2.0, 12.10, w_proj, y_hi - y_lo, 4.10)

        # Timber trim, lintel caihua, and window paper on all 4 projection facades
        m.box(CAIHUA, cx, cy, 15.65, 8.95, 8.95, 0.55)
        m.box(CAIHUA, cx + (x_lo + x_hi) / 2.0, cy, 15.65, x_hi - x_lo + 0.20, w_proj + 0.20, 0.55)
        m.box(CAIHUA, cx, cy + (y_lo + y_hi) / 2.0, 15.65, w_proj + 0.20, y_hi - y_lo + 0.20, 0.55)

        for x_end in (x_lo, x_hi):
            m.box(WOOD, cx + x_end, cy, 12.15, 0.16, w_proj * 0.78, 3.30)
            m.box(PAPER, cx + x_end + (0.06 if x_end > 0 else -0.06), cy, 13.10, 0.06, w_proj * 0.62, 1.90)
        for y_end in (y_lo, y_hi):
            m.box(WOOD, cx, cy + y_end, 12.15, w_proj * 0.78, 0.16, 3.30)
            m.box(PAPER, cx, cy + y_end + (0.06 if y_end > 0 else -0.06), 13.10, w_proj * 0.62, 0.06, 1.90)

        # 2b. Batch 19: Detailed per-cluster dougong (逐攒斗栱) under Tier 1, Tier 2, and Tier 3 eaves
        _add_dougong_ring(m, cx - half_c, cx + half_c, cy - half_c, cy + half_c, 15.42, step=1.10, scale=0.95)
        _add_dougong_ring(m, cx + x_lo, cx + x_hi, cy - w_proj / 2.0, cy + w_proj / 2.0, 15.52, step=1.20, scale=0.90)
        _add_dougong_ring(m, cx - w_proj / 2.0, cx + w_proj / 2.0, cy + y_lo, cy + y_hi, 15.52, step=1.20, scale=0.90)
        _add_dougong_ring(m, cx - 3.70, cx + 3.70, cy - 3.70, cy + 3.70, 18.02, step=1.25, scale=0.82)
        _add_dougong_ring(m, cx - 2.55, cx + 2.55, cy - 2.55, cy + 2.55, 20.88, step=1.28, scale=0.72)

        # 3. Tier 1: Lower half-slope waist eaves (下层半坡腰檐 Z=15.80..17.60)
        eave_pad = 1.25
        m.loft(
            TILE,
            [
                [(cx - half_c - eave_pad, cy - half_c - eave_pad, 15.80),
                 (cx + half_c + eave_pad, cy - half_c - eave_pad, 15.80),
                 (cx + half_c + eave_pad, cy + half_c + eave_pad, 15.80),
                 (cx - half_c - eave_pad, cy + half_c + eave_pad, 15.80)],
                [(cx - half_c + 0.2, cy - half_c + 0.2, 17.60),
                 (cx + half_c - 0.2, cy - half_c + 0.2, 17.60),
                 (cx + half_c - 0.2, cy + half_c - 0.2, 17.60),
                 (cx - half_c + 0.2, cy + half_c - 0.2, 17.60)],
            ],
        )
        # Lower eaves on X and Y asymmetric projections
        _gable_roof(m, cx + x_lo - 0.95, cx + x_hi + 0.95, cy - w_proj / 2 - 0.95, cy + w_proj / 2 + 0.95, 15.95, 18.20, along="X", ridge_inset=0.65)
        _gable_roof(m, cx - w_proj / 2 - 0.95, cx + w_proj / 2 + 0.95, cy + y_lo - 0.95, cy + y_hi + 0.95, 15.95, 18.20, along="Y", ridge_inset=0.65)

        # 4. Tier 2: Middle four-way xieshan projection roofs (二层四面歇山抱厦 Z=18.20..21.50)
        # Middle caihua clerestory neck
        m.box(CAIHUA, cx, cy, 17.60, 7.60, 7.60, 0.90)
        _gable_roof(m, cx + x_lo - 0.55, cx + x_hi + 0.55, cy - 2.65, cy + 2.65, 18.50, 21.50, along="X", ridge_inset=0.55)
        _gable_roof(m, cx - 2.65, cx + 2.65, cy + y_lo - 0.55, cy + y_hi + 0.55, 18.50, 21.50, along="Y", ridge_inset=0.55)

        # 5. Tier 3: Upper intersecting 4-gable xieshan roof (上层纵横相交四面显山歇山顶 Z=21.20..25.40)
        m.box(CAIHUA, cx, cy, 20.60, 5.20, 5.20, 0.70)
        _gable_roof(m, cx - 4.40, cx + 4.40, cy - 2.90, cy + 2.90, 21.30, 25.35, along="X", ridge_inset=0.45)
        _gable_roof(m, cx - 2.90, cx + 2.90, cy - 4.40, cy + 4.40, 21.30, 25.35, along="Y", ridge_inset=0.45)

        # 6. Copper gilded finial (铜鎏金宝顶, reaching exact Z=27.50 m per DPM 236522)
        m.loft(
            GOLD,
            [
                [(cx + r * cos(a * pi / 6), cy + r * sin(a * pi / 6), z) for a in range(12)]
                for z, r in [
                    (25.35, 0.52),
                    (25.75, 0.36),
                    (26.15, 0.44),
                    (26.65, 0.24),
                    (27.15, 0.14),
                    (27.50, 0.03),
                ]
            ],
        )

        m.finish(f"角楼_{tag}", group)


def _build_moat_and_banks(group):
    """Continuous single-ring moat water (Z=-0.75), battered inner/outer stone banks, and 4 gate bridges."""
    # 1. Continuous single-mesh moat water ring (no corner seam, zero Z-fighting with bed at -1.50)
    m_w = Mesh()
    # 4 corner-chamfered or mitered quads forming a closed ring (single mesh, 16 verts, 4 top + 4 bottom + walls)
    ix, iy = MOAT_IN_X, MOAT_IN_Y
    ox, oy = MOAT_OUT_X, MOAT_OUT_Y
    # Build 4 mitered trapezoidal ring segments sharing exact miter coordinates -> zero overlap!
    segs = [
        [(-ox, -oy), ( ox, -oy), ( ix, -iy), (-ix, -iy)],  # South
        [( ox, -oy), ( ox,  oy), ( ix,  iy), ( ix, -iy)],  # East
        [( ox,  oy), (-ox,  oy), (-ix,  iy), ( ix,  iy)],  # North
        [(-ox,  oy), (-ox, -oy), (-ix, -iy), (-ix,  iy)],  # West
    ]
    for quad in segs:
        m_w.loft(
            WATER,
            [
                [(x, y, MOAT_Z - 0.15) for x, y in quad],
                [(x, y, MOAT_Z) for x, y in quad],
            ],
        )
    m_w.finish("筒子河水体", group)

    # 2. Inner and outer battered stone revetments (石砌收分驳岸 + 压顶条石 + 水下坡脚)
    m_b = Mesh()
    # Inner bank: along X=±398, Y=±502 (revetment sits on inner edge, sloping into water by 0.45 m)
    for side_x, side_y, p0, p1, nx, ny in [
        # Inner south, north, east, west
        (0, -1, (-ix, -iy), ( ix, -iy),  0, -1),
        (0,  1, ( ix,  iy), (-ix,  iy),  0,  1),
        (1,  0, ( ix, -iy), ( ix,  iy),  1,  0),
        (-1, 0, (-ix,  iy), (-ix, -iy), -1,  0),
        # Outer south, north, east, west (normals point inward toward water)
        (0, -1, ( ox, -oy), (-ox, -oy),  0,  1),
        (0,  1, (-ox,  oy), ( ox,  oy),  0, -1),
        (1,  0, ( ox,  oy), ( ox, -oy), -1,  0),
        (-1, 0, (-ox, -oy), (-ox,  oy),  1,  0),
    ]:
        # Cross section along segment p0->p1: back is -n*0.80, top water-face is 0, bottom toe is +n*0.45
        (x0, y0), (x1, y1) = p0, p1
        r_start = [
            (x0 - nx * 0.80, y0 - ny * 0.80, MOAT_BED_Z),
            (x0 + nx * 0.45, y0 + ny * 0.45, MOAT_BED_Z),
            (x0,             y0,             0.05),
            (x0 - nx * 0.80, y0 - ny * 0.80, 0.05),
        ]
        r_end = [
            (x1 - nx * 0.80, y1 - ny * 0.80, MOAT_BED_Z),
            (x1 + nx * 0.45, y1 + ny * 0.45, MOAT_BED_Z),
            (x1,             y1,             0.05),
            (x1 - nx * 0.80, y1 - ny * 0.80, 0.05),
        ]
        m_b.loft("Moat_Stone", [r_start, r_end])
        # Coping stone strip along top of revetment (Z=0.05..0.18)
        c_start = [
            (x0 - nx * 0.55, y0 - ny * 0.55, 0.05),
            (x0 + nx * 0.05, y0 + ny * 0.05, 0.05),
            (x0 + nx * 0.05, y0 + ny * 0.05, 0.18),
            (x0 - nx * 0.55, y0 - ny * 0.55, 0.18),
        ]
        c_end = [
            (x1 - nx * 0.55, y1 - ny * 0.55, 0.05),
            (x1 + nx * 0.05, y1 + ny * 0.05, 0.05),
            (x1 + nx * 0.05, y1 + ny * 0.05, 0.18),
            (x1 - nx * 0.55, y1 - ny * 0.55, 0.18),
        ]
        m_b.loft(ASHLAR, [c_start, c_end])

    # 4 corner chamfered revetment piers (inner & outer corners)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m_b.box("Moat_Stone", sx * (ix - 0.3), sy * (iy - 0.3), MOAT_BED_Z, 2.4, 2.4, 1.68)
            m_b.box("Moat_Stone", sx * (ox + 0.3), sy * (oy + 0.3), MOAT_BED_Z, 2.4, 2.4, 1.68)
    m_b.finish("筒子河石砌驳岸", group)

    # 3. Four 3-arch stone moat bridges with abutments and marble balustrades
    bridges = [
        ("神武门护城河桥", 0.0,  528.0, 0.0,    20.0, 56.0),
        ("午门南护城河桥", 0.0, -528.0, 0.0,    20.0, 56.0),
        ("东华门护城河桥", 424.0, -220.0, pi/2, 16.0, 56.0),
        ("西华门护城河桥",-424.0, -220.0, pi/2, 16.0, 56.0),
    ]
    for name, bx, by, yaw, width, span in bridges:
        m = Mesh()
        half_l = span / 2.0  # 28.0 m (moat is 52 m wide, 2 m abutment embed each side)
        # 2 stone abutments + 2 intermediate piers rising from moat bed (-1.50)
        for py in (-half_l + 2.5, -9.0, 9.0, half_l - 2.5):
            pw = 5.0 if abs(py) > 20 else 3.2
            m.box("Moat_Stone", 0.0, py, MOAT_BED_Z, width + 0.8, pw, 1.85)
        # Smooth arched bridge deck (3-span subtle crown: ends Z=0.10, midspan Z=0.85)
        n_st = 28
        ys = [-half_l + i * span / n_st for i in range(n_st + 1)]
        def _deck_z(s):
            t = s / half_l
            return 0.10 + 0.75 * (1.0 - t * t)
        def _soffit_z(s):
            # 3 arches between piers at -25.5, -9, +9, +25.5
            for a, b in [(-23.0, -10.6), (-7.4, 7.4), (10.6, 23.0)]:
                if a <= s <= b:
                    u = (s - (a + b) / 2.0) / ((b - a) / 2.0)
                    return -0.55 + 0.90 * (1.0 - u * u)
            return -0.55
        m.loft(
            ASHLAR,
            [
                [(-width/2, y, _soffit_z(y)), (width/2, y, _soffit_z(y)), (width/2, y, _deck_z(y)), (-width/2, y, _deck_z(y))]
                for y in ys
            ],
        )
        # Marble balustrades & posts on both sides
        for side in (-1, 1):
            ux = side * (width / 2.0 - 0.25)
            m.loft(
                STONE,
                [
                    [(ux - 0.16, y, _deck_z(y)), (ux + 0.16, y, _deck_z(y)), (ux + 0.16, y, _deck_z(y) + 0.92), (ux - 0.16, y, _deck_z(y) + 0.92)]
                    for y in ys
                ],
            )
            for k in range(15):
                py = -half_l + 1.0 + k * (span - 2.0) / 14.0
                m.box(STONE, ux, py, _deck_z(py), 0.38, 0.38, 1.18)
        T = Matrix.Translation((bx, by, 0.0)) @ Matrix.Rotation(yaw, 4, "Z")
        m.finish(name, group, T)


def _build_moat_culverts(group):
    """Four stone-arched moat sluice culverts with bronze/iron grate bars (筒子河涵洞与铁栅闸口)."""
    # (name, x, y, yaw) -- yaw=0 faces along Y (south/north bank), yaw=pi/2 faces along X (east/west bank)
    culverts = [
        ("西北进水涵洞闸口", -MOAT_IN_X,  420.0, pi / 2.0),
        ("东南出水涵洞闸口",  MOAT_IN_X, -420.0, pi / 2.0),
        ("午门西涵洞闸口",       -56.0, -MOAT_IN_Y, 0.0),
        ("午门东涵洞闸口",        56.0, -MOAT_IN_Y, 0.0),
    ]
    for name, cx, cy, yaw in culverts:
        m = Mesh()
        # Stone arch surround piers (width 4.8 m, depth 1.8 m, Z=-1.50..0.38)
        for sx in (-1.90, 1.90):
            m.box("Moat_Stone", sx, 0.0, MOAT_BED_Z, 1.00, 1.80, 1.88)
        # Arch lintel & granite coping stone (Z=-0.05..0.38)
        m.box(ASHLAR, 0.0, 0.0, -0.05, 5.20, 2.00, 0.43)
        # Recessed sluice sill at moat bed
        m.box("Moat_Stone", 0.0, 0.0, MOAT_BED_Z, 3.00, 1.60, 0.30)
        # 7 vertical iron/bronze sluice grate bars (铁栅水闸, Z=-1.20..-0.05) + 2 horizontal tie bars
        for i in range(7):
            bx = -1.20 + i * 0.40
            m.box("Gate_Bronze", bx, 0.0, -1.20, 0.07, 0.07, 1.15)
        for bz in (-0.95, -0.35):
            m.box("Gate_Bronze", 0.0, 0.0, bz, 2.85, 0.09, 0.08)
        T = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(yaw, 4, "Z")
        m.finish(name, group, T)


def apply(master, group):
    _ensure_materials()

    # 1. Remove old unbattered curtain wall blocks, floating parapet strips, corner plinths
    def old_wall(p):
        # 8 main wall segments (z=5, h=10, w or d == 8.4)
        if abs(p.z - 5.0) < 0.05 and abs(p.h - 10.0) < 0.05 and (abs(p.w - 8.4) < 0.05 or abs(p.d - 8.4) < 0.05):
            return True
        # 16 floating parapet strips (z=10.9, h=1.1, w or d == 0.7)
        if abs(p.z - 10.9) < 0.05 and abs(p.h - 1.1) < 0.05 and (abs(p.w - 0.7) < 0.05 or abs(p.d - 0.7) < 0.05):
            return True
        # 4 corner bastions (z=5.25, h=10.5, w=20, d=20)
        if abs(p.z - 5.25) < 0.05 and abs(p.h - 10.5) < 0.05 and abs(p.w - 20.0) < 0.05 and abs(p.d - 20.0) < 0.05:
            return True
        return False

    removed_red = edit("OuterDefenses_red_wall", old_wall)
    assert removed_red == (8 + 16 + 4) * 8, f"Expected 224 verts removed from OuterDefenses_red_wall, got {removed_red}"

    # Remove 8 old wall top yellow-tile strips (z=10.35, h=0.7, w or d == 7.0)
    removed_tile = edit(
        "OuterDefenses_yellow_tile",
        lambda p: abs(p.z - 10.35) < 0.05 and abs(p.h - 0.7) < 0.05 and (abs(p.w - 7.0) < 0.05 or abs(p.d - 7.0) < 0.05),
    )
    assert removed_tile == 8 * 8, f"Expected 64 verts removed from OuterDefenses_yellow_tile, got {removed_tile}"

    # Remove 4 old moat bridge slabs + 8 curb strips from OuterDefenses_marble
    removed_marble = edit(
        "OuterDefenses_marble",
        lambda p: p.z < 1.0 and (p.w > 50 or p.d > 50),
    )
    assert removed_marble == 12 * 8, f"Expected 96 verts removed from OuterDefenses_marble, got {removed_marble}"

    # Remove old 4-piece moat water object
    old_water = bpy.data.objects.get("OuterDefenses_water")
    if old_water:
        bpy.data.objects.remove(old_water, do_unlink=True)

    # 2. Build new battered curtain walls, battlements, inner parapets, drainage, bastions, ramps
    wall_group = group(master, "B9_城墙与马道")
    for name, axis, coord, start, end, out_sign in WALL_RUNS:
        _build_wall_run(wall_group, name, axis, coord, start, end, out_sign)
    _build_corner_bastions(wall_group)
    _build_ramps(wall_group)

    # 3. Rebuild 4 asymmetric corner towers in V10_CornerTowers (preserving module ownership)
    ct_group = bpy.data.collections["V10_CornerTowers"]
    _rebuild_corner_towers(ct_group)

    # 4. Build continuous moat water, battered stone revetments, and 4 arched bridges
    moat_group = group(master, "C0_筒子河与桥台")
    _build_moat_and_banks(moat_group)
    _build_moat_culverts(moat_group)
