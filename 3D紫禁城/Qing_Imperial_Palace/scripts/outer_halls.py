"""Third modelling pass: roof and timber envelope of the outer court."""

from math import cos, pi, sin

import bpy
from ceramics import GLAZE, RECESS, chiwen, oval, row, stroke
from geometry import Mesh, edit, material
from halls import column, location, relocate_plaque
from mathutils import Matrix
from roofs import (
    BLUE,
    BRICK,
    CAP,
    DARK,
    GLASS,
    GOLD,
    GREEN,
    RED,
    RIDGE,
    STONE,
    finial,
    skirt,
)

SIDES = ("南", "东", "北", "西")
TAIHE = [
    (33.936, 19.936, 27.08, 13.20, 18.688, 2.01, 0.85),
    (30.633, 17.133, 14.54, 0.11, 22.962, 8.688, 1.05),
]


def glaze():
    mat = material(GLAZE, (0.79, 0.34, 0.054), 0.30)
    material(RECESS, (0.295, 0.076, 0.009), 0.43)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    shader = nodes.get("Principled BSDF")
    shader.inputs["Coat Weight"].default_value = 0.29
    uv = nodes.new("ShaderNodeTexCoord")
    uv.location = (-940, 0)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-720, 0)
    noise.inputs["Scale"].default_value = 18
    links.new(uv.outputs["Object"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-460, 150)
    ramp.color_ramp.elements[0].color = (0.49, 0.145, 0.009, 1)
    ramp.color_ramp.elements[1].color = (0.91, 0.434, 0.039, 1)
    links.new(noise.outputs["Fac"], ramp.inputs[0])
    links.new(ramp.outputs[0], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-230, -150)
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.0018
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])


def arrays(group, mesh, name, transforms):
    """Place repeated elements as separate objects sharing a single mesh."""
    first = None
    for key, transform in transforms:
        if first is None:
            first = mesh.finish(name + key, group, transform)
        else:
            o = bpy.data.objects.new(name + key, first.data)
            group.objects.link(o)
            o.matrix_world = transform


