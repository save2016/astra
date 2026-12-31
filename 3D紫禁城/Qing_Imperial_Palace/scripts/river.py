"""Five continuous stone arches on the existing alignment. Local heights are design estimates."""

import itertools
from math import cos, pi

import bpy
from geometry import Mesh, edit

STONE = "WhiteMarble"
TRIM = "Gate_Ashlar"
BRIDGES = (-36, -18, 0, 18, 36)


def centre(x):
    return -402 + 18 * cos(x * pi / 276)


def deck(s):
    return 1.33 * (1 - (s / 9) ** 2) ** 2


def soffit(s):
    return 0.70 - 2.13 * (s / 5.75) ** 2


def yz_strip(m, mat, x, width, stations, bottom, top):
    m.loft(
        mat,
        [
            [
                (x + dx, y, z(y))
                for dx, z in [
                    (-width / 2, bottom),
                    (width / 2, bottom),
                    (width / 2, top),
                    (-width / 2, top),
                ]
            ]
            for y in stations
        ],
    )


def bridge(group, x):
    m = Mesh()
    w = 7.4 if x == 0 else 5.2
    ys = [-9 + i / 8 for i in range(145)]
    yz_strip(m, STONE, 0, w, ys, lambda s: max(-1.45, soffit(s)), lambda s: deck(s) - 0.14)
    yz_strip(m, TRIM, 0, w + 0.14, ys, lambda s: deck(s) - 0.14, deck)
    for side in (-1, 1):
        # Voussoirs, joint reveals and a crowned coping on the curved parapet.
        for j in range(24):
            a = -5.75 + j * 11.5 / 24
            samples = [a + 0.006 + i * (11.5 / 24 - 0.012) / 4 for i in range(5)]
            yz_strip(m, TRIM, side * w / 2, 0.115, samples, soffit, lambda s: soffit(s) + 0.255)
        u = side * (w / 2 - 0.18)
        yz_strip(m, STONE, u, 0.34, ys, deck, lambda s: deck(s) + 0.17)
        yz_strip(m, STONE, u, 0.22, ys, lambda s: deck(s) + 0.17, lambda s: deck(s) + 0.85)
        yz_strip(m, TRIM, u, 0.31, ys, lambda s: deck(s) + 0.85, lambda s: deck(s) + 0.96)
        for i in range(11):
            y = -9 + i * 1.8
            z = deck(y)
            m.box(STONE, u, y, z - 0.09, 0.385, 0.385, 1.24)
            m.box(TRIM, u, y, z + 1.15, 0.44, 0.44, 0.10)
            m.loft(
                STONE,
                [
                    [
                        (u + r * cos(k * pi / 6), y + r * cos(k * pi / 6 - pi / 2), z + h)
                        for k in range(12)
                    ]
                    for h, r in [(1.25, 0.12), (1.33, 0.17), (1.45, 0.13), (1.54, 0.04)]
                ],
            )
        for i in range(10):
            a = -9 + 1.8 * i + 0.28
            samples = [a + j * 1.24 / 10 for j in range(11)]
            for h in (0.255, 0.71):
                yz_strip(
                    m,
                    TRIM,
                    u,
                    0.265,
                    samples,
                    lambda s, h=h: deck(s) + h,
                    lambda s, h=h: deck(s) + h + 0.055,
                )
            for s in (a, a + 1.24):
                m.box(TRIM, u, s, deck(s) + 0.26, 0.265, 0.055, 0.50)
    obj = m.finish(f"金水桥_{x:+d}", group)
    obj.location = (x, centre(x), 0)


