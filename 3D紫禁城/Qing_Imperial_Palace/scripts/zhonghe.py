"""Zhonghe, old portico maintained. Add return stones at the sides of all eight flights."""

from math import pi

from audience import beam, ceiling, throne
from geometry import Mesh
from halls import column
from joinery import pose
from roofs import STONE
from terrace import slope


def apply(master, group):
    g = group(master, "90_中和殿明间")
    y = -15
    z = 8.484
    ceiling(g, "中和", y, 14.54, 18.51, 18.51, 15, 15)
    m = Mesh()
    for s in [-1, 1]:
        for t in [-1, 1]:
            column(m, s * 3.085, y + t * 3.085, z, 14.48, 0.32)
    for a in [0, 1]:
        for i in [-3, -1, 1, 3]:
            T = pose(0, y, 14.51, a * pi / 2) @ pose(0, i * 3.085, 0)
            beam(g, f"中和·枋{a}_{i}", T, 18.51)
    m.finish("中和·内四柱", g)
    throne(
        g,
        "中和",
        y + 0.41,
        z,
        5,
        0.858,
        y + 3.085,
        14.51,
        "允執厥中",
        ("時乘六龍以御天所其無逸", "用敷五福而錫極彰厥有常"),
    )
    for i, side in enumerate("南东北西"):
        m = Mesh()
        for u in [-6.17, 0, 6.17] if i % 2 == 0 else [0]:
            centre = u == 0 and i % 2 == 0
            span = 1.22 if centre else 0.82
            half = 2.265 if i % 2 == 0 else 2.725
            for s in [-1, 1]:
                x = u + s * (half + 0.124)
                slope(m, STONE, x, 0.248, -12.3 - span, -12.3, 8.056, 8.456, 8)
                slope(m, STONE, x, 0.187, -12.3 - span, -12.3, 8.078, 8.478, 8.05)
        m.finish("中和·" + side + "象眼与边带", g, pose(0, y, 0, i * pi / 2))
