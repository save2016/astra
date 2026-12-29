"""Glazed ceramic ornaments. All animal meshes face local +X (the eave)."""

from math import atan2, cos, pi, sin

from geometry import Mesh
from mathutils import Matrix, Vector
from roofs import CAP, RIDGE, turn

ORDER = ("龙", "凤", "狮子", "天马", "海马", "狻猊", "押鱼", "獬豸", "斗牛", "行什")
GLAZE = "脊饰·蜜釉"
RECESS = "脊饰·凹纹"


def oval(m, mat, center, size, n=10):
    x, y, z = center
    a, b, c = size
    m.loft(
        mat,
        [
            [
                (
                    x + a * cos(t) * cos(2 * pi * i / n),
                    y + b * cos(t) * sin(2 * pi * i / n),
                    z + c * sin(t),
                )
                for i in range(n)
            ]
            for t in (-1.49, -0.94, -0.49, 0, 0.49, 0.94, 1.49)
        ],
    )


def stroke(m, mat, points, radii, n=7):
    """Varying-radius stroke for horns, crests, limbs and raised painted lines."""
    points = list(map(Vector, points))
    axis = Vector((0, 1, 0))
    rings = []
    for i, (p, r) in enumerate(zip(points, radii, strict=True)):
        direction = (points[min(i + 1, len(points) - 1)] - points[max(0, i - 1)]).normalized()
        if abs(direction.dot(axis)) > 0.997:
            axis = Vector((1, 0, 0)) if abs(direction.x) < 0.85 else Vector((0, 0, 1))
        v = direction.cross(axis).normalized()
        axis = v.cross(direction)
        rings.append(
            [
                tuple(p + r * (axis * cos(j * 2 * pi / n) + v * sin(j * 2 * pi / n)))
                for j in range(n)
            ]
        )
    m.loft(mat, rings)


