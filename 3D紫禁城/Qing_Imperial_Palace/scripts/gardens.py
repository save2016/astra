"""Three garden precincts, with an independent central range east of the retirement garden."""

from math import cos, pi, sin
from random import Random

import bpy
from audience import tablet
from ceramics import stroke
from garden import BARK, LEAF, TIP, crag, spray
from geometry import Mesh, material
from halls import bays, column
from joinery import copy, part, pose
from mathutils import Matrix, Vector
from precinct import Kit, fence, flight, gate, window
from roofs import (
    BLUE,
    BRICK,
    CAP,
    DARK,
    GOLD,
    JADE,
    RED,
    RIDGE,
    STONE,
    TILE,
    brackets,
    finial,
    saddle,
    skirt,
    turn,
    xieshan,
)

Z = 0.12
C = -342
Q = 246
M = 295
PURPLE = "亭瓦·葡萄紫"
CYAN = "剪边·孔雀蓝"


def sign(g, name, x, y, z, a=0, caption=None):
    # Keep the original 13 text objects and their packaged font. Move the whole plaque.
    o = next(a for a in bpy.context.scene.objects if a.name.startswith("Plaque_" + name + "_"))
    T = pose(x, y, z, a)
    body = caption or name
    o.data.body = body
    w = max(2.11, len(body) * 0.556)
    m = Mesh()
    m.box(GOLD, 0, 0, -0.353, w, 0.137, 0.706)
    m.box(BLUE, 0, -0.066, -0.297, w - 0.131, 0.071, 0.594)
    for s in [-1, 1]:
        m.box(DARK, s * (w / 2 - 0.244), 0.239, -0.095, 0.066, 0.454, 0.16)
    m.finish(name + "·旧额新框", g, T)
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    bpy.context.view_layer.update()
    pts = [Vector(p) for p in o.bound_box]
    lo, hi = [Vector([fn(a) for a in zip(*pts)]) for fn in [min, max]]
    k = min((w - 0.3) / (hi.x - lo.x), 0.467 / (hi.y - lo.y))
    o.matrix_world = (
        T
        @ pose(0, -0.117, 0)
        @ Matrix.Rotation(pi / 2, 4, "X")
        @ Matrix.Diagonal((k, k, 0.16, 1))
        @ Matrix.Translation(-(lo + hi) / 2)
    )


def roof_colors(m, first, a, b, inside, edge):
    for mat in [inside, edge]:
        if mat not in m.slots:
            m.slots.append(mat)
    for j in range(first, len(m.faces)):
        if m.slots[m.indices[j]] in (TILE, CAP, RIDGE):
            limit = max(max(abs(m.points[q][0]) / a, abs(m.points[q][1]) / b) for q in m.faces[j])
            m.indices[j] = m.slots.index(edge if limit > 0.882 else inside)


def curve(m, a, b, z, rise, green):
    start = len(m.faces)
    u = b * 0.43
    skirt(m, a, b, a - u, b - u, z, rise * 0.42, 0.433)
    saddle(m, a - u, b - u, z + rise * 0.42, rise * 0.58, rolled=True, joined=True)
    roof_colors(m, start, a, b, JADE if green else TILE, TILE if green else JADE)


