"""Shared joinery for audience halls. All heights measured from a finished floor."""

from math import cos, pi, sin

import bpy
from ceramics import stroke
from dragonwork import AZ, FOIL, GILT, LAC, SEA, SUN, relief, spiral
from geometry import Mesh
from joinery import SILK, ZITAN, copy, part, pose, seat
from mathutils import Matrix, Vector
from roofs import turn


def tablet(g, label, x, y, z, w, h, body, upright=False):
    m = Mesh()
    m.box(GILT, 0, 0, -h / 2, w, 0.125, h)
    m.box(AZ, 0, -0.07, -h / 2 + 0.045, w - 0.09, 0.026, h - 0.09)
    for s in [-1, 1]:
        m.box(FOIL, 0, -0.086, s * (h / 2 - 0.07) - 0.009, w - 0.123, 0.014, 0.018)
        m.box(FOIL, s * (w / 2 - 0.07), -0.086, -h / 2 + 0.07, 0.018, 0.014, h - 0.14)
        if not upright:
            spiral(m, s * (w / 2 - 0.236), -0.088, 0, 0.119, s)
    part(m, g, label, pose(x, y, z), "匾联")
    # Reuse the packaged font for temporary outlines. Store the inscription on the mesh.
    curve = bpy.data.curves.new(label, "FONT")
    curve.font = bpy.data.objects["Plaque_中和殿_0_-15"].data.font
    curve.body = "\n".join(body) if upright else body[::-1]
    curve.resolution_u = 3
    curve.extrude = 0.009
    curve.space_line = 1.11
    temp = bpy.data.objects.new(label + "字稿", curve)
    g.objects.link(temp)
    graph = bpy.context.evaluated_depsgraph_get()
    data = bpy.data.meshes.new_from_object(temp.evaluated_get(graph))
    bpy.data.objects.remove(temp, do_unlink=True)
    bpy.data.curves.remove(curve)
    data.name = label + "题字"
    data.materials.append(bpy.data.materials[FOIL])
    lo, hi = [Vector([fn(a) for a in zip(*(v.co for v in data.vertices))]) for fn in (min, max)]
    k = min((w - (0.19 if upright else 0.95)) / (hi.x - lo.x), (h - 0.21) / (hi.y - lo.y))
    data.transform(
        Matrix.Rotation(pi / 2, 4, "X")
        @ Matrix.Diagonal((k, k, 0.7, 1))
        @ Matrix.Translation(-(hi + lo) / 2)
    )
    o = bpy.data.objects.new(data.name, data)
    g.objects.link(o)
    o.location = (x, y - 0.089, z)
    o["题文"] = body


def panel():
    """Normalized ceiling pattern. Flat, four-sided strokes for distant gilt work."""
    m = Mesh()
    m.box(AZ, 0, 0, 0, 0.998, 0.998, 0.048)
    m.box(SEA, 0, 0, -0.008, 0.874, 0.874, 0.012)
    turn(m, AZ, 0, 0, [(-0.013, 0.386), (-0.008, 0.386)], 32)

    def draw(path, r=0.009):
        stroke(m, FOIL, [(x, y, -0.015) for x, y in path], [r] * len(path), 4)

    draw([(0.36 * cos(i * pi / 16), 0.36 * sin(i * pi / 16)) for i in range(33)])
    draw(
        [
            ((0.225 + 0.049 * sin(t * 4)) * cos(t), (0.225 + 0.049 * sin(t * 4)) * sin(t) - 0.036)
            for t in [i * 0.18 for i in range(34)]
        ],
        0.021,
    )
    for s in (-1, 1):
        for t in (-1, 1):
            m.box(GILT, 0.438 * s, 0, -0.022, 0.018, 0.887, 0.018) if t > 0 else m.box(
                GILT, 0, 0.438 * s, -0.022, 0.887, 0.018, 0.018
            )
            draw(
                [
                    (0.3 * s, 0.39 * t),
                    (0.39 * s, 0.39 * t),
                    (0.39 * s, 0.3 * t),
                    (0.345 * s, 0.345 * t),
                    (0.37 * s, 0.35 * t),
                ]
            )
            draw(
                [
                    (0.15 * s, 0.12 * t),
                    (0.22 * s, 0.12 * t),
                    (0.27 * s, 0.17 * t),
                    (0.3 * s, 0.14 * t),
                ]
            )
        draw(
            [(0, 0.03), (0.07 * s, 0.02), (0.106 * s, 0.13), (0.052 * s, 0.19), (0, 0.15)], 0.013
        )
        draw([(0.052 * s, 0.16), (0.12 * s, 0.22), (0.095 * s, 0.28)])
        draw([(0.05 * s, 0.05), (0.15 * s, 0.065), (0.18 * s, 0.015)])
        turn(m, FOIL, 0.045 * s, 0.11, [(-0.031, 0.021), (-0.014, 0.021)], 8)
    return m


