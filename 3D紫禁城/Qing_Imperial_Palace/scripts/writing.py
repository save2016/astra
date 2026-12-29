"""Small study fixtures in world metres. The origin of each prop is its bearing plane."""

from math import cos, pi, sin

from ceramics import oval
from dragonwork import AZ, FOIL, SEA, line, spiral
from geometry import Mesh
from imperial_hall import BRASS
from joinery import CLO, INK, JADE, PAPER, SILK, WOOD, ZITAN, part
from mathutils import Matrix
from roofs import turn


def volumes(g, name, T, n):
    m = Mesh()
    for i in range(n):
        t = 0.056 * i
        x = 0.009 * sin(2 * i)
        m.box(AZ, x, 0, t, 0.357, 0.249, 0.005)
        m.box(PAPER, x, 0, t + 0.005, 0.349, 0.241, 0.046)
        m.box(AZ, x, 0, t + 0.051, 0.357, 0.249, 0.005)
        m.box(PAPER, x + 0.119, 0.014, t + 0.055, 0.039, 0.169, 0.0017)
        for j in range(4):
            y = (j - 1.5) * 0.057
            line(
                m,
                [
                    (x - 0.153, y, t + 0.055),
                    (x - 0.18, y, t + 0.055),
                    (x - 0.18, y, t + 0.0032),
                    (x - 0.159, y, t + 0.0032),
                ],
                0.0024,
                PAPER,
            )
    return part(m, g, name, T, "线装书", [(0, 0)])


def vase(g, name, T, cloisonne=False):
    m = Mesh()
    color = CLO if cloisonne else JADE
    edge = FOIL if cloisonne else AZ
    profile = [
        (0, 0.074),
        (0.026, 0.074),
        (0.051, 0.064),
        (0.104, 0.102),
        (0.183, 0.134),
        (0.235, 0.132),
        (0.282, 0.108),
        (0.327, 0.057),
        (0.413, 0.047),
        (0.471, 0.067),
        (0.49, 0.073),
    ]
    m.loft(
        color,
        [
            [(r * cos(j * pi / 20), r * sin(j * pi / 20), z) for j in range(40)]
            for z, r in profile
            + [
                (0.49, 0.061),
                (0.414, 0.036),
                (0.317, 0.046),
                (0.171, 0.119),
                (0.052, 0.045),
                (0.025, 0.042),
                (0, 0.044),
            ]
        ],
        True,
    )
    turn(m, color, 0, 0, [(0, 0.062), (0.009, 0.062)])
    for z, r in [
        (0, 0.075),
        (0.036, 0.073),
        (0.157, 0.126),
        (0.226, 0.135),
        (0.321, 0.068),
        (0.458, 0.066),
        (0.481, 0.075),
    ]:
        turn(m, edge, 0, 0, [(z, r), (z + 0.006, r)], 40)
    for j in range(12):
        a = pi * j / 6
        line(
            m,
            [
                (
                    r * cos(a + 0.126 * sin((z - 0.1) * 26)),
                    r * sin(a + 0.126 * sin((z - 0.1) * 26)),
                    z,
                )
                for z, r in profile[3:8]
            ],
            0.004,
            edge,
        )
        for s in (-1, 1):
            q = a + s * 0.072
            oval(m, edge, (0.134 * cos(q), 0.134 * sin(q), 0.193), (0.0056, 0.0056, 0.019), 7)
    return part(m, g, name, T, "掐丝珐琅" if cloisonne else "青花瓷", [(0, 0)])


