"""Repair connected levels and replace blocked centre bays with open frames."""

from geometry import Mesh, edit

STONE = "WhiteMarble"
WOOD = "VermilionWood"
RED = "PalaceRedWall"


def terraces(group):
    m = Mesh()
    # Rebuild returns at two joints, including both lower courses.
    joints = []
    for level in range(3):
        z = (level + 1) * 8 / 3
        half = 22 - 2.6 * level
        for start, end, extent, side in [
            (-44 - 2.8 * level, -46 + 2.6 * level, 42 - 2.8 * level, 1),
            (13 + 2.8 * level, 16 - 2.6 * level, 38 - 2.8 * level, -1),
        ]:
            a, b = start - 0.22 * side, end + 0.22 * side
            joints.extend((a, b))
            length = (end - start) * side
            if length > 0:
                # Link each course at its own width, not with one thin slab.
                m.box(STONE, 0, (start + end) / 2, z - 8 / 3, 2 * half, length, 8 / 3)
                for sign in (-1, 1):
                    x = sign * (half - 0.22)
                    m.box(STONE, x, (a + b) / 2, z, 0.24, length + 0.44, 0.95)
                    for t in (0.25, 0.5, 0.75):
                        m.box(STONE, x, a + t * (b - a), z, 0.26, 0.26, 1.24)
                    for h, over, thick in [(z - 0.28, 0.15, 0.28), (z - 8 / 3, 0.175, 0.32)]:
                        m.box(
                            STONE,
                            sign * (half + over / 2),
                            (start + end) / 2,
                            h,
                            over,
                            length,
                            thick,
                        )
            for sign in (-1, 1):
                m.box(STONE, sign * ((extent + half) / 2 - 0.22), a, z, extent - half, 0.24, 0.95)
                for i in range(7):
                    x = sign * (half - 0.22 + (extent - half) * i / 6)
                    m.box(STONE, x, a, z, 0.26, 0.26, 1.24)

    def old_joint(p):
        if abs(p.d - 128) < 0.01 and abs(p.w - 34) < 0.01:
            return True
        return (
            abs(p.x) < 43
            and p.d < 0.3
            and 0.9 < p.h < 1.3
            and any(abs(y - p.y) < 0.02 for y in joints)
        )

    assert edit("OuterCourt_marble", old_joint) > 100
    m.finish("三台连座与转角栏板", group)


# Wall centre, width, depth, base, height, open bay spacing (zero for a single bay).
HALLS = [
    ("太和门", 0, -331.028, 42.8, 15.04, 3.2, 6.4, 44 / 9),
    ("乾清门", 0, 145.621, 20.8, 9.32, 2.2, 5.2, 4.4),
    ("坤宁门", 0, 332.486, 13.8, 7.12, 1, 4.4, 0),
    ("养心门", -98, 166.335, 9.8, 4.656, 0.8, 3.8, 0),
    ("养心殿后墙", -98, 211.45, 31.2, 0.9, 1.75, 5.2, 0),
    ("穿堂", -98, 215.932, 8.8, 6.24, 1.6, 4.6, 0),
    ("后寝", -98, 226.121, 28.8, 9.32, 1.6, 4.8, 0),
]


def passage(group, hall):
    name, x, y, w, d, z, h, pitch = hall
    if name == "养心殿后墙":
        # Sit behind 养心殿·前殿主圆柱 (Y<=211.345), clear 养心·罩枋与平顶 (Y=212.0), and step over InnerCourt_marble 穿堂 plinths (Z<=1.88)
        m = Mesh()
        y0, d0, h_top = 211.35, 0.78, 6.95
        opening, height = 2.55, min(5.2 * 0.78, 4.75)
        for side in (-1, 1):
            # Outer wing (X_local in [5.50, 15.45]) seated on Z=1.751 floor slab
            m.box(RED, x + side * 10.475, y0 + d0 / 2, 1.751, 9.95, d0, h_top - 1.751)
            # Inner wing (X_local in [1.275, 5.50]) seated on Z=1.881 over 穿堂 column plinths
            m.box(RED, x + side * 3.3875, y0 + d0 / 2, 1.881, 4.225, d0, h_top - 1.881)
        m.box(WOOD, x, y0 + d0 / 2, 1.751 + height, opening, d0, h_top - (1.751 + height))
        for v in (y0, y0 + d0):
            for side in (-1, 1):
                m.box(WOOD, x + side * (opening / 2 + 0.035), v, 1.881, 0.21, 0.34, height - 0.13)
                m.box(STONE, x + side * (opening / 2 + 0.035), v, 1.881, 0.28, 0.42, 0.22)
            m.box("CaihuaBlueGreen", x, v, 1.751 + height, opening + 0.34, 0.48, 0.32)
            m.box("GildedGold", x, v, 1.751 + height + 0.32, opening + 0.34, 0.49, 0.055)
        m.finish(name + "通道", group)
        return
    m = Mesh()
    front = y - d / 2
    bays = [-pitch, 0, pitch] if pitch else [0]
    opening = min(4, pitch - 0.75) if pitch else (2.55 if x == -98 else 3.8)
    height = min(h * 0.78, 4.75)
    # Full-depth side returns; leave accessible space behind the sleeping hall entrance.
    for side in (-1, 1):
        end = max(bays) + opening / 2
        depth = 0.4 if name == "后寝" else d
        m.box(RED, x + side * (w / 2 + end) / 2, front + depth / 2, z, w / 2 - end, depth, h)
        if name == "后寝":
            m.box(RED, x + side * (w / 2 - 0.2), y, z, 0.4, d, h)
    if name == "后寝":
        m.box(RED, x, y + d / 2 - 0.2, z, w, 0.4, h)
    if pitch:
        for side in (-1, 1):
            m.box(WOOD, x + side * pitch / 2, y, z, pitch - opening, d, h)
    if name == "后寝":
        m.box(WOOD, x, front + 0.2, z + height, 2 * max(bays) + opening, 0.4, h - height)
    else:
        m.box(WOOD, x, y, z + height, 2 * max(bays) + opening, d, h - height)
    for u in bays:
        v_list = [(front, 1), (y + d / 2, -1)] if name != "后寝" else [(front, 1)]
        for v, inward in v_list:
            v_jamb = v + inward * 0.215 if name in ("太和门", "乾清门") else v
            for side in (-1, 1):
                m.box(WOOD, x + u + side * (opening / 2 + 0.035), v_jamb, z, 0.21, 0.34, height)
                m.box(STONE, x + u + side * (opening / 2 + 0.035), v_jamb, z, 0.28, 0.42, 0.22)
            m.box("CaihuaBlueGreen", x + u, v, z + height, opening + 0.34, 0.48, 0.32)
            m.box("GildedGold", x + u, v, z + height + 0.32, opening + 0.34, 0.49, 0.055)
    # Framed leaves parked open on the inner jambs.
    if d > 2:
        for u in bays:
            for sign in (-1, 1):
                m.box(
                    "V10_DoorCrimson",
                    x + u + sign * (opening / 2 - 0.12),
                    front + opening / 4 + 0.20,
                    z + 0.035,
                    0.15,
                    opening / 2 - 0.07,
                    height - 0.06,
                )
    m.finish(name + "通道", group)


