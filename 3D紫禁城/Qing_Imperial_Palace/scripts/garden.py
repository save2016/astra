"""Imperial Garden. Model-world north is +Y. Keep the Qinan survey control points."""

from math import cos, pi, sin, sqrt
from random import Random

import bpy
from ceramics import oval, stroke
from dragonwork import spiral
from geometry import Mesh, edit, material
from halls import column
from joinery import pairs, pose
from mathutils import Matrix, Vector
from roofs import (
    BLUE,
    CAP,
    DARK,
    GOLD,
    JADE,
    RED,
    STONE,
    TILE,
    brackets,
    finial,
    skirt,
    turn,
    xieshan,
)

RNG = Random(1780)
ROCK = "御园·青灰岩"
PALE = "御园·浅石"
BARK = "古柏·裂皮"
LEAF = "柏叶·苍绿"
TIP = "柏叶·新梢"
WALL = "天一门·青砖"
MOSS = "御园·苔色"
WATER = "御园·池面"
PETAL = "御园·花瓣"
PAVERS = ["花石子·" + k for k in ("玄", "白", "赭", "青")]


def palette():
    for name, color in [
        (ROCK, (0.274, 0.255, 0.211)),
        (PALE, (0.407, 0.393, 0.331)),
        (BARK, (0.16, 0.072, 0.038)),
        (LEAF, (0.034, 0.135, 0.061)),
        (TIP, (0.105, 0.248, 0.082)),
        (WALL, (0.209, 0.229, 0.254)),
        (MOSS, (0.177, 0.208, 0.067)),
        (WATER, (0.063, 0.192, 0.179)),
        (PETAL, (0.875, 0.398, 0.452)),
        *zip(
            PAVERS,
            [
                (0.065, 0.061, 0.052),
                (0.736, 0.687, 0.56),
                (0.526, 0.169, 0.052),
                (0.317, 0.412, 0.367),
            ],
        ),
    ]:
        mat = material(name, color, 0.183 if name == WATER else 0.714)
        N = mat.node_tree.nodes
        L = mat.node_tree.links.new
        p = N["Principled BSDF"]
        tex = N.new("ShaderNodeTexCoord")
        tex.location = (-960, 0)
        noise = N.new("ShaderNodeTexNoise")
        noise.location = (-710, 0)
        noise.inputs["Scale"].default_value = 5.7 if name in (PALE, ROCK) else 28
        noise.inputs["Detail"].default_value = 5
        L(tex.outputs["Object"], noise.inputs[0])
        mix = N.new("ShaderNodeValToRGB")
        mix.location = (-415, 120)
        for e, k in zip(mix.color_ramp.elements, (0.42, 1.57)):
            e.color = (*[v * k for v in color], 1)
        L(noise.outputs[0], mix.inputs[0])
        L(mix.outputs[0], p.inputs["Base Color"])
        bump = N.new("ShaderNodeBump")
        bump.location = (-377, -211)
        bump.inputs["Distance"].default_value = 0.034 if name in (ROCK, PALE, BARK) else 0.003
        bump.inputs["Strength"].default_value = 0.41
        L(noise.outputs[0], bump.inputs["Height"])
        L(bump.outputs[0], p.inputs["Normal"])


def retire():
    for kind in (
        "red_wood",
        "window_paper",
        "marble",
        "yellow_tile",
        "yellow_ridge",
        "caihua",
        "gold",
        "red_wall",
        "rockery",
    ):

        def old(p, kind=kind):
            if kind == "red_wall" and abs(abs(p.x) - 22) < 0.01 and abs(p.y - 395) < 0.01:
                return True
            gate = abs(p.x) < 8 and 362 < p.y < 374
            if gate and kind == "marble" and p.w > 10:
                return False
            return gate or (39 < p.x < 59 and 430 < p.y < 447)

        edit("ImperialGarden_" + kind, old)
    # Remove only the existing planting where the new landings must be accessible.
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(("V4_T_", "V4_SH_", "V6_FL_")):
            x, y, _z = o.location
            if 33 < x < 62 and 428 < y < 447 or abs(x) < 4 and 339 < y < 384:
                bpy.data.objects.remove(o, do_unlink=True)