def painted_bay():
    """Low raised foil on a painted beam. One shared motif for the visible test bays."""
    m = Mesh()
    m.box(BLUE, 0, 0, 0, 5.45, 0.59, 0.77)
    m.box(GREEN, 0, 0, -0.24, 5.45, 0.59, 0.24)

    # Use shallow strokes bedded into the panel, not a floating line drawing.
    def line(points, r=0.011, mat=GOLD, depth=0.298):
        stroke(m, mat, [(x, -depth, z) for x, z in points], [r] * len(points), 6)

    def curl(x, y, rx, ry, a, delta, s, r=0.011):
        line(
            [
                (
                    s * (x + rx * (1 - 0.78 * i / 20) * cos(a + i * delta / 20)),
                    y + ry * (1 - 0.78 * i / 20) * sin(a + i * delta / 20),
                )
                for i in range(21)
            ],
            r,
        )

    def disc(x, z, w, h, mat=GOLD, depth=0.298):
        oval(m, mat, (x, -depth, z), (w, 0.013, h), 12)

    for z in (-0.216, -0.015, 0.022, 0.736):
        m.box(GOLD, 0, -0.296, z, 5.45, 0.018, 0.019)
    disc(0, 0.38, 0.083, 0.083, RED)
    disc(0, 0.38, 0.054, 0.054, GOLD, 0.309)
    for s in (-1, 1):
        # Flame pearl and scalloped frame.
        line(
            [
                (0, 0.434),
                (0.05 * s, 0.49),
                (0.028 * s, 0.56),
                (0.058 * s, 0.602),
                (0.062 * s, 0.54),
                (0.1 * s, 0.495),
                (0.083 * s, 0.411),
            ],
            0.009,
        )
        m.box(GREEN, 1.96 * s, -0.282, 0.047, 0.944, 0.028, 0.68)
        m.box(RED, 2.57 * s, -0.283, 0.045, 0.267, 0.025, 0.679)
        for x in (2.43, 2.458, 2.68):
            line([(x * s, 0.042), (x * s, 0.733)], 0.009)
        for z in (0.178, 0.384, 0.589):
            for j in range(6):
                disc(
                    s * (2.57 + 0.047 * cos(pi * j / 3)),
                    z + 0.047 * sin(pi * j / 3),
                    0.025,
                    0.025,
                )
            disc(s * 2.57, z, 0.026, 0.026, BLUE, 0.308)
        for a in (-1, 1):
            for gap in (0, 0.038):
                line(
                    [
                        (0, 0.38 + a * (0.31 - gap)),
                        (1.096 * s, 0.38 + a * (0.31 - gap)),
                        ((1.18 - gap) * s, 0.38 + a * 0.195),
                        ((1.26 - gap) * s, 0.38 + a * 0.16),
                        ((1.36 - gap) * s, 0.38 + a * 0.154),
                        ((1.485 - gap) * s, 0.38),
                    ],
                    0.011,
                )
            # Volutes, turning cloud heads and pointed leaf tips on the green field.
            line(
                [
                    (s * x, 0.38 + a * z)
                    for x, z in [
                        (1.385, 0.22),
                        (1.54, 0.025),
                        (1.765, 0.19),
                        (1.989, 0.219),
                        (2.19, 0.153),
                        (2.332, 0.238),
                        (2.39, 0.314),
                    ]
                ]
            )
            curl(1.84, 0.38 + a * 0.091, 0.163, 0.12, 0.5 * pi * a, 2.75 * pi * a, s)
            curl(2.187, 0.38 + a * 0.082, 0.172, 0.117, 0.9 * pi * a, 2.87 * pi * a, s)
            line(
                [
                    (s * x, 0.38 + a * z)
                    for x, z in [(1.49, 0.28), (1.56, 0.14), (1.63, 0.263), (2.05, 0.319)]
                ],
                0.008,
            )
            for x in (1.659, 2.337):
                disc(x * s, 0.38 + a * 0.111, 0.025, 0.022)
        # Coiled dragons: tapering back, raised scales, four limbs, antlers and whiskers.
        backbone = [
            (0.305 + 0.88 * j / 32, 0.376 + 0.148 * sin(0.318 * j - 0.76)) for j in range(33)
        ]
        stroke(
            m,
            GOLD,
            [(s * x, -0.293, z) for x, z in backbone],
            [0.056 - 0.029 * j / 32 for j in range(33)],
            8,
        )
        for j in range(4, 32, 2):
            x, z = backbone[j]
            line(
                [(s * (x - 0.014), z + 0.021), (s * x, z), (s * (x - 0.014), z - 0.021)],
                0.006,
                DARK,
                0.337 - 0.027 * j / 32,
            )
            line(
                [(s * x, z + 0.023), (s * (x + 0.025), z + 0.065), (s * (x + 0.035), z + 0.017)],
                0.009,
            )
        for j, a in ((7, -1), (11, 1), (19, -1), (25, 1)):
            x, z = backbone[j]
            end = min(0.57, max(0.19, z + a * 0.163))
            line([(s * x, z), (s * (x + 0.064), z + a * 0.075), (s * (x - 0.032), end)], 0.014)
            for k in (-1, 0, 1):
                line(
                    [
                        (s * (x - 0.032), end),
                        (s * (x - 0.086), end + 0.041 * k),
                        (s * (x - 0.081), end + 0.052 * k - 0.016),
                    ],
                    0.008,
                )
        curl(1.174, 0.337, 0.157, 0.104, 0.02, 2.37 * pi, s, 0.014)
        disc(0.303 * s, 0.388, 0.088, 0.082)
        disc(0.216 * s, 0.364, 0.071, 0.034)
        line([(0.29 * s, 0.302), (0.216 * s, 0.29), (0.172 * s, 0.32)], 0.018)
        for j in range(4):
            line(
                [
                    (0.328 * s, 0.422 - j * 0.035),
                    (0.426 * s, 0.49 - j * 0.059),
                    (0.448 * s, 0.533 - j * 0.076),
                ],
                0.013,
            )
        for j in (-1, 1):
            line(
                [
                    (0.286 * s, 0.446),
                    (0.34 * s, 0.526),
                    (0.465 * s, 0.581 + j * 0.029),
                    (0.513 * s, 0.617 + j * 0.019),
                ],
                0.01,
            )
        line([(0.205 * s, 0.391), (0.224 * s, 0.46), (0.306 * s, 0.5)], 0.013)
        line(
            [
                (0.186 * s, 0.374),
                (0.123 * s, 0.278),
                (0.156 * s, 0.197),
                (0.282 * s, 0.158),
                (0.318 * s, 0.229),
            ],
            0.009,
        )
        disc(0.259 * s, 0.418, 0.024, 0.021, DARK, 0.309)
        disc(0.257 * s, 0.419, 0.009, 0.009, GOLD, 0.32)
        for j in range(9):
            x = j * 0.298 + 0.155
            line(
                [
                    (s * (x - 0.15), -0.115),
                    (s * x, -0.048),
                    (s * (x + 0.15), -0.115),
                    (s * x, -0.174),
                    (s * (x - 0.15), -0.115),
                ],
                0.008,
            )
            disc(s * x, -0.115, 0.03, 0.024)
    return m


