"""Architecture pass for ca. 1780. Dimensions in metres; see references/第二批依据.md."""

from itertools import pairwise

import bpy
from geometry import Mesh, edit
from mathutils import Matrix, Vector
from roofs import (
    BLUE,
    DARK,
    GLASS,
    GOLD,
    GREEN,
    RED,
    RIDGE,
    STONE,
    WALL,
    brackets,
    finial,
    palette,
    saddle,
    skirt,
    tube,
    turn,
    xieshan,
)

Q_X = [-10.535, -6.505, -2.355, 2.355, 6.505, 10.535]
Q_Y = [-5.32, -3.67, 3.67, 5.32]
Y_X = [-18, -14.6, -9.4, -6, -2.6, 2.6, 6, 9.4, 14.6, 18]
Y_ROUND = [-18, -6, 6, 18]


def location(x, y, angle=0):
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(angle, 4, "Z")


def bays(n, width):
    return [width * (j / n - 0.5) for j in range(n + 1)]


def column(m, x, y, z, head, r=0.31, square=False, mat=RED):
    turn(
        m,
        STONE,
        x,
        y,
        [(z, 1.43 * r), (z + 0.105, 1.43 * r), (z + 0.16, 1.21 * r), (z + 0.24, 1.22 * r)],
    )
    if square:
        m.box(mat, x, y, z + 0.24, r * 1.62, r * 1.62, head - z - 0.24)
    else:
        turn(m, mat, x, y, [(z + 0.24, r), (head, r * 0.92)])
    m.box(BLUE, x, y, head - 0.19, 2.22 * r, 2.22 * r, 0.23)


def lattice(m, xs, y, z, h, skip=(), frame=RED):
    """Panelled apron, rails, stiles and glazing. Leave selected openings clear."""
    for j, (a, b) in enumerate(pairwise(xs)):
        mid = (a + b) / 2
        w = b - a
        if j in skip:
            m.box(frame, mid, y, z + h - 0.55, w, 0.30, 0.55)
            for side in (-1, 1):
                m.box(frame, mid + side * (w / 2 - 0.17), y + 0.47, z, 0.19, 1.1, h - 0.52)
            continue
        m.box(frame, mid, y, z, w, 0.22, h * 0.39)
        m.box(GLASS, mid, y, z + h * 0.39, w, 0.10, h * 0.55)
        m.box(frame, mid, y, z + h * 0.94, w, 0.20, h * 0.06)
        for f in (0.10, 0.35, 0.39, 0.57, 0.77, 0.92):
            m.box(DARK, mid, y - 0.116, z + f * h, w, 0.085, 0.082)
        for k in range(1, 12):
            wide = k % 3 == 0
            m.box(
                frame,
                a + w * k / 12,
                y - 0.13,
                z if wide else z + h * 0.39,
                0.092 if wide else 0.047,
                0.085,
                h if wide else 0.55 * h,
            )
        for s in (-1, 1):
            m.box(frame, mid + s * (w / 2 - 0.075), y, z, 0.15, 0.32, h)


def eave_block(m, w, d, low, high):
    m.box(RED, 0, 0, low, 2 * w, 2 * d, high - low)
    for s in (-1, 1):
        for j in range(-4, 5):
            m.box(DARK, j * w / 4, s * d, low, 0.2, 0.18, high - low)
        for j in range(-2, 3):
            m.box(DARK, s * w, j * d / 2, low, 0.18, 0.2, high - low)


def relocate_plaque(m, place, name, y, z, width):
    # Retain the actual font object. Its origin need not coincide with glyph bounds.
    o = next(o for o in bpy.context.scene.objects if o.name.startswith("Plaque_" + name + "_"))
    centre = sum((o.matrix_world @ Vector(p) for p in o.bound_box), Vector()) / 8
    o.location += place @ Vector((0, y - 0.135, z)) - centre
    m.box("GildedGold", 0, y, z - 0.49, width, 0.15, 0.98)
    m.box("PlaqueBlue", 0, y - 0.08, z - 0.42, width - 0.14, 0.07, 0.84)


