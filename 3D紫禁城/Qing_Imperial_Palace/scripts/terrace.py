"""Fourth pass: replace the outer court's shorthand slabs with three connected stone courses."""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin, sqrt

import bpy
from ceramics import oval, stroke
from geometry import Mesh, edit, material
from halls import location
from mathutils import Matrix, Vector
from roofs import turn
from stone_relief import MARBLE, PATINA, Carving

RISE = 8 / 3
NORTH = 71
SOUTH = -110
CENTER = 7.6
SIDE = -21.5
SLOT = 0.083


def stone_materials():
    for name, base in [(MARBLE, (0.66, 0.628, 0.549)), (PATINA, (0.485, 0.465, 0.406))]:
        mat = material(name, base, 0.54)
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        bs = nodes.get("Principled BSDF")
        coord = nodes.new("ShaderNodeTexCoord")
        coord.location = (-960, 0)
        for i, freq in enumerate((2.4, 115)):
            noise = nodes.new("ShaderNodeTexNoise")
            noise.location = (-720, 200 - 360 * i)
            noise.inputs["Scale"].default_value = freq
            noise.inputs["Detail"].default_value = 3
            links.new(coord.outputs["Object"], noise.inputs[0])
            if not i:
                ramp = nodes.new("ShaderNodeValToRGB")
                ramp.location = (-436, 192)
                for elem, k in zip(ramp.color_ramp.elements, (0.76, 1.11)):
                    elem.color = (*[c * k for c in base], 1)
                links.new(noise.outputs[0], ramp.inputs[0])
                links.new(ramp.outputs[0], bs.inputs["Base Color"])
            else:
                bump = nodes.new("ShaderNodeBump")
                bump.location = (-245, -145)
                bump.inputs["Distance"].default_value = 0.0011
                bump.inputs["Strength"].default_value = 0.21
                links.new(noise.outputs[0], bump.inputs["Height"])
                links.new(bump.outputs[0], bs.inputs["Normal"])


def remove_old():
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("V10_THD_Bal"):
            bpy.data.objects.remove(o, do_unlink=True)
    edit("V10_THD_ArchDetail", lambda p: abs(p.y + 91) > 0.02 or p.z < 8.3)

    def old(p):
        if not (-120 < p.y < 80 and abs(p.x) < 45):
            return False
        if p.z > 8.04:
            # Preserve the hall plinths, column footings and all three interiors.
            if p.w > 22 and p.d > 22 and p.h < 0.59:
                return False
            if p.z >= 8.49 and p.h < 0.31 and -91.7 < p.y < 55:
                return False
        return True

    edit("OuterCourt_marble", old)
    edit("OuterCourt_carved_marble", lambda p: -120 < p.y < 80)
    for suffix in ("bronze", "gold"):
        edit("OuterCourt_" + suffix, lambda p: -110 < p.y < -92 and p.z < 11.5)
    for face in ("南", "北"):
        edit("中和殿·" + face + "立面", lambda p: abs(p.x) < 0.01 and p.z < 8.45 and p.d > 0.35)


def slope(m, mat, x, width, y0, y1, h0, h1, base):
    m.loft(
        mat,
        [
            [
                (x + dx, y, z)
                for dx, z in [
                    (-width / 2, base),
                    (width / 2, base),
                    (width / 2, h),
                    (-width / 2, h),
                ]
            ]
            for y, h in [(y0, h0), (y1, h1)]
        ],
    )


