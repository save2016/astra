"""Hall of Preserving Harmony. Empty ritual floor between entrance and throne."""

from math import pi

import bpy
from audience import beam, ceiling, tablet, throne
from dragonwork import AZ, GILT, LAC, mask, spiral
from geometry import Mesh, edit
from halls import bays, column
from joinery import part, pose
from roofs import RED, WALL
from woodwork import board, paving, steps, wall

F = 8.462
B = 48 / 9


def chamber(g, s):
    side = "东" if s > 0 else "西"
    T = pose(s * 3.5 * B, 40, F, -s * pi / 2)
    m = Mesh()
    for t in [-1, 1]:
        m.box(LAC, t * 5.44, 0, 0, 7.77, 0.171, 7.35)
        m.box(GILT, t * 1.53, 0, 0, 0.15, 0.25, 4.21)
        for i in range(6):
            x = t * (2.21 + i * 1.247)
            m.box(RED, x, -0.104, 0.31, 1.135, 0.06, 5.82)
            for j in [-1, 1]:
                m.box(GILT, x + j * 0.505, -0.138, 0.475, 0.021, 0.021, 5.42)
                m.box(GILT, x, -0.138, 3.17 + j * 2.704, 1.03, 0.021, 0.021)
    m.box(RED, 0, 0, 4.04, 3.21, 0.191, 3.31)
    m.box(AZ, 0, 0, 4.04, 3.52, 0.277, 0.218)
    m.box(GILT, 0, -0.16, 4.25, 3.65, 0.17, 0.36)
    for i in range(-5, 6):
        h = 0.14 + 0.037 * (5 - abs(i))
        m.box(GILT, 0.312 * i, -0.16, 4.604, 0.31, 0.175, h)
        if i:
            spiral(m, 0.312 * i, -0.258, 4.487, 0.113, 1 if i > 0 else -1)
    mask(m, 0, -0.27, 4.56, 0.26)
    part(m, g, "保和·" + side + "暖阁毗卢帽与隔墙", T, "隔墙")
    board(g, "暖阁门·" + side, T @ pose(0, 0, 0.016), 2.78, 3.99, True)


def apply(master, group):
    # Remove only the old solid and the applied front shutters. Retain original bases.
    for suffix in ["red_wall", "window_paper", "red_wood"]:
        assert (
            edit(
                "OuterCourt_" + suffix,
                lambda p: abs(p.x) < 23.6 and 30 < p.y < 43 and p.z < 15.62,
            )
            > 0
        )
    g = group(master, "A0_保和殿减柱与陈设")
    paving(g, "保和", pose(0, 40, F), 46.8, 18.8, 75, 30)
    ceiling(g, "保和", 40, 15.80, 46.8, 18.8, 36, 15)
    m = Mesh()
    m.box(LAC, 0, 40, 15.988, 48.32, 24.36, 0.997)
    for s in [-1, 1]:
        m.box(WALL, s * 23.342, 40, 8.4, 0.29, 18.99, 7.588)
        m.box(AZ, 0, 40 + s * 12, 15.56, 48.6, 0.65, 0.492)
        m.box(AZ, s * 24, 40, 15.56, 0.66, 24, 0.492)
        for j in [-1, 0, 1]:
            steps(g, f"保和·接阶{s}_{j}", pose(j * B, 40 + s * 12.8, 8, pi if s > 0 else 0), 4.1)
        for j in range(-4, 5):
            mode = "窗"
            if abs(j) <= 2:
                mode = "开" if abs(j) <= (1 if s < 0 else 0) else "闭"
            wall(
                g,
                ("保和南" if s < 0 else "保和北") + f"{j}·",
                pose(j * B, 40 + s * 9.31, F, pi if s > 0 else 0),
                B,
                15.81 - F,
                mode,
            )
        chamber(g, s)
    m.finish("保和·山墙与檐枋", g)
    for i, x in enumerate(bays(9, 48)[1:-1]):
        for s in [-1, 1]:
            if s < 0 and 1 <= i <= 6:
                continue
            m = Mesh()
            column(m, 0, 0, 0, 15.75 - F, 0.392)
            part(m, g, f"保和金柱·{s}_{i}", pose(x, 40 + s * 7.2, F), "金柱", [(0, 0)])
        if 1 <= i <= 6:
            beam(g, f"保和·天花梁{i}", pose(x, 40, 15.741, pi / 2), 18.78)
    for s in [-1, 1]:
        beam(g, f"保和·通枋{s}", pose(0, 40 + s * 7.2, 15.741), 46.8)
    throne(g, "保和", 43.68, F, 7, 1.033, 47.2, 15.741, "皇建有極")
    chair = bpy.data.objects["保和·御座"]
    for j, mat in enumerate(chair.data.materials):
        if mat.name == "紫檀·细纹":
            chair.data.materials[j] = bpy.data.materials[GILT]
    for s, text in [
        (1, "祖訓昭垂我後嗣子孫尚克欽承有永"),
        (-1, "天心降鑒惟萬方臣庶當思容保無疆"),
    ]:
        tablet(
            g,
            "保和·" + ("上联" if s == 1 else "下联"),
            s * B / 2,
            46.785,
            11.75,
            0.61,
            4.615,
            text,
            True,
        )
