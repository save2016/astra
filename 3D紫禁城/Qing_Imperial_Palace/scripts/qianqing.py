"""Qianqing, c.1780. Distinguish recorded fixtures from extrapolated layout."""

from itertools import pairwise
from math import cos, pi, sin

import bpy
from ceramics import oval
from dragonwork import AZ, FOIL, GILT, SEA, line, relief, spiral
from geometry import Mesh, edit
from imperial_hall import BRASS, LAC, STONE, TILE
from joinery import (
    CLO,
    PAPER,
    WOOD,
    ZITAN,
    burner,
    copy,
    drape,
    lamp,
    pairs,
    palette,
    part,
    plaque,
    pose,
    seat,
    table,
)
from mathutils import Matrix
from roofs import turn

F = 3.27
X = [-25, -21.5, -15.9, -10.25, -3.64, 3.64, 10.25, 15.9, 21.5, 25]
Y = [192.5, 195.55, 201.42, 208.58, 214.45, 217.5]


def clear():
    bpy.data.objects.remove(bpy.data.objects["V10_Interior_Qianqing"], do_unlink=True)
    for key in ("red_wall", "red_wood", "window_paper", "marble", "jinzhuan"):

        def old(p, key=key):
            if key == "marble":
                return (abs(p.x) < 26 and abs(p.y - 205) < 13 and abs(p.h - 0.28) < 0.002) or (
                    abs(p.x) < 5 and abs(p.y - 223.78) < 0.03
                )
            return abs(p.x) < 26 and abs(p.y - 205) < 13 and p.z < 10.56

        edit("InnerCourt_" + key, old)