def bracket(steps):
    # Cross arms widen towards the roof. This describes the visible bearing stack,
    # not the concealed tenon cuts of a conservation drawing.
    m = Mesh()
    m.box(BLUE, 0, 0, 0, 0.4, 0.40, 0.12)
    for i in range(steps):
        z = 0.105 + i * 0.695 / steps
        t = i / (steps - 1)
        v = 0.12 + 0.94 * t
        arm = 0.295 + 0.234 * t
        m.loft(
            GREEN if i % 2 else BLUE,
            [
                [(-w, y, z + dz), (w, y, z + dz), (w, y, z + dz + 0.169), (-w, y, z + dz + 0.169)]
                for y, w, dz in [
                    (0.24, 0.148, 0.035),
                    (-v - 0.14, 0.148, 0),
                    (-v - 0.39, 0.116, -0.052),
                ]
            ],
        )
        m.loft(
            BLUE if i % 2 else GREEN,
            [
                [
                    (x, -v - 0.107, z + a),
                    (x, -v + 0.107, z + a),
                    (x, -v + 0.107, z + a + 0.14),
                    (x, -v - 0.107, z + a + 0.14),
                ]
                for x, a in [(-arm, 0.12), (-arm * 0.6, 0.027), (arm * 0.6, 0.027), (arm, 0.12)]
            ],
        )
        for s in (-1, 1):
            m.box(RED, s * arm, -v, z + 0.215, 0.171, 0.25, 0.112)
            m.box(GOLD, s * arm, -v - 0.132, z + 0.24, 0.103, 0.025, 0.043)
        m.box(GOLD, 0, -v - 0.405, z, 0.143, 0.048, 0.083)
    m.box(GREEN, 0, -0.48, 0.817, 1.16, 1.62, 0.21)
    return m


def timber(group, name, cy, w, d, base, top, nx, ny, steps):
    """Share painted bays and brackets around all four sides."""
    frames = []
    sockets = []
    for i, side in enumerate(SIDES):
        a, b, n = (w, d, nx) if i % 2 == 0 else (d, w, ny)
        T = location(0, cy, i * pi / 2)
        span = 2 * a / n
        for j in range(n):
            x = -a + (j + 0.5) * span
            y_off, y_sc = (-b - 0.99, 1.0) if name == "太和殿下" else ((-b - 0.86, 1.0) if name == "太和殿上" else (-b - 0.3, 1.0))
            frames.append(
                (
                    f"_{side}_{j:02}",
                    T
                    @ Matrix.Translation((x, y_off, base))
                    @ Matrix.Diagonal((span / 5.45, y_sc, 1, 1)),
                )
            )
        scale = top - 0.35 - (base + 0.74)
        count = 4 * n
        for j in range(count):
            x = -a + 2 * a * j / count
            sockets.append(
                (
                    f"_{side}_{j:02}",
                    T
                    @ Matrix.Translation((x, -b - 0.39, base + (0.7701 if name == "太和殿下" else 0.74)))
                    @ Matrix.Diagonal((min(1, span / 5.2), 1, scale, 1)),
                )
            )
        beam = Mesh()
        beam.box(DARK, 0, -b, base + 0.59, 2 * a + 0.31, 1.14, 0.18)
        beam.box(GREEN, 0, -b - 1.29, top - 0.59, 2 * a + 2.66, 0.35, 0.235)
        beam.box(GOLD, 0, -b - 1.44, top - 0.54, 2 * a + 2.66, 0.082, 0.034)
        beam.finish(name + "承檐枋_" + side, group, T)
    arrays(group, painted_bay(), name + "和玺", frames)
    arrays(group, bracket(steps), name + "斗栱", sockets)


