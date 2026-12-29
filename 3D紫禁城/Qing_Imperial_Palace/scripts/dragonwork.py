"""Raised linework, in local tangent planes. -Y faces the viewer, Z is up."""

from math import cos, pi, sin

from ceramics import oval, stroke
from geometry import Mesh
from mathutils import Vector

FOIL = "沥粉·亮金"
GILT = "漆地·沉金"
INK = "漆雕·深影"
LAC = "殿内·朱漆"
SEA = "殿内·石绿"
AZ = "殿内·石青"
SUN = "地平·髹金"
PEARL = "藻井·银珠"


def line(m, pts, r=0.012, mat=FOIL):
    stroke(m, mat, pts, [r] * len(pts) if isinstance(r, (int, float)) else r, 6)


def spiral(m, x, y, z, r, s=1, mat=FOIL):
    line(
        m,
        [
            (x + s * r * (1 - i / 24) * cos(i * 0.42), y, z + r * (1 - i / 24) * sin(i * 0.42))
            for i in range(21)
        ],
        r * 0.109,
        mat,
    )


def mask(m, x, y, z, u):
    def mass(a, b, c, w, d, h, mat=FOIL):
        oval(m, mat, (x + a * u, y + b * u, z + c * u), (w * u, d * u, h * u), 12)

    def ridge(seq, rr, mat=FOIL):
        line(m, [(x + a * u, y + b * u, z + c * u) for a, b, c in seq], [r * u for r in rr], mat)

    mass(0, 0, 0, 0.65, 0.43, 0.62, GILT)
    mass(0, -0.43, -0.37, 0.53, 0.24, 0.19, INK)
    mass(0, -0.52, -0.49, 0.48, 0.26, 0.109)
    mass(0, -0.54, -0.135, 0.52, 0.32, 0.22)
    for s in (-1, 1):
        mass(s * 0.25, -0.395, 0.15, 0.198, 0.123, 0.186)
        mass(s * 0.24, -0.501, 0.15, 0.085, 0.057, 0.098, INK)
        mass(s * 0.18, -0.812, -0.106, 0.077, 0.05, 0.05, INK)
        mass(s * 0.33, -0.686, -0.315, 0.044, 0.046, 0.098)
        ridge(
            [
                (s * 0.27, 0.0, 0.38),
                (s * 0.66, 0.03, 0.91),
                (s * 0.74, 0.06, 1.36),
                (s * 0.98, 0, 1.63),
            ],
            [0.14, 0.089, 0.057, 0.014],
        )
        ridge(
            [(s * 0.72, 0.04, 1.12), (s * 1.03, 0, 1.28), (s * 1.11, -0.03, 1.5)],
            [0.074, 0.043, 0.01],
        )
        ridge(
            [
                (s * 0.08, -0.41, 0.22),
                (s * 0.24, -0.5, 0.41),
                (s * 0.5, -0.3, 0.35),
                (s * 0.82, -0.1, 0.58),
            ],
            [0.081, 0.107, 0.072, 0.016],
        )
        for i in range(5):
            q = 0.33 - i * 0.19
            ridge(
                [
                    (s * 0.38, 0, q),
                    (s * 0.76, -0.08, q - 0.16),
                    (s * 1.05, 0.01, q + 0.03),
                    (s * 1.26, 0.07, q + 0.34),
                ],
                [0.14, 0.113, 0.068, 0.005],
                FOIL if i % 2 == 0 else SUN,
            )
        ridge(
            [
                (s * 0.26, -0.71, -0.16),
                (s * 0.75, -0.63, -0.31),
                (s * 1.06, -0.32, -0.7),
                (s * 1.5, -0.19, -0.51),
                (s * 1.61, -0.12, -0.22),
            ],
            [0.05, 0.04, 0.035, 0.026, 0.01],
        )
    for i in range(-3, 4):
        ridge(
            [
                (i * 0.1, -0.45, -0.47),
                (i * 0.14, -0.32, -0.86),
                (i * 0.17 + 0.1, -0.12, -1.32 + 0.15 * abs(i)),
            ],
            [0.072, 0.055, 0.008],
        )


