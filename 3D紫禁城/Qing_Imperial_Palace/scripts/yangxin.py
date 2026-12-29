"""Yangxin: keep the tested front post pattern, furnish the study and sleeping hall."""

from itertools import pairwise
from math import pi

import bpy
from dragonwork import AZ, FOIL, GILT, SEA, spiral
from geometry import Mesh
from halls import Y_X
from joinery import (
    SILK,
    WOOD,
    ZITAN,
    burner,
    drape,
    lamp,
    pairs,
    part,
    plaque,
    pose,
    seat,
    table,
)
from writing import bed, shelves, stationery, vase, volumes

F = 1.87
D = 2.35


def architecture(g):
    bpy.data.objects.remove(bpy.data.objects["V10_Interior_Yangxin"], do_unlink=True)
    m = Mesh()
    # Separate transoms from the opening leaves so each pivot remains editable.
    for j, (a, b) in enumerate(pairwise(Y_X)):
        n = 3 if b - a > 5 else 2
        span = (b - a - 0.201) / n
        for k in range(n):
            x = -98 + a + 0.1005 + (k + 0.5) * span
            pairs(
                g,
                f"养心前槅·{j}-{k}",
                pose(x, 199.704, F + 0.092),
                span,
                4.31,
                opened=j == 4 and k == 1,
                gap=0.036,
            )
        m.box(WOOD, (a + b) / 2, -5.296, -0.001, b - a, 0.22, 0.093)
        m.box(AZ, (a + b) / 2, -5.296, 4.402, b - a, 0.272, 0.78)
        m.box(FOIL, (a + b) / 2, -5.296, 4.636, b - a, 0.283, 0.029)
        m.box(WOOD, a, -5.296, 0, 0.212, 0.276, 4.412)
    m.box(WOOD, 18, -5.296, 0, 0.212, 0.276, 4.412)
    m.box(AZ, 0, 0, 5.124, 34.58, 11.842, 0.126)
    for x in range(-16, 17, 2):
        m.box(SEA, x, 0, 5.007, 0.157, 11.794, 0.118)
    for y in range(-5, 6, 2):
        m.box(GILT, 0, y, 5.051, 34.15, 0.102, 0.075)
    for s in (-1, 1):
        m.box(WOOD, s * 4, 0, 4.734, 0.31, 11.628, 0.39)
        m.box(ZITAN, s * 5.73, 0, 4.272, 0.328, 11.235, 0.86)
        m.box(SEA, s * 5.73, 0, 4.454, 0.362, 11.235, 0.169)
        for y in (-3.031, 3.327):
            pairs(
                g,
                f"养心暖阁槅·{s}-{y}",
                pose(-98 + s * 5.73, 205 + y, F, pi / 2),
                3.917,
                4.28,
                ZITAN,
                flower=False,
            )
        drape(g, f"养心暖阁帘·{s}", pose(-98 + s * 5.73, 205.15, F + 0.126, pi / 2), 2.473, 4.146)
        lamp(g, f"养心明灯·{s}", pose(-98 + s * 4, 203.24, F + 4.734), 0.751)
    m.box(SEA, 0, 0.7, 4.868, 8.3, 0.34, 0.262)
    m.box(WOOD, 0, 3.6, 3.676, 6.38, 0.27, 1.46)
    m.box(FOIL, 0, 3.6, 3.792, 6.396, 0.282, 0.031)
    # Level change into the existing back passage, beyond the original door threshold.
    m.box(WOOD, 0, 6.994, 1.6 - F, 2.36, 0.52, 0.151)
    part(m, g, "养心·罩枋与平顶", pose(-98, 205, F), "梁枋")
    plaque(
        g,
        "养心·内匾框",
        "Plaque_ZhongZhengRenHe",
        pose(-98, 205.7, 5.72),
        3.52,
        1.103,
        "中正仁和",
    )
    for j in (-1, 1):
        pairs(g, f"养心座后槅·{j}", pose(-98 + 1.458 * j, 208.6, F), 2.909, 3.676, ZITAN)
    m = Mesh()
    m.box(WOOD, 0, 0, 0, 6.086, 4.278, 0.377)
    m.box(ZITAN, 0, 0, 0.377, 6.132, 4.314, 0.103)
    for s in (-1, 1):
        m.box(GILT, 0, 2.152 * s, 0.415, 6.091, 0.019, 0.017)
        for i in range(-6, 7):
            spiral(m, i * 0.427, 2.14 * s, 0.199, 0.11, 1, FOIL)
    for j in range(3):
        m.box(ZITAN, 0, -2.157 - (j + 0.5) * 0.289, 0, 2.753, 0.289, 0.16 * (3 - j))
    part(
        m,
        g,
        "养心·地平",
        pose(-98, 206, F),
        "地平",
        [(x, y) for x in (-2.83, 2.83) for y in (-2, 2)],
    )
    seat(g, "养心·宝座", pose(-98, 206.712, D))
    table(g, "养心·御案", pose(-98, 205.034, D), 2.853, 1.028, 0.862)
    stationery(g, pose(-98, 205.034, D + 0.862))
    for s in (-1, 1):
        table(g, "养心·香几" + str(s), pose(-98 + 2.317 * s, 205.74, D), 0.84, 0.726, 0.823)
        burner(g, "养心·熏炉" + str(s), pose(-98 + 2.317 * s, 205.74, D + 0.823))