def strip_old():
    """Keep Taihe plinth, south partitions and existing interior, detach their old roof."""
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("V10_THD_DG"):
            bpy.data.objects.remove(o, do_unlink=True)
    edit("V10_THD_ArchDetail", lambda p: p.z > 15)
    for suffix in [
        "yellow_tile",
        "yellow_ridge",
        "red_wood",
        "marble",
        "red_wall",
        "caihua",
        "window_paper",
        "gold",
        "plaque_blue",
    ]:

        def replace(p, suffix=suffix):
            if abs(p.x) < 15 and -31 < p.y < 1:
                if suffix == "marble":
                    return abs(p.h - 0.28) < 0.02 and p.w < 1.1 and p.z > 8.4
                return True
            if abs(p.x) < 35 and -98 < p.y < -52:
                if suffix in ("yellow_tile", "yellow_ridge", "caihua"):
                    return True
                if suffix == "red_wood":
                    return abs(abs(p.x) - 30) < 0.02 and -90 < p.y < -60 and p.h > 8
                if suffix == "red_wall":
                    return p.z > 19
                if suffix == "gold":
                    return p.z > 18
            return False

        edit("OuterCourt_" + suffix, replace)


def taihe(group):
    T = location(0, -75)
    # Keep the two eave footprints. The upper four slopes meet one long horizontal ridge.
    for i, (w, d, iw, idp, z, h, kick) in enumerate(TAIHE):
        level = "上" if i else "下"
        tiles = Mesh()
        skirt(tiles, w, d, iw, idp, z, h, kick, open_centre=(i == 0))
        tiles.finish("太和殿·" + level + "檐瓦面", group, T)
        animals = Mesh()
        for sx in (-1, 1):
            for sy in (-1, 1):
                row(animals, sx, sy, w, d, iw, idp, z, h, kick, 10)
        animals.finish("太和殿·" + level + "檐四角十兽", group, T)
        ends = Mesh()
        for axis in (0, 1):
            length, depth = (d, w) if axis else (w, d)
            n = round(length / 0.255)
            for s in (-1, 1):
                for j in range(-n + 1, n):
                    u = length * j / n
                    a = z + kick * (j / n) ** 6

                    def xyz(t, v, k, axis=axis, s=s, depth=depth):
                        return ((depth + v) * s, t, k) if axis else (t, (depth + v) * s, k)

                    ends.loft(
                        CAP,
                        [
                            [
                                xyz(u + r * cos(k * pi / 6), v, a + r * sin(k * pi / 6))
                                for k in range(12)
                            ]
                            for v, r in ((-0.03, 0.093), (0.10, 0.106), (0.145, 0.084))
                        ],
                    )
                    if j == n - 1:
                        continue
                    mid = length * (j + 0.5) / n
                    top = z + kick * ((j + 0.5) / n) ** 6
                    ends.loft(
                        RIDGE,
                        [
                            [
                                xyz(mid + dx, v, top + dz)
                                for dx, dz in [
                                    (-0.105, -0.048),
                                    (0.105, -0.048),
                                    (0.096, -0.16),
                                    (0, -0.237),
                                    (-0.096, -0.16),
                                ]
                            ]
                            for v in (-0.026, 0.083)
                        ],
                    )
        ends.finish("太和殿·" + level + "檐瓦当滴水", group, T)
    loft = Mesh()
    # The red upper enclosure and eave soffit are perimeter members.
    for s in (-1, 1):
        # Clear 太和殿·承顶梁架 (top 20.98m) & 内朱柱 caps (|Y|<=13.16, |X|<=27.03, Z<=20.64)
        loft.box(RED, 0, s * 12.88, 21.00, 53, 0.24, 1.68)
        loft.box(RED, s * 26.38, 0, 21.00, 0.24, 25.52, 1.68)
        loft.box(DARK, 0, s * 14.74, 17.16, 60.25, 3.12, 1.19)
        loft.box(DARK, s * 28.59, 0, 17.16, 3.07, 25.52, 1.19)
    for sx in (-1, 1):
        for j in range(1, 5):
            column(loft, sx * 30, -16 + 6.4 * j, 8.55, 17.03, 0.451)
    loft.finish("太和殿·檐间围护与侧柱", group, T)
    ridge = Mesh()
    ridge.box(RIDGE, 0, 0, 31.52, 29.12, 0.57, 0.9)
    ridge.box(CAP, 0, 0, 32.37, 29.06, 0.71, 0.19)
    for s in (-1, 1):
        ridge.box(CAP, 0, 0.284 * s, 31.78, 28.98, 0.074, 0.091)
        ridge.box(CAP, 0, 0.284 * s, 32.18, 28.98, 0.074, 0.064)
        m = Mesh()
        chiwen(m, s)
        m.finish("太和殿·" + ("东" if s > 0 else "西") + "正吻", group, T)
    ridge.finish("太和殿·正脊", group, T)
    timber(group, "太和殿下", -75, 30, 16, 16.68, 18.688, 11, 5, 3)
    timber(group, "太和殿上", -75, 26.5, 13, 20.99, 22.962, 9, 5, 4)