def scales(m, pts, r):
    line(m, pts, [r * min(1, 0.19 + i * 0.075) for i in range(len(pts))], SUN)
    for i in range(4, len(pts) - 1):
        v = Vector(pts[i])
        t = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        side = Vector((t.z, 0, -t.x))
        u = r * min(1, 0.19 + i * 0.075)
        line(
            m,
            [
                v
                + side * (u * j * 0.27)
                + Vector((0, -u * (1 - 0.036 * j * j), 0))
                + t * (u * (0.25 - 0.06 * j * j))
                for j in range(-3, 4)
            ],
            u * 0.119,
            FOIL,
        )
        if i % 2:
            line(
                m,
                [v + side * u * 0.78, v + side * u * 1.47 - t * u * 0.33],
                [u * 0.285, 0.002],
                FOIL,
            )


def limb(m, p, r, s):
    v = Vector(p)
    wrist = v + Vector((s * 2.8, -0.51, -0.82)) * r
    line(m, [v, v + Vector((1.6 * s, 0, -1.5)) * r, wrist], [r * 0.68, r * 0.54, r * 0.38])
    for k in range(-2, 3):
        a = k * 0.58
        line(
            m,
            [
                wrist,
                wrist + Vector((s * cos(a), 0, sin(a))) * r * 1.18,
                wrist + Vector((s * cos(a) * 1.53, -0.13, 1.5 * sin(a) - 0.39)) * r,
            ],
            [r * 0.21, r * 0.13, r * 0.024],
        )


def relief():
    m = Mesh()
    path = [(0.166 * sin(i * 0.222), -0.012, 0.1 + i * 0.029) for i in range(57)]
    scales(m, path, 0.063)
    for i, s in [(12, -1), (23, 1), (38, -1), (49, 1)]:
        limb(m, path[i], 0.049, s)
    mask(m, 0, -0.046, 1.78, 0.136)
    for j in range(7):
        s = (-1) ** j
        spiral(m, 0.243 * s, -0.013, 0.26 + 0.237 * j, 0.069, s)
    oval(m, FOIL, (0.178, -0.041, 1.53), (0.057, 0.05, 0.057))
    return m


def post_dragon():
    # Unroll the circumference first. Bend the whole design onto the shaft,
    # including antlers, limbs and fine ridges, so it reads as gilded relief.
    m = Mesh()
    pts = []
    for j in range(137):
        t = j / 136
        pts.append((6.28 * (t - 1) + 0.27 * sin(10 * pi * t), -0.001, 0.7 + t * 8.27))
    scales(m, pts, 0.149)
    for j, s in [(26, 1), (47, -1), (90, 1), (117, -1)]:
        limb(m, pts[j], 0.154, s)
    mask(m, 0, -0.059, 9.27, 0.37)
    for i in range(14):
        z = 0.84 + i * 0.68
        # Keep the cloud relief to the unoccupied side of the winding body.
        x = pts[min(136, round((z - 0.7) / 8.27 * 136))][0] + 1.52
        spiral(m, x, 0, z, 0.211, (-1) ** i)
        spiral(m, x + 0.235, 0, z - 0.083, 0.11, -1)
        line(
            m,
            [(x + 0.18, 0, z - 0.1), (x + 0.4, 0, z - 0.23), (x + 0.63, 0, z - 0.06)],
            [0.031, 0.018, 0.005],
        )
    for j, (x, y, z) in enumerate(m.points):
        radius = 0.499 - y * 0.185
        m.points[j] = (radius * sin(2 * x), -radius * cos(2 * x), z)
    return m


def ceiling_dragon():
    m = Mesh()
    pts = []
    for i in range(115):
        t = i / 114
        a = t * pi * 3.79
        r = 2.09 - 1.79 * t
        pts.append((r * cos(a), -0.075 - 0.23 * t, r * sin(a)))
    scales(m, pts, 0.19)
    for j, s in [(17, -1), (38, 1), (63, 1), (83, -1)]:
        limb(m, pts[j], 0.166, s)
    mask(m, 0, -0.41, 0, 0.463)
    for i in range(9):
        a = 2 * pi * i / 9
        spiral(m, 1.99 * cos(a), -0.021, 1.99 * sin(a), 0.202)
    return m