def stationery(g, T):
    def here(x, y, z=0, angle=0):
        return T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(angle, 4, "Z")

    m = Mesh()
    for i in range(7):
        x = (i - 3) * 0.112
        # Pleated paper with a thin, continuous edge at every fold.
        m.loft(
            PAPER,
            [
                [
                    (x + s * 0.056, y, z + 0.006 * (1 + s * (-1) ** i))
                    for y, z in [(-0.193, 0), (0.193, 0), (0.193, 0.002), (-0.193, 0.002)]
                ]
                for s in (-1, 1)
            ],
        )
        for j in range(4):
            m.box(
                BRASS,
                x + (j - 1.5) * 0.021,
                0,
                0.00783 + 0.006 * (j - 1.5) * 0.021 * (-1) ** i / 0.056,
                0.0009,
                0.333,
                0.0006,
            )
    part(
        m, g, "御案·展开折本", here(-0.185, -0.057, 0, 0.056), "折奏", [(-0.1681, 0), (0.0559, 0)]
    )
    m = Mesh()
    for i in range(4):
        m.box(SILK, 0, 0, 0.027 * i, 0.143, 0.402, 0.027)
        m.box(PAPER, 0, 0, 0.027 * i + 0.003, 0.144, 0.396, 0.021)
    part(m, g, "御案·合折", here(-0.787, -0.049, 0, -0.111), "折奏", [(0, 0)])
    m = Mesh()
    m.box(INK, 0, 0, 0, 0.243, 0.322, 0.034)
    for s in (-1, 1):
        m.box(INK, 0.109 * s, 0, 0.034, 0.024, 0.32, 0.024)
        m.box(INK, 0, 0.147 * s, 0.034, 0.198, 0.024, 0.024)
    oval(m, BRASS, (0, 0.073, 0.035), (0.076, 0.038, 0.003), 18)
    m.box(INK, -0.015, -0.051, 0.034, 0.057, 0.114, 0.031)
    part(m, g, "御案·砚池与墨", here(0.487, -0.085), "砚台", [(0, 0)])
    m = Mesh()
    for s in (-1, 1):
        m.box(JADE, s * 0.128, 0, 0, 0.039, 0.072, 0.027)
        line(
            m,
            [(s * 0.128, 0, 0.025), (s * 0.134, 0, 0.061), (s * 0.169, 0, 0.12)],
            [0.019, 0.015, 0.002],
            JADE,
        )
    line(m, [(j * 0.025, 0, 0.06 + 0.016 * cos(j * pi / 2)) for j in range(-5, 6)], 0.016, JADE)
    part(m, g, "御案·玉笔架", here(0.87, 0.001), "笔架", [(-0.128, 0), (0.128, 0)])
    for s in (-1, 1):
        m = Mesh()
        line(m, [(0, -0.145, 0), (0, 0.182, 0)], 0.009, WOOD)
        line(m, [(0, -0.13, 0), (0, -0.165, 0)], 0.011, FOIL)
        line(m, [(0, -0.162, 0), (0, -0.184, 0), (0, -0.229, 0)], [0.01, 0.011, 0.0005], INK)
        part(m, g, "御案·毛笔" + str(s), here(0.87 + s * 0.05, 0, 0.0656), "毛笔")
    volumes(g, "御案·书册", here(-1.137, 0.051), 3)
    vase(g, "御案·青花瓶", here(1.162, 0.118))
    m = Mesh()
    m.box(ZITAN, 0, 0, 0, 0.089, 0.09, 0.046)
    oval(m, FOIL, (0, 0, 0.067), (0.034, 0.034, 0.037))
    part(m, g, "御案·印盒", here(0.232, 0.219), "印盒", [(0, 0)])


def shelves(g, name, T):
    m = Mesh()
    for j in range(5):
        m.box(ZITAN, 0, 0, 0.146 + j * 0.482, 2.61, 0.572, 0.062)
    for s in (-1, 1):
        m.box(ZITAN, s * 1.31, 0, 0, 0.088, 0.586, 2.22)
        m.box(FOIL, s * 1.31, 0, 0.033, 0.09, 0.592, 0.029)
    m.box(WOOD, 0, 0.278, 0.201, 2.59, 0.049, 1.939)
    for i in range(4):
        for x in (-0.65, 0.52) if i % 2 == 0 else (-0.34, 0.899):
            m.box(ZITAN, x, 0, 0.206 + i * 0.482, 0.055, 0.55, 0.431)
    m.box(ZITAN, 0, 0, 2.156, 2.793, 0.621, 0.094)
    part(m, g, name, T, "书格", [(-1.31, 0), (1.31, 0)])
    for i in range(4):
        volumes(
            g,
            name + "·册" + str(i),
            T @ Matrix.Translation((-0.97, -0.02, 0.208 + i * 0.482)),
            3 + i % 3,
        )
    for j in range(2):
        vase(g, name + "·瓶" + str(j), T @ Matrix.Translation((0.625 * j, 0, 2.25)), bool(j))


def bed(g, name, T):
    m = Mesh()
    feet = []
    for s in (-1, 1):
        for t in (-1, 1):
            x, y = s * 1.493, t * 0.918
            feet.append((x, y))
            m.box(WOOD, x, y, 0, 0.119, 0.118, 3.156)
            for z in (0.05, 0.642, 2.75, 3.017):
                m.box(FOIL, x, y, z, 0.133, 0.132, 0.034)
        m.box(ZITAN, s * 1.49, 0, 0.542, 0.125, 1.86, 0.422)
        m.box(WOOD, s * 1.49, 0, 2.84, 0.129, 1.86, 0.237)
        m.box(WOOD, 0, s * 0.921, 2.852, 3.061, 0.121, 0.261)
    for i in range(-6, 7):
        spiral(m, i * 0.218, -0.987, 2.977, 0.097, (-1) ** i, FOIL)
    m.box(WOOD, 0, 0, 0.386, 3.171, 2.033, 0.151)
    m.box(WOOD, 0, 0, 3.11, 3.261, 2.099, 0.094)
    m.box(ZITAN, 0, 0.958, 0.531, 3.062, 0.093, 0.597)
    m.box(SILK, 0, 0, 0.537, 2.869, 1.754, 0.133)
    m.box(SEA, -0.398, 0.012, 0.67, 1.987, 1.663, 0.132)
    for j in range(11):
        m.box(SILK, -1.34 + j * 0.179, 0.008, 0.802, 0.009, 1.634, 0.002)
    oval(m, PAPER, (0.991, 0.094, 0.788), (0.323, 0.526, 0.122), 22)
    part(m, g, name, T, "架子床", feet)