def flight(group, label, at, y, angle, level, run, half, steps, ramp=None):
    """Local +Y ascends. The landing starts exactly at the last step."""
    T = location(at, y, angle)
    low = level * RISE
    high = low + RISE
    m = Mesh()
    if ramp:
        width, n, side = ramp
        length = hypot(run, RISE)
        thickness = 1.70 if side == "保和" and level == 0 else 0.34
        # The structural core follows the underside, including the buried toe.
        pad = thickness * length / run
        # Solid structural masonry foundation seated directly on lower deck / outer ground (eliminates 1.6-2.1m underside void)
        sub_base = (level - 1) * RISE + 0.001 if level > 0 else (-3.499 if side == "保和" else -1.499)
        r_core = (run - 0.002) if level == 0 else run
        slope(m, MARBLE, 0, width, 0, r_core, low - pad, high - pad, sub_base)
        carving = Carving(width, length, 0.011 if length > 9 else 0.014).draw(side, n)
        carving.install(
            label + "·御路石", group, (at, y, low), atan2(RISE, run), side == "保和", thickness
        )
        for sign in (-1, 1):
            slope(
                m,
                MARBLE,
                sign * (width / 2 + 0.17),
                0.34,
                0,
                r_core,
                low + 0.11,
                high + 0.11,
                low + 0.001,
            )
        inner = width / 2 + 0.34
    else:
        inner = 0
    for sign in (-1, 1):
        offset = sign * (half + inner - 0.40) / 2
        for j in range(steps):
            h = RISE * (j + 1) / steps
            step_d = (run / steps - 0.002) if (j == steps - 1 and (not ramp or level == 0)) else (run / steps)
            step_y = (run * (j + 0.5) / steps - 0.001) if (j == steps - 1 and (not ramp or level == 0)) else (run * (j + 0.5) / steps)
            m.box(
                MARBLE,
                offset,
                step_y,
                low + 0.001,
                half - inner - 0.4,
                step_d,
                h - 0.001,
            )
        x = sign * (half - 0.2)
        r_end = (run - 0.002) if (ramp and level == 0) else (run if ramp else (run - 0.028))
        z_end = high if ramp else (low + r_end / run * RISE)
        slope(m, MARBLE, x, 0.4, 0, r_end, low + 0.16, z_end + 0.16, low + 0.001)
        # Continuous sloping stone parapet and coping.
        m.loft(
            MARBLE,
            [
                [
                    (x + u, t, low + t / run * RISE + v)
                    for u, v in [(-0.095, 0.16), (0.095, 0.16), (0.095, 0.84), (-0.095, 0.84)]
                ]
                for t in (0, r_end)
            ],
        )
        stroke(
            m,
            MARBLE,
            [(x, t, low + t / run * RISE + 0.884) for t in (0, r_end)],
            [0.085, 0.085],
            10,
        )
        count = max(2, round(run / 1.48))
        for j in range(count + 1):
            t = 0.13 + (run - 0.26) * j / count
            z = low + t / run * RISE
            m.box(MARBLE, x, t, z, 0.248, 0.248, 1.06)
            turn(m, MARBLE, x, t, [(z + 1.06, 0.139), (z + 1.12, 0.159), (z + 1.27, 0.074)], 10)
    # Pack the recessed moulding behind the high end, without projecting above the tread.
    if not ramp:
        m.box(MARBLE, 0, run - 0.161, low + 0.18, 2 * half - 0.01, 0.30, RISE - 0.36)
    obj = m.finish(label + "·踏跺与垂带", group, T)
    obj["run"] = run
    obj["half"] = half
    obj["steps"] = steps
    obj["level"] = level


