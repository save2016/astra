"""Shared Qing interior details. Local origin at foot or suspension, fronts face -Y."""

from math import cos, pi, sin, sqrt

import bpy
from ceramics import oval
from dragonwork import AZ, FOIL, GILT, line, spiral
from geometry import Mesh, material
from imperial_hall import BRASS
from mathutils import Matrix, Vector
from roofs import turn

WOOD = "楠木·直纹"
ZITAN = "紫檀·细纹"
SILK = "织金·秋香"
PAPER = "素笺·本色"
JADE = "青白釉"
INK = "墨·松烟"
CLO = "珐琅·孔雀蓝"
FIRE = "灯衣·暖绢"


def palette():
    for name, rgb, rough in [
        (WOOD, (0.285, 0.096, 0.025), 0.39),
        (ZITAN, (0.098, 0.019, 0.011), 0.31),
        (SILK, (0.864, 0.353, 0.039), 0.57),
        (PAPER, (0.78, 0.674, 0.477), 0.8),
        (JADE, (0.453, 0.677, 0.628), 0.228),
        (INK, (0.019, 0.017, 0.015), 0.484),
        (CLO, (0.01, 0.265, 0.376), 0.254),
        (FIRE, (0.94, 0.574, 0.186), 0.65),
    ]:
        mat = material(name, rgb, rough)
        nodes = mat.node_tree.nodes
        link = mat.node_tree.links.new
        p = nodes["Principled BSDF"]
        tex = nodes.new("ShaderNodeTexCoord")
        scaled = nodes.new("ShaderNodeVectorMath")
        scaled.operation = "MULTIPLY"
        wood = name in (WOOD, ZITAN)
        scaled.inputs[1].default_value = (51, 44, 2.7) if wood else (90, 90, 90)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0
        noise.inputs["Detail"].default_value = 3.4
        link(tex.outputs["Object"], scaled.inputs[0])
        link(scaled.outputs[0], noise.inputs[0])
        color = nodes.new("ShaderNodeValToRGB")
        for e, k in zip(color.color_ramp.elements, (0.34, 1.54) if wood else (0.82, 1.18)):
            e.color = (*[v * k for v in rgb], 1)
        link(noise.outputs[0], color.inputs[0])
        link(color.outputs[0], p.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.225
        bump.inputs["Distance"].default_value = 0.00062
        link(noise.outputs[0], bump.inputs["Height"])
        link(bump.outputs[0], p.inputs["Normal"])
        if name in (FIRE, SILK):
            p.inputs["Sheen Weight"].default_value = 0.43
        if name in (CLO, JADE, ZITAN):
            p.inputs["Coat Weight"].default_value = 0.37
        for i, n in enumerate((tex, scaled, noise, color, bump)):
            n.location = (-1080 + 230 * min(3, i), 0 if i < 4 else -300)


def pose(x, y, z, a=0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z")


def part(m, g, name, T, kind, foot=None):
    o = m.finish(name, g, T)
    o["类别"] = kind
    if foot is not None:
        o["承点"] = [c for pt in foot for c in pt]
    return o


def copy(g, source, name, T):
    o = source.copy()
    o.name = name
    g.objects.link(o)
    o.matrix_world = T
    return o


def fret(m, w, bot, top, pitch, wood):
    # Triangular lattice formed by three families of lines, with six petals at nodes.
    h = top - bot
    b = pitch * sqrt(3) / 2
    for j in range(int(h / b) + 1):
        z = bot + j * b
        m.box(wood, 0, 0, z - 0.013, w, 0.043, 0.026)
        for i in range(-int(w / pitch) - 2, int(w / pitch) + 3):
            x = (i + 0.5 * (j % 2)) * pitch
            for sign in (-1, 1):
                v = sign * pitch * 0.5
                lo, hi = sorted(((-w / 2 - x) / v, (w / 2 - x) / v))
                lo = max(0, lo)
                hi = min(1, hi, (top - z) / b)
                if hi - lo > 0.02:
                    line(m, [(x + v * q, 0, z + b * q) for q in [lo, hi]], 0.018, wood)
            if abs(x) < w / 2 - 0.082 and bot + 0.09 < z < top - 0.09:
                for k in range(6):
                    a = pi * k / 3
                    line(
                        m,
                        [
                            (x + 0.079 * cos(a), -0.022, z + 0.079 * sin(a)),
                            (x + 0.037 * cos(a + pi / 6), -0.037, z + 0.037 * sin(a + pi / 6)),
                            (x + 0.079 * cos(a + pi / 3), -0.022, z + 0.079 * sin(a + pi / 3)),
                        ],
                        0.009,
                        wood,
                    )
                turn(m, FOIL, x, -0.026, [(z - 0.019, 0.021), (z + 0.019, 0.021)], 6)


def leaf(w, h, wood, flower=True):
    m = Mesh()
    for s in (-1, 1):
        m.box(wood, s * (w / 2 - 0.055), 0, 0, 0.104, 0.147, h)
    for z in (0, 0.063 * h, 0.342 * h, 0.401 * h, 0.918 * h, h - 0.114):
        m.box(wood, 0, 0, z, w - 0.12, 0.135, 0.114)
        for s in (-1, 1):
            m.box(FOIL, s * (w / 2 - 0.109), 0, z + 0.016, 0.189, 0.153, 0.077)
    m.box(wood, 0, 0, 0.068 * h, w - 0.18, 0.069, 0.29 * h)
    for s in (-1, 1):
        for x in (-1, 1):
            m.box(GILT, x * (w / 2 - 0.137), s * 0.041, 0.102 * h, 0.019, 0.017, 0.217 * h)
        for z in (0.103 * h, 0.315 * h):
            m.box(GILT, 0, s * 0.041, z, w - 0.269, 0.017, 0.02)
        for i in (-1, 1):
            spiral(
                m,
                0.088 * i,
                s * 0.041,
                h * (0.21 + i * 0.044),
                min(w * 0.204, h * 0.042),
                i,
                GILT,
            )
    if flower:
        fret(m, w - 0.195, 0.401 * h + 0.103, 0.919 * h, 0.352, wood)
    else:
        for j in range(-3, 4):
            m.box(wood, j * (w - 0.216) / 8, 0, 0.401 * h, 0.031, 0.06, 0.52 * h)
        for k in range(1, 6):
            m.box(wood, 0, 0, h * (0.401 + 0.086 * k), w - 0.16, 0.057, 0.028)
    return m


def pairs(g, label, T, span, h, wood=WOOD, opened=False, flower=True, gap=0.012):
    w = span / 2
    m = leaf(w - gap, h, wood, flower)
    for s, key in [(-1, "左"), (1, "右")]:
        trans = T @ Matrix.Translation((s * w, 0.086, 0))
        A = trans @ Matrix.Rotation(-s * pi / 2 if opened else 0, 4, "Z")
        o = part(m, g, label + key, A @ Matrix.Translation((-s * w * 0.5, -0.086, 0)), "槅扇")
        o.data.transform(Matrix.Translation((-s * w * 0.5, -0.086, 0)))
        o.matrix_world = A
        o["半跨"] = w
        o["开向"] = s
        o["关闭角"] = T.to_euler().z


def plaque(g, name, font, T, w, h, body):
    m = Mesh()
    m.box(FOIL, 0, 0, -h / 2, w, 0.162, h)
    m.box(AZ, 0, -0.093, -h * 0.447, w - 0.139, 0.054, h * 0.894)
    for s in (-1, 1):
        m.box(GILT, 0, -0.122, s * h * 0.393, w - 0.248, 0.017, 0.021)
        spiral(m, s * (w * 0.5 - 0.202), -0.123, 0, 0.103, s)
        m.box(WOOD, s * w * 0.323, 0.003, h * 0.5, 0.085, 0.113, 0.75)
    part(m, g, name, T, "匾框")
    o = bpy.data.objects[font]
    o.data.body = body[::-1]
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.rotation_euler = (pi / 2, 0, 0)
    o.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    scale = min(w * 0.74 / o.dimensions.x, h * 0.62 / max(0.01, o.dimensions.y))
    o.scale = (scale,) * 3
    o.location = T.translation + Vector((0, -0.134, 0))
    bpy.context.view_layer.update()
    center = sum([o.matrix_world @ Vector(v) for v in o.bound_box], Vector()) / 8
    o.location += T.translation + Vector((0, -0.146, 0)) - center


def lamp(g, name, T, drop):
    m = Mesh()
    turn(m, BRASS, 0, 0, [(-drop, 0.022), (0, 0.022)], 10)
    for z in (0, -0.865):
        turn(
            m,
            WOOD,
            0,
            0,
            [(z - drop - 0.066, 0.334), (z - drop, 0.377), (z - drop + 0.04, 0.226)],
            6,
        )
        turn(m, FOIL, 0, 0, [(z - drop - 0.041, 0.37), (z - drop - 0.019, 0.375)], 6)
    turn(m, FIRE, 0, 0, [(-drop - 0.84, 0.266), (-drop - 0.44, 0.359), (-drop - 0.06, 0.266)], 6)
    for i in range(6):
        a = i * pi / 3
        line(
            m,
            [
                (r * cos(a), r * sin(a), z - drop)
                for r, z in [(0.271, -0.84), (0.366, -0.44), (0.271, -0.06)]
            ],
            0.023,
            WOOD,
        )
        x, y = 0.287 * cos(a), 0.287 * sin(a)
        turn(
            m,
            SILK,
            x,
            y,
            [
                (-drop - 1.26, 0.033),
                (-drop - 1.013, 0.015),
                (-drop - 0.979, 0.031),
                (-drop - 0.887, 0.012),
            ],
            9,
        )
    return part(m, g, name, T, "宫灯", [(0, 0)])


def drape(g, name, T, w, h):
    m = Mesh()
    for s in (-1, 1):
        rings = []
        for j in range(20):
            t = j / 19
            b = w * (0.125 + 0.2 * (t - 0.25) ** 2 + 0.039 * cos(8 * t))
            front = [
                (
                    s * (w * 0.5 - b * i / 26),
                    0.076 * cos(i * 1.43 + t * 0.45),
                    h * t + 0.02 * sin(i * 0.79) * (1 - t),
                )
                for i in range(27)
            ]
            rings.append(front + [(x, y + 0.024, z) for x, y, z in reversed(front)])
        m.loft(SILK, rings)
        m.box(GILT, s * (w * 0.5 - 0.061 * w), 0.02, h * 0.353, 0.152 * w, 0.239, 0.081)
    for i in range(3):
        u = w / 3
        m.loft(
            SILK,
            [
                [
                    ((i - 1) * u + u * (j / 24 - 0.5), y, z)
                    for y, z in [
                        (-0.088, h - 0.265 - 0.265 * sin(j * pi / 24)),
                        (-0.039, h - 0.265 - 0.265 * sin(j * pi / 24)),
                        (-0.039, h),
                        (-0.088, h),
                    ]
                ]
                for j in range(25)
            ],
        )
        line(
            m,
            [
                ((i - 1) * u + u * (j / 24 - 0.5), -0.09, h - 0.25 - 0.265 * sin(j * pi / 24))
                for j in range(25)
            ],
            0.019,
            FOIL,
        )
    return part(m, g, name, T, "帷幔", [(-w / 3, -0.06), (0, -0.06), (w / 3, -0.06)])


def table(g, name, T, w, d, h, wood=ZITAN):
    m = Mesh()
    feet = []
    for x in (-w / 2 + 0.113, w / 2 - 0.113):
        for y in (-d / 2 + 0.109, d / 2 - 0.109):
            feet.append((x, y))
            m.box(wood, x, y, 0, 0.095, 0.092, h - 0.096)
            m.box(BRASS, x, y, 0, 0.1, 0.097, 0.045)
        m.box(wood, x, 0, 0.197, 0.072, d - 0.173, 0.064)
    m.box(wood, 0, 0, h - 0.213, w - 0.148, d - 0.138, 0.125)
    m.box(wood, 0, 0, h - 0.097, w, d, 0.097)
    for s in (-1, 1):
        m.box(GILT, 0, s * d * 0.5, h - 0.063, w - 0.068, 0.008, 0.008)
        for i in (-1, 1):
            spiral(m, i * (w / 2 - 0.246), s * (d / 2 - 0.066), h - 0.156, 0.046, i)
    return part(m, g, name, T, "案几", feet)


def burner(g, name, T):
    m = Mesh()
    feet = []
    for i in range(3):
        a = i * 2 * pi / 3
        x, y = 0.139 * cos(a), 0.139 * sin(a)
        feet.append((x, y))
        turn(m, BRASS, x, y, [(0, 0.042), (0.132, 0.028), (0.169, 0.044)])
    turn(
        m,
        BRASS,
        0,
        0,
        [
            (0.131, 0.129),
            (0.201, 0.222),
            (0.273, 0.234),
            (0.314, 0.193),
            (0.342, 0.249),
            (0.36, 0.247),
            (0.377, 0.195),
        ],
        28,
    )
    for s in (-1, 1):
        line(
            m,
            [
                (s * x, 0, z)
                for x, z in [
                    (0.167, 0.194),
                    (0.289, 0.25),
                    (0.307, 0.437),
                    (0.223, 0.438),
                    (0.204, 0.335),
                ]
            ],
            0.023,
            GILT,
        )
    for i in range(18):
        a = i * pi / 9
        line(
            m,
            [
                (r * cos(a), r * sin(a), z)
                for r, z in [(0.186, 0.373), (0.136, 0.447), (0.025, 0.487)]
            ],
            0.014,
            BRASS,
        )
    oval(m, FOIL, (0, 0, 0.505), (0.043, 0.043, 0.058))
    return part(m, g, name, T, "熏炉", feet)


def seat(g, name, T, w=1.64):
    m = Mesh()
    feet = []
    for s in (-1, 1):
        for t in (-1, 1):
            x, y = s * (w / 2 - 0.119), t * 0.345
            feet.append((x, y))
            m.box(ZITAN, x, y, 0, 0.137, 0.137, 0.422)
            m.box(GILT, x, y, 0, 0.147, 0.145, 0.066)
        m.box(ZITAN, s * (w / 2 - 0.074), 0.012, 0.45, 0.135, 0.888, 0.32)
        m.box(GILT, s * (w / 2 - 0.074), 0.012, 0.76, 0.142, 0.899, 0.052)
        spiral(m, s * 0.447, 0.319, 0.969, 0.136, s, FOIL)
    for z, ww, d, h, mat in [
        (0.289, w - 0.106, 0.796, 0.112, ZITAN),
        (0.4, w, 0.943, 0.084, GILT),
        (0.484, w - 0.267, 0.724, 0.092, SILK),
    ]:
        m.box(mat, 0, 0, z, ww, d, h)
    m.box(ZITAN, 0, 0.394, 0.478, w - 0.021, 0.135, 0.814)
    for i in range(-3, 4):
        m.box(GILT, i * 0.208, 0.399, 1.264, 0.215, 0.148, 0.228 - 0.037 * abs(i))
    for y in (0.32, 0.466):
        for i in range(9):
            a = 2 * pi * i / 9
            oval(m, FOIL, (0.193 * cos(a), y, 0.961 + 0.193 * sin(a)), (0.048, 0.021, 0.048), 7)
        spiral(m, 0, y, 0.961, 0.152, 1, FOIL)
    return part(m, g, name, T, "御座", feet)