def leaf_mesh():
    m = Mesh()
    # All leaves share one set of rails, stiles, border mouldings and diamond lattice.
    w = 1.473
    for x in (0.072, w - 0.072):
        m.box(RED, x, 0, 0, 0.14, 0.145, 5.52)
    m.box(DARK, w / 2, 0, 0.15, w - 0.21, 0.087, 1.93)
    m.box(GLASS, w / 2, 0.008, 2.03, w - 0.21, 0.049, 3.29)
    for z in (0, 0.39, 1.58, 1.91, 5.16, 5.37):
        m.box(RED, w / 2, 0, z, w, 0.166, 0.15)
    for x in (0.17, w - 0.17):
        m.box(GOLD, x, -0.071, 0.56, 0.026, 0.027, 1.0)
    for z in (0.555, 1.537):
        m.box(GOLD, w / 2, -0.071, z, w - 0.32, 0.027, 0.027)
    for j in range(7):
        for k in range(3):
            a = 0.14 + k * 0.398
            b = 2.06 + j * 0.442
            for side in (-1, 1):
                m.loft(
                    RED,
                    [
                        [
                            (x, y, z + t)
                            for y, t in [
                                (-0.094, -0.024),
                                (-0.026, -0.024),
                                (-0.026, 0.024),
                                (-0.094, 0.024),
                            ]
                        ]
                        for x, z in [
                            (a, b + (0.442 if side < 0 else 0)),
                            (a + 0.398, b + (0.442 if side > 0 else 0)),
                        ]
                    ],
                )
            oval(m, GOLD, (a + 0.199, -0.094, b + 0.221), (0.046, 0.016, 0.046), 8)
    for x in (0.55, 0.935):
        m.box(RED, x, -0.054, 2.025, 0.038, 0.091, 3.16)
    for z in (2.31, 3.60, 4.9):
        m.box(GOLD, 0.09, -0.085, z, 0.17, 0.031, 0.114)
    return m