def imperial_ways(group):
    for sign, base, hall in [(1, NORTH, "保和"), (-1, SOUTH, "太和")]:
        for level in range(3):
            north = sign == 1
            label = hall + "殿" + ("北" if north else "南") + "·" + "下中上"[level] + "层"
            angle = pi if north else 0
            edge = base - sign * 4.8 * level
            run = 3.8 if level else (sqrt(16.57**2 - RISE**2) if north else 7.4)
            toe = edge + sign * run
            flight(
                group,
                label,
                0,
                toe,
                angle,
                level,
                run,
                CENTER,
                12 if level else 21,
                (3.07 if north else 3.60, (9, 1, 1)[level] if north else (4, 3, 2)[level], hall),
            )
            for x in (-18, 18) if north else (-26, -14, 14, 26):
                wing = 4.4 if not level else 3.8
                flight(
                    group, label + f"·侧阶{x}", x, edge + sign * wing, angle, level, wing, 2.6, 12
                )
    for sign in (-1, 1):
        direction = "北" if sign > 0 else "南"
        a = pi if sign > 0 else 0
        y = -15 + sign * 13.52
        m = Mesh()
        for k in (-1, 1):
            for j in range(2):
                m.box(MARBLE, k * 1.50, 0.305 + 0.61 * j, 8, 1.53, 0.61, 0.20 * (j + 1))
            slope(m, MARBLE, k * 0.68, 0.11, 0, 1.22, 8.052, 8.452, 8.001)
        slope(
            m,
            MARBLE,
            0,
            1.24,
            0,
            1.22,
            8 - 0.15 * hypot(1.22, 0.4) / 1.22,
            8.4 - 0.15 * hypot(1.22, 0.4) / 1.22,
            7.81,
        )
        m.finish("中和殿" + direction + "·踏跺与垂带", group, location(0, y, a))
        Carving(1.24, hypot(1.22, 0.4), 0.007).draw("中和", 1).install(
            "中和殿" + direction + "·御路石", group, (0, y, 8), atan2(0.4, 1.22), sign > 0, 0.15
        )
    # Outer east and west runs are offset from Zhonghe's door axis.
    for sign in (-1, 1):
        for level in range(3):
            edge = 16.8 + (2 - level) * 4.8
            label = "连台" + ("东" if sign > 0 else "西") + "·" + "下中上"[level] + "层"
            flight(group, label, sign * (edge + 3.8), SIDE, sign * pi / 2, level, 3.8, 2.5, 12)
            if level < 2:
                root = 22 - 2.6 * level
                m = Mesh()
                m.box(MARBLE, 0, (edge - root) / 2, level * RISE, 5, edge - root, RISE)
                for s in (-1, 1):
                    m.box(
                        MARBLE,
                        s * 2.32,
                        (edge - root - 1) / 2,
                        (level + 1) * RISE,
                        0.25,
                        edge - root + 1,
                        0.95,
                    )
                m.finish(label + "·接阶", group, location(sign * edge, SIDE, sign * pi / 2))


def profile(level, off, bearing=False):
    # CCW perimeter. A positive offset is outside the post axes.
    a = 41.78 - level * 2.8 + off
    # Maintain at least 16.74 m of continuous bearing at the narrow upper waist.
    # Only the shaft recedes less here, not the coping, floor or post line.
    b = 21.78 - level * 2.6 + off
    if bearing and level == 2 and off > -0.43:
        b = max(b, 16.74)
    c = 37.78 - level * 2.8 + off
    y = SOUTH + 0.22 + level * 4.8 - off
    u = -44.22 - level * 2.8 + off
    v = 13.22 + level * 2.8 - off
    n = NORTH - 0.22 - level * 4.8 + off
    return [
        (-a, y),
        (a, y),
        (a, u),
        (b, u),
        (b, v),
        (c, v),
        (c, n),
        (-c, n),
        (-c, v),
        (-b, v),
        (-b, u),
        (-a, u),
    ]


def rail_runs(level):
    points = profile(level, 0)
    for i, (p, q) in enumerate(pairwise(points + points[:1])):
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = hypot(dx, dy)
        T = location(*p, atan2(dy, dx)) @ Matrix.Translation((0, 0, (level + 1) * RISE))
        gaps = []
        if i in (0, 6):
            gaps = [(length / 2, CENTER)]
            centers = (14, 26) if i == 0 else (18,)
            gaps.extend((length / 2 + s * x, 2.6) for s in (-1, 1) for x in centers)
        elif i in (3, 9):
            gaps = [(abs(SIDE - p[1]), 2.50 if level == 2 else 2.72)]
        x0 = 0
        for j, (x, r) in enumerate(sorted(gaps) + [(length, 0)]):
            yield level, i, j, T, x0, x - r, length
            x0 = x + r


def plan():
    # Allocate the documented total by run length, preserving exact E/W symmetry.
    runs = [r for l in range(3) for r in rail_runs(l)]
    pairs = []
    mirror = {1: 11, 2: 10, 3: 9, 4: 8, 5: 7}
    for idx, (l, i, j, _, a, b, d) in enumerate(runs):
        if i in (0, 6) and a > d / 2 or i > 6:
            continue
        target = mirror.get(i, i)
        other = next(
            k
            for k, r in enumerate(runs)
            if r[0] == l
            and r[1] == target
            and abs(d - r[5] - a) < 0.001
            and abs(d - r[4] - b) < 0.001
        )
        pairs.append((idx, other, b - a))
    density = (571 + len(pairs)) / sum(pair[2] for pair in pairs)
    weights = [max(0, length * density - 1) for _, _, length in pairs]
    units = [int(f) for f in weights]
    order = sorted(range(len(pairs)), key=lambda k: weights[k] - units[k], reverse=True)
    for j in order[: 571 - sum(units)]:
        units[j] += 1
    counts = {}
    for (a, b, _), n in zip(pairs, units, strict=True):
        counts[a] = counts[b] = n
    assert len(counts) == len(runs) and sum(counts.values()) == 1142
    return [(r, counts[k]) for k, r in enumerate(runs)]


