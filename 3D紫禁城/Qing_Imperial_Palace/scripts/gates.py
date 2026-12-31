"""Gate bodies, splayed brick vaults and separate hinged leaves."""

from math import acos, cos, pi, sin

import bpy
from geometry import Mesh, edit
from mathutils import Matrix

RED = "PalaceRedWall"
WOOD = "V10_DoorCrimson"
STONE = "WhiteMarble"
METAL = "Gate_Bronze"
# Centre, yaw, half-width, half-depth, height, openings (offset, radius, spring).
GATES = [
    ("午门", 0, -474, 0, 32, 12, 12, 9.5),
    ("神武门", 0, 476, pi, 23, 11, 10.998, 9.5),
    ("东华门", 376, -220, pi / 2, 21, 10, 10.498, 28 / 3),
    ("西华门", -376, -220, -pi / 2, 21, 10, 10.498, 28 / 3),
]


def leaf(group, name, matrix, sign, radius, base, height, rows=9):
    # Local zero is the pintle. Turning the local Z angle to zero closes a leaf.
    width = radius - 0.10
    m = Mesh()
    x = -sign * width / 2
    m.box(WOOD, x, 0, 0, width, 0.12, height)
    for j in range(9):
        u = -sign * width * (j + 0.5) / 9
        m.box("Gate_Lacquer", u, -0.068, 0.04, width / 9 - 0.009, 0.018, height - 0.08)
        for k in range(rows):
            z = 0.20 + (height - 0.4) * k / (rows - 1)
            # Rounded gilt studs with a narrow foot.
            m.loft(
                METAL,
                [
                    [(u + r * cos(a * pi / 5), y, z + r * sin(a * pi / 5)) for a in range(10)]
                    for y, r in [
                        (-0.076, 0.046),
                        (-0.094, 0.046),
                        (-0.112, 0.035),
                        (-0.121, 0.014),
                    ]
                ],
            )
    for z in (0.10, height * 0.38, height * 0.75, height - 0.10):
        m.box("V10_DoorCrimsonDark", x, 0.092, z - 0.055, width, 0.075, 0.11)
    u = -sign * (width - 0.29)
    m.box("AgedBronze", u, -0.10, 1.22, 0.23, 0.08, 0.28)
    m.box(METAL, u, -0.15, 1.31, 0.09, 0.11, 0.10)
    m.loft(
        METAL,
        [
            [
                (
                    u + (0.118 + 0.022 * cos(b * pi / 5)) * cos(a * pi / 12),
                    -0.188 + 0.022 * sin(b * pi / 5),
                    1.22 + (0.118 + 0.022 * cos(b * pi / 5)) * sin(a * pi / 12),
                )
                for b in range(10)
            ]
            for a in range(24)
        ],
        loop=True,
    )
    hinge = matrix @ Matrix.Translation((sign * (radius - 0.09), 0, base))
    obj = m.finish(name + ("右扇" if sign > 0 else "左扇"), group)
    obj.parent = hinge_parent(group, name, hinge)
    obj.rotation_euler.z = -sign * pi / 2


def hinge_parent(group, name, matrix):
    obj = bpy.data.objects.new(name + "门轴", None)
    obj.empty_display_size = 0.12
    obj.matrix_world = matrix
    group.objects.link(obj)
    return obj


def vaulted(group, name, matrix, w, d, height, openings, taper=1.3):
    m = Mesh()
    # Cut the apertures directly into the silhouette, then loft across the
    # platform. Both faces retreat equally with height, including the trim.
    outline = [(-w, 0)]
    for i, (u, r, spring) in enumerate(openings):
        outline.append((u - r, 0))
        outline.extend(
            (u - r * cos(j * pi / 32), spring + r * sin(j * pi / 32)) for j in range(33)
        )
        outline.append((u + r, 0))
        for face in (-1, 1):

            def trim(x, z, t, face=face):
                return (x, face * (d - taper * z / height + t), z)

            for side in (-1, 1):
                for j in range(8):
                    z = spring * j / 8
                    m.loft(
                        "Gate_Ashlar",
                        [
                            [
                                trim(u + side * (r + b), a, t)
                                for b, t in [(0, -0.02), (0.42, -0.02), (0.42, 0.095), (0, 0.095)]
                            ]
                            for a in (z, z + spring / 8 - 0.008)
                        ],
                    )
            for j in range(32):
                m.loft(
                    "Gate_Ashlar",
                    [
                        [
                            trim(u - (r + b) * cos(a), spring + (r + b) * sin(a), t)
                            for b, t in [(0, -0.02), (0.42, -0.02), (0.42, 0.095), (0, 0.095)]
                        ]
                        for a in (j * pi / 32 + 0.001, (j + 1) * pi / 32 - 0.001)
                    ],
                )
        # A rigid wood lintel, stone stops and two independent doors.
        y = -d + 2
        m.box("V10_DoorCrimsonDark", u, y, spring + 0.34, 2 * r + 0.12, 0.42, 0.36)
        # Fill the crescent over the lintel, so a closed gate has no skylight.
        sweep = acos(0.67 / r)
        m.loft(
            "V10_DoorCrimsonDark",
            [
                [
                    (u + r * sin(t * sweep / 14), y + v, spring + r * cos(t * sweep / 14))
                    for t in range(-14, 15)
                ]
                for v in (-0.11, 0.11)
            ],
        )
        for side in (-1, 1):
            m.box("Gate_Ashlar", u + side * (r - 0.09), y, 0, 0.18, 0.46, spring + 0.34)
            leaf(
                group,
                f"{name}_{i}_",
                matrix @ Matrix.Translation((u, y, 0)),
                side,
                r,
                0.14,
                spring + 0.20,
                8 if name == "东华门" else 9,
            )
    outline += [(w, 0), (w - taper, height), (-w + taper, height)]
    m.loft(
        RED, [[(x, side * (d - taper * z / height), z) for x, z in outline] for side in (-1, 1)]
    )
    # Stone skirting terminates at each opening.
    edges = [-w] + [x for u, r, s in openings for x in (u - r - 0.42, u + r + 0.42)] + [w]
    for a, b in zip(edges[::2], edges[1::2]):
        for side in (-1, 1):
            m.box("Gate_Ashlar", (a + b) / 2, side * d, 0, b - a, 0.29, 0.68)
    m.finish(name + "城台与券洞", group, matrix)


