"""The three rear palaces, ca. 1780. Keep the mapped plinths and Qianqing unchanged."""

from math import cos, pi, sin

from audience import beam, ceiling, tablet
from ceramics import chiwen, oval
from dragonwork import FOIL, GILT, LAC, line, spiral
from geometry import Mesh, edit
from halls import column, relocate_plaque
from imperial_hall import BRASS
from joinery import PAPER, SILK, WOOD, ZITAN, copy, part, pose, seat, table
from roofs import DARK, RED, RIDGE, STONE, WALL, brackets, finial, skirt, turn
from woodwork import board, paving, steps, wall

F = 3.062
B = 46 / 9


def clear():
    # Delete connected components only within the two original envelopes.
    for kind in [
        "red_wall",
        "red_wood",
        "window_paper",
        "yellow_tile",
        "yellow_ridge",
        "caihua",
        "gold",
        "plaque_blue",
    ]:

        def old(p, kind=kind):
            if not (
                (abs(p.x) < 14 and abs(p.y - 252) < 14) or (abs(p.x) < 27 and abs(p.y - 296) < 14)
            ):
                return False
            if kind in ("gold", "plaque_blue"):
                return 250 < p.y < 254 or 284 < p.y < 285
            if kind == "red_wood":
                return p.h < 5 or abs(abs(p.x) - 23) < 0.005 and 288 < p.y < 304
            return True

        assert edit("InnerCourt_" + kind, old) > 0

    def stone(p):
        # The avenue already fills this volume up to 2.50 m. Replace the buried stair with its exposed landing.
        if (
            312.0 < p.y < 316
            and abs(p.x) < 3.6
            and (abs(p.w - 6.2) < 0.01 or abs(p.w - 0.42) < 0.01)
        ):
            return True
        if abs(abs(p.x) - 23) < 0.005 and 288 < p.y < 304 and abs(p.h - 0.28) < 0.01:
            return True
        if abs(p.d - 169) < 0.002 and abs(p.w - 0.32) < 0.005:
            return True
        return abs(p.x) < 7 and any(abs(p.y - n) < 0.02 for n in (236.22, 267.78, 280.22))

    assert edit("InnerCourt_marble", stone) > 0


def links(g):
    m = Mesh()
    for s in [-1, 1]:
        # Interrupt only the railings between terrace copings, keeping the continuous 2.50 m walk below.
        for lo, hi in [(153.002, 185.418), (224.002, 235.848), (268.152, 279.848), (312.152, 321.998)]:
            m.box(STONE, s * 6.8, (lo + hi) / 2, 2.501, 0.32, hi - lo, 0.899)
        for y, spans in [
            (236.22, [(6.977, 11.118), (11.382, 15.618)]),
            (267.78, [(6.977, 11.118), (11.382, 15.618)]),
            (280.22, [(6.977, 10.926), (11.190, 15.349), (15.613, 19.772), (20.036, 24.195), (24.459, 28.618)]),
        ]:
            for xa, xb in spans:
                m.box(STONE, s * (xa + xb) / 2, y, 2.601, xb - xa, 0.24, 0.949)
            m.box(STONE, s * 6.8, y, 2.601, 0.35, 0.35, 1.239)
    for y in [235.60, 268.40, 279.60, 312.40]:
        m.box(STONE, 0, y, 2.501, 8.26, 0.48, 0.099)
    m.finish("后三宫·连台收口与栏端", g)
    for s in [-1, 1]:
        a = pi if s > 0 else 0
        steps(g, "交泰·接阶" + str(s), pose(0, 252 + s * 11.8, 2.6, a), 5.67)
    steps(g, "坤宁·东次接阶", pose(B, 284.7, 2.6), 3.93)
    steps(g, "坤宁·北廊接阶", pose(0, 307.3, 2.6, pi), 4.02)


