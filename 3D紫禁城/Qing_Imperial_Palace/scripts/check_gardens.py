"""Check the four rear divisions against the assembled palace and the single-link city."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from math import pi, sin

import bpy
from court_test import Review, bounds, csvfile, near
from gardens import C, M, Q


class Gardens(Review):
    def members(self):
        return [
            a
            for c in bpy.data.collections
            if c.name.startswith(("B5_", "B6_", "B7_", "B8_"))
            for a in c.objects
        ]


r = Gardens(14)
o = r.objects
owners = {"B5": "慈宁园", "B6": "建福园", "B7": "乾隆园", "B8": "养性区"}


def receiver(a):
    return a.get("承体", owners[a.users_collection[0].name[:2]] + "·园地")


r.inventory(receiver)
for name in owners.values():
    r.hinges(name + "门扇")
for key, w, d in [
    ("慈宁园", 50, 130),
    ("乾隆园", 40, 160),
    ("建福园", 114, 114),
    ("养性区", 53.2, 166),
]:
    body = o[key + "·园地"]
    r.check(
        key,
        "铺地及墙体范围",
        bounds(body),
        near(body.dimensions.x, w + 0.893, 0.02) and near(body.dimensions.y, d + 0.893, 0.02),
    )
for name in ["临溪亭", "符望阁", "延春阁", "惠风亭"]:
    x, y, z = o[name].location
    ridge = r.level(name, x, y, 32, -32)
    eaves = [r.level(name, x + s * 3, y, 31, -31) for s in [-1, 1]] + [
        r.level(name, x, y + s * 3, 31, -31) for s in [-1, 1]
    ]
    r.check(
        name,
        "宝顶高及同半径四坡",
        (ridge, eaves),
        ridge > max(eaves) and max(eaves) - min(eaves) < 0.002,
    )
for name in ["延春阁", "符望阁"]:
    x, y, z = o[name].location
    hit = [r.level(name, x, y, z + a + 0.31, -0.6) for a in [0.956, 4.418, 7.29]]
    r.check(
        name,
        "底层、夹层、上层面",
        hit,
        all(near(h, z + a) for h, a in zip(hit, [0.956, 4.418, 7.29])),
    )
for name in ["宝相楼", "吉云楼", "慈荫楼", "慧曜楼", "萃赏楼", "景祺阁"]:
    a = o[name]
    x, y, z = a.location
    h = r.level(name, x, y, 5.17, -0.65)
    r.check(name, "上层地板", h, near(h, 5.08))
r.check(
    "两配楼",
    "东宝相西吉云",
    (o["宝相楼"].location.x, o["吉云楼"].location.x),
    o["宝相楼"].location.x > C > o["吉云楼"].location.x,
)
for name, expected in [("慈宁宫花园", True), ("建福宫花园", True), ("乾隆花园", True)]:
    a = o["Label_" + name]
    r.check(name, "标签停用", a.hide_render, a.hide_render == expected)
for name in [
    "咸若馆",
    "宝相楼",
    "吉云楼",
    "建福宫花园",
    "静怡轩",
    "慧曜楼",
    "衍祺门",
    "古华轩",
    "遂初堂",
    "萃赏楼",
    "禊赏亭",
    "符望阁",
    "倦勤斋",
]:
    font = next(a for a in o if a.name.startswith("Plaque_" + name + "_"))
    f = o[name + "·旧额新框"]
    dist = (font.location - f.location).length
    r.check(name, "文字随框定位", (font.data.body, dist), dist < 0.29 and not font.hide_render)
for dx in [-2, 0, 2]:
    for t in [-1, 1]:
        for j in range(1, 8):
            h = r.level(
                "临溪·单券桥与接阶", C + dx, 41 + t * (4.217 + 0.37 * (j - 0.5)), 1.69, -1.7
            )
            r.check("临溪桥", "南北接阶", (dx, j, t, h), near(h, 1.366 * (1 - j / 8)))
for y in [40, 41, 42]:
    hits = [r.first((C - 9, y, z), (C + 9, y, z)) for z in [0.36, 0.63, 0.92]]
    water = [r.level("临溪·通池", C + a, y, 0.41, -0.19) for a in [-12, 0, 12]]
    r.check(
        "临溪桥",
        "东西通水与首碰",
        (y, hits, water),
        not any(hits) and all(near(z, 0.291) for z in water),
    )
for j in range(1, 80, 2):
    t = j / 80
    x = 233 - (t * 5.46 - 2.73)
    y = 305 + 1.98 * sin((t * 5 - 0.5) * pi)
    heights = [r.level("禊赏亭·石渠", x, y + dy, 1.319, -0.75) for dy in [-0.196, 0, 0.196]]
    r.check(
        "禊赏亭",
        "曲渠水面低于两岸",
        (j, heights),
        all(near(h, expected) for h, expected in zip(heights, [0.849, 0.795, 0.849])),
    )
rows = []


def route(label, points):
    errors = []
    for x, y, z in points:
        hit = r.scene.ray_cast(r.graph, (x, y, z + 1.89), (0, 0, -1), distance=2.1)
        ok = hit[0] and near(hit[1].z, z)
        name = hit[4].name if hit[0] else ""
        rows.append((label, x, y, z, round(hit[1].z, 4), name, "通过" if ok else "失败"))
        if not ok:
            errors.append(rows[-1])
    r.check(label, "净空首碰", (len(points), errors[:6]), not errors)


for dx in [-0.45, 0, 0.45]:
    for label, x, y in [("慈宁", C, -4), ("建福", -246, 336), ("乾隆", Q, 284), ("养性", M, 279)]:
        route(
            label + str(dx),
            [(x + dx, y + q, 0.233 if q == 0 else 0.12) for q in [-0.217, 0, 0.33, 1.1, 2.4]],
        )
    route("通桥" + str(dx), [(C + dx, 41 + 0.31 * j, 1.366) for j in range(-13, 14)])
    route("分院门" + str(dx), [(262.75 + dx, 289 + j * 0.5, 0.12) for j in range(291)])
    route("建福侧门" + str(dx), [(-271 + 0.5 * j, 396 + dx, 0.12) for j in range(16)])
    route("颐和穿廊" + str(dx), [(M + dx, 392 + 0.5 * j, 0.12) for j in range(32)])
    route("中路东侧" + str(dx), [(318.01 + dx, 286 + j * 0.8, 0.12) for j in range(188)])
csvfile("走行14", ["段", "X", "Y", "应有Z", "首碰Z", "物体", "判定"], rows)
r.finish(
    [
        "临溪亭",
        "临溪·通池",
        "延春阁",
        "惠风亭",
        "禊赏亭·石渠",
        "符望阁",
        "倦勤斋",
        "颐和·穿廊",
        "景祺阁",
    ]
)
