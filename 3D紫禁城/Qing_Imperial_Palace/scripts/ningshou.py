"""Qianlong retirement palace. Architecture after the 1770s campaign, before Jiaqing."""

from math import cos, pi, sin

import ritual
from audience import tablet
from ceramics import oval
from dragonwork import FOIL, GILT, SUN, limb, line, mask, scales, spiral
from garden import portal
from geometry import Mesh, material
from halls import bays, column
from joinery import part, pose
from precinct import clear_area, fence, flight, hip, window
from roofs import (
    BLUE,
    BRICK,
    CAP,
    DARK,
    GOLD,
    GREEN,
    JADE,
    RED,
    RIDGE,
    STONE,
    TILE,
    WALL,
    brackets,
    saddle,
    skirt,
    turn,
    xieshan,
)
from woodwork import board, wall

X = 295
E = 344
Z = 0.12
T = 1.74
COLORS = ["琉璃·金黄", "琉璃·茄紫", "琉璃·霁蓝", "琉璃·月白"]


def dragons(g):
    for mat, c in zip(
        COLORS,
        [(0.94, 0.43, 0.032), (0.244, 0.036, 0.124), (0.019, 0.063, 0.377), (0.85, 0.804, 0.678)],
    ):
        material(mat, c, 0.231)
    m = Mesh()
    A = pose(X, 117, Z, pi)
    for z, w, d, h, mat in [
        (0, 29.4, 0.72, 0.147, STONE),
        (0.147, 29.2, 0.57, 0.22, STONE),
        (0.367, 29.39, 0.69, 0.125, STONE),
        (0.492, 29.4, 0.45, 2.09, JADE),
        (2.582, 29.4, 0.59, 0.14, BLUE),
        (2.722, 29.4, 0.69, 0.155, GREEN),
    ]:
        m.box(mat, 0, 0, z, w, d, h)
    for i in range(45):
        x = (i - 22) * 0.649
        m.box("珐琅·孔雀蓝", x, -0.225, 0.84, 0.647, 0.034, 1.721)
        m.box(TILE, x, -0.314, 2.632, 0.199, 0.222, 0.194)
        for j in range(2):
            spiral(
                m, x, -0.245, 0.731 + 1.62 * j, 0.139, (-1) ** i, JADE if j == 0 else COLORS[3]
            )
    for i in [-3, -1, 1, 3]:
        for j in range(6):
            x = (1.595 if abs(i) == 1 else 8.048) * (1 if i > 0 else -1)
            oval(
                m,
                JADE,
                (x + 0.073 * sin(j * 1.45), -0.254, 0.687 + 0.309 * j),
                (0.223, 0.077, 0.235),
                9,
            )
    skirt(m, 14.49, 0.593, 14.19, 0.036, 2.951, 0.228, 0.108)
    m.box(RIDGE, 0, 0, 3.17, 28.56, 0.164, 0.33)
    part(m, g, "九龙壁·琉璃壁身", A, "影壁", [(i, 0) for i in (-13, 0, 13)])
    for i, c in enumerate([0, 1, 2, 3, 0, 3, 2, 1, 0]):
        m = Mesh()
        k = i - 4
        s = 1 if k < 0 else -1
        # Follow a continuous coil in the tangent plane, with the head above the crossing.
        p = []
        for j in range(85):
            t = j / 84
            if k == 0:
                a = 3.25 * pi * t - 0.74 * pi
                x = (1.25 - 0.71 * t) * cos(a)
                z = (0.67 - 0.276 * t) * sin(a)
            else:
                a = 2 * pi * t + 0.174 * k
                x = s * (-1.069 + 1.928 * t + 0.292 * sin(2 * a))
                z = 0.516 * sin(1.38 * a + 0.39 * i)
            p.append((x, -0.049 - 0.036 * cos(t * 10), z))
        hx, hz = (0, 0.17) if k == 0 else (s * 0.876, 0.115 + 0.197 * sin(i * 2))
        end = p[-1]
        for j in range(1, 11):
            t = j / 10
            p.append((end[0] * (1 - t) + t * hx, -0.091 - 0.052 * t, end[2] * (1 - t) + t * hz))
        scales(m, p, 0.147)
        for j, u in [(17, -1), (29, 1), (49, -1), (64, 1)]:
            limb(m, p[j], 0.092, u)
        mask(m, hx, -0.179, hz, 0.363 if not k else 0.306)
        oval(m, RED, (hx - 0.103 * s, -0.207, hz - 0.476), (0.107, 0.076, 0.107))
        for d in [-1, 1]:
            line(
                m,
                [
                    (hx + d * 0.087, -0.209, hz - 0.496),
                    (hx + d * 0.143, -0.179, hz - 0.384),
                    (hx + d * 0.131, -0.133, hz - 0.284),
                ],
                [0.036, 0.024, 0.005],
                TILE,
            )
        # Keep the full relief within the field even on the two end panels.
        extent = max(abs(v[0]) for v in m.points)
        height = max(abs(v[2]) for v in m.points)
        m.points = [(x * 1.294 / extent, y, z * 0.791 / height) for x, y, z in m.points]
        # Limit the relief to the documented maximum measured from the field.
        depth = -min(point[1] for point in m.points)
        m.points = [(x, y * 0.198 / depth, z) for x, y, z in m.points]
        for a, mat in enumerate(m.slots):
            if mat in (FOIL, SUN, GILT):
                m.slots[a] = (
                    COLORS[c] if mat != FOIL else [CAP, "琉璃·月白", "琉璃·月白", GOLD][c]
                )
        obj = part(m, g, f"九龙壁·龙{i + 1}", A @ pose(k * 3.215, -0.242, 1.582), "琉璃龙")
        obj["釉色"] = COLORS[c]


