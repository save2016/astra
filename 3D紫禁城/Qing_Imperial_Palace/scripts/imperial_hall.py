"""Taihe hall, local origin on the court axis at world Y=-75. Units are metres."""

from itertools import pairwise
from math import cos, pi, sin

import bpy
from ceramics import oval
from dragonwork import (
    AZ,
    FOIL,
    GILT,
    INK,
    LAC,
    PEARL,
    SEA,
    SUN,
    ceiling_dragon,
    line,
    mask,
    post_dragon,
    relief,
    spiral,
)
from geometry import Mesh, edit, material
from mathutils import Matrix
from roofs import turn

F = 8.67
DECK = F + 1.96
SEAT = 0.72
TILE = "内殿·金砖"
SILK = "宝座·明黄织锦"
STONE = "柱础·青白石"
BASE = "雕漆·栗壳"
BRASS = "香具·古铜"
# Taihedian Jishi bay ratios constrained to the approved eave footprint.
X = [30 * v / 93.475 for v in (13.175, 30.475, 47.775, 65.075, 82.375, 93.475)]
Y = [16 * v / 51.795 for v in (17.425, 40.695, 51.795)]
XS = [-x for x in reversed(X)] + X
YS = [-y for y in reversed(Y)] + Y


def pose(x=0, y=0, z=0, a=0):
    return Matrix.Translation((x, y - 75, z)) @ Matrix.Rotation(a, 4, "Z")


def place(group, name, mesh, T):
    ob = bpy.data.objects.new(name, mesh.data)
    group.objects.link(ob)
    ob.matrix_world = T
    return ob


def palette():
    for name, c, rough, metal in [
        (FOIL, (0.97, 0.55, 0.145), 0.29, 0.74),
        (GILT, (0.58, 0.268, 0.049), 0.46, 0.53),
        (SUN, (0.76, 0.35, 0.052), 0.38, 0.57),
        (AZ, (0.024, 0.084, 0.198), 0.51, 0.08),
        (SEA, (0.021, 0.205, 0.16), 0.49, 0.08),
        (PEARL, (0.67, 0.72, 0.76), 0.195, 0.74),
        (BASE, (0.205, 0.037, 0.011), 0.34, 0.05),
        (INK, (0.063, 0.012, 0.007), 0.44, 0.15),
        (TILE, (0.094, 0.103, 0.108), 0.29, 0.11),
        (LAC, (0.404, 0.035, 0.014), 0.32, 0.035),
        (STONE, (0.45, 0.411, 0.351), 0.57, 0),
        (SILK, (0.96, 0.52, 0.023), 0.54, 0),
        (BRASS, (0.178, 0.096, 0.047), 0.42, 0.78),
    ]:
        mat = material(name, c, rough, metal)
        N = mat.node_tree.nodes
        link = mat.node_tree.links.new
        p = N["Principled BSDF"]
        tex = N.new("ShaderNodeTexCoord")
        noise = N.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 8 if name == TILE else 46
        noise.inputs["Detail"].default_value = 3.7
        link(tex.outputs["Object"], noise.inputs["Vector"])
        ramp = N.new("ShaderNodeMapRange")
        ramp.inputs[3].default_value = rough - 0.095
        ramp.inputs[4].default_value = rough + 0.095
        link(noise.outputs["Fac"], ramp.inputs[0])
        link(ramp.outputs[0], p.inputs["Roughness"])
        bump = N.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 0.00086 if name == TILE else 0.00024
        bump.inputs["Strength"].default_value = 0.22
        link(noise.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs[0], p.inputs["Normal"])
        if name in (LAC, BASE):
            p.inputs["Coat Weight"].default_value = 0.32
        if name == SILK:
            p.inputs["Sheen Weight"].default_value = 0.39
        for i, n in enumerate((tex, noise, ramp, bump)):
            n.location = (-940 + 230 * min(i, 2), 150 if i != 3 else -200)


def strip():
    for o in list(bpy.context.scene.objects):
        if o.name in ("V10_Interior_Taihedian", "V10_THD_ArchDetail") or o.name.startswith(
            "V10_THD_Geshan_Bay"
        ):
            bpy.data.objects.remove(o, do_unlink=True)
    # Keep the existing stone podium, side posts, outer plaque and all other halls.
    for k in ("red_wall", "red_wood", "window_paper", "jinzhuan", "marble"):
        edit(
            "OuterCourt_" + k,
            lambda p: abs(p.x) < 31 and abs(p.y + 75) < 16.1 and 8.46 < p.z < 17.1,
        )
    # Match the horizontal painted bays and bracket axes to the new column lines.
    for tier, grid in [("下", XS), ("上", [v * 26.5 / X[-2] for v in XS[1:-1]])]:
        for side, s in [("南", 1), ("北", -1)]:
            for j, (l, r) in enumerate(pairwise(grid)):
                o = bpy.data.objects[f"太和殿{tier}和玺_{side}_{j:02}"]
                o.location.x = s * (l + r) / 2
                o.scale.x = (r - l) / 5.45
                for k in range(4):
                    o = bpy.data.objects[f"太和殿{tier}斗栱_{side}_{4 * j + k:02}"]
                    o.location.x = s * (l + (r - l) * k / 4)
                    o.scale.x = min(1, (r - l) / 5.2)