def stacks(g, name, T, w, d, n, levels=1, open_sides=False, green=True, hiptop=False):
    m = Mesh()
    for j in range(levels):
        low = 0.57 + j * 4.39
        h = low + 4.52
        if j == 0:
            m.box(STONE, 0, 0, 0, w + 1.051, d + 1.056, low)
            flight(m, 3.123, d / 2 + 0.528, low, 3)
        else:
            m.box(DARK, 0, 0, low - 0.183, w + 0.606, d + 0.614, 0.183)
        for x in bays(n, w):
            for s in [-1, 1]:
                column(m, x, d * s / 2, low, h - 0.624, 0.187)
        for s in [-1, 1]:
            for i in range(n):
                x = w * ((i + 0.5) / n - 0.5)
                if not open_sides and (i != n // 2 or j):
                    window(m, x, s * (d / 2 - 0.623), w / n, low, 3.58)
                elif open_sides and i != n // 2:
                    m.box(RED, x, s * d / 2, low + 0.366, w / n, 0.389, 0.117)
                    m.box(GOLD, x, s * d / 2, low + 3.222, w / n, 0.185, 0.067)
            if not open_sides:
                m.box(RED, w / 2 * s, 0, low, 0.199, d, 3.971)
        brackets(m, w / 2, d / 2, h, 0.993, 1.57)
        m.box(DARK, 0, 0, h - 0.699, w + 0.16, d + 0.16, 0.34)
        if j < levels - 1:
            skirt(
                m,
                w / 2 + 1.453,
                d / 2 + 1.4,
                w / 2 - 0.208,
                d / 2 - 0.266,
                h,
                0.87,
                0.281,
                open_centre=True,
            )
        elif name == "静怡轩":
            for i in (-1, 0, 1):
                q = Mesh()
                saddle(q, w / 2 + 0.48, (d + 2.31) / 6, h, 1.179, rolled=True)
                roof_colors(q, 0, w / 2 + 0.48, (d + 2.31) / 6, TILE, JADE)
                q.finish(name + f"·卷棚{i}", g, T @ pose(0, i * (d + 2.31) / 3, 0))
        elif hiptop:
            xieshan(m, w / 2 + 1.298, d / 2 + 1.379, h, d * 0.404, d * 0.291)
        else:
            curve(m, w / 2 + 1.283, d / 2 + 1.278, h, d * 0.336, green)
    ob = part(m, g, name, T, "楼轩", [(w / 2 * s, d / 2 * t) for s in [-1, 1] for t in [-1, 1]])
    ob["层数"] = levels


def tower(g, name, x, y, a=7.25, violet=False, top_dz=0.0, with_finial=True):
    m = Mesh()
    m.box(STONE, 0, 0, 0, a * 2 + 1.832, a * 2 + 1.832, 0.956)
    flight(m, 3.82, a + 0.916, 0.956, 5)
    width = a if violet else a * 0.735
    for j, (r, n, z, h) in enumerate(
        [(a, 3 if violet else 5, 0.956, 7.071), (width, 3, 7.29, 11.989 + top_dz)]
    ):
        if j:
            m.box(DARK, 0, 0, z - 0.243, a * 2 + 0.14, a * 2 + 0.14, 0.243)
        for t in [-1, 1]:
            for u in bays(n, 2 * r):
                column(m, u, t * r, z, h - 0.73, 0.211)
                if abs(u) < r - 0.01:
                    column(m, t * r, u, z, h - 0.73, 0.211)
            for i in range(n):
                u = (i - (n - 1) / 2) * 2 * r / n
                if i != n // 2 or j:
                    window(m, u, t * (r - 0.67), 2 * r / n, z, h - z - 1.03)
            m.box(RED, t * (r - 0.545), 0, z, 0.225, 2 * r - 1.21, h - z - 0.66)
        brackets(m, r, r, h, 1.03, 1.578)
        start = len(m.faces)
        b = r + 1.553
        skirt(
            m,
            b,
            b,
            0.157 if j else width - 0.22,
            0.157 if j else width - 0.22,
            h,
            4.011 if j else 1.181,
            0.492,
            open_centre=not j,
        )
        roof_colors(m, start, b, b, PURPLE if violet else TILE, CYAN if violet else "琉璃·霁蓝")
        if j and with_finial:
            finial(m, 0, 0, h + 3.982, 0.726)
    if not violet:
        m.box(DARK, 0, 0, 4.204, 2 * a - 1.365, 2 * a - 1.365, 0.214)
        for s in [-1, 1]:
            for j in range(21):
                m.box(
                    RED, s * (a - 0.529), (j - 10) * (a - 0.586) / 10, 7.29, 0.067, 0.067, 0.786
                )
            m.box(GOLD, s * (a - 0.529), 0, 8.062, 0.113, 2 * a - 1, 0.062)
    obj = part(
        m, g, name, pose(x, y, Z), "方阁", [(a * s, a * t) for s in [-1, 1] for t in [-1, 1]]
    )
    obj["层数"] = 2 if violet else 3


def grove(g, name, places):
    templates = {}
    rng = Random(1780)
    for i, (x, y) in enumerate(places):
        k = i % 2
        T = pose(x, y, Z, rng.random() * 6.28)
        key = name + "·柏" + str(i)
        if k in templates:
            copy(g, templates[k], key, T)
            continue
        m = Mesh()
        h = 5.72 + 0.821 * k
        turn(m, BARK, 0, 0, [(0, 0.341), (0.48, 0.207), (h * 0.77, 0.122), (h, 0.042)], 11)
        for j in range(20):
            u = j * 2.4
            length = 1.357 - 0.037 * j
            z = h * (0.304 + 0.033 * j)
            a = (0, 0, z)
            b = Vector((length * cos(u), length * sin(u), z + 0.77))
            stroke(m, BARK, [a, (b.x * 0.81, b.y * 0.81, z + 0.273), b], [0.079, 0.05, 0.022], 5)
            for t in [-0.25, 0.25]:
                spray(m, b + Vector((t, -t, 0)), 0.584, LEAF if j % 6 else TIP)
        spray(m, (0, 0, h + 0.201), 0.673, LEAF)
        templates[k] = part(m, g, key, T, "柏", [(0, 0)])


def boundary(g, label, x, y, w, d, gate_x, back=False):
    m = Mesh()
    m.box(BRICK, 0, 0, 0, w, d + 0.64, Z)
    for s in [-1, 1]:
        fence(m, s * w / 2, 0, d, 3.216, False)
        end = x + s * w / 2
        start = gate_x + 2.94 * s
        fence(m, (start + end) / 2 - x, -d / 2, abs(end - start), 3.216)
        if back:
            fence(m, s * (w / 4 + 1), d / 2, w / 2 - 2, 3.216)
    if not back:
        fence(m, 0, d / 2, w, 3.216)
    o_bd = m.finish(label + "·园地", g, pose(x, y, 0))
    if label == "乾隆园":
        for v in o_bd.data.vertices:
            if v.co.z < 0.0001:
                v.co.z = 0.0001
        o_bd.data.update()
    gate(g, label, pose(gate_x, y - d / 2, Z))


def raised_pond(g):
    # Allow water to continue below the bridge. The two spandrels run east-west.
    m = Mesh()
    m.box("River_Water", 0, 0, 0.124, 40.48, 7.99, 0.167)
    for s in [-1, 1]:
        m.box(STONE, s * 20.317, 0, Z, 0.286, 8.426, 0.344)
        for t in [-1, 1]:
            m.box(STONE, s * 12.56, t * 4.037, Z, 15.657, 0.267, 0.344)
    m.finish("临溪·通池", g, pose(C, 41, 0))
    m = Mesh()
    for s in [-1, 1]:
        m.box(STONE, 0, s * 3.599, Z, 9.588, 1.236, 1.246)
    m.loft(
        STONE,
        [
            [
                (x, 2.994 * cos(a), z)
                for x, z in [
                    (-4.792, 0.344 + 0.847 * sin(a)),
                    (4.792, 0.344 + 0.847 * sin(a)),
                    (4.792, 1.366),
                    (-4.792, 1.366),
                ]
            ]
            for a in [j * pi / 32 for j in range(33)]
        ],
    )
    for s in [-1, 1]:
        flight(m, 5.5, 4.217, 1.366, 8, s)
        for i in range(11):
            m.box(RED, s * 4.568, (i - 5) * 0.712, 1.366, 0.097, 0.097, 0.897)
        m.box(RED, s * 4.568, 0, 2.213, 0.145, 7.34, 0.154)
    m.finish("临溪·单券桥与接阶", g, pose(C, 41, 0))
    m = Mesh()
    for s in [-1, 1]:
        for x in [-3.73, -1.244, 1.244, 3.73]:
            column(m, x, s * 3.73, 0, 3.687, 0.173)
            if abs(x) < 3:
                column(m, s * 3.73, x, 0, 3.687, 0.173)
        for t in [-1, 1]:
            window(m, t * 2.472, s * 3.462, 2.431, 0, 3.46)
            b = Mesh()
            window(b, t * 2.472, s * 3.462, 2.431, 0, 3.46)
            b.finish(f"临溪·侧槛窗{s}_{t}", g, pose(C, 41, 1.366, pi / 2))
    brackets(m, 3.733, 3.733, 4.494, 1.011)
    start = len(m.faces)
    skirt(m, 5.16, 5.16, 0.14, 0.14, 4.494, 2.947, 0.413)
    roof_colors(m, start, 5.16, 5.16, TILE, JADE)
    part(
        m,
        g,
        "临溪亭",
        pose(C, 41, 1.366),
        "桥亭",
        [(3.73 * s, 3.73 * t) for s in [-1, 1] for t in [-1, 1]],
    )["承体"] = "临溪·单券桥与接阶"


def cining(g, kit):
    boundary(g, "慈宁园", C, 61, 50, 130, C, True)
    raised_pond(g)
    kit.hall(g, "咸若馆", pose(C, 89, Z), 18.7, 9.1, 5, "歇山", 0.89, 6.346)
    m = Mesh()
    saddle(m, 5.627, 2.328, 5.42, 1.62)
    for x in [-5.19, -1.73, 1.73, 5.19]:
        column(m, x, -1.451, 0, 5.183, 0.17)
    m.box(RED, 0, -1.471, 5.044, 10.63, 0.416, 0.281)
    m.finish("咸若馆抱厦", g, pose(C, 81.419, Z))
    sign(g, "咸若馆", C, 79.655, 5.134)
    stacks(g, "慈荫楼", pose(C, 115, Z), 28.14, 6, 7, 2)
    for s, key in [(-1, "吉云楼"), (1, "宝相楼")]:
        x = C + 18.45 * s
        stacks(g, key, pose(x, 90, Z, -s * pi / 2), 22.52, 5.45, 7, 2)
        sign(g, key, x - s * 3.173, 90, 8.692, -s * pi / 2)
        kit.hall(
            g,
            "延寿堂" if s < 0 else "含清斋",
            pose(C + s * 16.342, 65, Z),
            10.151,
            5,
            3,
            "硬山",
            0.37,
            4.79,
        )
    grove(
        g,
        "慈宁",
        [
            (C + s * x, y)
            for s in [-1, 1]
            for x, y in [
                (7, 6),
                (14, 12),
                (19, 21),
                (11, 26),
                (17, 32),
                (9, 49),
                (18, 53),
                (7, 67),
                (13, 99),
                (9, 105),
            ]
        ],
    )
    m = Mesh()
    for s in [-1, 1]:
        for i in range(4):
            crag(m, C + s * (5 + i * 2), 14 + i * 3, 0, 2.6, 2.4, 1.9 + 0.62 * i)
    m.finish("慈宁·叠石", g)


def jianfu(g, kit):
    x = -246
    boundary(g, "建福园", -284, 393, 114, 114, x)
    sign(g, "建福宫花园", x, 335.215, 4.326, caption="建福門")
    for label, y, w, d, b in [
        ("抚辰殿", 348, 20.54, 7.02, 5),
        ("建福宫", 368, 15.25, 6.728, 3),
        ("静怡轩", 409, 22.6, 7.59, 5),
    ]:
        stacks(g, label, pose(x, y, Z), w, d, b, green=False)
    sign(g, "静怡轩", x, 404.366, 4.572)
    stacks(g, "慧曜楼", pose(x, 436, Z), 19, 7, 5, 2)
    sign(g, "慧曜楼", x, 431.979, 8.793)
    tower(g, "惠风亭", x, 387, 4.092, True)
    tower(g, "延春阁", -296, 409, with_finial=False)
    stacks(g, "敬胜斋", pose(-302, 436, Z), 31.41, 6.442, 9)
    for j, label in enumerate(["凝晖堂", "妙莲华室", "碧琳馆"]):
        kit.hall(
            g, label, pose(-328, 383 + 18 * j, Z, pi / 2), 11.28, 5.48, 3, "卷棚", 0.546, 4.9
        )
    m = Mesh()
    for a, b in [(336, 394), (398, 450)]:
        fence(m, -267, (a + b) / 2, b - a, 3.282, False)
    m.box(RED, -267, 396, 2.994, 0.928, 4.01, 0.46)
    for j in range(9):
        crag(
            m,
            -306 + 2.61 * j,
            390 + 2.6 * sin(j),
            0,
            4.207,
            4.11,
            2.79 + 2.48 * abs(cos(0.53 * j)),
        )
    m.finish("建福·通园门与南山", g)
    grove(
        g,
        "建福",
        [
            (x + u, y)
            for u, y in [
                (-12, 340),
                (13, 356),
                (-11, 378),
                (11, 397),
                (-11, 424),
                (13, 427),
                (-32, 381),
                (-31, 414),
                (-65, 373),
                (-83, 363),
                (-41, 368),
                (-71, 418),
            ]
        ],
    )


def brook(g):
    # A carved, sinuous open channel. Generate the surrounding stone and the channel bed together.
    m = Mesh()
    m.box(STONE, 0, 0, 0, 7.7, 7.7, 0.639)
    flight(m, 3, 3.85, 0.639, 4)
    for side in [-1, 1]:
        for v in bays(3, 6.63):
            column(m, v, side * 3.315, 0.637, 4.1, 0.151)
            if abs(v) < 3:
                column(m, side * 3.315, v, 0.637, 4.1, 0.151)
    strip = []
    for i in range(81):
        t = i / 80
        x = 1.98 * sin((t * 5 - 0.5) * pi)
        strip.append((x, 5.46 * t - 2.73))
    for s in [-1, 1]:
        m.loft(
            STONE,
            [
                [
                    (a, y, z)
                    for a, z in [
                        (x + s * 0.129, 0.636),
                        (2.68 * s, 0.636),
                        (2.68 * s, 0.729),
                        (x + s * 0.129, 0.729),
                    ]
                ]
                for x, y in strip
            ],
        )
        m.box(STONE, 0, s * 3.016, 0.638, 5.36, 0.572, 0.091)
    m.loft(
        "River_Water",
        [
            [
                (x + u, y, z)
                for u, z in [(-0.129, 0.637), (0.129, 0.637), (0.129, 0.675), (-0.129, 0.675)]
            ]
            for x, y in strip
        ],
    )
    brackets(m, 3.315, 3.315, 4.764, 0.992)
    start = len(m.faces)
    skirt(m, 4.391, 4.391, 0.144, 0.144, 4.764, 2.713, 0.446)
    roof_colors(m, start, 4.391, 4.391, TILE, JADE)
    finial(m, 0, 0, 7.451, 0.626)
    part(m, g, "禊赏亭·石渠", pose(233, 305, Z, pi / 2), "流杯亭", [(0, 0)])
    for i in [-1, 0, 1]:
        m = Mesh()
        p = pose(233, 305, Z, pi / 2) @ pose(0, 0, 0, i * pi / 2)
        curve(m, 2.019, 1.588, 4.475, 1.312, False)
        m.finish("禊赏亭·三面歇山" + str(i), g, p @ pose(0, -3.815, 0))
    sign(g, "禊赏亭", 238.014, 305, 4.191, pi / 2)


def plum(g):
    m = Mesh()

    def ring(r, h):
        return [
            (r * (1 + 0.079 * cos(5 * u)) * cos(u), r * (1 + 0.079 * cos(5 * u)) * sin(u), h)
            for u in [j * pi / 30 for j in range(60)]
        ]

    m.loft(
        STONE,
        [
            ring(r, z)
            for r, z in [
                (2.573, 0),
                (2.475, 0.295),
                (2.182, 0.435),
                (2.274, 0.817),
                (2.468, 0.925),
            ]
        ],
    )
    for i in range(5):
        a = 2 * pi * i / 5
        column(m, 1.683 * cos(a), 1.683 * sin(a), 0.925, 4.46, 0.108)
    for r, h, mat in [(2.56, 3.742, CYAN), (2.08, 4.624, JADE)]:

        def node(a, t, r=r, h=h):
            radius = r * (1 - t) + 0.061 * t
            return (
                radius * cos(a),
                radius * sin(a),
                h + 0.298 * cos(5 * a) * (1 - t) ** 2 + 1.691 * t**1.68,
            )

        m.loft(
            mat,
            [
                [node(k * pi / 30, t) for k in range(60)]
                for t in (0, 0.115, 0.25, 0.4, 0.55, 0.68, 0.82, 0.95, 1)
            ],
        )
        for i in range(5):
            a = 2 * pi * i / 5
            stroke(m, PURPLE, [node(a, j / 10) for j in range(11)], [0.077] * 11, 7)
        stroke(m, PURPLE, [node(i * pi / 30, 0) for i in range(61)], [0.082] * 61, 7)
        for i in range(40):
            stroke(m, mat, [node(i * pi / 20, j / 10) for j in range(9)], [0.024] * 9, 4)
    turn(m, "琉璃·霁蓝", 0, 0, [(6.28, 0.186), (6.46, 0.255), (6.672, 0.097), (6.91, 0.017)], 14)
    part(m, g, "碧螺亭·五柱梅座", pose(Q, 405, Z), "亭", [(0, 0)])
    m = Mesh()
    for j in range(8):
        a = 2 * pi * j / 8
        crag(m, Q + 2.39 * cos(a), 405 + 2.39 * sin(a), 0.08, 1.164, 1.041, 0.69 + 0.278 * cos(a))
    m.finish("碧螺·山石", g)


def qianlong(g, kit):
    boundary(g, "乾隆园", Q, 364, 40, 160, Q)
    sign(g, "衍祺门", Q, 283.198, 4.356)
    for j, y in enumerate([324, 365, 401]):
        m = Mesh()
        fence(m, 243.41, y, 34.82, 2.824)
        fence(m, 265.34, y, 1.32, 2.824)
        m.box(RED, 262.75, y, 2.616, 4.06, 0.682, 0.412)
        for s in [-1, 1]:
            m.box(RED, 262.75 + s * 1.82, y, 0, 0.197, 0.701, 2.733)
        m.box(CAP, 262.75, y, 2.98, 4.3, 1.17, 0.218)
        m.finish("内园·分院门" + str(j + 1), g)
    stacks(g, "古华轩", pose(Q, 311, Z), 12.514, 6.13, 3, 1, True, False)
    sign(g, "古华轩", Q, 307.48, 4.536)
    brook(g)
    stacks(g, "遂初堂", pose(Q, 353, Z), 19.33, 8.061, 5)
    sign(g, "遂初堂", Q, 348.552, 4.542)
    stacks(g, "萃赏楼", pose(Q, 392, Z), 18.142, 7.092, 5, 2, False, False)
    sign(g, "萃赏楼", Q, 388.004, 8.837)
    plum(g)
    tower(g, "符望阁", Q, 417, 6.431, top_dz=1.80, with_finial=False)
    sign(g, "符望阁", Q, 411.785, 11.149)
    o = kit.hall(g, "倦勤斋", pose(Q, 438, Z), 32.023, 6.172, 9, "卷棚", 0.54, 5.428)
    for j, mat in enumerate(o.data.materials):
        if mat.name in (CAP, TILE):
            o.data.materials[j] = bpy.data.materials[JADE]
    sign(g, "倦勤斋", Q, 434.448, 4.786)
    m = Mesh()
    for x, y, h in [
        (235, 295, 3.017),
        (238, 293, 3.6),
        (254, 296, 4.139),
        (256, 307, 3.672),
        (233, 375, 4.593),
        (236, 377, 3.466),
        (239, 376, 3.17),
        (255, 382, 2.994),
        (231, 410, 3.883),
        (257, 412, 3.841),
    ]:
        crag(m, x, y, 0, 3.66, 3.44, h)
    m.finish("乾隆园·分院山石", g)
    grove(
        g,
        "乾隆",
        [
            (252, 291),
            (231, 288),
            (257, 299),
            (230, 319),
            (235, 332),
            (249, 339),
            (258, 358),
            (231, 362),
            (258, 374),
            (232, 385),
            (230, 427),
            (257, 428),
        ],
    )


def spine(g, kit):
    boundary(g, "养性区", M, 362, 53.2, 166, M)
    tablet(g, "养性门额", M, 278.197, 4.349, 2.337, 0.719, "養性門")
    for name, y, w, d, n, h, b in [
        ("养性殿", 303, 29, 11.2, 7, 7.582, "養性殿"),
        ("乐寿堂", 344, 35.7, 15.4, 7, 10.661, "樂壽堂"),
        ("颐和轩", 385, 29.611, 6.531, 7, 6.919, "頤和軒"),
    ]:
        kit.hall(g, name, pose(M, y, Z), w, d, n, "歇山", 0.571, h, True)
        if name != "养性殿":
            tablet(g, name + "外额", M, y - d / 2 - 0.514, Z + h - 0.848, 2.76, 0.775, b)
    m = Mesh()
    saddle(m, 10.74, 2.713, 5.337, 1.656, rolled=True)
    for x in bays(5, 20.28):
        column(m, x, -1.777, 0, 5.336, 0.173)
    m.box(RED, 0, -1.777, 4.748, 20.62, 0.338, 0.43)
    m.finish("养性·抱厦", g, pose(M, 294.79, Z))
    tablet(g, "养性殿外额", M, 292.774, 5.026, 2.76, 0.772, "養性殿")
    stacks(g, "景祺阁", pose(M, 414, Z), 23.518, 8.537, 5, 2, False, True, True)
    tablet(g, "景祺阁额", M, 409.27, 8.74, 2.663, 0.744, "景祺閣")
    m = Mesh()
    saddle(m, 10.908, 1.92, 3.951, 1.295, rolled=True)
    for s in [-1, 1]:
        for x in bays(6, 19.4):
            column(m, x, s * 1.517, 0, 3.869, 0.126)
        m.box(RED, 0, s * 1.517, 3.618, 19.85, 0.213, 0.308)
    m.finish("颐和·穿廊", g, pose(M, 398.98, Z, pi / 2))


def apply(master, group):
    # Preserve labels, real text objects, cameras and world. Only replace the schematic meshes.
    for ob in list(bpy.context.scene.objects):
        if ob.type != "MESH":
            continue
        if ob.name.startswith("InnerGardens_"):
            bpy.data.objects.remove(ob, do_unlink=True)
        elif ob.name.startswith(("V4_T_", "V4_SH_", "V6_FL_")):
            x, y = ob.location.xy
            if (
                (-370 < x < -316 and -4 < y < 126)
                or (-343 < x < -225 and 332 < y < 452)
                or (220 < x < 323 and 278 < y < 460)
            ):
                bpy.data.objects.remove(ob, do_unlink=True)
    material(PURPLE, (0.219, 0.047, 0.139), 0.245)
    material(CYAN, (0.012, 0.283, 0.296), 0.248)
    kit = Kit()
    cining(group(master, "B5_慈宁宫花园"), kit)
    jianfu(group(master, "B6_建福宫花园"), kit)
    qianlong(group(master, "B7_乾隆花园"), kit)
    spine(group(master, "B8_宁寿后寝"), kit)
    for name, x, y in [("慈宁宫花园", C, 4), ("建福宫花园", -296, 373), ("乾隆花园", Q, 289)]:
        bpy.data.objects["Label_" + name].location = (x, y, 0.31)