def zhonghe(group):
    place = location(0, -15)
    posts = Mesh()
    for x in (-11.5, -11.5 / 3, 11.5 / 3, 11.5):
        for y in (-11.5, -11.5 / 3, 11.5 / 3, 11.5):
            if max(abs(x), abs(y)) > 11:
                column(posts, x, y, 8.4, 15.12, 0.36)
    posts.box("JinzhuanFloor", 0, 0, 8.4, 18.64, 18.64, 0.084)
    posts.box(DARK, 0, 0, 14.71, 23.15, 23.15, 1.52)
    posts.finish("中和殿·四廊与金砖地", group, place)
    mesh = Mesh()
    skirt(mesh, 14.42, 14.42, 0.33, 0.33, 16.568, 7.82, 0.85)
    finial(mesh, 0, 0, 24.36, 1.08)
    mesh.finish("中和殿·单檐四角攒尖", group, place)
    timber(group, "中和殿", -15, 11.5, 11.5, 14.75, 16.568, 3, 3, 2)
    leaves = []
    for i, face in enumerate(SIDES):
        wall = Mesh()
        T = location(0, -15, i * pi / 2)
        for x in (-9.255, -3.085, 3.085, 9.255):
            wall.box(RED, x, -9.255, 8.4, 0.27, 0.30, 6.48)
        wall.box(BLUE, 0, -9.255, 14, 18.53, 0.24, 0.83)
        for bay in (-1, 0, 1):
            center = bay * 6.17
            if i and bay:
                wall.box(BRICK, center, -9.255, 8.4, 5.94, 0.275, 1.93)
                wall.box(GLASS, center, -9.255, 10.33, 5.94, 0.086, 3.67)
                for j in range(19):
                    wall.box(RED, center + (j - 9) * 0.306, -9.34, 10.33, 0.058, 0.13, 3.67)
                for j in range(8):
                    wall.box(RED, center, -9.35, 10.3 + j * 0.516, 6.08, 0.15, 0.086)
                continue
            wall.box(DARK, center, -9.255, 8.43, 5.96, 0.32, 0.067)
            for j in range(4):
                sign = 1 if j < 2 else -1
                swing = j in (1, 2) and bay == 0
                x = center - sign * (2 if j in (0, 3) else 1) * 1.48
                # A real hinge pivot. Local +X points along each leaf when closed.
                rotation = (0 if sign == 1 else pi) + (pi / 2 * sign if swing else 0)
                mat = (
                    T @ Matrix.Translation((x, -9.255, 8.502)) @ Matrix.Rotation(rotation, 4, "Z")
                )
                if sign < 0:
                    mat = mat @ Matrix.Diagonal((1, -1, 1, 1))
                leaves.append((f"_{face}_{bay + 1}_{j + 1}", mat))
        if i == 0:
            relocate_plaque(wall, place, "中和殿", -12.37, 15.05, 2.75)
        for dx in (-6.17, 0, 6.17) if i % 2 == 0 else (0,):
            width = 4.53 if i % 2 == 0 else 5.45
            for j in range(2):
                wall.box(STONE, dx, -12.505 - j * 0.41, 8, width, 0.41, 0.4 - 0.2 * j)
            if i % 2 == 0 and dx == 0:
                wall.loft(
                    "CarvedMarble",
                    [
                        [(x, y, z) for x, z in [(-0.62, 8), (0.62, 8), (0.62, h), (-0.62, h)]]
                        for y, h in [(-13.52, 8.033), (-12.3, 8.486)]
                    ],
                )
        wall.finish("中和殿·" + face + "立面", group, T)
    arrays(group, leaf_mesh(), "中和殿·槅扇", leaves)


def apply(master, make_group):
    strip_old()
    taihe(make_group(master, "30_太和殿檐脊"))
    zhonghe(make_group(master, "31_中和殿四面"))
    # Preserve hard edges on the bedding tiles and smooth only the glazed figures.
    for o in master.all_objects:
        if o.name.endswith(("角九兽", "角十兽", "正吻")):
            for f in o.data.polygons:
                if len(f.vertices) == 4:
                    f.use_smooth = True