def floor(group):
    m = Mesh()
    m.box(INK, 0, 0, 8.55, 53.28, 25.6, 0.115)
    for j in range(40):
        for i in range(84):
            x = (i - 41.5) * 0.634
            y = (j - 19.5) * 0.64
            m.box(TILE, x, y, F - 0.005, 0.631, 0.637, 0.005)
    # Flush bedding between the bricks. The recessed backing alone left 5 mm slots.
    for i in range(-41, 42):
        m.box(INK, i * 0.634, 0, F - 0.005, 0.003, 25.6, 0.005)
    for j in range(-19, 20):
        for i in range(84):
            m.box(INK, (i - 41.5) * 0.634, j * 0.64, F - 0.005, 0.631, 0.003, 0.005)
    m.finish("金砖地坪", group, pose())
    for sign, side in [(-1, "南"), (1, "北")]:
        m = Mesh()
        m.box(BASE, 0, sign * Y[1], F, 2 * X[0] - 0.92, 0.282, 0.145)
        m.box(BRASS, 0, sign * Y[1], F + 0.145, 2 * X[0] - 0.92, 0.29, 0.012)
        m.finish("太和" + side + "门槛", group, pose())
        m = Mesh()
        for j in range(3):
            m.box(STONE, 0, sign * (16.8 + 0.35 * (2.5 - j)), 8.002, 7.36, 0.35, 0.55 * (j + 1) / 3 - 0.002)
        m.finish("太和" + side + "门外接阶", group, pose())


def posts(group):
    # Existing side posts at X=±30 stay in their original compound object.
    templates = {}
    for row, y in enumerate(YS):
        for col, x in enumerate(XS):
            if col in (0, 11) and row not in (0, 5):
                continue
            outer = row in (0, 5)
            gold = col in (5, 6) and row in (2, 3, 4)
            t = "檐柱" if outer else "盘龙金柱" if gold else "内朱柱"
            name = f"{t}·{row + 1:02}-{col + 1:02}"
            z = 8.55 if outer else F
            height = (17.03 if outer else 20.64) - z
            r = 0.45 if outer else 0.50 if gold else 0.47
            T = pose(x, y, z)
            if t not in templates:
                m = Mesh()
                turn(
                    m,
                    STONE,
                    0,
                    0,
                    [
                        (0, 0.686),
                        (0.113, 0.686),
                        (0.134, 0.633),
                        (0.188, 0.605),
                        (0.241, 0.616),
                        (0.285, 0.559),
                    ],
                    36,
                )
                turn(m, GILT if gold else LAC, 0, 0, [(0.285, r), (height, r)], 64)
                for h in (0.286, height - 0.47):
                    turn(
                        m,
                        FOIL if gold else BASE,
                        0,
                        0,
                        [(h, r + 0.023), (h + 0.065, r + 0.023)],
                        48,
                    )
                m.box(AZ, 0, 0, height - 0.36, 1.165, 1.165, 0.36)
                m.box(SEA, 0, 0, height - 0.277, 1.182, 1.182, 0.105)
                templates[t] = m.finish(name, group, T)
                ob = templates[t]
            else:
                ob = place(group, name, templates[t], T)
            ob["柱径"] = 2 * r
            if gold:
                T = pose(x, y, z, -pi / 2 if x > 0 else pi / 2)
                d = "沥粉云龙" + name[4:]
                if "dragon" not in templates:
                    templates["dragon"] = post_dragon().finish(d, group, T)
                else:
                    place(group, d, templates["dragon"], T)
    m = Mesh()
    for y in YS[1:-1]:
        # Keep top at 20.98m (< 太和殿上和玺 Z_bot=20.99m) so upper beams never penetrate upper hexi panels
        m.box(SEA, 0, y, 20.64, 53.2, 0.98, 0.34)
        m.box(SUN, 0, y, 20.654, 53.22, 1.02, 0.051)
    for x in XS[1:-1]:
        if abs(x) < 5:
            # Offset the inner trimmers around the top of the octagonal court.
            for sign in (-1, 1):
                m.box(AZ, x, sign * 8.8, 20.64, 0.86, 8.2, 0.34)
            m.box(AZ, x + (0.205 if x > 0 else -0.205), 0, 20.64, 0.6, 9.4, 0.34)
        else:
            m.box(AZ, x, 0, 20.64, 0.86, 25.8, 0.34)
    for s in (-1, 1):
        m.box(BASE, 0, s * 16, 17.03, 60.25, 1.04, 0.12)
        m.box(BASE, s * 30, 0, 17.07, 0.97, 30.96, 0.08)
    m.finish("太和殿·承顶梁架", group, pose())


