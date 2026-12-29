"""Repeatable fenestration and stone approaches, all origins on finished floors."""

from math import pi

from ceramics import oval
from dragonwork import AZ, FOIL, GILT, LAC
from geometry import Mesh
from imperial_hall import BRASS, TILE
from joinery import pairs, part, pose
from mathutils import Matrix
from roofs import BRICK, GLASS, RED, STONE


def paving(g, label, T, w, d, n, k):
    m = Mesh()
    m.box(TILE, 0, 0, -0.062, w, d, 0.057)
    for i in range(n):
        for j in range(k):
            m.box(
                TILE,
                ((i + 0.5) / n - 0.5) * w,
                ((j + 0.5) / k - 0.5) * d,
                -0.005,
                w / n - 0.004,
                d / k - 0.004,
                0.005,
            )
    part(m, g, label + "·金砖", T, "地坪")


def steps(g, name, T, width):
    m = Mesh()
    for j in range(2):
        m.box(STONE, 0, -(j + 0.5) * 0.425, 0, width, 0.425, 0.4 - 0.2 * j)
    for s in [-1, 1]:
        m.loft(
            STONE,
            [
                [(s * (width / 2 + x), y, z) for x, z in [(0, 0), (0.27, 0), (0.27, h), (0, h)]]
                for y, h in [(-0.85, 0.073), (0, 0.473)]
            ],
        )
    part(m, g, name, T, "踏跺")


def wall(g, name, T, w, h, mode, leaf_gap=0.024):
    m = Mesh()
    for s in (-1, 1):
        m.box(RED, s * (w * 0.5 - 0.081), 0, 0, 0.162, 0.294, h)
        m.box(FOIL, s * (w * 0.5 - 0.14), -0.154, 0.06, 0.016, 0.016, h - 0.14)
    m.box(AZ, 0, 0, h - 0.62, w, 0.292, 0.62)
    m.box(FOIL, 0, 0, h - 0.57, w, 0.31, 0.038)
    m.box(LAC, 0, 0, h - 0.68, w, 0.279, 0.061)
    inside = w - 0.332
    if mode in ("窗", "吊搭"):
        m.box(BRICK, 0, 0, 0, inside, 0.22, 1.49)
        m.box(RED, 0, 0, 1.49, inside, 0.288, 0.147)
        top = h - 0.66
        # Paper on the outer frame of the Kunning lifting windows.
        m.box(GLASS, 0, -0.081 if mode == "吊搭" else 0, 1.635, inside, 0.024, top - 1.635)
        for i in range(25):
            m.box(
                RED,
                (i - 12) * inside / 24,
                0,
                1.62,
                0.076 if i % 6 == 0 else 0.038,
                0.137,
                top - 1.61,
            )
        for i in [0, 0.49, 0.52, 1] if mode == "吊搭" else [j / 7 for j in range(8)]:
            m.box(RED, 0, 0, 1.617 + i * (top - 1.68), inside, 0.154, 0.083)
    else:
        m.box(RED, 0, 0, 0, inside, 0.31, 0.115)
        m.box(BRASS, 0, 0, 0.115, inside, 0.32, 0.021)
        if mode == "板门":
            board(g, name, T @ pose(0, 0, 0.147), inside - 0.24, h - 0.836, True)
        else:
            for j in [-1, 0, 1]:
                pairs(
                    g,
                    name + str(j),
                    T @ pose(j * inside / 3, 0, 0.146),
                    inside / 3,
                    h - 0.834,
                    RED,
                    j == 0 and mode == "开",
                    True,
                    leaf_gap,
                )
    part(m, g, name + "·槛墙", T, mode)


def board(g, name, T, w, h, opened):
    for s, side in [(-1, "左"), (1, "右")]:
        m = Mesh()
        x = -s * w * 0.25
        m.box(LAC, x, -0.09, 0, w / 2 - 0.039, 0.158, h)
        for r in [-1, 1]:
            for z in [0.21, h - 0.29, h * 0.51]:
                m.box(RED, x, r * 0.089 - 0.09, z, w / 2 - 0.062, 0.079, 0.13)
                for j in [-1, 0, 1]:
                    oval(
                        m,
                        GILT,
                        (x + 0.155 * w * j, r * 0.133 - 0.09, z + 0.062),
                        (0.04, 0.033, 0.04),
                        8,
                    )
            oval(
                m,
                BRASS,
                (-s * (w * 0.5 - 0.18), r * 0.093 - 0.09, h * 0.417),
                (0.122, 0.026, 0.122),
                12,
            )
            oval(
                m,
                FOIL,
                (-s * (w * 0.5 - 0.18), r * 0.143 - 0.09, h * 0.417),
                (0.049, 0.061, 0.049),
                10,
            )
        base = T @ pose(s * w * 0.5, 0.09, 0)
        o = part(
            m,
            g,
            name + side,
            base @ Matrix.Rotation(-s * pi / 2 if opened else 0, 4, "Z"),
            "板门",
        )
        o["半跨"] = w / 2
        o["开向"] = s
        o["关闭角"] = T.to_euler().z