def spout():
    m = Mesh()
    # A genuinely hollow snout. The inside runs from the recessed deck slot to
    # the lower lip. Its circular bore is never capped.
    shell = []
    for y, z, r, w in [
        (-0.215, -0.131, 0.062, 0.078),
        (-0.75, -0.191, 0.075, 0.082),
        (-1.16, -0.236, 0.084, 0.09),
        (-1.16, -0.236, 0.131, 0.157),
        (-1.09, -0.225, 0.17, 0.20),
        (-0.94, -0.207, 0.162, 0.185),
        (-0.67, -0.175, 0.211, 0.215),
        (-0.25, -0.161, 0.238, 0.228),
        (-0.215, -0.16, 0.235, 0.228),
    ]:
        shell.append(
            [(w * cos(2 * pi * j / 12), y, z + r * sin(2 * pi * j / 12)) for j in range(12)]
        )
    m.loft(MARBLE, shell, loop=True)
    for s in (-1, 1):
        oval(m, MARBLE, (s * 0.121, -0.74, 0.002), (0.1, 0.14, 0.087), 8)
        oval(m, PATINA, (s * 0.134, -0.815, 0.011), (0.064, 0.084, 0.051), 8)
        oval(m, MARBLE, (s * 0.082, -1.038, -0.082), (0.076, 0.11, 0.057), 8)
        oval(m, PATINA, (s * 0.082, -1.115, -0.061), (0.034, 0.048, 0.02), 6)
        stroke(
            m,
            MARBLE,
            [
                (s * 0.054, -0.87, 0.012),
                (s * 0.12, -0.77, 0.10),
                (s * 0.206, -0.56, 0.09),
                (s * 0.158, -0.35, 0.16),
            ],
            [0.028, 0.041, 0.037, 0.016],
            6,
        )
        stroke(
            m,
            MARBLE,
            [
                (s * 0.164, -1.07, -0.137),
                (s * 0.207, -0.897, -0.11),
                (s * 0.222, -0.715, -0.063),
                (s * 0.236, -0.65, -0.123),
                (s * 0.211, -0.741, -0.17),
            ],
            [0.024, 0.03, 0.035, 0.025, 0.017],
            6,
        )
        # Swept eyebrows, side whiskers and a pair of flared ears.
        stroke(
            m,
            MARBLE,
            [
                (s * 0.079, -0.929, -0.033),
                (s * 0.133, -0.843, 0.078),
                (s * 0.184, -0.735, 0.109),
                (s * 0.226, -0.606, 0.098),
                (s * 0.211, -0.456, 0.124),
            ],
            [0.022, 0.028, 0.036, 0.032, 0.013],
            7,
        )
        stroke(
            m,
            MARBLE,
            [
                (s * 0.153, -0.72, 0.009),
                (s * 0.249, -0.591, 0.018),
                (s * 0.271, -0.408, 0.084),
                (s * 0.255, -0.341, 0.061),
            ],
            [0.049, 0.067, 0.036, 0.01],
        )
        for j in range(2):
            stroke(
                m,
                MARBLE,
                [
                    (s * 0.17, -1.06, -0.196 - j * 0.045),
                    (s * 0.201, -0.83, -0.156 - j * 0.066),
                    (s * 0.19, -0.624, -0.231 - j * 0.068),
                    (s * 0.23, -0.41, -0.176 - j * 0.052),
                ],
                [0.018, 0.023, 0.026, 0.009],
                6,
            )
    return m