def fenestration(group):
    # Doors and windows along the inner column line. The outer columns form a veranda.
    m = Mesh()
    for side in (-1, 1):
        m.box(LAC, side * X[-2], 0, F, 0.43, 2 * Y[1], 11.76)
        y = side * Y[1]
        m.box(AZ, 0, y, 15.36, 2 * X[-2], 0.37, 5.17)
        for z in (15.37, 15.76, 16.84, 19.54):
            m.box(SEA, 0, y, z, 2 * X[-2], 0.51, 0.25)
            m.box(FOIL, 0, y, z + 0.16, 2 * X[-2], 0.542, 0.034)
    m.finish("太和殿·山墙与门楣", group, pose())
    for sign, side in [(-1, "南"), (1, "北")]:
        for j, (a, b) in enumerate(pairwise(XS[1:-1])):
            door = abs(j - 4) <= 2
            span = b - a - 0.936
            n = 4 if door else 2
            w = span / n
            m = Mesh()
            if not door:
                m.box(LAC, (a + b) / 2, 0, 0, span, 0.30, 2.69)
            elif j != 4:
                m.box(BASE, (a + b) / 2, 0, 0, span, 0.23, 0.145)
            if j == 4:
                m.box(FOIL, 0, 0, 6.65, span, 0.38, 0.04)
            m.finish(f"门窗下枋·{side}{j}", group, pose(0, sign * Y[1], F))
            for k in range(n):
                m = Mesh()
                low = 0.157 if door else 2.69
                for s in (-1, 1):
                    m.box(LAC, s * (w / 2 - 0.066), 0, low, 0.124, 0.165, 6.69 - low)
                for z in (2.69, 2.89, 2.99, 6.21, 6.4, 6.50):
                    m.box(LAC, 0, 0, z, w - 0.1, 0.165, 0.19)
                    m.box(SUN, 0, 0, z + 0.061, w - 0.119, 0.18, 0.021)
                if door:
                    m.box(BASE, 0, 0, low, w - 0.13, 0.117, 2.55)
                    for z in (0.225, 0.53, 2.31):
                        m.box(LAC, 0, 0, z, w - 0.1, 0.165, 0.171)
                    for s in (-1, 1):
                        for z in (0.35, 2.39):
                            m.box(FOIL, s * (w * 0.5 - 0.135), 0, z, 0.201, 0.177, 0.09)
                    for s in (-1, 1):
                        spiral(m, 0, 0.06 * s, 1.49, 0.38, s, SUN)
                # Actual apertures. Both directions of the diamond grille are solid wood.
                left = w * 0.5 - 0.111
                for s in (-1, 1):
                    for i in range(-7, 18):
                        z = 3.13 + i * 0.304
                        l = max(-left, 3.125 - z)
                        h = min(left, 6.243 - z)
                        if h > l + 0.008:
                            line(
                                m,
                                [(s * l, s * 0.013, z + l), (s * h, s * 0.013, z + h)],
                                0.024,
                                BASE,
                            )
                x = a + 0.45 + w * (k + 0.5)
                hinged = side == "南" and j == 4 and k in (1, 2)
                if hinged:
                    sg = 1 if k == 2 else -1
                    T = pose(sg * w, sign * Y[1], F, -sg * pi / 2) @ Matrix.Translation(
                        (-sg * w / 2, 0, 0)
                    )
                else:
                    T = pose(x, sign * Y[1], F)
                m.finish(("金扉" if door else "金锁窗") + f"·{side}{j}-{k}", group, T)


def rosette(m, x, y, z, r, mat=FOIL):
    for i in range(8):
        a = i * pi / 4
        oval(
            m,
            mat,
            (x + r * 0.71 * cos(a), y, z + r * 0.71 * sin(a)),
            (r * 0.294, r * 0.29, r * 0.294),
            6,
        )
    oval(m, SUN, (x, y - 0.005, z), (0.46 * r, 0.376 * r, 0.46 * r), 8)