def baohe(group):
    place = location(0, 40)
    # Retain the footprint and the nine existing front bays. Correct the side
    # columns from four to five intervals. Replace both tiers and their drum.
    for suffix in ("yellow_tile", "yellow_ridge", "caihua", "red_wall", "red_wood"):

        def remove(p, suffix=suffix):
            if not (abs(p.x) < 31 and 21 < p.y < 60):
                return False
            if suffix == "red_wall":
                return p.z > 18
            if suffix == "red_wood":
                return abs(abs(p.x) - 24) < 0.02 and 29 < p.y < 51
            return True

        edit("OuterCourt_" + suffix, remove)
    m = Mesh()
    for x in (-24, 24):
        for y in bays(5, 24)[1:-1]:
            column(m, x, y, 8.4, 15.88, 0.40)
    brackets(m, 24, 12, 17.34, 1.76, 1.56)
    lower = Mesh()
    skirt(m, 27.46, 15.46, 20.5, 9.5, 17.34, 2.37, 0.86, lower)
    eave_block(m, 20.65, 9.65, 19.58, 21.2)
    brackets(m, 20.65, 9.65, 21.37, 1.57, 1.34, 3)
    m.finish("保和殿·下檐与五进深", group, place)
    lower.finish("保和殿·下檐四角九兽", group, place)
    upper = Mesh()
    m = Mesh()
    xieshan(m, 24.3, 13.3, 21.37, 7.26, 6.35, upper)
    m.finish("保和殿·上檐歇山", group, place)
    upper.finish("保和殿·上檐四角九兽", group, place)


def qinan(group):
    place = location(0, 396)
    for suffix in (
        "yellow_tile",
        "yellow_ridge",
        "caihua",
        "gold",
        "red_wall",
        "red_wood",
        "plaque_blue",
        "window_paper",
        "marble",
    ):

        def old(p, suffix=suffix):
            if not (abs(p.x) < 18 and 382 < p.y < 411):
                return False
            if suffix == "marble":
                if abs(p.w - 21.6) < 0.01:
                    for v in p.verts:
                        v.co.x *= 22.36 / 21.6
                return (
                    p.z >= 1.9
                    and p.w < 1
                    and p.d < 1
                    and p.h < 0.4
                    or (abs(p.y - 386.22) < 0.02 and abs(p.x) < 10)
                )
            return True

        edit("ImperialGarden_" + suffix, old)
    frame = Mesh()
    for y in (Q_Y[0], Q_Y[-1]):
        for x in Q_X:
            column(frame, x, y, 1.8, 6.33)
    for x in (Q_X[0], Q_X[-1]):
        for y in Q_Y[1:3]:
            column(frame, x, y, 1.8, 6.33)
    frame.finish("钦安殿·五间三进深檐柱", group, place)
    m = Mesh()
    m.box(WALL, 0, 0.65, 1.8, 18, 8.66, 4.68)
    lattice(m, Q_X, -3.83, 1.8, 4.61)
    brackets(m, 10.535, 5.32, 7.55, 1.35, 1.02)
    skirt(m, 12.62, 7.43, 8.75, 3.52, 7.55, 1.62, 0.51)
    eave_block(m, 8.87, 3.615, 9.04, 10.86)
    brackets(m, 8.87, 3.615, 10.93, 1.49, 1.04, 3)
    m.finish("钦安殿·下檐与上层围护", group, place)
    m = Mesh()
    # 2004 survey: top of podium slab 10.596 m above the column base.
    top = 2.04 + 10.596
    skirt(m, 10.62, 5.55, 6.43, 1.81, 10.93, top - 10.93, 0.53)
    m.box(RIDGE, 0, 0, top - 0.01, 12.86, 3.62, 0.10)
    for s in (-1, 1):
        tube(m, RIDGE, [(-6.48, s * 1.81, top + 0.14), (6.48, s * 1.81, top + 0.14)], 0.18, 10)
        tube(m, RIDGE, [(s * 6.43, -1.86, top + 0.14), (s * 6.43, 1.86, top + 0.14)], 0.18, 10)
    m.finish("钦安殿·盝顶与四围脊", group, place)
    m = Mesh()
    finial(m, 0, 0, top + 0.09, 1.32)
    m.finish("钦安殿·鎏金宝瓶", group, place)
    # The three-bay portico has its own object because its exact 1780 profile is uncertain.
    m = Mesh()
    m.box(STONE, 0, -8.52, 1.8001, 14.3, 2.02, 0.04)
    for x in Q_X[1:-1]:
        column(m, x, -8.89, 1.8, 5.73)
    m.box(BLUE, 0, -8.89, 5.57, 13.8, 0.60, 0.65)
    for x in Q_X[1:-1]:
        m.box(GREEN, x, -6.8, 5.76, 0.4, 4.65, 0.42)
    roof = Mesh()
    saddle(roof, 7.36, 3.12, 6.32, 1.4, rolled=True)
    relocate_plaque(m, place, "钦安殿", -9.33, 5.92, 2.15)
    m.finish("钦安殿·三间抱厦", group, place)
    roof.finish("钦安殿·抱厦卷棚", group, location(0, 388.74))