def figure(kind):
    m = Mesh()
    # One octagonal bedding pad per ornament also provides an independent count datum.
    turn(m, RIDGE, 0, 0, [(0, 0.14), (0.045, 0.14), (0.075, 0.117)], 8)

    def mass(x, y, z, a, b, c, mat=GLAZE):
        oval(m, mat, (x, y, z), (a, b, c))

    def line(pts, widths, mat=CAP):
        stroke(m, mat, pts, widths)

    horse = kind in ("天马", "海马")
    bird = kind == "凤"
    fish = kind == "押鱼"
    upright = kind == "行什"
    head_z = 0.401 if horse or bird else (0.458 if upright else 0.326)
    head_x = 0.055 if upright else 0.103
    # Common body axis with legs meeting the foot instead of hovering above the tile.
    mass(-0.016, 0, 0.216, 0.096 if upright else 0.136, 0.088, 0.134 if upright else 0.081)
    for sign in (-1, 1):
        sy = sign * 0.053
        if fish:
            line(
                [(0.048, sy, 0.22), (-0.052, 2 * sy, 0.143), (-0.076, sy, 0.056)],
                [0.027, 0.046, 0.019],
            )
        else:
            mass(-0.081, sy, 0.157, 0.058, 0.045, 0.092)
            line(
                [(-0.078, sy, 0.146), (-0.07, sy, 0.093), (-0.02, sy, 0.073)],
                [0.033, 0.027, 0.032],
            )
            if not bird:
                line(
                    [
                        (0.061, sy, 0.217),
                        (0.074, sy, 0.127),
                        (0.096, sy, 0.077),
                        (0.126, sy, 0.074),
                    ],
                    [0.041, 0.022, 0.021, 0.023],
                )
    line(
        [(0.022, 0, 0.24), (head_x * 0.78, 0, head_z - 0.048), (head_x, 0, head_z)],
        [0.085, 0.062, 0.048],
        GLAZE,
    )
    mass(head_x, 0, head_z, 0.068, 0.065, 0.066)
    if bird:
        line([(0.12, 0, 0.4), (0.183, 0, 0.391), (0.199, 0, 0.37)], [0.035, 0.018, 0.006])
        line([(0.1, 0, 0.44), (0.046, 0, 0.492), (0.014, 0, 0.464)], [0.022, 0.018, 0.006])
    else:
        mass(head_x + 0.054, 0, head_z - (0.044 if horse else 0.022), 0.041, 0.052, 0.035, CAP)
        mass(head_x + 0.078, 0, head_z - (0.053 if horse else 0.029), 0.016, 0.037, 0.009, RECESS)
    for sign in (-1, 1):
        mass(head_x + 0.03, 0.052 * sign, head_z + 0.012, 0.013, 0.011, 0.012, RECESS)
        if not (bird or fish):
            line(
                [
                    (head_x - 0.028, 0.036 * sign, head_z + 0.027),
                    (head_x - 0.055, 0.054 * sign, head_z + 0.092),
                ],
                [0.026, 0.004],
            )
        if bird or kind in ("天马", "行什"):
            for j in range(4):
                line(
                    [
                        (0.026, 0.066 * sign, 0.24),
                        (-0.066, 0.105 * sign, 0.309),
                        (-0.169, 0.146 * sign, 0.445 - 0.049 * j),
                    ],
                    [0.031, 0.029, 0.004],
                    CAP if j % 2 else GLAZE,
                )
        if kind in ("龙", "斗牛"):
            horns = [
                (0.1, sign * 0.038, 0.375),
                (0.054, sign * 0.089, 0.428),
                (-0.027, sign * 0.095, 0.453),
            ]
            if kind == "斗牛":
                horns = [
                    (0.096, 0.049 * sign, 0.367),
                    (0.068, 0.149 * sign, 0.38),
                    (0.115, 0.185 * sign, 0.455),
                ]
            line(horns, [0.025, 0.022, 0.003])
            if kind == "龙":
                line([(0.067, 0.079 * sign, 0.415), (0.064, 0.098 * sign, 0.489)], [0.019, 0.003])
                line(
                    [
                        (0.165, 0.031 * sign, 0.311),
                        (0.115, 0.105 * sign, 0.275),
                        (0.019, 0.092 * sign, 0.278),
                    ],
                    [0.009, 0.007, 0.002],
                )
        if kind in ("狮子", "狻猊"):
            for j in range(5):
                a = j * pi / 4
                mass(
                    0.053 - 0.058 * sin(a),
                    sign * 0.061,
                    0.31 + 0.077 * cos(a),
                    0.041,
                    0.033,
                    0.034,
                    CAP,
                )
            if kind == "狻猊":
                line(
                    [
                        (0.095, 0.052 * sign, 0.36),
                        (0.036, 0.068 * sign, 0.445),
                        (-0.066, 0.062 * sign, 0.407),
                    ],
                    [0.031, 0.027, 0.003],
                )
        if horse:
            for j in range(4):
                line(
                    [
                        (0.056, 0.018 * sign, 0.38 - 0.021 * j),
                        (-0.017, 0.031 * sign, 0.34 - 0.021 * j),
                    ],
                    [0.019, 0.007],
                )
    if kind == "獬豸":
        line([(0.127, 0, 0.352), (0.139, 0, 0.445), (0.179, 0, 0.509)], [0.039, 0.019, 0.002])
    if fish:
        for j in range(5):
            line(
                [
                    (-0.087, 0, 0.235),
                    (-0.175, 0, 0.29 + j * 0.038),
                    (-0.132 + j * 0.03, 0, 0.471),
                ],
                [0.042, 0.025, 0.003],
            )
        mass(0.094, 0, 0.173, 0.086, 0.062, 0.116)
    elif upright:
        line([(0.124, -0.105, 0.144), (0.124, -0.105, 0.481)], [0.012, 0.012])
        for z in (0.154, 0.47):
            mass(0.124, -0.105, z, 0.027, 0.027, 0.031, CAP)
        line(
            [(0.019, -0.06, 0.317), (0.036, -0.104, 0.28), (0.124, -0.105, 0.332)],
            [0.03, 0.024, 0.024],
        )
    else:
        height = 0.474 if bird else (0.401 if kind in ("海马", "龙") else 0.312)
        line(
            [
                (-0.095, 0, 0.213),
                (-0.164, 0, 0.236),
                (-0.174, 0, height),
                (-0.118, 0, height + 0.023),
                (-0.1, 0, height - 0.02),
            ],
            [0.036, 0.026, 0.021, 0.019, 0.008],
        )
        if kind == "海马":
            mass(-0.159, 0, 0.336, 0.039, 0.041, 0.075, CAP)
    return m