def dais(group):
    m = Mesh()
    for low, h, w, d, c in [
        (0, 0.13, 6.96, 6.72, BASE),
        (0.13, 0.11, 6.93, 6.66, SUN),
        (0.24, 0.2, 6.81, 6.54, GILT),
        (0.44, 0.085, 6.74, 6.5, FOIL),
        (0.525, 0.82, 6.58, 6.32, LAC),
        (1.345, 0.09, 6.76, 6.5, FOIL),
        (1.435, 0.22, 6.84, 6.55, GILT),
        (1.655, 0.14, 6.95, 6.69, SUN),
        (1.795, 0.165, 6.98, 6.74, BASE),
    ]:
        m.box(c, 0, 0, low, w, d, h)
    for s in (-1, 1):
        for i in range(-4, 5):
            m.box(GILT, 0.71 * i, 3.17 * s, 0.525, 0.064, 0.096, 0.82)
            m.box(GILT, 3.303 * s, 0.69 * i, 0.525, 0.094, 0.069, 0.82)
            if i == 0:
                for z in (0.62, 1.22):
                    m.box(FOIL, 0, s * 3.169, z, 6.56, 0.042, 0.03)
            if i != 4:
                rosette(m, 0.71 * i + 0.355, s * 3.165, 0.925, 0.206)
                oval(m, FOIL, (3.305 * s, 0.69 * i + 0.345, 0.935), (0.037, 0.125, 0.159))
        for j in range(26):
            x = (j - 12.5) * 0.256
            oval(m, FOIL, (x, s * 3.26, 0.343), (0.114, 0.06, 0.09), 7)
        for j in range(9):
            y = -3.11 + 0.77 * j
            turn(
                m,
                GILT,
                s * 3.36,
                y,
                [
                    (1.96, 0.09),
                    (2.023, 0.12),
                    (2.079, 0.076),
                    (2.65, 0.075),
                    (2.677, 0.102),
                    (2.72, 0.07),
                ],
                10,
            )
            oval(m, FOIL, (s * 3.36, y, 2.783), (0.096, 0.096, 0.118))
            if j < 8:
                m.box(BASE, s * 3.36, y + 0.385, 2.058, 0.072, 0.685, 0.36)
                m.box(SUN, s * 3.36, y + 0.385, 2.17, 0.085, 0.685, 0.045)
        m.box(SUN, s * 3.36, 0, 2.495, 0.141, 6.32, 0.109)
    m.finish("地平·须弥台", group, pose(0, 0, F))
    for n in (-1, 0, 1):
        m = Mesh()
        for j in range(7):
            z = (j + 1) * 0.28
            y = -3.37 - (6.5 - j) * 0.344
            m.box(LAC, 0, y, 0, 1.444, 0.344, z - 0.046)
            m.box(GILT, 0, y, z - 0.046, 1.46, 0.344, 0.046)
            m.box(FOIL, 0, y - 0.17, z - 0.063, 1.453, 0.017, 0.026)
            for s in (-1, 1):
                m.box(SUN, s * 0.773, y, 0, 0.093, 0.344, z + 0.099)
                oval(m, FOIL, (s * 0.773, y, z + 0.098), (0.057, 0.136, 0.058))
        m.finish("地平·七级" + str(n), group, pose(2.07 * n, 0, F))