def shell(g):
    m = Mesh()
    m.box(TILE, 0, 0, 3.15, 44, 19.9, 0.114)
    for j in range(32):
        for i in range(70):
            m.box(
                TILE,
                (i - 34.5) * 44 / 70,
                (j - 15.5) * 19.9 / 32,
                F - 0.006,
                44 / 70 - 0.004,
                19.9 / 32 - 0.004,
                0.006,
            )
    part(m, g, "乾清·金砖", pose(0, 205, 0), "地坪")
    m = Mesh()
    for s in (-1, 1):
        for j in range(3):
            m.box(STONE, 0, s * (13.302 + 0.37 * (j + 0.5)), 2.601, 6.5, 0.37, 0.55 * (3 - j) / 3 - 0.001)
        m.box(WOOD, 0, s * 9.45, F, 6.53, 0.218, 0.132)
        m.box(BRASS, 0, s * 9.45, F + 0.132, 6.53, 0.237, 0.016)
        # Individual marble rail panels seated cleanly between InnerCourt_marble balustrade posts (2 mm joints)
        for xa, xb in [
            (4.60, 5.160), (5.424, 7.805), (8.070, 10.451), (10.715, 13.097),
            (13.361, 15.743), (16.007, 18.389), (18.653, 21.035), (21.299, 23.681),
            (23.944, 26.326), (26.590, 28.972), (29.236, 31.618),
        ]:
            m.box(STONE, s * (xa + xb) / 2, 18.78, 2.601, xb - xa, 0.24, 0.949)
    m.box(STONE, 0, 19.32, 2.501, 8.83, 0.4, 0.099)
    part(m, g, "乾清·前后接阶与槛", pose(0, 205, 0), "接阶")
    m = Mesh()
    for x in X[1:-1]:
        m.box(AZ, x, 0, 10.24, 0.627, 19.8, 0.31)
        for side in (-1, 1):
            m.box(FOIL, x + side * 0.283, 0, 10.22, 0.041, 19.8, 0.064)
    for y in Y:
        if y in (192.5, 217.5):
            m.box(SEA, 0, y - 205, 10.35, 50.6, 0.809, 0.217)
        else:
            m.box(SEA, 0, y - 205, 10.24, 43.71, 0.47, 0.32)
    for s in (-1, 1):
        m.box(SEA, 25 * s, 0, 10.35, 0.82, 25.66, 0.217)
        m.box(LAC, s * 21.5, 0, F, 0.49, 18.92, 6.97)
        m.box(WOOD, 0, s * 9.45, 9.476, 43.37, 0.383, 0.81)
        m.box(SEA, 0, s * 9.45, 9.657, 43.31, 0.438, 0.33)
        m.box(GILT, 0, s * 9.45, 9.89, 43.32, 0.461, 0.034)
    m.box(AZ, 0, 0, 10.56, 43.8, 19.86, 0.21)
    for j in range(-6, 7):
        m.box(SEA, 0, j * 1.562, 10.454, 43.3, 0.127, 0.11)
    for i in range(-14, 15):
        m.box(GILT, i * 1.522, 0, 10.42, 0.081, 19, 0.14)
    part(m, g, "乾清·平顶梁架", pose(0, 205, 0), "梁枋")
    m = Mesh()
    for j in range(8):
        a = pi * j / 4
        oval(m, FOIL, (0.239 * cos(a), 0.239 * sin(a), 0), (0.106, 0.106, 0.034), 7)
    turn(m, SEA, 0, 0, [(-0.07, 0.143), (0, 0.186)], 12)
    root = None
    for i in range(-14, 14):
        for j in range(-6, 6):
            T = pose((i + 0.5) * 1.522, 205 + (j + 0.5) * 1.562, 10.553)
            name = f"乾清团花·{i + 15}-{j + 7}"
            if not root:
                root = m.finish(name, g, T)
            else:
                copy(g, root, name, T)
    for j, y in enumerate(Y):
        for i, x in enumerate(X):
            edge = i in (0, 9) or j in (0, 5)
            if not edge and j == 2 and i in (4, 5):
                continue
            z, h = (3.15, 7.20) if edge else (F, 6.97)
            m = Mesh()
            turn(m, STONE, 0, 0, [(0, 0.519), (0.127, 0.519), (0.212, 0.443), (0.259, 0.468)], 24)
            turn(m, LAC, 0, 0, [(0.259, 0.379), (h, 0.357)], 32)
            for q in [0.27, h - 0.262]:
                turn(m, GILT, 0, 0, [(q, 0.384), (q + 0.043, 0.384)], 24)
            part(
                m,
                g,
                f"乾清柱·{j + 1}-{i + 1}",
                pose(x, y, z),
                "檐柱" if edge else "内柱",
                [(0, 0)],
            )
    for y, side in [(195.55, "南"), (214.45, "北")]:
        for i, (a, b) in enumerate(pairwise(X[1:-1])):
            sign = 1 if y < 205 else -1
            span = b - a - 0.724
            key = f"乾清{side}槅·{i}"
            for j in range(3):
                A = pose((a + b) / 2 + (j - 1) * span / 3, y, F + 0.148, 0 if sign > 0 else pi)
                pairs(g, key + f"-{j}", A, span / 3, 6.058, opened=(i == 3 and j == 1))
            if i != 3:
                m = Mesh()
                m.box(WOOD, 0, 0, 0, span, 0.208, 0.148)
                m.finish(key + "槛", g, pose((a + b) / 2, y, F))
    # A rear passage and side returns around the screen.
    m = Mesh()
    for s in (-1, 1):
        m.box(WOOD, s * 3.79, 0, 0, 0.192, 5.56, 6.38)
        m.box(SEA, s * 3.79, 0, 6.34, 0.321, 5.56, 0.248)
    m.box(AZ, 0, 0, 6.548, 7.87, 5.56, 0.172)
    part(m, g, "乾清·后穿堂", pose(0, 217.26, 3.15), "穿堂")
    # Remove the short solid panel in the original elevated avenue's northern rail.
    for s in (-1, 1):
        for j, y in enumerate((198.49, 205, 211.52)):
            span = (5.87 if j != 1 else 7.16) - 0.735
            if j != 1:
                for k in (-1, 1):
                    pairs(
                        g,
                        f"乾清隔断·{s}-{j}-{k}",
                        pose(s * 10.25, y + k * span / 4, F, pi / 2),
                        span / 2,
                        6.01,
                        ZITAN,
                        flower=False,
                    )
            else:
                drape(g, "乾清帘·" + str(s), pose(s * 10.25, y, F + 0.127, pi / 2), span, 5.835)
        m = Mesh()
        m.box(WOOD, 0, 0, 5.962, 18.956, 0.342, 0.999)
        for i in range(-10, 11):
            spiral(m, i * 0.842, -0.173, 6.41, 0.268, 1)
        part(m, g, "乾清罩·" + str(s), pose(s * 10.25, 205, F, pi / 2), "罩")
        m = Mesh()
        m.box(WOOD, 0, 0, 3.51, 5.197, 5.63, 0.167)
        for x in (-2.435, 2.435):
            m.box(WOOD, x, 0, 3.675, 0.105, 5.63, 0.681)
        for x in (-2.435, 2.435):
            m.box(GILT, x, 0, 4.34, 0.123, 5.64, 0.063)
        m.box(FOIL, 0, -2.801, 4.31, 5.087, 0.119, 0.076)
        for i in range(16):
            m.box(WOOD, (i - 7.5) * 0.324, -2.8, 3.675, 0.058, 0.062, 0.641)
        part(m, g, "乾清·暖阁仙楼" + str(s), pose(s * 18.7, 211.52, F), "仙楼")