def portal(m, r, spring, top, half, back, mat):
    # Rectangular spandrels with a continuous semicircular intrados.
    for s in (-1, 1):
        m.box(mat, s * (r + half) / 2, back / 2, 0, half - r, back, top)
    m.loft(
        mat,
        [
            [
                (r * cos(a), y, z)
                for y, z in [
                    (0, spring + r * sin(a)),
                    (back, spring + r * sin(a)),
                    (back, top),
                    (0, top),
                ]
            ]
            for a in [j * pi / 32 for j in range(33)]
        ],
    )
    for j in range(23):
        m.loft(
            PALE,
            [
                [
                    (rad * cos(a), y, spring + rad * sin(a))
                    for rad, y in [
                        (r, -0.119),
                        (r + 0.263, -0.119),
                        (r + 0.263, 0.043),
                        (r, 0.043),
                    ]
                ]
                for a in [(j + q) * pi / 23 for q in (0.008, 0.992)]
            ],
        )


def gate(g):
    m = Mesh()
    portal(m, 1.642, 2.091, 4.159, 4.73, 4.46, WALL)
    for s in (-1, 1):
        for i in range(19):
            for j in range(6):
                x = 1.952 + 0.5 * (j + 0.5)
                if x < 4.73:
                    m.box(WALL, x * s, -0.012, 0.194 * i + 0.015, 0.489, 0.039, 0.183)
        for k in range(3):
            m.box(PALE, s * 1.788, -0.055, k * 0.695, 0.271, 0.132, 0.687)
        m.box(WALL, s * 22, 374.74 - 365.77, -0.6999, 0.90, 11.48, 4.1739)
        m.box(WALL, s * 22, 402.26 - 365.77, -0.6999, 0.90, 37.48, 4.1739)
        m.box(WALL, s * 22, 382 - 365.77, 2.53, 0.90, 3.04, 0.944)
        for side in (-1, 1):
            m.box(JADE, s * 22, 382 - 365.77 + side * 1.474, -0.54, 1.076, 0.151, 3.08)
        m.box(JADE, s * 22, 382 - 365.77, 2.507, 1.096, 3.236, 0.152)
        m.box(WALL, s * 13.9885, 2.26, -0.6999, 15.873, 0.911, 4.7499)
        m.box(WALL, s * 5.3735, 2.26, 0.001, 1.357, 0.911, 4.049)
        m.box(JADE, s * 13.31, 2.26, 4.012, 17.358, 1.196, 0.293)
        m.box(JADE, s * 6.84, 1.749, 0.251, 4.142, 0.201, 3.106)
        for j in (-1, 1):
            m.box(GOLD, s * 6.84 + j * 1.874, 1.628, 0.414, 0.051, 0.079, 2.758)
            m.box(GOLD, s * 6.84, 1.628, 1.796 + j * 1.38, 3.79, 0.079, 0.062)
            spiral(m, s * 6.84 + j * 0.664, 1.611, 1.8, 0.546, j, JADE)
        for k in range(3):
            h = 0.54 * (k + 1) / 3
            m.box(STONE, 0, 2.23 + s * (3.902 + 0.36 * (2.5 - k)), -0.54, 3.65, 0.36, h)
    m.loft(
        RED,
        [
            [
                (x, y, z)
                for y, z in [
                    (1.64, 2.543),
                    (1.85, 2.543),
                    (1.85, 2.091 + sqrt(1.642**2 - x**2)),
                    (1.64, 2.091 + sqrt(1.642**2 - x**2)),
                ]
            ]
            for x in [1.576 * j / 16 for j in range(-16, 17)]
        ],
    )
    m.box(WALL, 0, 2.23, -0.539, 12.08, 7.788, 0.138)
    m.box(JADE, 0, 2.23, 4.158, 10.29, 5.115, 0.56)
    brackets(m, 4.75, 2.393, 5.215, 0.948, 1.19)
    m.finish("天一·券门影壁", g, pose(0, 365.77, 0.70))
    roof = Mesh()
    xieshan(roof, 6.05, 3.929, 5.906, 2.589, 2.74)
    roof.finish("天一·黄瓦歇山", g, pose(0, 368, 0))
    for s in (-1, 1):
        d = Mesh()
        d.box(RED, -s * 0.742, 0, 0, 1.484, 0.13, 2.52)
        for i in range(9):
            for j in range(9):
                oval(
                    d,
                    GOLD,
                    (-s * (0.102 + i * 0.16), -0.068, 0.178 + 0.279 * j),
                    (0.041, 0.037, 0.041),
                    8,
                )
        for j in range(4):
            d.box(DARK, -s * 0.742, 0.071, 0.128 + j * 0.735, 1.461, 0.082, 0.091)
        o = d.finish("天一·朱扉" + str(s), g, pose(s * 1.491, 367.54, 0.7, -s * pi / 2))
        o["钉阵"] = "9×9"
    # The upper 40 cm of the Qinan platform requires a second landing.
    t = Mesh()
    t.box(STONE, 0, 386.25, 1.4, 3.84, 0.402, 0.2)
    t.finish("钦安台前接步", g)