def row(mesh, sx, sy, w, d, iw, idp, z, h, kick, count):
    """Lay a row along the real hip, from the eave in. Measure spacing horizontally."""
    length = ((w - iw) ** 2 + (d - idp) ** 2) ** 0.5
    yaw = atan2(sy * (d - idp), sx * (w - iw))
    for i, name in enumerate(ORDER[:count]):
        t = (0.51 + 0.395 * i) / length
        center = (
            sx * (w - t * (w - iw)),
            sy * (d - t * (d - idp)),
            z + h * (0.51 * t + 0.49 * t * t) + kick * (1 - t) ** 2 + 0.215,
        )
        item = figure(name)
        transform = Matrix.Translation(center) @ Matrix.Rotation(yaw, 4, "Z")
        base = len(mesh.points)
        mesh.points.extend(tuple(transform @ Vector(p)) for p in item.points)
        mesh.faces.extend(tuple(base + v for v in f) for f in item.faces)
        for slot in item.slots:
            if slot not in mesh.slots:
                mesh.slots.append(slot)
        mesh.indices.extend(mesh.slots.index(item.slots[i]) for i in item.indices)


def chiwen(mesh, side):
    """An inward-facing dragon jaw and curled fin. Profile is a reconstruction."""

    def pos(u, v, h):
        return (side * (14.54 + u), v, 31.65 + h)

    # Broad foot, tapering S-shaped neck and upturned crown.
    profile = [
        (0, 0.12, 1.05, 0.40),
        (0.44, 0.07, 1.24, 0.43),
        (1.04, 0.21, 1.07, 0.39),
        (1.65, 0.42, 0.78, 0.36),
        (2.03, 0.67, 0.53, 0.315),
        (2.49, 0.78, 0.37, 0.27),
        (2.91, 0.60, 0.30, 0.24),
        (3.24, 0.21, 0.29, 0.20),
        (3.4, -0.16, 0.16, 0.15),
    ]
    mesh.loft(
        GLAZE,
        [
            [pos(u + a * cos(j * pi / 12), b * sin(j * pi / 12), h) for j in range(24)]
            for h, u, a, b in profile
        ],
    )
    stroke(
        mesh,
        CAP,
        [pos(-1.21, 0, 0.83), pos(-0.95, 0, 1.14), pos(-0.51, 0, 1.19), pos(0.14, 0, 1.5)],
        [0.16, 0.22, 0.19, 0.245],
        12,
    )
    for sign in (-1, 1):
        for j in range(5):
            t = j * 0.105
            stroke(
                mesh,
                CAP,
                [
                    pos(u + t, sign * v, h)
                    for u, v, h in [
                        (-0.41, 0.36, 1.25),
                        (-0.07, 0.315, 1.85),
                        (0.37, 0.26, 2.37),
                        (0.39, 0.23, 2.78),
                        (0.04, 0.185, 3.15),
                        (-0.27, 0.145, 3.34),
                    ]
                ],
                [0.055, 0.05, 0.048, 0.04, 0.024, 0.01],
            )
        oval(mesh, RIDGE, pos(-0.41, 0.32 * sign, 1.21), (0.27, 0.12, 0.235))
        oval(mesh, RECESS, pos(-0.47, 0.43 * sign, 1.23), (0.093, 0.042, 0.097))
        for j in range(5):
            u = -1.10 + j * 0.147
            stroke(
                mesh,
                CAP,
                [pos(u, sign * 0.347, 0.97), pos(u - 0.034, sign * 0.37, 0.807)],
                [0.067, 0.009],
            )
    for j in range(7):
        u = 1.08 + 0.14 * sin(j * 0.47)
        stroke(
            mesh,
            RIDGE,
            [pos(u - 0.42, 0, 0.5 + j * 0.34), pos(u + 0.126, 0, 0.75 + j * 0.34)],
            [0.175, 0.024],
        )
