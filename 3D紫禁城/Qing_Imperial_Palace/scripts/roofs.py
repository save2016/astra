"""Structural roof vocabulary for the Qianlong-period model. Local axes X along ridge."""

from math import cos, pi, sin

from geometry import material
from mathutils import Vector

TILE = "琉璃·黄釉"
CAP = "琉璃·筒瓦"
RIDGE = "琉璃·脊"
BLUE = "彩画·石青"
GREEN = "彩画·石绿"
RED = "朱漆·柱"
DARK = "朱漆·阴面"
GOLD = "贴金·线脚"
STONE = "WhiteMarble"
BLACK = "藏书阁·玄瓦"
JADE = "藏书阁·绿剪边"
WALL = "PalaceRedWall"
BRICK = "山墙·青砖"
GLASS = "窗纸·背阴"


def palette():
    for key, color, rough, metal in [
        (TILE, (0.69, 0.296, 0.029), 0.32, 0),
        (CAP, (0.92, 0.46, 0.044), 0.27, 0),
        (RIDGE, (0.79, 0.34, 0.031), 0.28, 0),
        (BLUE, (0.023, 0.084, 0.153), 0.63, 0),
        (GREEN, (0.019, 0.17, 0.137), 0.55, 0),
        (RED, (0.324, 0.031, 0.017), 0.42, 0),
        (DARK, (0.105, 0.012, 0.008), 0.55, 0),
        (GOLD, (0.84, 0.407, 0.06), 0.32, 0.65),
        (BLACK, (0.018, 0.032, 0.042), 0.37, 0),
        (JADE, (0.009, 0.154, 0.066), 0.31, 0),
        (BRICK, (0.22, 0.234, 0.235), 0.71, 0),
        (GLASS, (0.40, 0.35, 0.268), 0.72, 0),
    ]:
        material(key, color, rough, metal)


def turn(m, mat, x, y, profile, n=16):
    m.loft(
        mat,
        [
            [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n)]
            for z, r in profile
        ],
    )


def tube(m, mat, points, r, n=6):
    """Sweep a solid section along one nonvertical roof curve."""
    path = list(map(Vector, points))
    rings = []
    for i, p in enumerate(path):
        tangent = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
        v = tangent.cross(Vector((0, 0, 1))).normalized()
        u = v.cross(tangent)
        rings.append(
            [tuple(p + r * (u * cos(2 * pi * j / n) + v * sin(2 * pi * j / n))) for j in range(n)]
        )
    m.loft(mat, rings)


def finial(m, x, y, z, scale=1):
    # Lotus foot, vase belly, neck, cap and spire.
    profile = [
        (0, 0.63),
        (0.12, 0.65),
        (0.19, 0.55),
        (0.25, 0.60),
        (0.4, 0.42),
        (0.47, 0.33),
        (0.52, 0.42),
        (0.58, 0.41),
        (0.71, 0.53),
        (0.91, 0.55),
        (1.09, 0.44),
        (1.19, 0.22),
        (1.37, 0.18),
        (1.42, 0.31),
        (1.51, 0.32),
        (1.60, 0.15),
        (1.8, 0.055),
        (1.86, 0.02),
    ]
    turn(m, "GildedGold", x, y, [(z + h * scale, r * scale) for h, r in profile], 32)


def beast(m, x, y, z, sx, sy):
    """Scale and spacing proxies only, without an attribution to a particular animal."""
    turn(
        m,
        RIDGE,
        x,
        y,
        [(z, 0.14), (z + 0.08, 0.16), (z + 0.19, 0.105), (z + 0.30, 0.138), (z + 0.34, 0.07)],
        8,
    )
    turn(
        m,
        CAP,
        x + sx * 0.09,
        y + sy * 0.09,
        [(z + 0.22, 0.055), (z + 0.36, 0.108), (z + 0.43, 0.065), (z + 0.49, 0.03)],
        8,
    )
    turn(
        m,
        RIDGE,
        x - sx * 0.086,
        y - sy * 0.086,
        [(z + 0.1, 0.065), (z + 0.35, 0.075), (z + 0.45, 0.02)],
        6,
    )


