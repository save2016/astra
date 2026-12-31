"""Twelve independent two-court residences in the working coordinate system."""

from math import pi

from audience import tablet
from geometry import Mesh, edit
from joinery import pose
from precinct import Kit, clear_area, fence, gate, screen
from roofs import BRICK, CAP, RED, STONE, saddle, turn

# Name, inscription, centre x/y, half depth, front bays, screen, gate axis adjustment, rear bays.
COURTS = [
    ("景仁", "景仁", 100, 192, 28, 5, "石", 0, 5),
    ("承乾", "承乾", 100, 258, 28, 5, "木", 0, 5),
    ("钟粹", "鍾粹", 100, 324, 28, 5, "屏门", 0, 5),
    ("延禧", "延禧", 166, 192, 28, 5, "木", 0, 5),
    ("永和", "永和", 166, 258, 28, 5, "木", 0, 5),
    ("景阳", "景陽", 166, 324, 28, 3, "木", 0, 5),
    ("永寿", "永壽", -100, 270, 24, 5, "木", 0, 5),
    ("翊坤", "翊坤", -100, 326, 24, 5, "屏门", 0, 5),
    ("储秀", "儲秀", -100, 382, 24, 5, "木", 0, 5),
    ("启祥", "啟祥", -166, 270, 24, 5, "木", 0, 5),
    ("长春", "長春", -166, 326, 24, 5, "木", 0, 5),
    ("咸福", "咸福", -166, 382, 24, 3, "屏门", 0, 5),
]
Z = 0.12


def streets(g, sign):
    m = Mesh()
    # The solid east and west corridor backs previously blocked the transverse streets.
    cuts = [225, 291] if sign > 0 else [298]
    for x, lo, hi, w, h in [(60, 145, 331, 1.2, 6), (54, 157, 267, 6.5, 4.6)]:
        use = [y for y in cuts if lo < y < hi]
        if not use:
            continue

        def remove(p, x=x, lo=lo, hi=hi):
            return abs(p.x - sign * x) < 0.01 and abs(p.d - (hi - lo)) < 0.02

        assert edit("InnerCourt_red_wall", remove) == 8
        a = lo
        for y in use:
            m.box("PalaceRedWall", sign * x, (a + y - 2) / 2, 0, w, y - 2 - a, h)
            m.box(RED, sign * x, y, 3.95, w, 4, h - 3.95)
            for t in [-1, 1]:
                m.box(RED, sign * x, y + t * 1.94, 0, w + 0.12, 0.166, 4.07)
            a = y + 2
        m.box("PalaceRedWall", sign * x, (a + hi) / 2, 0, w, hi - a, h)
    lo, hi = (157, 357) if sign > 0 else (241, 411)
    z_bot = 0.002 if sign < 0 else 0
    m.box(BRICK, sign * 133, (lo + hi) / 2, z_bot, 132, hi - lo, Z - z_bot)
    for y in cuts:
        m.box(BRICK, sign * 55.5, y, z_bot, 23, 3.61, Z - z_bot)
    for x in [70, 131, 135, 196]:
        m.box(STONE, sign * x, (lo + hi) / 2, Z, 0.17, hi - lo, 0.012)
    m.finish(("东" if sign > 0 else "西") + "六宫·街巷与铺地", g)


def yard(kit, g, entry):
    short, caption, x, y, b, n, form, dx, rear = entry
    name = short + "宫"
    sy = y - b
    T = pose(x, y, Z)
    m = Mesh()
    for s in [-1, 1]:
        fence(m, s * 27, 0, 2 * b, across=False)
        fence(m, s * 14.94, -b, 24.12)
        # Preserve two cross passages instead of a single straight path through a solid block.
        fence(m, s * 21.81, -1, 10.38, 3.02)
        fence(m, s * 12.87, -1, 1.74, 3.02)
        m.box(RED, 15.18 * s, -1, 2.92, 3.1, 0.56, 0.258)
        m.box(CAP, 15.18 * s, -1, 3.178, 3.12, 0.775, 0.19)
        for j in [-1, 1]:
            m.box(RED, s * 15.18 + j * 1.38, -1, 0, 0.167, 0.68, 3)
        for v in [-1, 1]:
            m.box(STONE, 3.26 * s, 5 * v - b + 8, 0, 0.183, 5.5, 0.018)
    fence(m, 0, b, 54)
    m.finish(name + "·宫墙与卡墙", g, T)
    gate(g, name, pose(x + dx, sy, Z))
    screen(g, name, pose(x + dx, sy + 4.51, Z), form)
    tablet(g, name + "门额", x + dx, sy - 0.786, 4.378, 2.065, 0.735, caption + "門")
    kind = "庑殿" if n == 3 else "歇山"
    main = kit.hall(
        g,
        name + "·前殿",
        pose(x, y - 1, Z),
        18 if n == 3 else 24,
        9,
        n,
        kind,
        0.90,
        6.93,
        True,
        5,
    )
    main["院名"] = name
    kit.hall(g, name + "·后殿", pose(x, y + b - 7.63, Z), 20, 7.06, rear, "硬山", 0.54, 5.64)
    for s, key in [(-1, "西"), (1, "东")]:
        for tag, v, w in [("前", -b * 0.584, 10.8), ("后", b * 0.516, 9.6)]:
            kit.hall(
                g,
                name + "·" + key + tag + "配殿",
                pose(x + s * 22.228, y + v, Z, -s * pi / 2),
                w,
                4.73,
                3,
                "硬山",
                0.36,
                4.62,
            )
    m = Mesh()
    if short == "永和":
        saddle(m, 6.21, 2.42, 5.08, 1.52)
        for u in [-5.7, -1.9, 1.9, 5.7]:
            from halls import column

            column(m, u, -1.58, 0, 4.988, 0.16)
        m.box(RED, 0, -1.58, 4.711, 11.828, 0.345, 0.29)
        m.finish(name + "·三间抱厦", g, pose(x, y - 8.67, Z))
    if short in ("景仁", "钟粹", "永寿", "景阳", "咸福"):
        m = Mesh()
        for a in [-1, 1]:
            for t in [-1, 1]:
                turn(m, RED, a * 1.106, t * 1.106, [(0, 0.112), (2.67, 0.099)], 10)
        turn(
            m,
            STONE,
            0,
            0,
            [(0, 0.778), (0.47, 0.745), (0.528, 0.815), (0.563, 0.524), (0.12, 0.517)],
            16,
        )
        from roofs import finial, skirt

        skirt(m, 1.58, 1.58, 0.115, 0.115, 2.91, 1.08, 0.195)
        finial(m, 0, 0, 3.959, 0.43)
        m.finish(name + "·井亭", g, pose(x + 11.59, y + b * 0.404, Z))
    if short == "景阳":
        tablet(g, "景阳学诗堂额", x, y + b - 11.24, 4.947, 2.333, 0.74, "學詩堂")


def apply(master, group):
    clear_area(
        lambda x, y: (66 < x < 201 and 157 < y < 357) or (-201 < x < -66 and 241 < y < 411)
    )
    kit = Kit()
    for s, key in [(1, "B0_东六宫"), (-1, "B1_西六宫")]:
        g = group(master, key)
        streets(g, s)
        for entry in COURTS:
            if entry[2] * s > 0:
                yard(kit, g, entry)
