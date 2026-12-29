"""Modular court architecture. Origins on finished paving, front toward local -Y."""

import bpy
from ceramics import row
from dragonwork import spiral
from geometry import Mesh, edit
from halls import bays, column
from joinery import copy, part, pose
from roofs import (
    BLUE,
    BRICK,
    CAP,
    DARK,
    GLASS,
    GOLD,
    GREEN,
    RED,
    RIDGE,
    STONE,
    WALL,
    brackets,
    saddle,
    skirt,
    xieshan,
)
from woodwork import board


def clear_area(test):
    for ob in list(bpy.context.scene.objects):
        if ob.type != "MESH":
            continue
        if ob.name.startswith("InnerCourt_") and len(ob.data.vertices):
            edit(ob.name, lambda p: test(p.x, p.y))
        if ob.name.startswith(("V4_T_", "V4_SH_", "V6_FL_")) and test(*ob.location.xy):
            bpy.data.objects.remove(ob, do_unlink=True)


def fence(m, x, y, length, h=3.54, across=True):
    for mat, z, depth, height in [
        (WALL, 0, 0.565, h),
        (BRICK, 0, 0.622, 0.467),
        (DARK, h, 0.721, 0.089),
        (CAP, h + 0.089, 0.893, 0.151),
        (RIDGE, h + 0.24, 0.213, 0.104),
    ]:
        m.box(mat, x, y, z, *((length, depth) if across else (depth, length)), height)


def flight(m, w, d, base, n, sign=-1):
    for j in range(1, n):
        m.box(STONE, 0, sign * (d + (j - 0.5) * 0.37), 0, w, 0.37, base * (1 - j / n))
    for s in [-1, 1]:
        m.loft(
            STONE,
            [
                [
                    (s * (w / 2 + a), sign * (d + b), z)
                    for a, z in [(0, 0), (0.215, 0), (0.215, h), (0, h)]
                ]
                for b, h in [(0, base + 0.06), ((n - 1) * 0.37, 0.139)]
            ],
        )


def window(m, x, y, w, z, h):
    m.box(BRICK, x, y, z, w, 0.212, h * 0.31)
    m.box(GLASS, x, y, z + h * 0.31, w, 0.046, h * 0.69)
    for i in range(17):
        m.box(
            RED, x + (i - 8) * w / 16, y, z + h * 0.31, 0.039 if i % 4 else 0.092, 0.138, h * 0.69
        )
    for i in range(7):
        m.box(RED, x, y, z + h * (0.306 + 0.108 * i), w, 0.144, 0.069)
    m.box(GOLD, x, y, z + h * 0.305, w, 0.15, 0.029)


def hip(m, a, b, z, rise, beasts=0):
    tip = max(0.27, a - b)
    skirt(m, a, b, tip, 0.147, z, rise, 0.61)
    m.box(RIDGE, 0, 0, z + rise - 0.076, tip * 2 + 0.31, 0.363, 0.426)
    for s in [-1, 1]:
        for j in range(4):
            m.box(
                CAP,
                s * (tip + 0.08 * j),
                0,
                z + rise + 0.258 + j * 0.168,
                0.53 - 0.071 * j,
                0.395 - 0.028 * j,
                0.17,
            )
        if beasts:
            for t in [-1, 1]:
                row(m, s, t, a, b, tip, 0.147, z, rise, 0.61, beasts)


