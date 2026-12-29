"""Taihe ritual furnishings. Local origin is the centre of each stone seat."""

from math import cos, pi, radians, sin, sqrt

from ceramics import oval, stroke
from geometry import Mesh, material
from halls import location
from mathutils import Matrix, Vector
from roofs import turn
from stone_relief import MARBLE, PATINA
from terrace import RISE

BRONZE = "烧古铜·深褐"
EDGE = "铜·磨亮"
GILT = "铜·鎏金"
OXIDE = "铜·暗部"
SAND = "石亭·浅灰"


def metals():
    for name, base, metal, rough in [
        (BRONZE, (0.16, 0.092, 0.038), 0.7, 0.42),
        (EDGE, (0.39, 0.21, 0.066), 0.8, 0.31),
        (GILT, (0.74, 0.386, 0.079), 0.83, 0.30),
        (OXIDE, (0.056, 0.053, 0.028), 0.59, 0.51),
        (SAND, (0.48, 0.45, 0.394), 0, 0.49),
    ]:
        mat = material(name, base, rough, metal)
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        bs = nodes.get("Principled BSDF")
        coord = nodes.new("ShaderNodeTexCoord")
        coord.location = (-860, 0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = (-660, 0)
        noise.inputs["Scale"].default_value = 6.5
        noise.inputs["Detail"].default_value = 5
        links.new(coord.outputs["Object"], noise.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.location = (-408, 130)
        a, b = ramp.color_ramp.elements
        a.position = 0.22
        b.position = 0.8
        a.color = (
            (0.042, 0.074, 0.056, 1) if name == BRONZE else tuple(c * 0.68 for c in base) + (1,)
        )
        b.color = tuple(c * 1.15 for c in base) + (1,)
        links.new(noise.outputs[0], ramp.inputs[0])
        links.new(ramp.outputs[0], bs.inputs["Base Color"])
        remap = nodes.new("ShaderNodeMapRange")
        remap.location = (-365, -165)
        remap.inputs[3].default_value = rough + 0.12
        remap.inputs[4].default_value = rough - 0.09
        links.new(noise.outputs[0], remap.inputs[0])
        links.new(remap.outputs[0], bs.inputs["Roughness"])


def ring(m, mat, center, radius, bar, vertical=False, n=36):
    x, y, z = center
    points = []
    for j in range(n + 1):
        a = 2 * pi * j / n
        u, v = radius * cos(a), radius * sin(a)
        points.append((x + u, y, z + v) if vertical else (x + u, y + v, z))
    stroke(m, mat, points, [bar] * len(points), 8)


def plinth(m, w, d, h):
    m.loft(
        MARBLE,
        [
            [
                (w * i * r / 2, d * j * r / 2, z * h)
                for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]
            for z, r in [
                (0, 1),
                (0.105, 1),
                (0.14, 0.96),
                (0.225, 0.95),
                (0.29, 1),
                (0.35, 1),
                (0.47, 0.84),
                (0.62, 0.82),
                (0.76, 0.96),
                (0.81, 0.96),
                (0.84, 1),
                (0.96, 1),
                (1, 0.97),
            ]
        ],
    )
    for i in range(9):
        for s in (-1, 1):
            oval(
                m,
                MARBLE,
                ((i - 4) * w * 0.10, s * d * 0.45, h * 0.73),
                (0.045 * w, 0.054, h * 0.115),
                8,
            )


def censer(m, d):
    # Stone drum with a carved lotus band, three cast legs, separate lug handles
    # and an open lantern-like middle stage between the belly and canopy.
    r = d / 2
    turn(
        m,
        MARBLE,
        0,
        0,
        [
            (0, 0.75),
            (0.095, 0.75),
            (0.136, 0.704),
            (0.176, 0.71),
            (0.21, 0.745),
            (0.31, 0.621),
            (0.435, 0.596),
            (0.51, 0.74),
            (0.6, 0.74),
        ],
        36,
    )
    for j in range(26):
        a = 2 * pi * j / 26
        oval(m, MARBLE, (0.651 * cos(a), 0.651 * sin(a), 0.46), (0.067, 0.067, 0.072), 8)
    for j in range(3):
        a = -pi / 2 + j * 2 * pi / 3
        x, y = 0.304 * cos(a), 0.304 * sin(a)
        turn(
            m,
            BRONZE,
            x,
            y,
            [(0.60, 0.089), (0.66, 0.095), (0.70, 0.056), (0.88, 0.071), (1.03, 0.122)],
            12,
        )
        ring(m, EDGE, (x, y, 0.731), 0.061, 0.01, n=12)
    turn(
        m,
        BRONZE,
        0,
        0,
        [
            (0.88, r * 0.55),
            (0.95, r * 0.81),
            (1.075, r * 0.96),
            (1.25, r),
            (1.373, r * 0.945),
            (1.412, r * 0.96),
            (1.45, r * 1.025),
            (1.505, r * 1.025),
        ],
        44,
    )
    for z, rr in [(0.965, 0.83), (1.104, 0.972), (1.34, 0.964), (1.48, 1.03)]:
        ring(m, EDGE, (0, 0, z), rr * r, 0.015)
    for j in range(28):
        a = 2 * pi * j / 28

        def at(t, z, a=a):
            return ((r + 0.002) * cos(a + t), (r + 0.002) * sin(a + t), z)

        stroke(
            m,
            EDGE,
            [at(-0.11, 1.222), at(0, 1.304), at(0.11, 1.222), at(0, 1.132), at(-0.11, 1.222)],
            [0.009] * 5,
        )
        oval(m, BRONZE, at(0, 1.22), (0.025, 0.025, 0.039), 8)
    for s in (-1, 1):
        stroke(
            m,
            BRONZE,
            [
                (s * x, 0, z)
                for x, z in [
                    (r - 0.055, 1.23),
                    (r + 0.094, 1.31),
                    (r + 0.158, 1.54),
                    (r + 0.206, 1.7),
                    (r + 0.188, 1.786),
                    (r + 0.081, 1.805),
                    (r + 0.051, 1.732),
                    (r + 0.106, 1.7),
                ]
            ],
            [0.066, 0.053, 0.042, 0.05, 0.064, 0.056, 0.038, 0.017],
            10,
        )
    for j in range(14):
        a = 2 * pi * j / 14
        turn(m, BRONZE, 0.296 * cos(a), 0.296 * sin(a), [(1.5, 0.043), (1.84, 0.038)], 8)
    turn(
        m,
        BRONZE,
        0,
        0,
        [
            (1.818, 0.354),
            (1.86, 0.478),
            (1.9, 0.478),
            (1.939, 0.394),
            (2.025, 0.268),
            (2.08, 0.241),
            (2.109, 0.34),
            (2.14, 0.34),
            (2.26, 0.16),
            (2.32, 0.097),
        ],
        36,
    )
    for i in range(24):
        a = i * pi / 12
        stroke(
            m,
            EDGE,
            [
                (r0 * cos(a), r0 * sin(a), z)
                for z, r0 in [(1.909, 0.448), (1.96, 0.38), (2.065, 0.245)]
            ],
            [0.013, 0.01, 0.01],
        )
    turn(
        m,
        EDGE,
        0,
        0,
        [
            (2.30, 0.11),
            (2.35, 0.118),
            (2.4, 0.076),
            (2.448, 0.12),
            (2.52, 0.1),
            (2.568, 0.046),
            (2.6, 0.018),
        ],
        24,
    )


def vat(m):
    turn(
        m,
        MARBLE,
        0,
        0,
        [(0, 1.02), (0.098, 1.02), (0.13, 0.955), (0.35, 0.955), (0.38, 0.99), (0.46, 0.99)],
        40,
    )
    turn(
        m,
        GILT,
        0,
        0,
        [
            (0.46, 0.64),
            (0.5, 0.67),
            (0.57, 0.72),
            (0.83, 0.83),
            (1.16, 0.879),
            (1.45, 0.85),
            (1.64, 0.76),
            (1.71, 0.735),
            (1.767, 0.79),
            (1.821, 0.79),
            (1.833, 0.73),
            (1.8, 0.692),
            (1.71, 0.684),
            (1.54, 0.727),
            (1.3, 0.79),
            (0.96, 0.8),
            (0.57, 0.6),
        ],
        52,
    )
    ring(m, GILT, (0, 0, 1.74), 0.766, 0.021)
    for sign in (-1, 1):
        y = 0.83 * sign
        oval(m, EDGE, (0, y, 1.34), (0.217, 0.071, 0.195), 16)
        for s in (-1, 1):
            oval(m, GILT, (s * 0.08, y * 1.08, 1.385), (0.084, 0.057, 0.061), 12)
            oval(m, OXIDE, (s * 0.063, y * 1.14, 1.384), (0.025, 0.015, 0.023), 10)
        oval(m, GILT, (0, y * 1.14, 1.303), (0.117, 0.077, 0.09))
        ring(m, GILT, (0, 0.977 * sign, 1.128), 0.171, 0.036, True)
        for j in range(16):
            a = j * pi / 8
            oval(
                m,
                EDGE,
                (0.231 * cos(a), 0.851 * sign, 1.329 + 0.201 * sin(a)),
                (0.043, 0.038, 0.044),
                10,
            )
        for side in (-1, 1):
            stroke(
                m,
                EDGE,
                [
                    (side * u, v * sign, z)
                    for u, v, z in [
                        (0.037, 0.938, 1.37),
                        (0.079, 0.948, 1.459),
                        (0.127, 0.928, 1.47),
                        (0.209, 0.885, 1.41),
                    ]
                ],
                [0.027, 0.032, 0.023, 0.011],
            )
            oval(m, OXIDE, (side * 0.044, 0.983 * sign, 1.318), (0.017, 0.012, 0.023))
    turn(m, "River_Water", 0, 0, [(1.415, 0.718), (1.435, 0.724)], 48)


def crane(m):
    plinth(m, 1.06, 1.13, 0.74)
    turn(m, BRONZE, 0, 0, [(0.74, 0.37), (0.78, 0.37), (0.809, 0.33)], 28)
    for s in (-1, 1):
        x = 0.113 * s
        stroke(
            m,
            BRONZE,
            [(x, 0.013, 0.804), (x, 0.012, 1.34), (x, -0.025, 1.825)],
            [0.031, 0.037, 0.053],
            12,
        )
        oval(m, BRONZE, (x, 0.012, 1.327), (0.051, 0.052, 0.067))
        for k in (-1, 0, 1):
            stroke(
                m,
                BRONZE,
                [(x, 0, 0.843), (x + k * 0.058, -0.111, 0.828), (x + k * 0.094, -0.22, 0.819)],
                [0.026, 0.019, 0.01],
            )
    oval(m, BRONZE, (0, 0, 1.949), (0.253, 0.478, 0.262), 22)
    for s in (-1, 1):
        oval(m, BRONZE, (s * 0.167, 0.056, 1.983), (0.132, 0.389, 0.221), 18)
        for j in range(9):
            t = j / 8
            stroke(
                m,
                BRONZE,
                [
                    (s * 0.22, -0.21 + 0.24 * t, 2.11 - 0.25 * t),
                    (s * 0.29, 0.018 + 0.15 * t, 2.05 - 0.185 * t),
                    (s * 0.225, 0.288 + 0.12 * t, 2.026 - 0.21 * t),
                    (s * 0.126, 0.57 + 0.07 * t, 1.885 - 0.19 * t),
                ],
                [0.035, 0.042, 0.037, 0.013],
            )
    stroke(
        m,
        BRONZE,
        [
            (0, y, z)
            for y, z in [
                (-0.21, 2),
                (-0.365, 2.175),
                (-0.428, 2.36),
                (-0.44, 2.565),
                (-0.41, 2.764),
                (-0.41, 2.942),
                (-0.485, 3.095),
            ]
        ],
        [0.166, 0.134, 0.097, 0.078, 0.067, 0.07, 0.079],
        18,
    )
    for sign in (-1, 1):
        for j in range(8):
            t = j / 8
            stroke(
                m,
                EDGE,
                [
                    (sign * 0.216, -0.109 + t * 0.28, 2.078 - 0.16 * t),
                    (sign * 0.292, 0.075 + t * 0.133, 2.027 - 0.16 * t),
                    (sign * 0.18, 0.474 + t * 0.086, 1.952 - 0.226 * t),
                ],
                [0.006, 0.009, 0.003],
            )
    oval(m, BRONZE, (0, -0.526, 3.134), (0.09, 0.155, 0.094), 16)
    oval(m, EDGE, (0, -0.498, 3.208), (0.059, 0.081, 0.025), 12)
    stroke(
        m,
        EDGE,
        [(0, -0.621, 3.158), (0, -0.738, 3.222), (0, -1.005, 3.413)],
        [0.053, 0.039, 0.003],
        14,
    )
    for s in (-1, 1):
        oval(m, EDGE, (s * 0.081, -0.57, 3.164), (0.015, 0.023, 0.019))
        oval(m, OXIDE, (s * 0.094, -0.572, 3.164), (0.008, 0.011, 0.012))


def tortoise(m):
    plinth(m, 1.49, 1.74, 0.81)
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = i * 0.395, j * 0.462
            stroke(
                m,
                BRONZE,
                [(x * 0.79, y * 0.7, 1.187), (x, y, 1.031), (x, y * 1.107, 0.861)],
                [0.137, 0.128, 0.113],
                12,
            )
            oval(m, BRONZE, (x, y * 1.132, 0.884), (0.145, 0.191, 0.074), 12)
            for k in (-1, 0, 1):
                oval(m, EDGE, (x + 0.081 * k, y * 1.45, 0.842), (0.033, 0.081, 0.032))
    oval(m, BRONZE, (0, 0, 1.129), (0.528, 0.727, 0.228), 22)
    oval(m, BRONZE, (0, 0, 1.253), (0.605, 0.782, 0.345), 28)

    def shell(x, y):
        return (x, y, 1.253 + 0.345 * sqrt(max(0, 1 - (x / 0.605) ** 2 - (y / 0.782) ** 2)))

    for row in range(-2, 3):
        for col in range(-2, 3):
            x = col * 0.252 + (row % 2) * 0.126
            y = row * 0.222
            pts = [(x + 0.147 * sin(k * pi / 3), y + 0.147 * cos(k * pi / 3)) for k in range(7)]
            if max((u / 0.605) ** 2 + (v / 0.782) ** 2 for u, v in pts) < 1:
                stroke(m, EDGE, [shell(u, v) for u, v in pts], [0.014] * 7)
    for j in range(36):
        a = 2 * pi * j / 36
        oval(m, BRONZE, (0.576 * cos(a), 0.762 * sin(a), 1.222), (0.06, 0.068, 0.049), 8)
    stroke(
        m, BRONZE, [(0, 0.61, 1.13), (0, 0.796, 1.11), (0.066, 0.894, 1.19)], [0.09, 0.048, 0.012]
    )
    stroke(
        m,
        BRONZE,
        [(0, -0.52, 1.155), (0, -0.751, 1.28), (0, -0.838, 1.535), (0, -0.903, 1.734)],
        [0.148, 0.142, 0.122, 0.127],
        16,
    )
    oval(m, BRONZE, (0, -0.985, 1.792), (0.171, 0.223, 0.168), 16)
    oval(m, BRONZE, (0, -1.162, 1.76), (0.145, 0.156, 0.092))
    for j in range(5):
        neck_z = 1.301 + j * 0.073
        ring(m, BRONZE, (0, -0.766 - j * 0.03, neck_z), 0.128, 0.013)
    for sign in (-1, 1):
        stroke(
            m,
            BRONZE,
            [
                (sign * 0.051, -1.182, 1.882),
                (sign * 0.119, -1.13, 1.938),
                (sign * 0.18, -1.069, 1.92),
                (sign * 0.225, -0.911, 1.952),
            ],
            [0.023, 0.034, 0.031, 0.007],
        )
        for j in range(3):
            stroke(
                m,
                BRONZE,
                [
                    (sign * 0.15, -1.031, 1.815 - 0.041 * j),
                    (sign * 0.188, -0.928, 1.77 - 0.046 * j),
                    (sign * 0.159, -0.777, 1.804 - 0.067 * j),
                ],
                [0.029, 0.032, 0.005],
            )
        oval(m, OXIDE, (sign * 0.058, -1.269, 1.818), (0.019, 0.025, 0.018))
    oval(m, OXIDE, (0, -1.21, 1.704), (0.116, 0.115, 0.024))
    for s in (-1, 1):
        stroke(
            m,
            EDGE,
            [(s * 0.095, -0.91, 1.87), (s * 0.129, -0.798, 1.974), (s * 0.152, -0.706, 2.077)],
            [0.046, 0.035, 0.011],
        )
        oval(m, EDGE, (s * 0.123, -1.107, 1.862), (0.052, 0.051, 0.045))
        oval(m, OXIDE, (s * 0.146, -1.13, 1.864), (0.029, 0.033, 0.03))
        stroke(
            m,
            BRONZE,
            [(s * 0.116, -1.16, 1.763), (s * 0.216, -0.98, 1.699), (s * 0.153, -0.901, 1.58)],
            [0.018, 0.024, 0.009],
        )


def dial(m):
    plinth(m, 1.49, 1.49, 0.52)
    for s in (-1, 1):
        for t in (-1, 1):
            m.box(MARBLE, s * 0.412, t * 0.412, 0.52, 0.217, 0.217, 0.75)
    m.box(MARBLE, 0, 0, 1.27, 1.32, 1.32, 0.155)
    turn(m, MARBLE, 0, 0, [(1.425, 0.286), (1.506, 0.191), (1.821, 0.121), (2.042, 0.126)])
    # Equatorial dial, axis inclined by the approximate local latitude to the horizon.
    start = len(m.points)
    turn(m, MARBLE, 0, 0, [(-0.062, 0.632), (-0.046, 0.658), (0.05, 0.658), (0.071, 0.63)], 64)
    turn(m, BRONZE, 0, 0, [(-0.672, 0.012), (-0.06, 0.027), (0.07, 0.027), (0.717, 0.009)], 16)
    for sign in (-1, 1):
        ring(m, PATINA, (0, 0, sign * 0.063), 0.56, 0.012, n=48)
        for i in range(48):
            a = i * pi / 24
            stroke(
                m,
                PATINA,
                [
                    (r * cos(a), r * sin(a), 0.068 if sign > 0 else -0.062)
                    for r in (0.459 if i % 4 == 0 else 0.514, 0.597)
                ],
                [0.009, 0.009],
                5,
            )
    T = Matrix.Translation((0, 0, 2.09)) @ Matrix.Rotation(radians(-50.1), 4, "X")
    m.points[start:] = [tuple(T @ Vector(p)) for p in m.points[start:]]
    for j in range(3):
        m.box(MARBLE, 0, -0.87 - 0.25 * j, 0, 0.95, 0.25, 0.39 - 0.13 * j)


def measure(m):
    plinth(m, 1.68, 1.63, 0.87)
    for s in (-1, 1):
        for t in (-1, 1):
            m.box(SAND, 0.66 * s, 0.58 * t, 0.87, 0.144, 0.144, 1.22)
    m.box(MARBLE, 0, 0, 2.09, 1.69, 1.52, 0.124)
    m.loft(
        SAND,
        [
            [(x * w, y * d, h) for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
            for w, d, h in [(1.026, 0.92, 2.21), (0.795, 0.65, 2.354), (0.763, 0.051, 2.77)]
        ],
    )
    m.box(MARBLE, 0, 0, 2.72, 1.68, 0.173, 0.156)
    for s in (-1, 1):
        m.box(MARBLE, s * 0.782, 0, 2.80, 0.096, 0.164, 0.177)
    m.box(GILT, 0, 0, 0.87, 0.638, 0.59, 0.085)
    for s in (-1, 1):
        m.box(GILT, 0.292 * s, 0, 0.955, 0.054, 0.591, 0.61)
        m.box(GILT, 0, 0.27 * s, 0.955, 0.56, 0.052, 0.61)
        m.box(GILT, 0, 0.282 * s, 1.529, 0.675, 0.081, 0.047)
        m.box(GILT, 0.306 * s, 0, 1.529, 0.067, 0.613, 0.047)
        turn(
            m,
            GILT,
            0.423 * s,
            0,
            [
                (1.12, 0.12),
                (1.14, 0.135),
                (1.42, 0.135),
                (1.45, 0.153),
                (1.45, 0.11),
                (1.17, 0.11),
            ],
            20,
        )
    for j in range(3):
        m.box(MARBLE, 0, -0.94 - 0.25 * j, 0, 0.96, 0.25, 0.65 - 0.215 * j)


def apply(group):
    metals()

    def put(kind, label, x, y, z, angle=0, d=1):
        m = Mesh()
        if kind == "鼎式香炉":
            censer(m, d)
        else:
            {"铜龟": tortoise, "铜鹤": crane, "铜缸": vat, "日晷": dial, "嘉量": measure}[kind](m)
        obj = m.finish(kind + "·" + label, group, location(x, y, angle))
        obj.location.z = z
        obj["器类"] = kind
        obj["依据"] = "陈设定位推演，详见第四批依据"
        for f in obj.data.polygons:
            if (
                len(f.vertices) == 4
                and abs(f.normal.z) < 0.95
                and obj.material_slots[f.material_index].name in (BRONZE, EDGE, GILT, OXIDE)
            ):
                f.use_smooth = True

    for sign, side in [(-1, "西"), (1, "东")]:
        # The inventory is attested. The exact split by terrace is a reversible hypothesis.
        for level, xs in enumerate(
            [(9.45, 19.95, 31.32, 38.45), (9.45, 32.72), (9.45, 19.95, 31.32)]
        ):
            for j, x in enumerate(xs):
                put(
                    "鼎式香炉",
                    side + "下中上"[level] + str(j + 1),
                    x * sign,
                    -107.72 + level * 4.8,
                    (level + 1) * RISE,
                    d=0.90 if level == 1 else 1,
                )
        put("铜龟", side, 4.05 * sign, -96.62, 8, sign * -0.46)
        put("铜鹤", side, 7.04 * sign, -94.24, 8, sign * -0.70)
        for j, x in enumerate((19.81, 32.1)):
            put("铜缸", side + str(j + 1), x * sign, -115.47, 0)
    put("日晷", "东", 14.15, -95.42, 8)
    put("嘉量", "西", -14.15, -95.42, 8)
