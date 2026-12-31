"""Wenhua precinct. Anchors are expressed in the palace's +Y north system."""

from math import pi

from geometry import Mesh, edit
from halls import bays, column, lattice, location
from roofs import (
    BRICK,
    DARK,
    GOLD,
    GREEN,
    JADE,
    RIDGE,
    STONE,
    TILE,
    WALL,
    brackets,
    finial,
    saddle,
    xieshan,
)


def stairs(m, x, y, z, width, n, side=-1):
    for i in range(n):
        m.box(STONE, x, y + side * (i + 0.5) * 0.37, 0, width, 0.37, z * (n - i) / (n + 1))


def rail(m, x, y, length, z, along_y=False):
    def piece(pos, a, b, h, level):
        if along_y:
            m.box(STONE, x, y + pos, z + level, b, a, h)
        else:
            m.box(STONE, x + pos, y, z + level, a, b, h)

    piece(0, length, 0.17, 0.75, 0)
    piece(0, length, 0.25, 0.105, 0.75)
    count = round(length / 1.87)
    for i in range(count + 1):
        pos = length * (i / count - 0.5)
        piece(pos, 0.28, 0.28, 1.05, 0)
        piece(pos, 0.33, 0.33, 0.12, 1.05)


def hall(group, name, x, y, w, d, base, h, angle=0, kind="hip", gate=False, rear_open=False, n=5):
    """One external frame with independent bay axes, recessed doors and a bearing roof."""
    m = Mesh()
    xs = bays(n, w)
    m.box(STONE, 0, 0, 0, w + 2, d + 2, base)
    m.box(STONE, 0, 0, base - 0.20, w + 2.26, d + 2.26, 0.20)
    if name not in ("文华门", "文华殿", "主敬殿"):
        stairs(m, 0, -d / 2 - 1.13, base, min(4, w / 3), round(base / 0.18))
    for u in xs:
        for v in (-d / 2, d / 2):
            column(m, u, v, base, h - 0.96, min(0.36, w / 75))
    for s in (-1, 1):
        for v in (-d / 6, d / 6):
            column(m, s * w / 2, v, base, h - 0.96, min(0.36, w / 75))
        m.box(WALL, s * (w / 2 - 0.45), 0, base, 0.38, d - 1.5, h - base - 0.81)
    gaps = tuple(range(1, n - 1)) if name == "文华门" else (n // 2,)
    lattice(
        m,
        xs,
        -d / 2 + 0.84,
        base,
        h - base - 1.11,
        skip=gaps if gate or name in ("文华殿", "主敬殿") else (),
    )
    if gate:
        lattice(m, xs, d / 2 - 0.84, base, h - base - 1.11, skip=gaps)
    elif rear_open:
        for s in (-1, 1):
            m.box(WALL, s * (w + 4) / 4, d / 2 - 0.91, base, (w - 4) / 2, 0.40, h - base - 0.82)
    else:
        m.box(WALL, 0, d / 2 - 0.91, base, w - 0.62, 0.4, h - base - 0.82)
    m.box(DARK, 0, 0, h - 1.17, w + 0.2, d + 0.2, 0.28)
    brackets(m, w / 2, d / 2, h, 1.26)
    if kind == "hip":
        xieshan(m, w / 2 + 1.92, d / 2 + 1.92, h, d * 0.39, min(d * 0.315, 4.5))
    else:
        span = w / 2 + (0.45 if kind == "flush" else 1.32)
        saddle(m, span, d / 2 + 1.25, h, d * 0.34)
        if kind == "flush":
            for s in (-1, 1):
                m.box(WALL, s * (span - 0.33), 0, base, 0.38, d + 1, h - base - 0.21)
    m.finish(name, group, location(x, y, angle))


def axis(group):
    # Five bays at the gate, three flights to its raised court.
    hall(group, "文华门", 255, -267.5, 23, 8, 1.62, 7.9, gate=True)
    hall(group, "文华殿", 255, -225, 30, 14, 1.98, 10.16, rear_open=True)
    hall(group, "主敬殿", 255, -202, 28, 11.6, 1.98, 9.37)
    hall(group, "本仁殿", 292, -240, 22, 8.4, 0.95, 6.93, -pi / 2)
    hall(group, "集义殿", 218, -240, 22, 8.4, 0.95, 6.93, pi / 2)
    m = Mesh()
    for side in (-1, 1):
        for dx in (-4.6, 0, 4.6):
            stairs(m, dx, -267.5 + side * 5.13, 1.62, 3.76, 9, side)
        stairs(m, side * 5.35, -239.5, 1.98, 3.65, 11)
        rail(m, side * 10.3, -239.36, 5.85, 1.98)
        rail(m, side * 13.18, -236.25, 6.1, 1.98, True)
        for j in range(4):
            column(m, side * 2.51, -218.68 + j * 3.37, 1.98, 7.62, 0.23)
        m.box(GREEN, side * 2.51, -213.6, 7.52, 0.47, 11.94, 0.55)
        m.box(GOLD, side * 2.51, -213.6, 7.66, 0.51, 11.94, 0.052)
    m.box(STONE, 0, -236.25, 0, 26.6, 6.5, 1.98)
    m.box(STONE, 0, -213.6, 0, 6.08, 7.2, 1.98)
    m.box("RoyalWalkway", 0, -251, 0, 4.7, 23, 0.09)
    m.finish("文华殿区·穿廊与月台", group, location(255, 0))
    m = Mesh()
    saddle(m, 5.12, 3.19, 8.03, 1.52, rolled=True)
    m.finish("文华殿区·穿廊顶", group, location(255, -213.6, pi / 2))


def library(group):
    m = Mesh()
    m.box(STONE, 0, 0, 0, 35, 14.5, 1.05)
    stairs(m, 0, -7.25, 1.05, 4.1, 6)
    for z, h in [(1.05, 5.94), (6.23, 10.96)]:
        for x in bays(6, 31.2):
            column(m, x, -5.93, z, h, 0.286, mat=GREEN)
            column(m, x, 5.93, z, h, 0.286, mat=GREEN)
        lattice(m, bays(6, 31.2), -4.36, z, h - z, frame=GREEN)
        m.box(BRICK, 0, 5.5, z, 31.5, 0.54, h - z)
        m.box(GREEN, 0, -5.9, h - 0.31, 31.6, 0.53, 0.41)
        m.box(GOLD, 0, -5.9, h - 0.18, 31.9, 0.55, 0.045)
    m.box(DARK, 0, 0, 5.91, 32, 12.34, 0.32)
    m.box(DARK, 0, 0, 10.86, 32, 12.34, 0.35)
    for side in (-1, 1):
        m.box(BRICK, side * 16.04, 0, 1.05, 0.55, 12.6, 10.33)
        # Front and rear waist eaves, with a visible edge and rail above the mezzanine.
        m.loft(
            "藏书阁·玄瓦",
            [
                [
                    (x, side * y, z)
                    for y, z in [(4.6, 6.84), (7.28, 6.06), (7.28, 5.86), (4.6, 6.64)]
                ]
                for x in (-16.24, 16.24)
            ],
        )
        m.box(JADE, 0, side * 7.25, 5.82, 32.64, 0.29, 0.27)
    for i in range(61):
        m.box(GREEN, -15.6 + 0.52 * i, -6.1, 6.25, 0.067, 0.082, 0.93)
        m.box(GREEN, -15.6 + 0.52 * i, -6.1, 10.25, 0.081, 0.09, 0.63)
    for z in (6.62, 7.13, 10.26):
        m.box(GREEN, 0, -6.1, z, 31.5, 0.15, 0.11)
    saddle(m, 16.37, 7.38, 11.4, 4.31, library=True)
    m.finish("文渊阁·六间黑瓦绿剪边", group, location(255, -165))
    m = Mesh()
    m.box("River_Water", 0, 0, -1.46, 29.94, 9.94, 1.01)
    for s in (-1, 1):
        m.box(BRICK, 15 * s, 0, -1.5, 0.44, 10.5, 1.70)
        m.box(BRICK, 0, 5 * s, -1.5, 30, 0.44, 1.70)
        rail(m, 15 * s, 0, 10, 0.20, True)
        for j in (-1, 1):
            rail(m, 8.58 * j, 5 * s, 12.82, 0.20)
            m.box(STONE, 8.58 * j, 5 * s, 0.20, 12.82, 0.55, 0.035)
    # Slab bridge supported on stepped abutments at the pond edges.
    m.box(STONE, 0, 0, 0.015, 4.42, 11.6, 0.32)
    for s in (-1, 1):
        rail(m, 2.08 * s, 0, 11.55, 0.335, True)
        m.box(STONE, 0, s * 6.05, 0, 4.42, 0.5, 0.165)
    m.finish("文渊阁·方池与石桥", group, location(255, -183))
    m = Mesh()
    m.box(STONE, 0, 0, 0, 7.2, 7.2, 0.68)
    stairs(m, 0, -3.6, 0.68, 4, 4)
    m.box(BRICK, 0, 0, 0.68, 2.44, 1.17, 0.69)
    m.box(BRICK, 0, 0, 1.37, 1.89, 0.65, 3.92)
    for x in (-2.62, 2.62):
        for y in (-2.62, 2.62):
            column(m, x, y, 0.68, 5.54, 0.22)
    brackets(m, 2.62, 2.62, 6.26, 1.1)
    # Helmet roof with concave transition, swelling crown and gilt finial.
    m.loft(
        TILE,
        [
            [(x * r, y * r, z) for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
            for z, r in [
                (6.02, 3.72),
                (6.25, 3.72),
                (6.72, 2.63),
                (7.25, 2.31),
                (8.52, 2.04),
                (9.12, 1.7),
                (9.53, 1.1),
                (9.82, 0.37),
            ]
        ],
    )
    finial(m, 0, 0, 9.8, 0.8)
    m.finish("文渊阁东·御制碑亭", group, location(281, -169))


def enclosure(group):
    m = Mesh()
    for s in (-1, 1):
        m.box(WALL, 255 + s * 30, -267.5, 0, 36, 0.86, 4.37)
        m.box(RIDGE, 255 + s * 30, -267.5, 4.37, 36, 1.2, 0.42)
        m.box(WALL, 255 + s * 48, -210, 0, 0.86, 115, 4.37)
        m.box(RIDGE, 255 + s * 48, -210, 4.37, 1.22, 115, 0.42)
    m.box(WALL, 255, -152.5, 0, 96, 0.86, 4.37)
    m.box(RIDGE, 255, -152.5, 4.37, 96, 1.22, 0.42)
    # Subsidiary ritual courtyard east of Wenhua, south of the Donghua entry route.
    for s in (-1, 1):
        for a, b in [(-306, -288), (-284, -234)]:
            m.box(WALL, 330 + 19 * s, (a + b) / 2, 0, 0.78, b - a, 3.62)
        m.box(WALL, 330 + 19 * s, -286, 3.04, 0.78, 4, 0.58)
        m.box(RIDGE, 330 + 19 * s, -286, 3.35, 2.3, 4.7, 0.37)
        m.box(RIDGE, 330 + 19 * s, -270, 3.62, 1.08, 72, 0.31)
        m.box(WALL, 330, -270 + 36 * s, 0, 38, 0.78, 3.62)
        m.box(RIDGE, 330, -270 + 36 * s, 3.62, 38, 1.08, 0.31)
        m.box(WALL, 330 + 13 * s, -276, 0, 12, 0.78, 3.34)
        m.box(RIDGE, 330 + 13 * s, -276, 3.34, 12, 1, 0.35)
    o_wh = m.finish("文华与传心院墙", group)
    for v in o_wh.data.vertices:
        if v.co.z < 0.0001:
            v.co.z = 0.0001
    o_wh.data.update()
    hall(group, "传心殿", 330, -252, 21, 9.9, 0.95, 7.22, kind="flush")
    hall(group, "景行门", 330, -276, 13.7, 6.2, 0.46, 5.97, kind="overhang", gate=True, n=3)
    hall(group, "治牲所", 330, -298, 20, 7.5, 0.44, 5.17, angle=pi, kind="flush")


def court(group):
    # The original generic compound shared meshes with the rest of the Inner Court.
    for suffix in (
        "green_tile",
        "caihua",
        "red_wall",
        "red_wood",
        "window_paper",
        "marble",
        "royal_walkway",
    ):
        removed = edit("InnerCourt_" + suffix, lambda p: 200 < p.x < 310 and -280 < p.y < -133)
        assert removed, suffix
    enclosure(group)
    axis(group)
    library(group)