def ceiling(g, name, y, z, w, d, n, k):
    first = None
    for i in range(n):
        for j in range(k):
            T = pose(
                (i - (n - 1) / 2) * w / n, y + (j - (k - 1) / 2) * d / k, z
            ) @ Matrix.Diagonal((w / n, d / k, 1, 1))
            key = name + f"·天花{i + 1:02}-{j + 1:02}"
            if first is None:
                first = part(panel(), g, key, T, "天花")
            else:
                copy(g, first, key, T)
    m = Mesh()
    m.box(LAC, 0, 0, z + 0.048, w, d, 0.14)
    for i in range(n + 1):
        m.box(AZ, w * (i / n - 0.5), 0, z - 0.074, 0.077, d, 0.12)
        m.box(GILT, w * (i / n - 0.5), 0, z - 0.08, 0.022, d, 0.009)
    for j in range(k + 1):
        m.box(SEA, 0, d * (j / k - 0.5), z - 0.073, w, 0.077, 0.12)
        m.box(GILT, 0, d * (j / k - 0.5), z - 0.079, w, 0.022, 0.009)
    m.finish(name + "·井口支条", g, pose(0, y, 0))


def beam(g, label, T, length):
    m = Mesh()
    m.box(SEA, 0, 0, -0.56, length, 0.37, 0.56)
    for s in [-1, 1]:
        for z in [-0.526, -0.117]:
            m.box(FOIL, 0, s * 0.19, z, length, 0.03, 0.026)
        m.box(AZ, 0, s * 0.192, -0.463, length * 0.61, 0.032, 0.324)
        for t in [-1, 1]:
            for a in [0.311, 0.455, 0.47]:
                m.box(GILT, t * a * length, s * 0.201, -0.48, 0.04, 0.035, 0.37)
            for a in [0.35, 0.4]:
                spiral(m, t * a * length, s * 0.209, -0.304, 0.127, t)
        for i in [-2, -1, 0, 1, 2]:
            spiral(m, i * length * 0.109, s * 0.21, -0.31, 0.117, (-1) ** i)
    part(m, g, label, T, "梁枋")


def throne(g, name, y, z, count, spacing, py, top, inscription, couplets=None):
    w = count * spacing + 0.55
    floor = 0.36
    m = Mesh()
    for h, a, mat, b in [
        (0, 0.105, ZITAN, 0),
        (0.105, 0.033, FOIL, 0.05),
        (0.138, 0.121, GILT, 0.115),
        (0.259, 0.053, FOIL, 0.066),
        (0.312, 0.048, SUN, 0),
    ]:
        m.box(mat, 0, 0, h, w - b, 3.31 - b, a)
    for i in range(-int(w), int(w) + 1):
        m.box(ZITAN, i * 0.452, -1.598, 0.146, 0.365, 0.021, 0.102)
        spiral(m, i * 0.452, -1.61, 0.195, 0.045, 1)
    m.box(GILT, 0, -1.86, 0, w * 0.69, 0.41, 0.165)
    m.box(FOIL, 0, -1.86, 0.165, w * 0.69, 0.41, 0.015)
    part(
        m,
        g,
        name + "·地平",
        pose(0, y, z),
        "地平",
        [(s * (w / 2 - 0.1), t * 1.51) for s in [-1, 1] for t in [-1, 1]] + [(0, -1.84)],
    )
    T = pose(0, y, z + floor)
    seat(g, name + "·御座", T)
    m = Mesh()
    for s in [-1, 1]:
        m.box(ZITAN, s * 0.535, 0, 0, 0.116, 0.43, 0.173)
        m.box(FOIL, s * 0.535, 0, 0.052, 0.125, 0.44, 0.029)
    m.box(GILT, 0, 0, 0.17, 1.342, 0.493, 0.062)
    m.box(SILK, 0, 0, 0.232, 1.235, 0.403, 0.04)
    part(m, g, name + "·承足", pose(0, y - 0.903, z + floor), "承足", [(-0.535, 0), (0.535, 0)])
    dragon = None
    for i in range(-count // 2 + 1, count // 2 + 1):
        h = 3.15 - 0.134 * abs(i)
        m = Mesh()
        m.box(ZITAN, 0, 0, 0, spacing - 0.008, 0.18, h)
        for s in [-1, 1]:
            m.box(GILT, 0, s * 0.094, 0.217, spacing - 0.105, 0.018, h - 0.462)
            m.box(SUN, 0, s * 0.106, 0.44, spacing - 0.215, 0.014, h - 0.837)
            m.box(FOIL, s * (spacing / 2 - 0.056), 0, 0.052, 0.058, 0.233, h - 0.02)
            for a in [0.13, 0.34, h - 0.32, h - 0.105]:
                m.box(FOIL, 0, s * 0.104, a, spacing - 0.032, 0.035, 0.048)
            for j in [-1, 0, 1]:
                spiral(m, j * 0.194, s * 0.114, h - 0.19, 0.076, s)
        m.box(FOIL, 0, 0, h - 0.032, spacing - 0.006, 0.219, 0.074)
        A = pose(i * spacing, y + 1.081, z + floor)
        part(m, g, name + f"·屏心{i}", A, "地屏", [(0, 0)])
        R = (
            A
            @ Matrix.Translation((0, -0.114, 0.49))
            @ Matrix.Diagonal((spacing * 1.11, 0.55, (h - 0.96) / 2, 1))
        )
        key = name + f"·屏龙{i}"
        if dragon is None:
            dragon = part(relief(), g, key, R, "雕龙")
        else:
            copy(g, dragon, key, R)
    tablet(g, name + "·御额", 0, py - 0.28, top - 0.662, 3.938, 1.166, inscription)
    if couplets:
        for s, t in zip([1, -1], couplets):
            tablet(
                g,
                name + ("·上联" if s == 1 else "·下联"),
                s * 3.085,
                py - 0.369,
                z + 2.83,
                0.514,
                3.95,
                t,
                True,
            )