def arch(g):
    for i in [-1, 0, 1]:
        m = Mesh()
        r = 1.886 if not i else 1.593
        h = 6.56 if not i else 5.935
        portal(m, r, 3.122, h, 3.43, 2.048, WALL)
        brackets(m, 3.127, 0.965, h + 0.691, 1.161, 1.62)
        hip(m, 3.42, 1.786, h + 0.691, 1.465)
        for s in [-1, 1]:
            turn(
                m,
                GOLD,
                s * 2.267,
                -0.499,
                [
                    (h - 0.998, 0.081),
                    (h - 0.844, 0.169),
                    (h - 0.68, 0.069),
                    (h - 0.634, 0.113),
                    (h + 0.194, 0.113),
                ],
            )
        part(
            m,
            g,
            "皇极门·券" + str(i),
            pose(X + 6.86 * i, 134, Z),
            "券洞",
            [(s * 2.541, 0.64) for s in [-1, 1]],
        )
        board(
            g, "皇极扇" + str(i), pose(X + 6.86 * i, 134.56, Z + 0.024), 2 * r - 0.265, 3.08, True
        )
    m = Mesh()
    for i in [-1.5, -0.5, 0.5, 1.5]:
        hip(m, 1.145, 1.01, 4.916, 0.59)
        m.box(GREEN, 0, 0, 4.045, 1.397, 1.644, 0.579)
        m.finish("皇极门·夹楼" + str(i), g, pose(X + i * 6.86, 133.68, Z))
        m = Mesh()
    for s in [-1, 1]:
        fence(m, s * 36.145, 135, 51.71, 4.395)
        fence(m, s * 62, 202.5, 135, 4.395, False)
    m.finish("皇极门·墙垣", g, pose(X, 0, Z))
    tablet(g, "皇极门额", X, 133.349, 5.914, 2.557, 0.844, "皇極門")