def crown(g, k):
    m = Mesh()
    skirt(m, 13.645, 13.645, 0.28, 0.28, 10.496, 7.48, 0.75)
    finial(m, 0, 0, 17.96, 1.03)
    brackets(m, 11, 11, 10.496, 1.58, 1.57, 2)
    m.box(DARK, 0, 0, 9.238, 22.21, 22.21, 0.895)
    m.finish("交泰·四角攒尖与金顶", g, pose(0, 252, 0))
    m = Mesh()
    skirt(m, 26.168, 13.668, 19.74, 8.36, 11.39, 1.32, 0.74)
    brackets(m, 23, 10.5, 11.39, 1.628, 1.606, 2)
    m.box(LAC, 0, 0, 10.18, 46.17, 21.19, 0.856)
    m.box(RED, 0, 0, 12.644, 39.56, 16.80, 1.887)
    brackets(m, 19.78, 8.4, 14.674, 1.108, 1.54, 2)
    skirt(m, 23.106, 11.726, 12.05, 0.163, 14.674, 6.384, 0.57)
    m.box(RIDGE, 0, 0, 20.958, 24.45, 0.451, 0.673)
    m.box(RIDGE, 0, 0, 21.62, 24.5, 0.52, 0.11)
    relocate_plaque(m, pose(0, 296, 0), "坤宁宫", -9.04, 13.46, 3.8)
    for i in [-1, 1]:
        m.box(DARK, i * 1.46, -8.72, 13.18, 0.191, 0.645, 0.49)
    m.finish("坤宁·重檐庑殿与正脊", k, pose(0, 296, 0))


def clock(g):
    m = Mesh()
    for z, w, d, h, mat in [
        (0, 1.49, 0.84, 0.187, ZITAN),
        (0.187, 1.29, 0.673, 2.506, WOOD),
        (2.693, 1.5, 0.88, 0.144, GILT),
        (2.837, 1.41, 0.763, 0.106, ZITAN),
    ]:
        m.box(mat, 0, 0, z, w, d, h)
    m.box(ZITAN, 0, -0.337, 0.32, 1.136, 0.069, 2.295)
    for s in [-1, 1]:
        m.box(GILT, s * 0.526, -0.375, 0.429, 0.037, 0.019, 1.089)
        spiral(m, s * 0.43, -0.384, 2.495, 0.082, s)
    oval(m, PAPER, (0, -0.377, 2.046), (0.431, 0.04, 0.431), 32)
    for i in range(12):
        a = i * pi / 6
        line(m, [(r * sin(a), -0.426, 2.046 + r * cos(a)) for r in [0.314, 0.389]], 0.015, ZITAN)
    for dx, dz in [(0.21, 0.164), (-0.114, 0.245)]:
        line(m, [(0, -0.44, 2.046), (dx, -0.44, 2.046 + dz)], 0.02, ZITAN)
    line(m, [(0, -0.392, 1.55), (0, -0.392, 0.84)], 0.022, GILT)
    oval(m, GILT, (0, -0.399, 0.796), (0.19, 0.038, 0.19), 24)
    part(m, g, "交泰·西自鸣钟", pose(-6.14, 251.88, F), "钟", [(0, 0)])
    m = Mesh()
    for j in range(4):
        x = (j - 1.5) * 0.558
        h = 0.28 + j * 0.59
        m.box(ZITAN, x, 0, 0, 0.53, 0.57, h)
        m.box(GILT, x, 0, h, 0.553, 0.593, 0.036)
        turn(
            m,
            BRASS,
            x,
            0,
            [
                (h + 0.036, 0.196),
                (h + 0.092, 0.218),
                (h + 0.521, 0.242),
                (h + 0.544, 0.255),
                (h + 0.575, 0.255),
                (h + 0.59, 0.228),
                (h + 0.555, 0.218),
                (h + 0.106, 0.191),
            ],
            24,
        )
        if j:
            line(
                m,
                [(x - 0.20, 0, h + 0.18), (x - 0.55, 0, h + 0.13), (x - 0.55, 0, h + 0.068)],
                0.026,
                BRASS,
            )
    turn(m, FOIL, -0.837, 0, [(0.398, 0.022), (1.47, 0.022)], 8)
    part(m, g, "交泰·东铜壶刻漏", pose(6.11, 251.88, F), "漏", [(s * 0.837, 0) for s in [-1, 1]])