def pier():
    m = Mesh()
    m.box(MARBLE, 0, 0, 0, 0.283, 0.285, 1.02)
    m.box(MARBLE, 0, 0, 1.02, 0.349, 0.351, 0.068)
    turn(
        m,
        MARBLE,
        0,
        0,
        [
            (1.088, 0.143),
            (1.139, 0.105),
            (1.18, 0.163),
            (1.37, 0.157),
            (1.44, 0.106),
            (1.48, 0.036),
        ],
        10,
    )
    for j in range(4):
        a = pi * j / 2
        stroke(
            m,
            MARBLE,
            [
                (0.15 * cos(a + t * 0.21), 0.15 * sin(a + t * 0.21), 1.169 + t * 0.027)
                for t in range(9)
            ],
            [0.022] * 9,
            5,
        )
    for s in (-1, 1):
        for z in (0.13, 0.94):
            m.box(MARBLE, 0, s * 0.142, z, 0.248, 0.026, 0.035)
        stroke(
            m,
            MARBLE,
            [(0.069 * sin(j * 0.69), s * 0.145, 0.216 + 0.032 * j) for j in range(20)],
            [0.018] * 20,
            5,
        )
        oval(m, MARBLE, (0.012, s * 0.146, 0.839), (0.068, 0.025, 0.052), 8)
    return m


def panel():
    # One sample bay in normalized width, stretched only along its horizontal axis.
    m = Mesh()
    for s in (-1, 1):
        m.box(MARBLE, s * 0.27, 0, 0, 0.46, 0.241, 0.18)
    m.box(MARBLE, 0, 0, 0.118, 1, 0.25, 0.085)
    m.box(MARBLE, 0, 0, 0.203, 1, 0.119, 0.452)
    m.box(MARBLE, 0, 0, 0.65, 1, 0.157, 0.063)
    for x in (-0.32, 0.32):
        m.box(MARBLE, x, 0, 0.713, 0.066, 0.125, 0.162)
    for side in (-1, 1):
        m.box(MARBLE, 0, 0.062 * side, 0.405, 0.796, 0.041, 0.288)
        for h in (0.245, 0.57):
            m.box(MARBLE, 0, 0.075 * side, h, 0.86, 0.041, 0.031)
        oval(m, MARBLE, (0, 0.086 * side, 0.398), (0.048, 0.022, 0.048), 8)
        for s in (-1, 1):
            stroke(
                m,
                MARBLE,
                [
                    (s * (0.1 + 0.013 * j), side * 0.084, 0.414 + 0.083 * sin(0.39 * j))
                    for j in range(22)
                ],
                [0.023 - 0.00045 * j for j in range(22)],
                5,
            )
            oval(m, MARBLE, (s * 0.098, side * 0.087, 0.409), (0.054, 0.025, 0.047), 8)
            for k in (-1, 1):
                pts = [
                    (
                        s * (0.217 + 0.105 * (1 - j / 16) * cos(j * 0.60)),
                        side * 0.084,
                        0.408 + k * (0.083 + 0.052 * (1 - j / 16) * sin(j * 0.6)),
                    )
                    for j in range(15)
                ]
                stroke(m, MARBLE, pts, [0.012] * 15, 5)
                stroke(
                    m,
                    MARBLE,
                    [
                        (s * 0.104, side * 0.084, 0.415),
                        (s * 0.111, side * 0.087, 0.423 + k * 0.069),
                        (s * 0.162, side * 0.086, 0.43 + k * 0.102),
                    ],
                    [0.015, 0.011, 0.006],
                    5,
                )
    stroke(m, MARBLE, [(-0.5, 0, 0.89), (0.5, 0, 0.89)], [0.085, 0.085], 12)
    return m


_TIER_MESHES = []
_RIM_MESH = None


def _clean_manifold(obj):
    import bmesh as _bm
    _b = _bm.new()
    _b.from_mesh(obj.data)
    _bm.ops.remove_doubles(_b, verts=_b.verts[:], dist=1e-4)
    _bm.ops.triangulate(_b, faces=_b.faces[:])
    _bm.ops.recalc_face_normals(_b, faces=_b.faces[:])
    _b.to_mesh(obj.data)
    _b.free()
    obj.data.update()