def bases(g):
    m = Mesh()
    m.box(STONE, 0, 0, Z, 60, 75, T - Z)
    m.box(STONE, 0, -52.5, Z, 13.76, 30, T - Z)
    m.box(STONE, 0, -75, Z, 32, 15, T - Z)
    for x in [-5, 0, 5]:
        a = Mesh()
        flight(a, 4.121, 7.5, T - Z, 9)
        a.finish("宁寿门·南阶" + str(x), g, pose(X + x, 160, Z))
    for s in [-1, 1]:
        for j in range(16):
            m.box(STONE, s * 6.61, -66.8 + j * 1.886, T, 0.235, 0.227, 0.951)
            if j < 15:
                m.box(STONE, s * 6.61, -65.857 + j * 1.886, T + 0.114, 0.113, 1.884, 0.62)
        for j in range(47):
            y = -36.8 + 1.577 * j
            m.box(GREEN, s * 29.69, y, T, 0.242, 0.237, 0.743)
            m.box(CAP, s * 29.69, y + 0.787, T + 0.69, 0.283, 1.59, 0.116)
            for i in range(5):
                m.box(JADE, s * 29.69, y + 0.286 + i * 0.243, T, 0.148, 0.076, 0.692)
    m.finish("宁寿·连台与甬道", g, pose(X, 235, 0))
    m = Mesh()
    flight(m, 6.51, 0, T - Z, 9, 1)
    m.finish("宁寿·北接阶", g, pose(X, 272.5, Z))