def seals(g):
    # Single board screen, seal tables placed around the seat, a separate case for each.
    table_z = 0.934
    table(g, "交泰·后案", pose(0, 257.104, F), 5.76, 0.94, table_z)
    places = [(i * 0.574, 257.104, "后案") for i in range(-4, 5)]
    for s, key in [(1, "东案"), (-1, "西案")]:
        table(g, "交泰·" + key, pose(s * 4.67, 255.21, F, pi / 2), 5.28, 0.95, table_z)
        places.extend([(s * 4.67, 255.21 + 0.573 * (i - 3.5), key) for i in range(8)])
    m = Mesh()
    for z, w, h, mat in [
        (0, 0.458, 0.053, FOIL),
        (0.053, 0.425, 0.249, GILT),
        (0.302, 0.465, 0.045, FOIL),
        (0.347, 0.404, 0.044, GILT),
    ]:
        m.box(mat, 0, 0, z, w, w, h)
    for i in [-1, 1]:
        spiral(m, i * 0.079, -0.217, 0.179, 0.063, i)
    turn(m, FOIL, 0, 0, [(0.391, 0.045), (0.454, 0.049), (0.474, 0.027)], 12)
    for i, (x, y, key) in enumerate(places, 1):
        T = pose(x, y, F + table_z)
        name = "交泰·宝盝" + str(i).zfill(2)
        if i == 1:
            first = part(m, g, name, T, "宝盝", [(0, 0)])
            ob = first
        else:
            ob = copy(g, first, name, T)
        ob["承体"] = "交泰·" + key


def jiaotai(g):
    paving(g, "交泰", pose(0, 252, F), 18.12, 18.12, 29, 29)
    ceiling(g, "交泰", 252, 9.05, 18, 18, 12, 12)
    m = Mesh()
    for i, side in enumerate("南东北西"):
        A = pose(0, 252, F, i * pi / 2)
        for j in range(-1, 2):
            wall(
                g,
                "交泰" + side + str(j) + "·",
                A @ pose(6 * j, -9, 0),
                6,
                9.1 - F,
                "开" if i in [0, 2] and j == 0 else "窗",
            )
    for s in [-1, 1]:
        for t in [-1, 1]:
            column(m, 3 * s, 252 + 3 * t, F, 9, 0.286)
        beam(g, "交泰·横枋" + str(s), pose(0, 252 + s * 3, 9.02), 18)
        beam(g, "交泰·纵枋" + str(s), pose(s * 3, 252, 9.02, pi / 2), 18)
    m.finish("交泰·内柱", g)
    m = Mesh()
    m.box(ZITAN, 0, 0, 0, 3.926, 2.766, 0.224)
    m.box(GILT, 0, 0, 0.224, 3.98, 2.8, 0.058)
    m.box(ZITAN, 0, -1.57, 0, 2.262, 0.38, 0.143)
    part(m, g, "交泰·座台", pose(0, 252.3, F), "地平", [(0, 0)])
    seat(g, "交泰·御座", pose(0, 252.3, F + 0.282))["承体"] = "交泰·座台"
    m = Mesh()
    m.box(ZITAN, 0, 0, 0, 3.164, 0.19, 2.987)
    m.box(GILT, 0, 0, 2.912, 3.254, 0.225, 0.101)
    m.box(LAC, 0, -0.092, 0.217, 2.84, 0.027, 2.541)
    for s in [-1, 1]:
        m.box(GILT, s * 1.473, 0, 0.032, 0.057, 0.223, 2.883)
        m.box(FOIL, 0, 0, 1.49 + s * 1.237, 2.93, 0.224, 0.026)
        for j in range(-3, 4):
            spiral(m, j * 0.367, -0.119, 1.49 + s * 1.075, 0.11, s)
    part(m, g, "交泰·单板座屏", pose(0, 253.239, F + 0.282), "板屏", [(0, 0)])["承体"] = (
        "交泰·座台"
    )
    tablet(g, "交泰·无为额", 0, 254.743, 8.214, 2.78, 1.212, "無為")
    seals(g)
    clock(g)