def waterworks(group):
    # Remove the river overlay, old banks and all five stepped decks.
    for name in (
        "OuterCourt_water",
        "OuterDefenses_courtyard_stone",
        "OuterDefenses_royal_walkway",
    ):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    assert edit("OuterDefenses_dark_stone", lambda p: p.w > 790) == 8
    assert edit("OuterCourt_marble", lambda p: -415 < p.y < -370) == 8 * (56 + 25 * 5)
    soil = Mesh()
    for side in (-1, 1):
        soil.box("DarkStone", side * 386.225, 0, -1.5, 19.45, 999.9, 1.5)
        soil.box("DarkStone", 0, side * 490.225, -1.5, 753, 19.45, 1.5)
        if side < 0:
            soil.box("CourtyardStone", side * 257.25, 0, -1.5, 238.5, 961, 1.5)
        else:
            # Reserve the actual 30 x 10 metre pond opening south of Wenyuan.
            for a, b, c, d in [
                (138, 239.4, -480.5, 480.5),
                (270.6, 376.5, -480.5, 480.5),
                (239.4, 270.6, -480.5, -188.6),
                (239.4, 270.6, -177.4, 480.5),
            ]:
                soil.box("CourtyardStone", (a + b) / 2, (c + d) / 2, -1.5, b - a, d - c, 1.5)
    # A single strip per bank, with a true void through the full ground thickness.
    edge = sorted(
        set(
            [-138 + 2 * i for i in range(139)]
            + [x + s * (3.7 if x == 0 else 2.6) for x in BRIDGES for s in (-1, 1)]
        )
    )
    for side in (-1, 1):
        soil.loft(
            "CourtyardStone",
            [
                [
                    (x, y, z)
                    for y, z in [
                        (centre(x) + side * 5.75, -1.5),
                        (side * 480.5, -1.5),
                        (side * 480.5, 0),
                        (centre(x) + side * 5.75, 0),
                    ]
                ]
                for x in edge
            ],
        )
        for a, b in itertools.pairwise(edge):
            if any(abs((a + b) / 2 - x) < (3.7 if x == 0 else 2.6) for x in BRIDGES):
                continue
            for mat, near, far, low, high in [
                ("DarkStone", 5.56, 5.91, -1.5, 0.025),
                (TRIM, 5.48, 6.12, 0.025, 0.19),
            ]:
                soil.loft(
                    mat,
                    [
                        [
                            (x, centre(x) + side * y, z)
                            for y, z in [(near, low), (far, low), (far, high), (near, high)]
                        ]
                        for x in (a, b)
                    ],
                )
    for a, b in [(-502, -393), (-375, 500)]:
        # Ease the last two metres down to the zero-height bridge landing.
        inner, outer = (b, a) if b < 0 else (a, b)
        toward = 1 if outer > inner else -1
        if a == -375:
            # Terminate the axial pavement at the new processional stair toes.
            for y0, y1, h0, h1 in [
                (-375, -373, 0, 0.10),
                (-373, -121, 0.1, 0.1),
                (-121, -117.4, 0.1, 0),
                (87.354, 91, 0, 0.1),
                (91, 498, 0.1, 0.1),
                (498, 500, 0.1, 0.2),
            ]:
                yz_strip(
                    soil,
                    "RoyalWalkway",
                    0,
                    10.5,
                    [y0, y1],
                    lambda y: -0.06,
                    lambda y, a=y0, b=y1, u=h0, v=h1: u + (v - u) * (y - a) / (b - a),
                )
                for x in (-5.5, 5.5):
                    yz_strip(
                        soil,
                        STONE,
                        x,
                        0.5,
                        [y0, y1],
                        lambda y: -0.06,
                        lambda y, a=y0, b=y1, u=h0, v=h1: 1.6 * (u + (v - u) * (y - a) / (b - a)),
                    )
            continue
        yz_strip(
            soil,
            "RoyalWalkway",
            0,
            10.5,
            [inner, inner + 2 * toward, outer - 2 * toward, outer],
            lambda y: -0.06,
            lambda y, inner=inner, outer=outer: 0 if y == inner else (0.2 if y == outer else 0.1),
        )
        for x in (-5.5, 5.5):
            soil.box(STONE, x, (a + b) / 2, 0, 0.5, b - a, 0.16)
    soil.finish("宫城地坪与金水河岸", group)
    water = Mesh()
    water.loft(
        "River_Water",
        [
            [
                (x, centre(x) + y, z)
                for y, z in [(-5.75, -1.49), (5.75, -1.49), (5.75, -0.83), (-5.75, -0.83)]
            ]
            for x in edge
        ],
    )
    water.finish("内金水河水体", group)
    for x in BRIDGES:
        bridge(group, x)