def yangxin(group):
    place = location(-98, 205)
    for suffix in (
        "yellow_tile",
        "yellow_ridge",
        "caihua",
        "gold",
        "red_wall",
        "red_wood",
        "plaque_blue",
        "window_paper",
        "marble",
        "jinzhuan",
    ):

        def old(p, suffix=suffix):
            if not (-120 < p.x < -76 and 187 < p.y < 215):
                return False
            if suffix == "yellow_tile":
                return p.z > 10 or abs(p.y - 205) < 0.02
            if suffix == "yellow_ridge":
                return p.y < 209 or abs(p.x + 98) > 10
            if suffix == "marble":
                return (
                    (abs(p.h - 0.28) < 0.01 and (abs(p.y - 198) < 0.01 or abs(p.y - 212) < 0.01))
                    or (p.y < 196 and p.h < 1.4 and p.d < 4)
                    or abs(p.w - 33.6) < 0.02
                )
            if p.y >= 211:
                return abs(p.y - 212) < 0.01 and (p.w > 25 or p.h > 5)
            return True

        edit("InnerCourt_" + suffix, old)
    core = Mesh()
    for x in Y_ROUND:
        for y in (-6, 6):
            column(core, x, y, 1.75, 7.25, 0.345)
    for x in (-18, 18):
        for y in (-2, 2):
            column(core, x, y, 1.75, 7.25, 0.345)
    core.finish("养心殿·前殿主圆柱", group, place)
    inserts = Mesh()
    for x in Y_X:
        if x not in Y_ROUND:
            column(inserts, x, -6, 1.75, 7.25, 0.30, square=True)
    inserts.finish("养心殿·前檐六方柱", group, place)
    m = Mesh()
    # Step floor slab cleanly around InnerCourt_marble 穿堂 terrace (X_local in [-5.8,5.8], Y_local>=5.7, Z=1.2..1.6) & plinths (Y_local>=6.14)
    m.box(STONE, 0, -0.5135, 1.201, 37.12, 12.423, 0.549)
    for sx in (-1, 1):
        m.box(STONE, sx * 12.181, 6.2125, 1.201, 12.758, 1.025, 0.549)
    m.box(STONE, 0, 5.9175, 1.601, 11.60, 0.435, 0.149)
    m.box("JinzhuanFloor", 0, 0, 1.75, 34.9, 11.5, 0.12)
    for s in (-1, 1):
        m.box(WALL, s * 17.36, 0.2, 1.75, 0.44, 12.45, 5.55)
        m.box(WALL, s * 16.55, 6.42, 1.75, 2.18, 0.87, 5.55)
    # The seventh pass installs independently hinged leaves after fitting the floor.
    brackets(m, 18, 6, 8.45, 1.42, 1.32)
    m.box(DARK, 0, 0, 7.17, 36.2, 12.3, 0.21)
    m.finish("养心殿·前殿隔扇及梁枋", group, place)
    roof = Mesh()
    xieshan(roof, 20.25, 8.25, 8.45, 4.9, 3.85)
    roof.finish("养心殿·歇山顶", group, place)
    m = Mesh()
    m.box(STONE, -6, -10.31, 0, 25.5, 1.24, 1.75)
    m.box(STONE, -5.90, -8.20, 1.201, 25.30, 2.98, 0.549)
    # Exposed podium shoulder and stairs aligned to the open central bay.
    for j in range(10):
        m.box(STONE, 0, -11.12 - 0.38 * j, 0, 5.7, 0.38, 1.75 * (10 - j) / 11)
    for x in Y_X[:7]:
        column(m, x, -10.14, 1.75, 6.5, 0.29, x not in Y_ROUND)
        m.box(GREEN, x, -8.06, 6.32, 0.37, 4.68, 0.36)
    m.box(BLUE, -6, -10.14, 6.31, 24.6, 0.66, 0.62)
    m.box(GOLD, -6, -10.14, 6.50, 24.65, 0.68, 0.055)
    relocate_plaque(m, place, "养心殿", -10.69, 6.56, 2.66)
    m.finish("养心殿·偏西两间抱厦", group, place)
    m = Mesh()
    saddle(m, 13.33, 3.33, 7.02, 1.52, rolled=True)
    m.finish("养心殿·卷棚抱厦顶", group, location(-104, 196.59))


def apply(master, make_group):
    import wenhua

    palette()
    baohe(make_group(master, "20_保和殿"))
    qinan(make_group(master, "21_钦安殿"))
    yangxin(make_group(master, "22_养心殿"))
    wenhua.court(make_group(master, "23_文华殿区"))