def make_rails(group):
    global _TIER_MESHES, _RIM_MESH
    runs = plan()
    _TIER_MESHES = []
    cores = Mesh()
    for level in range(3):
        z = RISE * level
        rings = [
            [(x, y, z + h) for x, y in profile(level, offset, bearing=True)]
            for h, offset in [
                (0.001 if level > 0 else 0, 0.22),
                (0.22, 0.22),
                (0.36, 0.075),
                (0.69, 0.075),
                (0.92, -0.036),
                (1.65, -0.036),
                (1.84, 0.083),
                (2.02, 0.083),
                (2.19, 0.22),
                (RISE - 0.43, 0.22),
                (RISE - 0.43, -0.44),
                (RISE, -0.44),
            ]
        ]
        cores.loft(MARBLE, rings)
        tm = Mesh()
        tm.loft(MARBLE, rings)
        _TIER_MESHES.append(tm)
    rim_only = Mesh()

    # The rim occupies the top 43 cm above the stepped core. The centre of
    # each drain is left open and the bottom falls towards the mouth.
    def part(T, x0, x1, lo=0, hi=0):
        def at(x, y, z):
            return tuple(T @ Vector((x, y, z)))

        _rim_rings = [
            [
                at(x + k * y, y, z)
                for y, z in [(-0.22, -0.43), (0.44, -0.43), (0.44, 0), (-0.22, 0)]
            ]
            for x, k in ((x0, lo), (x1, hi))
        ]
        cores.loft(MARBLE, _rim_rings)
        rim_only.loft(MARBLE, _rim_rings)

    for l in range(3):
        points = profile(l, 0)
        for i, (p, q) in enumerate(pairwise(points + points[:1])):
            dx, dy = q[0] - p[0], q[1] - p[1]
            L = hypot(dx, dy)
            T = location(*p, atan2(dy, dx)) @ Matrix.Translation((0, 0, (l + 1) * RISE))
            lo = 1 if i not in (3, 4, 9, 10) else -1
            hi = -1 if (i + 1) % 12 not in (3, 4, 9, 10) else 1
            stations = [0, L]
            for (lev, idx, _, _, a, b, _), n in runs:
                if lev == l and idx == i:
                    stations.extend(a + (b - a) * j / (n + 1) for j in range(1, n + 1))
            start = 0
            for x in sorted(stations)[1:-1]:
                part(T, start, x - SLOT, lo if start == 0 else 0)
                _slot_rings = [
                    [
                        tuple(T @ Vector((u, y, z)))
                        for y, z in [
                            (-0.22, -0.43),
                            (0.44, -0.43),
                            (0.44, 0),
                            (0.16, -0.151),
                            (-0.22, -0.199),
                        ]
                    ]
                    for u in [x - SLOT, x + SLOT]
                ]
                cores.loft(MARBLE, _slot_rings)
                rim_only.loft(MARBLE, _slot_rings)
                start = x + SLOT
            part(T, start, L, lo if start == 0 else 0, hi)
    old = bpy.data.objects["三台连座与转角栏板"]
    bpy.data.objects.remove(old, do_unlink=True)
    _RIM_MESH = rim_only
    cores.finish("三台连座与转角栏板", group)
    sample = {}
    used = set()

    def instance(key, ident, mat):
        name = key + ident
        if key not in sample:
            obj = {"望柱": pier, "栏板": panel, "螭首": spout}[key]().finish(name, group, mat)
            for f in obj.data.polygons:
                if len(f.vertices) == 4 and (key == "螭首" or f.area < 0.008):
                    f.use_smooth = True
            sample[key] = obj.data
        else:
            obj = bpy.data.objects.new(name, sample[key])
            group.objects.link(obj)
            obj.matrix_world = mat
        return obj

    for (l, i, j, T, a, b, L), n in runs:
        step = (b - a) / (n + 1)
        for k in range(n + 2):
            ident = f"_{l + 1}_{i:02}_{j}_{k:02}"
            M = T @ Matrix.Translation((a + k * step, 0, 0))
            point = tuple(round(v, 3) for v in M.translation)
            if point not in used:
                instance("望柱", ident, M)
                used.add(point)
            if 0 < k <= n:
                instance("螭首", ident, M)
            if k <= n:
                instance(
                    "栏板",
                    ident,
                    M
                    @ Matrix.Translation((step / 2, 0, 0))
                    @ Matrix.Diagonal((step - 0.272, 1, 1, 1)),
                )


def apply(master, make_group):
    stone_materials()
    remove_old()
    imperial_ways(make_group(master, "40_三殿御路"))
    make_rails(make_group(master, "41_三台石作"))