def chambers(g):
    # West reading alcove with low southern kang, separate study on its east.
    for i, y in enumerate((201.152, 208.724)):
        pairs(
            g, f"养心书房槅·{i}", pose(-110.74, y, F, pi / 2), 2.815, 4.283, ZITAN, flower=False
        )
    m = Mesh()
    m.box(WOOD, 0, 0, 4.28, 0.278, 10.43, 0.844)
    part(m, g, "养心·书房横披", pose(-110.74, 204.952, F), "隔断")
    m = Mesh()
    m.box(WOOD, 0, 0, 0, 3.761, 1.615, 0.536)
    m.box(SEA, 0, 0, 0.536, 3.739, 1.603, 0.088)
    m.box(SILK, 1.069, 0, 0.624, 1.015, 1.017, 0.09)
    m.box(SILK, 1.57, 0, 0.714, 0.21, 1.011, 0.304)
    part(m, g, "养心·西南炕", pose(-113.06, 200.869, F), "炕", [(1, 0), (-1, 0)])
    table(g, "养心·炕桌", pose(-113.126, 200.875, F + 0.624), 0.931, 0.637, 0.338)
    volumes(g, "养心·法帖书匣", pose(-113.126, 200.875, F + 0.962), 3)
    table(g, "养心·西阁案", pose(-106.967, 202.252, F), 2.412, 0.882, 0.82)
    volumes(g, "养心·西阁案书", pose(-107.657, 202.286, F + 0.82), 4)
    vase(g, "养心·西阁案瓶", pose(-106.279, 202.28, F + 0.82), True)
    shelves(g, "养心·西书格", pose(-107.73, 209.657, F))
    table(g, "养心·东长几", pose(-87.11, 202.413, F), 3.671, 0.883, 0.918)
    for i in (-1, 1):
        vase(g, "养心·东案瓶" + str(i), pose(-87.11 + i * 1.151, 202.413, F + 0.918), i > 0)
    m = Mesh()
    m.box(SEA, 0, 0, 0, 3.08, 1.46, 0.465)
    m.box(SILK, 0, 0, 0.465, 3, 1.392, 0.105)
    for i in (-1, 1):
        m.box(ZITAN, i * 1.502, 0, 0.456, 0.114, 1.412, 0.328)
    part(m, g, "养心·东榻", pose(-87, 207.21, F), "榻", [(1, 0), (-1, 0)])


def sleep(g):
    m = Mesh()
    m.box(AZ, 0, 0, 4.696, 28.4, 9.32, 0.116)
    for i in range(-6, 7):
        m.box(SEA, i * 2.065, 0, 4.605, 0.128, 9.19, 0.091)
    for s in (-1, 1):
        for j, x in enumerate([3.347, 8.664]):
            m.box(WOOD, s * x, 0, 3.728, 0.257, 8.711, 0.97)
            for k in (-1, 1):
                pairs(
                    g,
                    f"养寝分隔·{s}-{j}-{k}",
                    pose(-98 + s * x, 226.12 + k * 2.898, 1.6, pi / 2),
                    2.93,
                    3.729,
                    WOOD,
                    flower=False,
                )
            if j == 1:
                drape(g, f"养寝门帘·{s}", pose(-98 + s * x, 226.12, 1.68, pi / 2), 2.906, 3.648)
        lamp(g, f"养寝宫灯·{s}", pose(-98 + s * 6.195, 226.18, 6.205), 0.652)
        bed(g, "养寝·架子床" + str(s), pose(-98 + s * 11.399, 228.539, 1.6))
        drape(g, "养寝床帘·" + str(s), pose(-98 + s * 11.399, 227.678, 2.186), 2.9, 2.266)
        table(g, "养寝·床几" + str(s), pose(-98 + s * 11.387, 223.781, 1.6), 1.461, 0.79, 0.716)
        vase(g, "养寝·床几瓷" + str(s), pose(-98 + s * 11.392, 223.784, 2.316), s < 0)
        shelves(g, "养寝·随墙格" + str(s), pose(-98 + s * 6.066, 229.766, 1.6))
    part(m, g, "养寝·隔断梁顶", pose(-98, 226.12, 1.6), "梁枋")


def apply(master, group):
    architecture(group(master, "70_养心明间"))
    chambers(group(master, "71_前殿暖阁"))
    sleep(group(master, "72_后寝"))
    for key, energy in [("Main", 494), ("Desk", 92), ("WestW", 320), ("EastC", 354)]:
        bpy.data.objects["V10_Light_YXD_" + key].data.energy = energy
    for s in (-1, 1):
        o = bpy.data.objects["V10_Light_YXD_EastC"]
        light = o.copy()
        light.data = o.data.copy()
        light.name = f"V10_Light_YXD_Rear{s}"
        light.location = (-98 + s * 8, 225.3, 4.618)
        light.data.energy = 522
        master.children["72_后寝"].objects.link(light)