def chair(group):
    T = pose(0, SEAT, DECK)
    m = Mesh()
    for z, h, w, d, mat in [
        (0, 0.052, 1.55, 1.015, BASE),
        (0.052, 0.064, 1.572, 1.029, FOIL),
        (0.116, 0.073, 1.51, 0.976, GILT),
        (0.189, 0.152, 1.405, 0.904, AZ),
        (0.341, 0.071, 1.502, 0.965, GILT),
        (0.412, 0.078, 1.585, 1.039, SUN),
    ]:
        m.box(mat, 0, 0, z, w, d, h)
    for s in (-1, 1):
        for i in range(-7, 8):
            x = i * 0.096
            rosette(m, x, s * 0.453, 0.265, 0.059)
            for z in (0.149, 0.384):
                oval(m, FOIL, (x, s * 0.492, z), (0.046, 0.023, 0.033), 7)
        for i in range(10):
            oval(m, FOIL, (s * 0.708, (i - 4.5) * 0.09, 0.265), (0.023, 0.041, 0.061), 8)
    m.box(SILK, 0, -0.05, 0.49, 1.292, 0.805, 0.082)
    m.box(GILT, 0, 0.436, 0.49, 1.094, 0.109, 0.997)
    for s in (-1, 1):
        for x in (0.5 * s,):
            m.box(FOIL, x, 0.436, 0.53, 0.05, 0.153, 0.97)
        for z in (0.62, 0.766, 1.412):
            m.box(FOIL, 0, 0.436 + s * 0.069, z, 1.023, 0.017, 0.031)
        for k in range(4):
            y = -0.416 + k * 0.258
            h = 0.888 + 0.11 * k
            turn(
                m,
                SUN,
                s * 0.692,
                y,
                [(0.49, 0.064), (0.576, 0.069), (0.627, 0.042), (h, 0.055)],
                12,
            )
            oval(m, FOIL, (s * 0.692, y, h), (0.084, 0.081, 0.087))
        for j in range(3):
            pts = [
                (
                    s * (0.691 + 0.027 * cos(i * 0.72)),
                    -0.432 + i * 0.037,
                    0.761 + j * 0.069 + i * 0.016 + 0.019 * cos(i * 0.52),
                )
                for i in range(23)
            ]
            line(m, pts, 0.034, SUN if j == 1 else FOIL)
            mask(m, s * 0.691, -0.456, 0.754 + j * 0.084, 0.042)
        for i in range(3):
            # Three ascending scrolls on each shoulder, terminating at the crest.
            pts = [
                (
                    s * (0.679 - 0.017 * k),
                    0.427 + 0.019 * sin(k * 0.9),
                    1.073 + 0.081 * i + 0.378 * sin(k * pi / 48),
                )
                for k in range(25)
            ]
            line(m, pts, 0.041, FOIL)
            mask(m, *pts[-1], 0.054)
    for i in range(-5, 6):
        spiral(m, i * 0.084, 0.38, 0.692, 0.042, 1)
    mask(m, 0, 0.383, 1.57, 0.095)
    m.box(FOIL, 0, 0.433, 1.473, 0.36, 0.11, 0.047)
    m.finish("御座·髹金大椅", group, T)
    dragon = relief().finish(
        "御座·正龙",
        group,
        T @ Matrix.Translation((0, 0.375, 0.757)) @ Matrix.Diagonal((1.09, 0.81, 0.331, 1)),
    )
    place(
        group,
        "御座·背龙",
        dragon,
        T
        @ Matrix.Translation((0, 0.494, 0.575))
        @ Matrix.Rotation(pi, 4, "Z")
        @ Matrix.Diagonal((1.12, 0.77, 0.422, 1)),
    )
    m = Mesh()
    for i in (-1, 1):
        for j in (-1, 1):
            turn(
                m,
                SUN,
                i * 0.45,
                j * 0.188,
                [(0, 0.055), (0.044, 0.06), (0.106, 0.037), (0.212, 0.064)],
                10,
            )
    m.box(GILT, 0, 0, 0.21, 1.066, 0.53, 0.056)
    m.box(SILK, 0, 0, 0.266, 1.023, 0.49, 0.034)
    m.finish("御座·承足", group, pose(0, SEAT - 0.867, DECK))


def screen(group):
    mesh = None
    for j in range(-3, 4):
        a = -j * 0.18
        x = 0.868 * sum(cos((i + 0.5) * 0.18) for i in range(abs(j)))
        y = 2.31 - 0.868 * sum(sin((i + 0.5) * 0.18) for i in range(abs(j)))
        h = 3.81 - 0.208 * abs(j)
        T = pose(x if j >= 0 else -x, y, DECK, a)
        m = Mesh()
        for side in (-1, 1):
            m.box(BASE, side * 0.314, 0, 0, 0.134, 0.475, 0.086)
            m.box(SUN, side * 0.314, 0, 0.086, 0.096, 0.193, 0.375)
            m.box(FOIL, side * 0.383, 0, 0.344, 0.077, 0.175, h - 0.36)
            for z in (0.391, 0.882, h - 0.232):
                m.box(FOIL, 0, side * 0.077, z, 0.744, 0.032, 0.061)
            for z in (0.522, 0.763, h - 0.331):
                m.box(SUN, 0, side * 0.079, z, 0.706, 0.014, 0.023)
        m.box(GILT, 0, 0, 0.391, 0.743, 0.135, h - 0.534)
        m.box(BASE, 0, 0, 0.455, 0.693, 0.145, 0.414)
        for k in range(-2, 3):
            spiral(m, k * 0.129, -0.074, 0.649, 0.059, 1 if k % 2 else -1)
            spiral(m, k * 0.129, 0.074, 0.649, 0.059, -1)
        for i in range(9):
            for s in (-1, 1):
                oval(
                    m,
                    FOIL,
                    (s * 0.351, -0.092, 1.052 + i * (h - 1.48) / 8),
                    (0.024, 0.027, 0.024),
                    7,
                )
        m.box(SUN, 0, 0, h - 0.167, 0.852, 0.18, 0.134)
        for s in (-1, 1):
            spiral(m, s * 0.216, 0, h - 0.035, 0.111, s)
            line(
                m,
                [
                    (s * 0.414, 0, h - 0.104),
                    (s * 0.246, 0, h + 0.078),
                    (s * 0.147, 0, h + 0.063),
                    (0, 0, h + 0.239),
                ],
                0.036,
            )
        mask(m, 0, -0.014, h + 0.05, 0.098)
        m.finish(f"围屏·第{j + 4}扇", group, T)
        for s in (-1, 1):
            A = (
                T
                @ Matrix.Translation((0, s * 0.067, 0.932))
                @ Matrix.Rotation(pi if s > 0 else 0, 4, "Z")
                @ Matrix.Diagonal((0.974, 0.57, (h - 1.28) / 2.011, 1))
            )
            name = f"围屏云龙·{j + 4}" + ("背" if s > 0 else "正")
            if mesh is None:
                mesh = relief().finish(name, group, A)
            else:
                place(group, name, mesh, A)