def furnishings(g):
    m = Mesh()
    for z, w, d, h, mat in [
        (0, 6.02, 4.24, 0.14, ZITAN),
        (0.14, 5.911, 4.116, 0.412, WOOD),
        (0.552, 6.047, 4.268, 0.085, GILT),
        (0.637, 6.119, 4.3, 0.083, ZITAN),
    ]:
        m.box(mat, 0, 0, z, w, d, h)
    for i in range(4):
        m.box(WOOD, 0, -2.15 - (3.5 - i) * 0.33, 0, 2.436, 0.33, (i + 1) * 0.18)
        m.box(GILT, 0, -2.15 - (4 - i) * 0.33, (i + 1) * 0.18 - 0.042, 2.432, 0.021, 0.032)
    for x in (-1.91, 1.91):
        spiral(m, x, -2.067, 0.356, 0.178, 1)
    part(
        m,
        g,
        "乾清·地平",
        pose(0, 206.34, F),
        "地平",
        [(x, y) for x in (-2.81, 2.81) for y in (-1.76, 1.76)],
    )
    z = F + 0.72
    seat(g, "乾清·御座", pose(0, 206.24, z))
    table(g, "乾清·足踏", pose(0, 205.419, z), 1.116, 0.518, 0.245)
    for i in range(-2, 3):
        h = 3.48 - abs(i) * 0.19
        T = pose(i * 1.014, 207.674 - 0.085 * i * i, z, -0.162 * i)
        m = Mesh()
        for s in (-1, 1):
            m.box(ZITAN, s * 0.36, 0, 0, 0.13, 0.442, 0.101)
            m.box(WOOD, s * 0.36, 0, 0.1, 0.103, 0.119, 0.262)
            m.box(GILT, s * 0.448, 0, 0.276, 0.071, 0.173, h - 0.314)
        m.box(WOOD, 0, 0, 0.289, 0.877, 0.11, h - 0.411)
        m.box(CLO, 0, 0, 0.655, 0.796, 0.134, h - 0.91)
        for q in (0.331, 0.61, h - 0.257, h - 0.111):
            m.box(FOIL, 0, 0, q, 0.956, 0.159, 0.057)
        for s in (-1, 1):
            for k in range(4):
                spiral(m, (k - 1.5) * 0.181, s * 0.063, 0.493, 0.078, s)
            spiral(m, s * 0.202, 0, h - 0.034, 0.101, s)
        part(m, g, f"乾清屏·{i + 3}", T, "座屏", [(0.36, 0), (-0.36, 0)])
        for s in (-1, 1):
            A = (
                T
                @ Matrix.Translation((0, s * 0.067, 0.662))
                @ Matrix.Rotation(pi if s > 0 else 0, 4, "Z")
                @ Matrix.Diagonal((0.986, 0.54, (h - 0.968) / 2, 1))
            )
            part(relief(), g, f"乾清屏雕·{i + 3}-{s}", A, "浮雕")
    for s in (-1, 1):
        table(g, "乾清·香几" + str(s), pose(s * 2.221, 205.41, z), 0.852, 0.789, 0.789)
        burner(g, "乾清·铜炉" + str(s), pose(s * 2.221, 205.41, z + 0.789))
        table(g, "乾清·图史案" + str(s), pose(s * 6.539, 207.135, F), 3.19, 1.026, 0.949)
        m = Mesh()
        for i in range(5):
            m.box(PAPER, -0.94, 0, 0.065 * i, 0.622, 0.432, 0.054)
            m.box(AZ, -0.94, 0, 0.065 * i + 0.054, 0.638, 0.449, 0.011)
        for a in (-1, 1):
            turn(m, BRASS, 0.812 + a * 0.517, 0, [(0, 0.078), (0.056, 0.055), (0.667, 0.036)])
        oval(m, CLO, (0.812, 0, 0.669), (0.443, 0.443, 0.443), 22)
        for i in range(3):
            line(
                m,
                [
                    (
                        0.812 + 0.514 * cos(t * pi / 24),
                        0.514 * sin(t * pi / 24) * sin(i * pi / 3),
                        0.668 + 0.514 * sin(t * pi / 24) * cos(i * pi / 3),
                    )
                    for t in range(49)
                ],
                0.018,
                FOIL,
            )
        part(
            m,
            g,
            "乾清·图史仪器" + str(s),
            pose(s * 6.539, 207.135, F + 0.949),
            "图史与仪器",
            [(0.295, 0), (1.329, 0), (-0.94, 0)],
        )
        for j, y in enumerate([201.42, 208.58]):
            lamp(g, f"乾清灯·{s}-{j}", pose(6.894 * s, y, 10.24), 1.166)
    m = Mesh()
    m.box(SEA, 0, 0, 9.984, 8.1, 0.31, 0.303)
    m.box(FOIL, 0, 0, 10.024, 8.1, 0.32, 0.041)
    m.finish("乾清·悬匾枋", g, pose(0, 205.72, 0))
    plaque(
        g,
        "乾清·内匾框",
        "Plaque_ZhengDaGuangMing",
        pose(0, 205.72, 8.74),
        4.138,
        1.331,
        "正大光明",
    )


def apply(master, group):
    clear()
    palette()
    shell(group(master, "60_乾清宫柱网门窗"))
    furnishings(group(master, "61_乾清宫陈设"))
    for name, energy in [("Main", 780), ("Plaque", 170), ("SideL", 480), ("SideR", 430)]:
        bpy.data.objects["V10_Light_QQG_" + name].data.energy = energy