def skirt(m, w, d, iw, idp, z, h, kick=0.53, animals=None):
    """Four slopes around a rectangular top. All arguments are half-spans.
    The hips, rolled tiles and soffit share the same eave and pitch function.
    """

    def level(t, f):
        return z + h * (0.51 * t + 0.49 * t * t) + kick * abs(f) ** 6 * (1 - t) ** 2

    def point(side, t, f):
        a = w - (w - iw) * t
        b = d - (d - idp) * t
        return [(a * f, -b), (a, b * f), (-a * f, b), (-a, -b * f)][side] + (level(t, f),)

    def ring(t, down=0):
        return [
            (x, y, a - down)
            for side in range(4)
            for j in range(24)
            for x, y, a in [point(side, t, j / 12 - 1)]
        ]

    # Sloping eaves are solid. A dark return closes the gap to the bearing frame.
    # A planar inner seat avoids triangulating a non-planar ngon's underside.
    seat = [(x * (w - 1.36) / w, y * (d - 1.36) / d, z - 0.37) for x, y, _ in ring(0)]
    before = len(m.indices)
    m.loft(TILE, [seat, ring(0, 0.20)] + [ring(i / 10) for i in range(11)])
    if DARK not in m.slots:
        m.slots.append(DARK)
    for index in range(before, before + len(seat)):
        m.indices[index] = m.slots.index(DARK)
    m.indices[-2] = m.slots.index(DARK)
    for side in range(4):
        span, top = (w, iw) if side % 2 == 0 else (d, idp)
        n = round(span / 0.255)
        for i in range(-n + 1, n):
            f = i / n
            last = min(1, (span - abs(span * f)) / (span - top))
            pts = [
                point(side, t, span * f / (span - (span - top) * t))
                for t in [last * j / 8 for j in range(9)]
            ]
            tube(m, CAP, pts, 0.069)
        tube(m, RIDGE, [point(side, 0, j / 16 - 1) for j in range(33)], 0.118, 8)
        pts = [point(side, j / 16, -1) for j in range(17)]
        tube(m, RIDGE, [(x, y, a + 0.084) for x, y, a in pts], 0.185, 8)
        if animals is not None:
            for i in range(9):
                x, y, a = point(side, 0.065 + 0.097 * i, -1)
                beast(animals, x, y, a + 0.242, 1 if x > 0 else -1, 1 if y > 0 else -1)