def crag(m, x, y, z, w, d, h, mat=None):
    # Bedded limestone with changing lobes, eroded shoulders and ledges.
    phase = RNG.uniform(0, 6.28)
    p = RNG.uniform(0, 6.28)
    rings = []
    for j, (u, r) in enumerate(
        (
            (0, 0.61),
            (0.107, 0.89),
            (0.288, 1),
            (0.39, 0.88),
            (0.527, 0.97),
            (0.637, 0.763),
            (0.79, 0.904),
            (0.934, 0.683),
            (1, 0.46),
        )
    ):
        ring = []
        for i in range(13):
            a = 2 * pi * i / 13
            k = r * (
                0.882
                + 0.069 * sin(3 * a + p)
                + 0.094 * cos(5 * a + u * 6 + phase)
                + RNG.uniform(-0.088, 0.088)
            )
            ring.append(
                (
                    x + w * (k * cos(a) + 0.1 * sin(phase + u * 3)),
                    y + d * (k * sin(a) + 0.071 * sin(p + u * 4)),
                    z + h * (u + 0.024 * sin(a * 3 + phase) * sin(u * pi)),
                )
            )
        rings.append(ring)
    m.loft(mat or RNG.choice([ROCK, ROCK, PALE]), rings)


def stairs(g, sign):
    m = Mesh()
    # Three traverses, two intermediate landings, from grade to the terrace.
    data = []
    for i in range(50):
        if i < 18:
            x, y, w, d = 11.6, 429.9 + (i + 0.5) * 6.4 / 18, 1.5, 6.4 / 18
        elif i < 32:
            x, y, w, d = 10.85 - (i - 17.5) * 4.8 / 14, 437.05, 4.8 / 14, 1.5
        else:
            x, y, w, d = 5.3, 437.8 + (i - 31.5) * 0.32, 1.5, 0.32
        z = (i + 1) * 0.198
        m.box(PALE, x * sign, y, 0, w, d, z)
        for s in (-1, 1):
            a, b = (x + s * 0.701, y) if i < 18 or i >= 32 else (x, y + s * 0.701)
            m.box(ROCK, a * sign, b, z, 0.099 if d < 1 else w, d if d < 1 else 0.099, 0.146)
        data.extend([x * sign + 48, y, z])
    for x, n in [(11.6, 18), (5.3, 32)]:
        m.box(PALE, x * sign, 437.05, 0, 1.50, 1.50, n * 0.198)
    m.box(PALE, sign * 5.30, 444.31, 0, 1.50, 1.50, 9.9)
    o = m.finish("堆秀·" + ("东" if sign > 0 else "西") + "磴道", g, pose(48, 0, 0))
    o["踏心"] = data