def inner(group):
    for zone, halls in [("OuterCourt", HALLS[:1]), ("InnerCourt", HALLS[1:])]:

        def wall(p, halls=halls):
            if abs(p.x + 98) < 0.01 and abs(p.y - 166) < 0.01 and p.w > 57:
                return True
            return any(
                abs(x - p.x) < 0.02 and abs(y - p.y) < 0.02 and abs(w - p.w) < 0.02
                for name, x, y, w, d, *_ in halls
            )

        extra = 1 if zone == "InnerCourt" else 0
        assert edit(zone + "_red_wall", wall) == 8 * (len(halls) + extra)

        def infill(p, halls=halls):
            return any(
                abs(p.x - x) < max(1, pitch * 1.4) and abs(p.y - (y - d / 2)) < 0.75 and p.w > 2
                for name, x, y, w, d, z, h, pitch in halls
                if name != "养心殿后墙"
            )

        for suffix in ("_red_wood", "_window_paper"):
            edit(zone + suffix, infill)
        for hall in halls:
            passage(group, hall)

    def remove_rail(p):
        if abs(p.y - 214.28) < 0.02 and abs(p.x + 98) < 5 and p.d < 0.3:
            return True
        if abs(p.y - 242) < 0.01 and abs(p.d - 178) < 0.01:
            # End the elevated inner avenue before the lower Kunning threshold.
            for v in p.verts:
                if v.co.y > 330:
                    v.co.y = 322
        return False

    assert edit("InnerCourt_marble", remove_rail) > 0
    m = Mesh()
    for side in (-1, 1):
        # Step Y=166 wing wall cleanly over Z=0.80 养心门 terrace (X in [-104.3, -91.7])
        m.box(RED, -98 + side * 17.651, 166, 0.001, 22.698, 1, 4.999)
        m.box(RED, -98 + side * 5.60, 166, 0.801, 1.40, 1, 4.199)
        # Segment Y=214.28 marble railing panels cleanly between InnerCourt_marble balustrade posts
        for ua, ub in [(6.382, 10.285), (10.549, 14.451), (14.715, 18.618)]:
            m.box(STONE, -98 + side * (ua + ub) / 2, 214.28, 1.201, ub - ua, 0.24, 0.949)
    # Start 穿堂 sub-base flush at Y=214.682 north of 养心殿 terrace footing (Y<=214.68) and stop at Y=218.948 south of 后寝 sub-base
    for y, w, d, h in [(166, 12.6, 7.8, 0.4), (216.815, 11.6, 4.266, 1.2), (225.5, 31.6, 13.1, 1.2)]:
        m.box(STONE, -98, y, 0.001, w, d, h - 0.001)
    # Central section X in [-5.75, 5.75] sits on Z=0.16 central royal road; side wings sit on Z=0.0 courtyard
    m.box(STONE, 0, 332, 0.161, 11.50, 10.6, 0.439)
    for sx in (-1, 1):
        m.box(STONE, sx * 7.026, 332, 0.001, 2.548, 10.6, 0.599)
    # Steps from the raised avenue and from courtyard levels to the gate floors.
    for i in range(9):
        m.box(STONE, 0, 322.002 + (i + 0.5) * 4.7 / 9, 0.161, 9, 4.7 / 9, 2.5 - (i + 1) * 1.5 / 9 - 0.161)
    for x, y, d, h in [(-98, 166, 7.8, 0.8), (0, 332, 10.6, 1)]:
        z0 = 0.001 if x else 0.161
        for side in (-1, 1) if x else (1,):
            for i in range(4):
                m.box(
                    STONE, x, y + side * (d / 2 + 0.38 * (i + 0.5)), z0, 4.8, 0.38, h * (4 - i) / 5 - z0
                )
    m.finish("内廷接阶与台身", group)