def ornaments(group):
    # Reversible pairs. Z origin is the bottom face of the individual pedestal.
    for kind, x, y, z, h in [
        ("宝象", 3.62, -4.32, F, 0.38),
        ("甪端", 2.666, -1.91, DECK, 0.341),
        ("仙鹤", 1.7, -1.49, DECK, 0.52),
        ("香亭", 2.72, 0.277, DECK, 0.33),
    ]:
        m = Mesh()
        r = 0.493 if kind == "宝象" else 0.306
        turn(
            m,
            BASE,
            0,
            0,
            [(0, r), (0.046, r), (0.067, r * 0.89), (h * 0.8, r * 0.865), (h - 0.05, r), (h, r)],
            8,
        )
        turn(m, SUN, 0, 0, [(h - 0.076, r * 1.018), (h - 0.036, r * 1.018)], 8)
        if kind in ("宝象", "甪端"):
            f = 1 if kind == "宝象" else 0.617
            c = BRASS if f == 1 else GILT

            def mass(x, y, z, w, d, b, mat=c, f=f, m=m, h=h):
                oval(m, mat, (x * f, y * f, h + z * f), (w * f, d * f, b * f), 12)

            def path(seq, rr, mat=c, f=f, m=m, h=h):
                line(m, [(x * f, y * f, h + z * f) for x, y, z in seq], [v * f for v in rr], mat)

            for a in (-1, 1):
                for b in (-1, 1):
                    path(
                        [
                            (a * 0.218, b * 0.253, 0.092),
                            (a * 0.196, b * 0.239, 0.359),
                            (a * 0.21, b * 0.238, 0.643),
                        ],
                        [0.106, 0.104, 0.129],
                    )
                    mass(a * 0.218, b * 0.253, 0.088, 0.117, 0.126, 0.095)
            mass(0, 0, 0.607, 0.345, 0.537, 0.395)
            mass(0, -0.495, 0.785, 0.31, 0.312, 0.336)
            for a in (-1, 1):
                mass(a * 0.289, -0.412, 0.805, 0.118, 0.195, 0.232)
                mass(a * 0.21, -0.697, 0.865, 0.04, 0.039, 0.035, INK)
                path(
                    [
                        (a * 0.165, -0.646, 0.662),
                        (a * 0.173, -0.85, 0.538),
                        (a * 0.127, -1.021, 0.589),
                    ],
                    [0.061, 0.041, 0.006],
                    FOIL,
                )
            if f == 1:
                path(
                    [
                        (0, -0.671, 0.746),
                        (0, -0.834, 0.613),
                        (0, -0.854, 0.274),
                        (0, -1.056, 0.191),
                        (0, -1.198, 0.344),
                    ],
                    [0.146, 0.117, 0.096, 0.076, 0.053],
                )
                m.box(SEA, 0, 0, h + 0.62, 0.738, 0.551, 0.341)
                for s in (-1, 1):
                    for j in range(8):
                        mass(s * 0.366, (j - 3.5) * 0.068, 0.448, 0.017, 0.024, 0.076, FOIL)
                turn(
                    m,
                    SUN,
                    0,
                    0,
                    [
                        (h + 0.948, 0.243),
                        (h + 1.06, 0.194),
                        (h + 1.17, 0.137),
                        (h + 1.37, 0.241),
                        (h + 1.49, 0.202),
                        (h + 1.6, 0.091),
                        (h + 1.74, 0.143),
                    ],
                    24,
                )
            else:
                mass(0, -0.717, 0.732, 0.226, 0.197, 0.135)
                path(
                    [(0, -0.435, 1), (0, -0.401, 1.286), (0, -0.246, 1.549)],
                    [0.103, 0.067, 0.008],
                    FOIL,
                )
                for j in range(8):
                    a = pi * j / 4
                    mass(0.31 * cos(a), -0.46, 0.838 + 0.31 * sin(a), 0.109, 0.138, 0.126, FOIL)
        elif kind == "仙鹤":
            for s in (-1, 1):
                line(
                    m,
                    [
                        (s * 0.082, 0, h),
                        (s * 0.08, 0.01, h + 0.359),
                        (s * 0.104, -0.056, h + 0.674),
                    ],
                    0.024,
                    BRASS,
                )
                oval(m, FOIL, (s * 0.082, -0.061, h + 0.02), (0.047, 0.108, 0.026))
                oval(m, FOIL, (s * 0.08, 0.01, h + 0.359), (0.031, 0.04, 0.049))
                oval(m, BRASS, (s * 0.126, 0.107, h + 0.727), (0.069, 0.239, 0.122))
            oval(m, SUN, (0, 0, h + 0.74), (0.16, 0.268, 0.179))
            line(
                m,
                [
                    (0, -0.164, h + 0.778),
                    (0, -0.291, h + 0.962),
                    (0, -0.201, h + 1.141),
                    (0, -0.205, h + 1.336),
                ],
                [0.095, 0.055, 0.047, 0.05],
                SUN,
            )
            oval(m, SUN, (0, -0.227, h + 1.363), (0.069, 0.094, 0.078))
            oval(m, LAC, (0, -0.213, h + 1.411), (0.054, 0.06, 0.041))
            line(m, [(0, -0.289, h + 1.378), (0, -0.556, h + 1.555)], [0.04, 0.005], BRASS)
        else:
            for j in range(6):
                a = j * pi / 3
                turn(m, GILT, 0.21 * cos(a), 0.21 * sin(a), [(h, 0.023), (h + 1.168, 0.023)], 8)
            turn(
                m,
                BRASS,
                0,
                0,
                [(h, 0.202), (h + 0.17, 0.149), (h + 0.361, 0.217), (h + 0.48, 0.139)],
                16,
            )
            for i in range(2):
                z0 = h + 0.93 + i * 0.253
                turn(
                    m,
                    FOIL,
                    0,
                    0,
                    [
                        (z0, 0.397 - i * 0.063),
                        (z0 + 0.041, 0.386 - i * 0.063),
                        (z0 + 0.095, 0.233),
                        (z0 + 0.27, 0.094),
                    ],
                    6,
                )
            oval(m, SUN, (0, 0, h + 1.538), (0.069, 0.069, 0.138))
        template = m.finish(kind + "·东", group, pose(x, y, z, -0.165))
        place(group, kind + "·西", template, pose(-x, y, z, 0.165))