class Kit:
    def __init__(self):
        self.cache = {}

    def hall(
        self, g, name, T, w, d, n=5, style="歇山", base=0.72, h=6.27, through=False, beasts=0
    ):
        key = (w, d, n, style, base, h, through, beasts)
        if key in self.cache:
            return copy(g, self.cache[key], name, T)
        m = Mesh()
        a, b = w / 2, d / 2
        radius = min(0.269, w / n * 0.056)
        m.box(STONE, 0, 0, 0, w + 1.18, d + 1.18, base - 0.092)
        m.box(STONE, 0, 0, base - 0.092, w + 1.27, d + 1.27, 0.092)
        m.box("内殿·金砖", 0, 0, base, w - 0.68, d - 1.31, 0.032)
        nstep = max(2, round(base / 0.18))
        xs = bays(n, w)
        for x in xs:
            for t in [-1, 1]:
                column(m, x, t * b, base, h - 0.83, radius)
        for t in [-1, 1]:
            m.box(WALL, t * (a - 0.251), 0, base, 0.299, d - 1.21, h - base - 0.616)
            if t > 0 and not through:
                m.box(WALL, 0, b - 0.69, base, w - 0.404, 0.266, h - base - 0.616)
                continue
            flight(m, min(w / n - 0.66, 3.65), b + 0.635, base, nstep, t)
            y = t * (b - 0.75)
            high = h - base - 1.28
            m.box(BLUE, 0, y, h - 1.28, w - 0.35, 0.27, 0.707)
            for j, x in enumerate(xs[:-1]):
                centre = x + w / n / 2
                if j != n // 2:
                    window(m, centre, y, w / n, base, high)
                else:
                    gap = min(w / n - 1, 2.59)
                    m.box(DARK, 0, y, base, w / n, 0.227, 0.109)
                    for s in [-1, 1]:
                        width = (w / n - gap) * 0.5
                        m.box(RED, s * (gap + width) / 2, y, base, width, 0.154, high)
                        m.box(
                            GOLD, s * (gap + 0.124) / 2, y, base + 0.18, 0.021, 0.166, high - 0.34
                        )
                        m.box(
                            RED,
                            s * (gap - 0.049) / 2,
                            y - t * 0.412,
                            base + 0.131,
                            0.096,
                            0.925,
                            high - 0.14,
                        )
        m.box(DARK, 0, 0, h - 0.637, w + 0.349, d + 0.381, 0.465)
        brackets(m, a, b, h, 1.036, 1.86, 2)
        if style == "庑殿":
            hip(m, a + 1.46, b + 1.46, h, d * 0.442, beasts)
        elif style == "歇山":
            A, D = a + 1.43, b + 1.43
            run = min(3.02, b * 0.735)
            rise = d * 0.451
            xieshan(m, A, D, h, rise, run)
            if beasts:
                for s in [-1, 1]:
                    for t in [-1, 1]:
                        row(
                            m,
                            s,
                            t,
                            A,
                            D,
                            A - run,
                            D - run,
                            h,
                            rise * run / D * 0.76,
                            min(0.82, run * 0.135),
                            beasts,
                        )
        else:
            saddle(m, a + 0.37, b + 1, h, d * 0.335, rolled=style == "卷棚")
            for s in [-1, 1]:
                m.box(WALL, s * a, 0, base, 0.324, d + 0.41, h - base - 0.225)
        o = part(m, g, name, T, "殿宇", [(s * a, t * b) for s in [-1, 1] for t in [-1, 1]])
        o["屋顶"] = style
        o["面阔间数"] = n
        o["柱轴宽"] = w
        o["柱轴深"] = d
        o["台高"] = base
        o["檐高"] = h
        o["踏步"] = nstep
        self.cache[key] = o
        return o


def gate(g, name, T, wide=3.62):
    m = Mesh()
    for s in [-1, 1]:
        x = s * (wide / 2 + 0.568)
        m.box(WALL, x, 0, 0, 1.136, 1.237, 4.18)
        m.box(STONE, x, 0, 0, 1.179, 1.294, 0.48)
        for t in [-1, 1]:
            m.box(RED, s * (wide / 2 + 0.128), t * 0.621, 0.38, 0.227, 0.132, 3.694)
            m.box(GREEN, x, t * 0.638, 0.725, 0.599, 0.11, 2.822)
            for i in [-1, 1]:
                m.box(GOLD, x + i * 0.243, t * 0.699, 0.825, 0.025, 0.018, 2.626)
    m.box(RED, 0, 0, 3.695, wide, 0.542, 0.527)
    m.box(DARK, 0, 0, 0, wide, 0.377, 0.113)
    m.box(BLUE, 0, 0, 4.155, wide + 2.49, 1.49, 0.435)
    m.box(GOLD, 0, 0, 4.32, wide + 2.534, 1.538, 0.043)
    hip(m, wide / 2 + 1.65, 1.395, 4.899, 1.235)
    part(m, g, name + "门洞", T, "门洞", [(s * (wide / 2 + 0.568), 0) for s in [-1, 1]])
    board(g, name + "门扇", T @ pose(0, 0, 0.13), wide - 0.242, 3.54, True)


def screen(g, name, T, kind):
    m = Mesh()
    body = STONE if kind == "石" else DARK
    for s in [-1, 1]:
        m.box(STONE, s * 2.112, 0, 0, 0.49, 1.095, 0.224)
        m.box(body, s * 2.112, 0, 0.224, 0.268, 0.283, 2.953)
    m.box(body, 0, 0, 0.195, 4.396, 0.27, 0.206)
    m.box(body, 0, 0, 2.986, 4.714, 0.345, 0.182)
    m.box(body, 0, 0, 3.166, 4.856, 0.431, 0.096)
    n = 4 if kind == "屏门" else 1
    if n == 4:
        for offset in (-0.9925, 0, 0.9925):
            m.box(DARK, offset, 0.089, 0.398, 0.066, 0.041, 2.59)
    for j in range(n):
        x = 3.97 * ((j + 0.5) / n - 0.5)
        m.box(STONE if kind == "石" else RED, x, 0, 0.396, 3.97 / n - 0.012, 0.17, 2.59)
        for s in [-1, 1]:
            pigment = BRICK if kind == "石" else GOLD
            m.box(pigment, x + s * (1.985 / n - 0.093), 0, 0.535, 0.031, 0.193, 2.258)
            m.box(pigment, x, 0, 1.667 + s * 1.13, 3.97 / n - 0.16, 0.194, 0.029)
            spiral(m, x, s * 0.091, 1.689, 0.266, s, pigment)
    part(m, g, name + "影壁", T, kind, [(2.112, 0), (-2.112, 0)])