def hill(g):
    m = Mesh()
    portal(m, 1.783, 1.91, 4.42, 4.39, 5.809, ROCK)
    m.box(ROCK, 0, 9.934, 0, 8.82, 8.25, 9.51)
    m.box(ROCK, 0, 4.137, 4.42, 8.778, 3.35, 5.09)
    m.box(STONE, 0, 8.917, 9.51, 9.1, 10.26, 0.39)
    m.box(PALE, 0, 2.87, 0, 3.56, 5.74, 0.067)
    m.finish("堆秀·岩洞与亭基", g, pose(48, 431, 0))
    m = Mesh()
    # Cover the solid intrados with voussoirs and a recessed stone dragon.
    for j in range(13):
        start = j * pi / 13
        m.loft(
            PALE,
            [
                [
                    (rad * cos(a), y, 1.91 + rad * sin(a))
                    for rad, y in [(1.737, 0.06), (1.737, 5.73), (1.793, 5.73), (1.793, 0.06)]
                ]
                for a in [start + q * pi / 13 for q in (0.01, 0.99)]
            ],
        )
    from dragonwork import ceiling_dragon

    d = ceiling_dragon()
    d.slots = [ROCK if k % 2 else PALE for k in range(len(d.slots))]
    d.finish(
        "堆秀·石雕蟠龙",
        g,
        pose(48, 433.97, 3.444)
        @ Matrix.Rotation(pi / 2, 4, "X")
        @ Matrix.Diagonal((0.385, 0.285, 0.385, 1)),
    )
    turn(m, ROCK, 0, 2.97, [(3.406, 1.028), (3.71, 1.03)], 32)
    m.box(WALL, 0, -0.18, 3.989, 1.602, 0.13, 0.409)
    m.finish("堆秀·洞顶石作", g, pose(48, 431, 0))
    m = Mesh()
    for s in (-1, 1):
        stairs(g, s)
        for i in range(6):
            for j in range(4):
                x = 2.98 + i * 1.28
                y = -0.75 + j * 1.548
                h = min(8.83, 8.57 - 0.72 * i + 0.34 * j + RNG.uniform(-0.46, 0.22))
                # Stagger the bed joints and lean the outer slabs towards the hill.
                count = 3 + ((i * 3 + j + (1 if s > 0 else 0)) % 4)
                for k in range(count):
                    t = k / count
                    crag(
                        m,
                        (
                            x
                            + (0.251 * sin(3 * k + i * 2 + s) if i else 0.069 * cos(t * pi))
                            - t * 0.367 * (i > 0)
                        )
                        * s,
                        y
                        + (
                            1.51 * t + 0.312 * cos(i * 4 + k)
                            if j == 0
                            else 0.117 * sin(i + j + k)
                        ),
                        h * t - 0.055,
                        0.934 if not i else 1.02 + 0.141 * cos(i + k + s),
                        1.068 + 0.163 * sin(i + k + s),
                        h * (1.14 + 0.1 * sin(k + j)) / count,
                    )
        for i in range(5):
            for j in range(4):
                x = 7.16 + i * 1.07
                y = 7.91 + j * 1.79
                h = 7.32 - i * 0.72 - 0.117 * j
                for k in range(3):
                    crag(m, x * s, y, h * k / 3 - 0.074, 0.873, 1.133, 0.417 * h)
        for j in range(6):
            for k in range(3):
                crag(m, s * 3.583, 4.623 + j * 1.647, k * 3.02, 0.79, 1.2, 3.466)
        for j in range(5):
            crag(m, s * (2.72 + j * 1.39), 3.15, 5.23 - j * 0.69, 1.32, 1.133, 1.942)
    for i in range(-2, 3):
        crag(m, i * 0.871, 1.372, 4.235, 0.814, 1.523, 2.571)
        crag(m, i * 0.931, 2.19, 6.02, 1.006, 1.383, 3.526)
    for s in (-1, 1):
        for j in range(33):
            x = 2.6 + j % 8 * 0.969 + 0.197 * cos(j * 3.27)
            z = (7.93 - 0.69 * (x - 2.6)) * (0.11 + 0.174 * (j // 8)) + 0.29 * sin(j * 2 + s)
            y = -1.373 + 0.156 * z
            crag(m, s * x, y, z, 0.59 + 0.221 * cos(j), 0.842, 0.78 + 0.68 * abs(sin(2.71 * j)))
            if j % 4 == 2:
                spray(m, Vector((s * x, y - 0.412, z + 0.91)), 0.306, MOSS)
                spray(m, Vector((s * x + 0.23, y - 0.442, z + 0.802)), 0.218, LEAF)
    o_rk = m.finish("堆秀·叠石", g, pose(48, 431, 0))
    for v in o_rk.data.vertices:
        if v.co.z < 0.002:
            v.co.z = 0.002
    o_rk.data.update()
    from dragonwork import mask

    for s in (-1, 1):
        m = Mesh()
        mask(m, 0, 0, 1.745, 0.416)
        m.slots = [ROCK if k % 2 else PALE for k in range(len(m.slots))]
        m.box(ROCK, 0, 0.416, 0, 1.297, 0.93, 2.049)
        m.loft(
            PALE,
            [
                [(rad * cos(a), y, 1.62 + rad * sin(a)) for a in [j * pi / 12 for j in range(24)]]
                for rad, y in [(0.174, -0.55), (0.159, -0.217), (0.089, -0.217), (0.091, -0.55)]
            ],
            True,
        )
        turn(
            m,
            PALE,
            0,
            -0.917,
            [(0, 0.876), (0.372, 1.011), (0.48, 0.988), (0.48, 0.841), (0.16, 0.749)],
            32,
        )
        turn(m, WATER, 0, -0.917, [(0.124, 0.754), (0.297, 0.764)], 32)
        m.finish("堆秀·石龙水法" + str(s), g, pose(48 + 3.45 * s, 428.609, 0))


def pavilion(g):
    T = pose(48, 438.5, 9.9)
    m = Mesh()
    for s in (-1, 1):
        for k in (-1, 1):
            column(m, s * 2.34, k * 2.34, 0, 3.342, 0.191)
        m.box(RED, 0, s * 2.34, 3.254, 5.02, 0.36, 0.308)
        m.box(RED, s * 2.34, 0, 3.254, 0.36, 5.02, 0.308)
    m.box(BLUE, 0, 0, 3.496, 5.306, 5.306, 0.297)
    brackets(m, 2.39, 2.39, 4.075, 0.747, 1.21, steps=1)
    m.finish("御景·四柱与梁枋", g, T)
    for k in range(4):
        A = T @ Matrix.Rotation(k * pi / 2, 4, "Z") @ Matrix.Translation((0, -2.338, 0))
        for j in (-1, 1):
            pairs(
                g,
                f"御景槅·{k}-{j}",
                A @ Matrix.Translation((j * 1.081, 0, 0)),
                2.154,
                3.257,
                flower=False,
                gap=0.031,
            )
    m = Mesh()
    skirt(m, 3.779, 3.779, 0.142, 0.142, 4.075, 2.528, 0.412)
    # Keep edge caps, hip ridges and the first tile band yellow, all other barrel tiles green.
    m.slots.append(JADE)
    for i, face in enumerate(m.faces):
        if (
            m.slots[m.indices[i]] in (TILE, CAP)
            and max(max(abs(m.points[q][0]), abs(m.points[q][1])) for q in face) < 3.55
        ):
            m.indices[i] = m.slots.index(JADE)
    m.finish("御景·绿瓦黄剪边", g, T)
    m = Mesh()
    for axis in (0, 1):
        for s in (-1, 1):
            for i in range(9):
                u = (i - 4) * (1.05 if axis == 0 else 1.034)
                x, y = (u, 1.416 + s * 4.95) if axis == 0 else (s * 4.412, 0.77 + u)
                turn(
                    m,
                    STONE,
                    x,
                    y,
                    [(0, 0.10), (0.792, 0.097), (0.849, 0.117), (0.926, 0.066)],
                    10,
                )
                oval(m, STONE, (x, y, 0.976), (0.102, 0.102, 0.105), 8)
                if i == 8:
                    continue
                p, q = (x + 0.525, y) if axis == 0 else (x, y + 0.517)
                m.box(
                    STONE,
                    p,
                    q,
                    0.09,
                    1.04 if axis == 0 else 0.137,
                    0.137 if axis == 0 else 1.032,
                    0.417,
                )
                m.box(
                    STONE,
                    p,
                    q,
                    0.623,
                    1.04 if axis == 0 else 0.128,
                    0.128 if axis == 0 else 1.032,
                    0.1,
                )
    m.finish("御景·四面石栏", g, T)


def spray(m, centre, size, mat):
    # Small overlapping sprays, their tilted tips catch direct light.
    x, y, z = centre
    a = RNG.random() * 6.28
    for i in range(7):
        u = i * 2.4 + a
        q = 0.43 * size
        root = Vector((x + q * cos(u), y + q * sin(u), z + RNG.uniform(-q, q)))
        v = Vector((cos(u), sin(u), RNG.uniform(0.15, 0.89))) * size
        e = Vector((-sin(u), cos(u), 0)) * size
        m.loft(
            mat,
            [
                [
                    root
                    + v * t
                    + e * (r * cos(j * pi / 3))
                    + Vector((0, 0, size * r * sin(j * pi / 3)))
                    for j in range(6)
                ]
                for t, r in [(-0.56, 0.074), (0.15, 0.41), (0.79, 0.249), (1.21, 0.019)]
            ],
        )


def cypress(g, index, x, y, h, s=0):
    m = Mesh()
    bend = RNG.random() * 6.28

    def spine(t):
        return Vector(
            (
                0.39 * sin(6 * t + bend) * t - s * min(1, t * 1.16) * 0.74,
                0.39 * sin(8 * t) * t,
                h * t,
            )
        )

    def rad(t):
        return 0.457 * (1 - 0.813 * t) + 0.284 * (1 - t) ** 15

    m.loft(
        BARK,
        [
            [
                spine(i / 24)
                + Vector((cos(j * pi / 11), sin(j * pi / 11), 0))
                * rad(i / 24)
                * (1 + 0.113 * sin(j * 2.3 + i * 0.29))
                for j in range(22)
            ]
            for i in range(25)
        ],
    )
    for j in range(13):
        a = j * 2 * pi / 13
        pts = [
            spine(k / 17)
            + Vector((cos(a + 0.91 * k / 17), sin(a + 0.91 * k / 17), 0)) * rad(k / 17) * 0.965
            for k in range(15)
        ]
        stroke(m, BARK, pts, [0.047 - 0.002 * k for k in range(15)], 5)
        axis = Vector((cos(a), sin(a), 0))
        stroke(
            m,
            BARK,
            [
                spine(0.086),
                axis * 0.605 + Vector((0, 0, 0.186)),
                axis * 0.971 + Vector((0, 0, 0.063)),
                axis * RNG.uniform(1.24, 1.641),
            ],
            [0.179, 0.153, 0.093, 0.023],
            7,
        )
    for j in range(17):
        t = 0.248 + 0.041 * j
        a = j * 2.398 + bend
        k = RNG.uniform(2.839, 4.136) * (1.22 - 0.79 * t)
        axis = Vector((cos(a), sin(a), 0))
        side = Vector((-sin(a), cos(a), 0))
        start = spine(t)
        end = start + axis * k + Vector((0, 0, 0.091 * h))
        mid = start.lerp(end, 0.391) + side * 0.318 + Vector((0, 0, 0.343))
        stroke(
            m,
            BARK,
            [start, mid, end - axis * 0.361, end],
            [0.162 * (1.3 - t), 0.109, 0.069, 0.032],
            9,
        )
        for sign in (-1, 0, 1):
            base = mid.lerp(end, 0.81 if sign else 1)
            tip = base + side * 0.716 * sign + Vector((0, 0, 0.607))
            stroke(
                m,
                BARK,
                [base, base.lerp(tip, 0.49) + axis * 0.119, tip],
                [0.061, 0.047, 0.018],
                6,
            )
            for l in range(3):
                spray(
                    m,
                    tip + Vector((0.377 * cos(l * 2.1), 0.377 * sin(l * 2.1), 0.085 * l)),
                    RNG.uniform(0.335, 0.511),
                    TIP if RNG.random() < 0.23 else LEAF,
                )
    spray(m, spine(0.994), 0.747, LEAF)
    if s:
        stroke(
            m,
            BARK,
            [spine(0.39), (-s * 1.2, 0.04, h * 0.452), (-s * 2.08, 0, 4.43)],
            [0.253, 0.195, 0.14],
            10,
        )
    o = m.finish(f"柏·{index:02}", g, pose(x, y, 0))
    for v in o.data.vertices:
        if v.co.z < 0.0:
            v.co.z = 0.0
    o.data.update()


def garden_plants(g):
    for i, (x, y, h) in enumerate(
        [
            (-2.06, 377.41, 9.96),
            (2.06, 377.41, 10.36),
            (-7.42, 354, 9.74),
            (7.21, 349, 10.7),
            (-10.52, 376, 11.13),
            (12.45, 375.18, 8.45),
            (-15.8, 408.98, 8.91),
            (15.41, 407.41, 9.91),
            (-28.14, 409.96, 10.87),
            (28.63, 403.84, 11.76),
            (31.76, 431.35, 9.374),
            (58.80, 425.80, 11.54),
            (27.81, 387.17, 9.198),
            (-26.66, 387.8, 9.33),
            (-43.42, 401.1, 11.87),
        ]
    ):
        cypress(g, i, x, y, h, -1 if i == 0 else 1 if i == 1 else 0)
    m = Mesh()
    for x, y in [
        (7.1, 348),
        (-7.1, 348),
        (-7.1, 358),
        (7.1, 358),
        (8, 375),
        (-7, 375),
        (-13, 379),
        (15, 379),
        (28, 413),
        (57.51, 425),
        (20.0, 415.0),
        (25.76, 426),
        (-36, 408),
    ]:
        for j in range(9):
            a = j * 2.4
            p = Vector((x + cos(a) * 0.61, y + sin(a) * 0.61, 0))
            tip = p + Vector((cos(a) * 0.42, sin(a) * 0.42, RNG.uniform(0.432, 1.511)))
            stroke(m, BARK, [p, p.lerp(tip, 0.42), tip], [0.038, 0.025, 0.01], 6)
            for t in (0.38, 0.695, 0.94):
                spray(m, p.lerp(tip, t), 0.245, LEAF if t < 0.8 else TIP)
            for k in range(5):
                q = tip + Vector((0.075 * cos(k * 1.257), 0.075 * sin(k * 1.257), 0.116))
                oval(m, PETAL, q, (0.069, 0.061, 0.061), 6)
    o_fl = m.finish("御园·花木与新梢", g)
    for v in o_fl.data.vertices:
        if v.co.z < 0.002:
            v.co.z = 0.002
    o_fl.data.update()


def ground(g):
    m = Mesh()
    # Set stone inlay into individual dark edge bands, preserving the royal walk beneath.
    for s in (-1, 1):
        # Stop cleanly south of 天一·券门影壁 (Y=362.547): local y in [-12.0, +11.0] -> world Y in [339.02, 362.02]
        # Keep all 19 rows (row 19 center at 362.225 < 天一影壁 362.547), stop edge band at +11.42 (362.44 < 362.547)
        m.box(PAVERS[0], s * 2.284, -0.29, 0, 1.372, 23.42, 0.026)
        for j in range(19):
            y = (j - 9) * 1.245
            x = s * 2.284
            for row, count in [(0, 1), (1, 9), (2, 17), (3, 24), (4, 32), (5, 37)]:
                for i in range(count):
                    a = i * 2 * pi / count
                    r = row * 0.108 * (1 + 0.043 * sin(6 * a))
                    q = x + r * cos(a)
                    u = min(11.40, y + r * sin(a))
                    c = PAVERS[1 if row in (0, 3, 5) else 2 if (i + j) % 3 else 3]
                    turn(m, c, q, u, [(0.021, 0.049), (0.041, 0.045), (0.049, 0.032)], 7)
            for i in range(6):
                a = i * pi / 3 + (j % 2) * 0.524
                x0 = x + 0.242 * cos(a)
                y0 = min(11.40, y + 0.242 * sin(a))
                oval(m, PAVERS[2], (x0, y0, 0.049), (0.071, 0.071, 0.022), 7)
            for i in (-1, 1):
                for k in range(12):
                    yy = y + 0.1 * (k - 5.5)
                    if yy <= 11.42:
                        m.box(PAVERS[1], x + 0.629 * i, yy, 0.026, 0.054, 0.093, 0.021)
    m.finish("御园·花石子", g, pose(0, 351.02, 0.16))
    # Module-owned avenue stone base (migrated from legacy ImperialGarden_royal_walkway; seated on Z=0.100 ground, top Z=0.160)
    m_walk = Mesh()
    m_walk.box(PAVERS[0], 0.0, 350.735, 0.101, 5.96, 23.43, 0.059)
    m_walk.finish("御园·甬路石基", g)
    m = Mesh()
    for s in (-1, 1):
        for i in range(12):
            cx, cw = (3.28 * s, 0.60) if i >= 10 else (3.484 * s, 0.90)
            m.box(PAVERS[(i + 1) % 4], cx, 339.61 + 2.06 * i, 0.101, cw, 2.011, 0.300)
    # Keep grade accessible between the east walk and the stone dragon forecourt without intersecting 堆秀·石龙水法±1 or stone lanterns (Z=0.100).
    m.box(PALE, 48.0, 429.40, 0.002, 3.20, 0.55, 0.065)
    m.box(PALE, 48.0, 427.85, 0.002, 5.00, 1.15, 0.096)
    m.box(PALE, 57.11, 427.85, 0.002, 5.52, 1.15, 0.096)
    m.box(PALE, 38.845, 427.85, 0.002, 5.61, 0.85, 0.096)
    for x in (36.4, 59.6):
        m.box(PALE, x, 428.68, 0.002, 1.20, 0.32, 0.096)
    m.finish("御园·路缘与山前铺石", g)


def apply(master, group):
    RNG.seed(1780)
    palette()
    retire()
    gate(group(master, "80_天一门"))
    hill(group(master, "81_堆秀山"))
    pavilion(group(master, "82_御景亭"))
    garden_plants(group(master, "83_御园花木"))
    ground(group(master, "84_花石子路"))