def outer(group):
    def replaced(p):
        return (
            p.z < 7
            and p.h > 10
            and (
                (abs(p.x) < 1 and abs(p.y + 474) < 1)
                or (abs(abs(p.x) - 39) < 1 and abs(p.y + 474) < 1)
                or (abs(p.x) < 1 and abs(p.y - 476) < 1)
                or (abs(abs(p.x) - 376) < 1 and abs(p.y + 220) < 1)
            )
        )

    assert edit("OuterDefenses_red_wall", replaced) == 6 * 8
    bpy.data.objects.remove(bpy.data.objects["OuterDefenses_dark_shadow"], do_unlink=True)
    assert (
        edit("OuterDefenses_marble", lambda p: abs(p.z - 0.45) < 0.01 or 5 < p.z < 7 or p.d > 900)
        == 18 * 8
    )
    for name, x, y, angle, w, d, h, pitch in GATES:
        local = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(angle, 4, "Z")
        vaulted(
            group, name, local, w, d, h, [(-pitch, 1.8, 3.4), (0, 2.3, 3.9), (pitch, 1.8, 3.4)]
        )
        # Seat the existing wall, cap and parapet inside the sloping flank.
        for side in (-1, 1):
            if name == "午门":
                vaulted(
                    group,
                    "东掖门" if side > 0 else "西掖门",
                    Matrix.Translation((39 * side, -474, 0)),
                    10,
                    11,
                    11.2,
                    [(-4.25 * side, 1.6, 3.15)],
                    1,
                )
                origin = Matrix.Translation((0, -476.5, 0))
                start, end = 51, 61.5
            elif name == "神武门":
                origin = Matrix.Translation((0, 476.5, 0))
                start, end = 21.5, 23.5
            else:
                origin = Matrix.Translation(
                    (376.5 if x > 0 else -376.5, -220, 0)
                ) @ Matrix.Rotation(pi / 2, 4, "Z")
                start, end = 19.5, 22 if side < 0 else 21.5
            m = Mesh()
            if name == "午门":
                # Match 南墙东段/南墙西段 (defenses.py) exact battered wall + sloped brick top + 堞墙/宇墙 at X=±61.50
                u0, u1 = (start, end) if side > 0 else (-end, -start)
                ring_s = [(u0, 4.2, 0.0), (u0, -4.2, 0.0), (u0, -3.2, 10.12), (u0, 3.2, 10.0)]
                ring_e = [(u1, 4.2, 0.0), (u1, -4.2, 0.0), (u1, -3.2, 10.12), (u1, 3.2, 10.0)]
                ring_s.reverse(); ring_e.reverse()
                m.loft(RED, [ring_s, ring_e])
                pave_s = [(u0, 3.2, 10.0), (u0, -3.2, 10.12), (u0, -3.2, 10.20), (u0, 3.2, 10.08)]
                pave_e = [(u1, 3.2, 10.0), (u1, -3.2, 10.12), (u1, -3.2, 10.20), (u1, 3.2, 10.08)]
                pave_s.reverse(); pave_e.reverse()
                m.loft(STONE, [pave_s, pave_e])
                # Outer parapet (堞墙, Y_local=[-3.20,-2.83], Z=10.20..11.45) & inner parapet (宇墙, Y_local=[2.75,3.20], Z=10.08..10.98)
                for va, vb, z0, z1 in [(-3.20, -2.83, 10.20, 11.45), (2.75, 3.20, 10.08, 10.98)]:
                    m.loft(
                        RED,
                        [
                            [(u, v, z) for u, v in [(u0, va), (u1, va), (u1, vb), (u0, vb)]]
                            for z in (z0, z1)
                        ],
                    )
            else:
                m.loft(
                    RED,
                    [
                        [(side * u, v, z) for u, v in [(start, -r), (end, -r), (end, r), (start, r)]]
                        for z, r in [(0, 4.2), (10, 3.2)]
                    ],
                )
                mid = side * (start + end) / 2
                m.box("YellowGlazedTile", mid, 0, 10, end - start, 7, 0.7)
                for v in (-2.9, 2.9):
                    m.box(RED, mid, v, 10.35, end - start, 0.7, 1.1)
            m.finish(name + "接墙" + str(side), group, origin)