def saddle(m, w, d, z, h, rolled=False, library=False, joined=False):
    """A two-slope upper roof. The end boards are recessed below the projecting bargeboards."""
    tile, cap, edge = (BLACK, BLACK, JADE) if library else (TILE, CAP, RIDGE)

    def level(y):
        t = abs(y) / d
        if rolled:
            return z + h * (1 - t * t) ** 0.65
        return z + h * (1 - t) * (0.99 - 0.32 * t)

    ys = [i * d / 16 for i in range(-16, 17)]
    m.loft(
        tile,
        [
            [
                (-w, y, level(y)),
                (w, y, level(y)),
                (w, y, level(y) - 0.17),
                (-w, y, level(y) - 0.17),
            ]
            for y in ys
        ],
    )
    n = round(w / 0.25)
    for i in range(-n + 1, n):
        tube(m, cap, [(i * w / n, y, level(y)) for y in ys], 0.067)
    for s in (-1, 1):
        if not joined:
            tube(m, edge, [(-w, s * d, z), (w, s * d, z)], 0.125, 8)
        tube(m, edge, [(s * w, y, level(y) + 0.018) for y in ys], 0.14, 8)
        if library:
            tube(
                m,
                JADE,
                [(-w, s * (d - 0.26), level(d - 0.26)), (w, s * (d - 0.26), level(d - 0.26))],
                0.16,
                8,
            )
        # A closed triangular tympanum under the top roof.
        x = s * (w - 0.33)
        m.loft(
            BRICK if library else DARK,
            [
                [
                    (a, y, z - 0.34),
                    (a, y, level(y) - 0.13),
                    (a + 0.18, y, level(y) - 0.13),
                    (a + 0.18, y, z - 0.34),
                ]
                for y in ys
                for a in [x - 0.09]
            ],
        )
        if not library:
            tube(m, RED, [(s * (w - 0.14), y, level(y) - 0.13) for y in ys], 0.102)
            for i in range(-7, 8):
                y = d * i / 8
                m.box(RED, x + s * 0.1, y, z - 0.12, 0.09, 0.10, level(y) - z - 0.02)
            m.box(GOLD, x + s * 0.17, 0, z + 0.04, 0.07, d * 1.82, 0.065)
            m.box(RED, x + s * 0.2, 0, z - 0.12, 0.12, 0.21, h * 0.97)
    if not rolled:
        top = level(0)
        m.box(edge, 0, 0, top - 0.085, 2 * w, 0.38, 0.44)
        tube(m, edge, [(-w, 0, top + 0.35), (w, 0, top + 0.35)], 0.12, 8)
        for s in (-1, 1):
            # Raised ridge ends follow a stepped hooked profile.
            m.loft(
                edge,
                [
                    [
                        (s * (w + offset + q), r, top + v)
                        for q, r in [(-a, -b), (a, -b), (a, b), (-a, b)]
                    ]
                    for offset, v, a, b in [
                        (-0.24, 0, 0.36, 0.27),
                        (-0.10, 0.36, 0.31, 0.25),
                        (0, 0.65, 0.18, 0.2),
                        (-0.12, 0.86, 0.12, 0.14),
                        (-0.32, 0.92, 0.06, 0.08),
                    ]
                ],
            )


def xieshan(m, w, d, z, rise, hip, animals=None):
    # Keep the gable visible above the four-sided skirt, with a continuous side ridge.
    gw, gd = w - hip, d - hip
    h = rise * hip / d * 0.76
    skirt(m, w, d, gw, gd, z, h, min(0.82, hip * 0.135), animals)
    saddle(m, gw, gd, z + h, rise - h, joined=True)
    for sign in (-1, 1):
        tube(m, RIDGE, [(sign * gw, -gd, z + h + 0.05), (sign * gw, gd, z + h + 0.05)], 0.16)


def brackets(m, w, d, z, height, spacing=1.65, steps=2):
    """Perimeter beams and projecting bracket tiers. z is the eave surface."""
    for flip in (False, True):
        a, b = (d, w) if flip else (w, d)
        for sign in (-1, 1):

            def item(mat, u, v, base, width, depth, h, flip=flip, sign=sign):
                if flip:
                    m.box(mat, sign * v, u, base, depth, width, h)
                else:
                    m.box(mat, u, sign * v, base, width, depth, h)

            item(BLUE, 0, b, z - height, 2 * a + 0.42, 0.53, height * 0.43)
            item(GOLD, 0, b, z - height * 0.67, 2 * a + 0.43, 0.55, 0.045)
            item(GREEN, 0, b, z - height * 0.56, 2 * a + 0.5, 0.67, height * 0.35)
            count = max(2, round(2 * a / spacing))
            for i in range(count):
                u = -a + 2 * a * (i + 0.5) / count
                for j in range(steps):
                    t = j / steps
                    item(
                        GREEN if j % 2 == 0 else BLUE,
                        u,
                        b + 0.24 + t * 0.31,
                        z - height * (0.65 - 0.48 * t),
                        0.38 + 0.59 * t,
                        0.51 + 0.72 * t,
                        0.55 * height / steps,
                    )
                item(GOLD, u, b + 0.27, z - 0.87 * height, 0.15, 0.12, 0.115)