def ceiling(group):
    # Square bays, a true central aperture, octagon, polygonal drum, and carved dome.
    m = Mesh()
    C = 20.35
    for s in (-1, 1):
        m.box(AZ, s * 15.155, 0, C, 22.31, 25.48, 0.29)
        m.box(AZ, 0, s * 8.37, C, 8, 8.74, 0.29)
        for j in range(4):
            m.box(SEA if j % 2 else GILT, s * 4.069, 0, C - 0.174 - j * 0.118, 0.313, 8.34, 0.133)
            m.box(
                SEA if j % 2 else GILT, 0, s * 4.069, C - 0.174 - j * 0.118, 8.001, 0.313, 0.133
            )

    # Square-to-octagon and overhead drum are closed shells, open only below.
    def ring(n, r, z, square=False):
        def point(a):
            k = r / max(abs(cos(a)), abs(sin(a))) if square else r
            return (k * cos(a), k * sin(a), z)

        return [point(j * 2 * pi / n) for j in range(n)]

    m.loft(
        AZ,
        [
            ring(16, 4, C, True),
            ring(16, 3.64, C + 0.56),
            ring(16, 3.64, C + 0.68),
            ring(16, 4, C + 0.173, True),
        ],
        True,
    )
    m.loft(
        SEA,
        [
            ring(8, 3.943, C + 0.43),
            ring(8, 3.791, C + 0.837),
            ring(8, 3.18, C + 1.283),
            ring(8, 3.185, C + 1.433),
            ring(8, 4.04, C + 0.625),
        ],
        True,
    )
    m.loft(
        AZ,
        [
            ring(48, 3.19, C + 1.076),
            ring(48, 2.58, C + 1.696),
            ring(48, 2.27, C + 1.857),
            ring(48, 2.27, C + 1.919),
            ring(48, 3.19, C + 1.274),
        ],
        True,
    )
    # Two backing rings cover the mitres of the faceted returns.
    for r1, r2, z in [(3.53, 4.07, 21.11), (2.79, 3.315, 21.826)]:
        m.loft(
            AZ,
            [ring(48, r1, z), ring(48, r2, z), ring(48, r2, z + 0.054), ring(48, r1, z + 0.054)],
            True,
        )
    turn(m, AZ, 0, 0, [(22.174, 2.355), (22.36, 2.355)], 64)
    for n, r, z in [
        (8, 3.919, 20.805),
        (8, 3.778, 21.156),
        (8, 3.246, 21.534),
        (48, 2.618, 22.009),
        (48, 2.326, 22.146),
    ]:
        m.loft(
            FOIL,
            [
                ring(n, r - 0.09, z),
                ring(n, r, z - 0.071),
                ring(n, r + 0.076, z),
                ring(n, r, z + 0.079),
            ],
            True,
        )
    for j in range(48):
        a = j * pi / 24
        b = len(m.points)
        m.box(GILT, 3.566, 0, 20.786, 0.42, 0.135, 0.198)
        m.box(FOIL, 3.463, 0, 20.934, 0.242, 0.279, 0.139)
        m.box(LAC, 3.309, 0, 21.053, 0.375, 0.13, 0.176)
        m.box(SUN, 3.21, 0, 21.179, 0.25, 0.294, 0.133)
        line(m, [(3.179, 0, 21.452), (2.89, 0, 21.64), (2.531, 0, 22.028)], 0.038)
        oval(m, FOIL, (2.37, 0, 22.093), (0.086, 0.074, 0.103), 8)
        for i in range(b, len(m.points)):
            x, y, z = m.points[i]
            m.points[i] = (x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z)
    m.finish("藻井·方井八角圆顶", group, pose())
    ceiling_dragon().finish(
        "藻井·俯首蟠龙", group, pose(0, 0, 22.183) @ Matrix.Rotation(pi / 2, 4, "X")
    )
    m = Mesh()
    turn(m, SUN, 0, 0, [(20.775, 0.041), (21.563, 0.041)], 16)
    for i in range(7):
        oval(m, FOIL, (0, 0, 20.856 + i * 0.073), (0.068, 0.068, 0.066))
    oval(m, PEARL, (0, 0, 20.54), (0.301, 0.301, 0.301), 32)
    m.finish("藻井·悬珠", group, pose())
    # Use linked rosettes. Panel faces stop at the opening, no hidden ceiling across it.
    tile = Mesh()
    tile.box(AZ, 0, 0, -0.048, 1.99, 1.99, 0.048)
    for s in (-1, 1):
        tile.box(SEA, 0.933 * s, 0, -0.124, 0.134, 2, 0.076)
        tile.box(SEA, 0, 0.933 * s, -0.124, 1.732, 0.134, 0.076)
        tile.box(FOIL, 0.882 * s, 0, -0.133, 0.037, 1.79, 0.023)
        tile.box(FOIL, 0, 0.882 * s, -0.133, 1.79, 0.037, 0.023)
    for i in range(12):
        a = i * pi / 6
        line(
            tile,
            [
                (r * cos(a + delta), r * sin(a + delta), -0.052)
                for r, delta in [
                    (0.19, 0),
                    (0.486, 0.178),
                    (0.703, 0),
                    (0.486, -0.178),
                    (0.19, 0),
                ]
            ],
            0.019,
        )
    turn(tile, SUN, 0, 0, [(-0.153, 0.061), (-0.071, 0.219), (-0.041, 0.214)], 18)
    first = None
    for i in range(-13, 13):
        for j in range(-6, 6):
            x, y = i * 2 + 1, j * 2 + 1
            if max(abs(x), abs(y)) < 4:
                continue
            name = f"天花团花·{i + 14}-{j + 7}"
            if first is None:
                first = tile.finish(name, group, pose(x, y, C))
            else:
                place(group, name, first, pose(x, y, C))


def apply(master, group):
    palette()
    strip()
    a = group(master, "50_太和殿柱网与门窗")
    floor(a)
    posts(a)
    fenestration(a)
    b = group(master, "51_御座与地平")
    dais(b)
    chair(b)
    screen(group(master, "52_七扇围屏"))
    ornaments(group(master, "53_殿内礼器"))
    ceiling(group(master, "54_天花与藻井"))
    for tag, power in [("Throne", 1260), ("Caisson", 1720), ("FillL", 680), ("FillR", 680)]:
        light = bpy.data.objects["V10_Light_THD_" + tag]
        light.data.energy = power
        if tag == "Caisson":
            light.location.z = 17.81