def palace(g, key, y, w, d, n, k, h):
    m = Mesh()
    gate = key == "宁寿门"
    great = key == "皇极殿"
    pitch = w / n
    for x in bays(n, w):
        for s in [-1, 1]:
            column(m, x, s * d / 2, 0, h - 1.03, 0.316)
    for s in [-1, 1]:
        for j in bays(k, d)[1:-1]:
            column(m, s * w / 2, j, 0, h - 1.03, 0.316)
        m.box(WALL, s * (w / 2 - 0.377), 0, 0, 0.39, d - 2.245, h - 0.654)
        for i in range(-(n // 2), n // 2 + 1):
            A = pose(X + i * pitch, y + s * (d / 2 - 1.174), T, pi if s > 0 else 0)
            mode = "窗"
            if gate:
                if s == -1 and abs(i) <= 1:
                    continue
                if s == 1 and abs(i) <= 1:
                    mode = "板门"
            elif great:
                if abs(i) <= 2:
                    mode = "开" if abs(i) <= 1 else "闭"
            elif s == -1:
                mode = "板门" if i == 1 else "吊搭"
            elif abs(i) <= 1:
                mode = "开"
            wall(
                g,
                key + ("南" if s < 0 else "北") + str(i) + "·",
                A,
                pitch,
                h - 0.621,
                mode,
                leaf_gap=0.047,
            )
    m.box(DARK, 0, 0, h - 0.711, w + 0.459, d + 0.395, 0.381)
    brackets(m, w / 2, d / 2, h, 1.254, 1.62)
    if great:
        skirt(m, w / 2 + 2.422, d / 2 + 2.422, w / 2 - 3, d / 2 - 2.75, h, 2.087)
        m.box(RED, 0, 0, h + 2.01, w - 5.92, d - 5.44, 1.841)
        brackets(m, w / 2 - 3, d / 2 - 2.75, h + 4.061, 1.362)
        hip(m, w / 2 - 0.92, d / 2 - 0.73, h + 4.061, 6.27, 7)
    else:
        xieshan(m, w / 2 + 1.826, d / 2 + 1.826, h, d * 0.393, 3.44)
    part(
        m,
        g,
        key + "·柱网檐顶",
        pose(X, y, T),
        "殿宇",
        [(s * w / 2, t * d / 2) for s in [-1, 1] for t in [-1, 1]],
    )
    tablet(
        g,
        key + "外额",
        X,
        y - d / 2 - 0.475,
        T + h - 0.909,
        3.105,
        0.928,
        {"皇极殿": "皇極殿", "宁寿宫": "寧壽宮", "宁寿门": "寧壽門"}[key],
    )


def terrace(g):
    for s in [-1, 1]:
        for i, (kind, x) in enumerate([("龟", 5), ("鹤", 8.57), ("炉", 13.4), ("炉", 18.6)]):
            m = Mesh()
            if kind == "炉":
                ritual.censer(m, 0.92)
            else:
                (ritual.crane if kind == "鹤" else ritual.tortoise)(m)
            part(m, g, f"皇极·{kind}{s}_{i}", pose(X + s * x, 201.15, T, -s * 0.443), "月台器物")


def rolled(g, name, x, y, z, a, b, rise):
    m = Mesh()
    run = b * 0.433
    skirt(m, a, b, a - run, b - run, z, rise * 0.366, 0.47, open_centre=True)
    saddle(m, a - run, b - run, z + rise * 0.366, rise * 0.634, rolled=True, joined=True)
    m.slots.append(JADE)
    for j, face in enumerate(m.faces):
        if (
            m.slots[m.indices[j]] in (TILE, CAP)
            and max(max(abs(m.points[q][0]) / a, abs(m.points[q][1]) / b) for q in face) < 0.935
        ):
            m.indices[j] = m.slots.index(JADE)
    m.finish(name, g, pose(x, y, 0))



def _slab_with_3_wells(m, mat, cx, cy, w, d, z0, h, well_xs, wy, hw=0.62):
    """Build rectangular slab [cx-w/2, cx+w/2] x [cy-d/2, cy+d/2] with 3 clean square openings at (wx, wy)."""
    x0, x1 = cx - w * 0.5, cx + w * 0.5
    y0, y1 = cy - d * 0.5, cy + d * 0.5
    wy0, wy1 = wy - hw, wy + hw
    if wy0 > y0:
        m.box(mat, cx, (y0 + wy0) * 0.5, z0, w, wy0 - y0, h)
    if y1 > wy1:
        m.box(mat, cx, (wy1 + y1) * 0.5, z0, w, y1 - wy1, h)
    # Pier strips between & flanking the 3 openings in y in [wy0, wy1]
    cuts = [x0]
    for wx in sorted(well_xs):
        cuts.extend([wx - hw, wx + hw])
    cuts.append(x1)
    for k in range(0, len(cuts), 2):
        xa, xb = cuts[k], cuts[k + 1]
        if xb - xa > 1e-4:
            m.box(mat, (xa + xb) * 0.5, wy, z0, xb - xa, wy1 - wy0, h)

def theatre(g):
    # All three platforms face +Y. No central shafts through the lower stage.
    for idx, (key, z, w, d) in enumerate(
        [("寿台", 1.38, 15, 14), ("禄台", 7.45, 13.88, 12.82), ("福台", 12.83, 12.54, 11.55)]
    ):
        m = Mesh()
        h = [6.17, 5.481, 5.08][idx]
        if idx == 0:
            # Cut 3 real 1.24x1.24m shaft openings at local x=[-2.4,0,2.4], y=-1.8 through BOTH plinth and stage deck
            _slab_with_3_wells(m, BRICK, 0.0, 0.0, w + 0.294, d + 0.294, Z - z, z - Z - 0.158, (-2.4, 0.0, 2.4), -1.8, 0.62)
            _slab_with_3_wells(m, DARK, 0.0, 0.0, w + 0.455, d + 0.455, -0.169, 0.169, (-2.4, 0.0, 2.4), -1.8, 0.62)
        else:
            m.box(DARK, 0, 0, -0.169, w + 0.455, d + 0.455, 0.169)
        m.box(RED, 0, -d * 0.5, 0, w, 0.205, h - 0.632)
        for s in [-1, 1]:
            for j in [-3, -1, 1, 3]:
                column(m, s * w * 0.5, j * d / 6, 0, h - 0.68, 0.216)
            m.box(RED, s * w * 0.5, -d * 0.32, 0, 0.171, 0.331 * d, h - 0.719)
            m.box(BLUE, 0, s * d * 0.49, h - 0.824, w, 0.308, 0.616)
            for i in range(11):
                m.box(
                    GOLD,
                    s * (w * 0.5 - 0.51 - i * 0.445),
                    d * 0.491,
                    h - 0.629,
                    0.111,
                    0.362,
                    0.123,
                )
            m.box(GREEN, s * (w * 0.5 - 0.985), d * 0.5 - 0.776, h - 0.92, 2.54, 0.26, 0.289)
            if idx:
                for j in range(11):
                    m.box(RED, s * w * 0.493, (j - 5) * d * 0.089, 0, 0.064, 0.067, 0.749)
                m.box(GOLD, s * w * 0.493, 0, 0.71, 0.115, d, 0.065)
        # Tuck the lower roof tips under the next platform, with a bearing below it.
        if idx < 2:
            m.box(DARK, 0, 0, h - 0.99, w - 0.804, d - 0.792, 0.725)
        brackets(m, w / 2, d / 2, h - 1.22 if idx < 2 else h, 0.88, 1.292)
        if idx != 2:
            skirt(
                m,
                w / 2 + 1.32,
                d / 2 + 1.32,
                w / 2 - 0.678,
                d / 2 - 0.627,
                h - 1.22,
                1.106,
                0.304,
                open_centre=True,
            )
        part(m, g, "畅音·" + key, pose(E, 292, z), "戏台")
    rolled(g, "畅音·绿瓦黄剪边", E, 292, 17.91, 8.12, 7.616, 2.67)
    for j in range(2):
        m = Mesh()
        z = 1.03 + 4.76 * j
        m.box(RED, 0, 0, -0.204, 20.4, 8.561, 0.204)
        if not j:
            m.box(STONE, 0, -2.52, Z - z, 21.1, 14.68, z - Z - 0.198)
        for x in bays(5, 20):
            for s in [-1, 1]:
                column(m, x, s * 4, 0, 4.55, 0.231)
        for i in [-2, -1, 1, 2]:
            window(m, 4 * i, -3.71, 3.96, 0, 4.116)
        m.box(WALL, 0, 4, 0, 20, 0.2, 4.617)
        for s in [-1, 1]:
            m.box(WALL, s * 10, 0, 0, 0.3, 8, 4.617)
        brackets(m, 10, 4, 4.768, 0.841)
        if not j:
            skirt(m, 11.61, 5.58, 9.47, 3.53, 4.738, 1.1, 0.282, open_centre=True)
        m.finish("阅是楼·" + ("上层" if j else "下层与月台"), g, pose(E, 325, z))
    rolled(g, "阅是楼·檐顶", E, 325, 10.554, 11.56, 5.624, 2.709)
    tablet(g, "阅是楼额", E, 320.535, 9.785, 2.718, 0.78, "閱是樓")
    # Rotate the physical sign together with the letters for a north-facing stage.
    import bpy

    for name, y, z, caption in [
        ("畅音阁额", 298.19, 17.18, "暢音閣"),
        ("禄台额", 298.79, 11.10, "導和怡泰"),
        ("寿台额", 299.38, 5.592, "壺天宣豫"),
    ]:
        tablet(g, name, E, y, z, 2.672, 0.737, caption)
        bpy.context.view_layer.update()
        R = pose(E, y, 0, pi) @ pose(-E, -y, 0)
        for key in [name, name + "题字"]:
            obj = bpy.data.objects[key]
            obj.matrix_world = R @ obj.matrix_world


def apply(master, group):
    clear_area(lambda x, y: 215 < x < 366 and 108 < y < 338)
    g = group(master, "B2_宁寿前区")
    m = Mesh()
    m.box(BRICK, X, 194.5, 0, 142, 163, Z)
    _slab_with_3_wells(m, BRICK, E, 308.0, 34.0, 64.0, 0.0, Z, (E - 2.4, E, E + 2.4), 290.2, 0.62)
    m.box(WALL, X, 115.88, 0, 43, 0.68, 2.76)
    m.finish("宁寿·院地", g)
    dragons(group(master, "B3_九龙壁"))
    arch(g)
    bases(g)
    palace(g, "宁寿门", 160, 25, 10, 5, 3, 6.822)
    palace(g, "皇极殿", 218, 42, 18, 9, 5, 9.231)
    palace(g, "宁寿宫", 252, 32.2, 13.62, 7, 3, 7.622)
    terrace(g)
    theatre(group(master, "B4_畅音阁与阅是楼"))