def kunning(k):
    # Change the two mountain runs from four intervals to five, holding the four corners.
    m = Mesh()
    for s in [-1, 1]:
        for j in [-1.5, -0.5, 0.5, 1.5]:
            column(m, s * 23, 296 + j * 4.2, 3, 9.88, 0.369)
        m.box(WALL, s * 22.934, 296, 3, 0.222, 16.24, 7.19)
        for j in range(-4, 5):
            wall(
                k,
                ("坤宁南" if s < 0 else "坤宁北") + str(j) + "·",
                pose(j * B, 296 + 8 * s, F, pi if s > 0 else 0),
                B,
                10.01 - F,
                "板门" if s < 0 and j == 1 else "吊搭",
            )
        beam(k, "坤宁·贯枋" + str(s), pose(0, 296 + s * 6, 9.936), 45.93)
    m.finish("坤宁·五进深侧柱与山墙", k)
    m = Mesh()
    for i, x in enumerate([-3.5 * B, -1.5 * B, 1.5 * B, 3.5 * B]):
        beam(k, "坤宁·内梁" + str(i), pose(x, 296, 9.936, pi / 2), 16)
        for s in [-1, 1]:
            column(m, x, 296 + s * 6, F, 9.946, 0.338)
    m.finish("坤宁·内柱", k)
    paving(k, "坤宁", pose(0, 296, F), 46, 16.21, 73, 27)
    ceiling(k, "坤宁", 296, 9.992, 46, 16, 32, 12)
    for idx, x in enumerate([-3.5 * B, 1.5 * B, 3.5 * B]):
        m = Mesh()
        for s in [-1, 1]:
            m.box(WOOD, 0, s * 4.566, 0, 0.158, 6.866, 6.93)
            m.box(RED, 0, s * 1.114, 0, 0.231, 0.131, 4.458)
            for j in range(6):
                m.box(ZITAN, 0, s * (1.38 + 1.26 * j), 0.212, 0.177, 0.044, 4.169)
        m.box(RED, 0, 0, 4.321, 0.176, 2.36, 2.61)
        part(m, k, "坤宁·分室" + str(idx), pose(x, 296, F), "隔墙")
        board(
            k,
            "坤宁隔门" + str(idx),
            pose(x, 296, F + 0.021, pi / 2 if idx == 0 else -pi / 2),
            1.92,
            4.26,
            True,
        )
    m = Mesh()
    for x in [-3.63, 3.63]:
        for y in [-1.55, 1.55]:
            m.box(RED, x, y, 0, 0.177, 0.177, 3.23)
    m.box(WOOD, 0, 0, 3.21, 7.75, 3.55, 0.152)
    for i in range(21):
        m.box(ZITAN, 0.36 * (i - 10), -1.718, 3.362, 0.061, 0.061, 0.75)
    m.box(RED, 0, -1.718, 4.09, 7.74, 0.096, 0.094)
    m.box(GILT, 0, -1.718, 4.181, 7.75, 0.103, 0.021)
    part(
        m,
        k,
        "坤宁·东暖阁上层",
        pose(12.71, 301.78, F),
        "阁台",
        [(x, y) for x in [-3.63, 3.63] for y in [-1.55, 1.55]],
    )
    tablet(k, "坤宁·东阁额", 12.71, 299.957, F + 3.694, 2.24, 0.736, "福德相")
    # East sleeping area is separate from the ritual room; no temporary wedding scene.
    table(k, "坤宁·东室案", pose(12.72, 300.13, F), 2.65, 0.887, 0.886)
    m = Mesh()
    for x in [-0.95, 0.95]:
        for y in [-0.798, 0.798]:
            m.box(ZITAN, x, y, 0, 0.145, 0.145, 2.563)
    m.box(WOOD, 0, 0, 0.306, 2.121, 1.77, 0.251)
    m.box(SILK, 0, 0, 0.557, 1.751, 1.451, 0.119)
    m.box(ZITAN, 0, 0, 2.54, 2.24, 1.937, 0.18)
    m.box(GILT, 0, 0, 2.658, 2.255, 1.944, 0.033)
    part(
        m,
        k,
        "坤宁·东暖阁帐床",
        pose(15.67, 298.82, F),
        "床",
        [(x, y) for x in [-0.95, 0.95] for y in [-0.798, 0.798]],
    )
    # North, west and south join into one U-shaped platform, foot wall kept clear.
    for tag, x, y, w, d in [
        ("南", -6.75, 289.144, 17.078, 1.99),
        ("北", -6.75, 302.856, 17.078, 1.99),
        ("西", -16.423, 296, 2.220, 15.702),
    ]:
        m = Mesh()
        m.box(WOOD, 0, 0, 0, w, d, 0.534)
        m.box(ZITAN, 0, 0, 0.534, w + 0.024, d + 0.024, 0.05)
        m.box(SILK, 0, 0, 0.584, w - 0.118, d - 0.092, 0.022)
        for j in range(1, 10):
            if w > d:
                m.box(ZITAN, w * (j / 10 - 0.5), 0, 0.041, 0.041, d + 0.013, 0.463)
            else:
                m.box(ZITAN, 0, d * (j / 10 - 0.5), 0.041, w + 0.013, 0.041, 0.463)
        part(m, k, "坤宁·" + tag + "炕", pose(x, y, F), "炕", [(0, 0)])
    for i, x in enumerate([-13.564, -6.75]):
        m = Mesh()
        m.box(ZITAN, 0, 0, 0, 1.741, 0.696, 1.541)
        m.box(WOOD, 0, 0, 1.54, 1.847, 0.756, 0.082)
        for s in [-1, 1]:
            m.box(LAC, s * 0.411, -0.362, 0.121, 0.79, 0.056, 1.312)
            oval(m, GILT, (s * 0.116, -0.398, 0.802), (0.073, 0.026, 0.073), 10)
            for j in [-1, 1]:
                spiral(m, s * 0.412, -0.399, 0.801 + 0.33 * j, 0.135, s)
        part(m, k, "坤宁·北炕柜" + str(i), pose(x, 302.916, F + 0.606), "柜", [(0, 0)])[
            "承体"
        ] = "坤宁·北炕"
    m = Mesh()
    m.box(ZITAN, 0, 0, 0, 2.326, 1.251, 0.126)
    m.box(SILK, 0, 0, 0.126, 2.163, 1.137, 0.112)
    m.box(WOOD, 0, 0.551, 0.126, 2.245, 0.12, 0.59)
    for s in [-1, 1]:
        m.box(WOOD, s * 1.074, 0, 0.122, 0.104, 1.071, 0.343)
    part(m, k, "坤宁·西南北向榻", pose(-13.38, 289.08, F + 0.606, pi), "榻", [(0, 0)])["承体"] = (
        "坤宁·南炕"
    )
    table(k, "坤宁·西案", pose(-14.16, 296, F, pi / 2), 3.271, 0.875, 0.914)
    m = Mesh()
    m.box(DARK, 0, 0, 0, 4.346, 1.74, 0.881)
    m.box(STONE, 0, 0, 0.881, 4.407, 1.802, 0.074)
    for j in [-1, 0, 1]:
        m.box(ZITAN, j * 1.399, -0.874, 0.156, 0.68, 0.05, 0.42)
        m.box(BRASS, j * 1.399, -0.906, 0.231, 0.533, 0.05, 0.264)
        turn(
            m,
            BRASS,
            j * 1.399,
            0,
            [
                (0.952, 0.412),
                (1.085, 0.55),
                (1.137, 0.622),
                (1.176, 0.617),
                (1.176, 0.563),
                (1.087, 0.518),
                (0.974, 0.378),
                (0.967, 0.067),
            ],
            28,
        )
    part(m, k, "坤宁·后檐三锅灶", pose(B, 302.78, F), "灶", [(0, 0)])
    m = Mesh()
    for s in [-1, 1]:
        chiwen(m, s)
    m.points = [(x * 0.835, y * 0.788, 21.071 + (z - 31.65) * 0.72) for x, y, z in m.points]
    m.finish("坤宁·正脊两吻", k, pose(0, 296, 0))


def apply(master, group):
    clear()
    g = group(master, "A1_交泰殿")
    k = group(master, "A2_坤宁宫")
    links(group(master, "A3_后三宫连台"))
    crown(g, k)
    jiaotai(g)
    kunning(k)
