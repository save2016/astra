"""Ningshou, Huangji, the ceramic relief and opposite theatrical stages."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from court_test import Review, bounds, csvfile, near


class East(Review):
    def members(self):
        return [
            o
            for c in bpy.data.collections
            if c.name.startswith(("B2_", "B3_", "B4_"))
            for o in c.objects
        ]


r = East(13)
X = 295
E = 344
o = r.objects
r.inventory(lambda a: "宁寿·连台与甬道" if a["类别"] == "殿宇" else "宁寿·院地")
for name in ["皇极扇", "宁寿门北", "皇极殿南", "皇极殿北", "宁寿宫南", "宁寿宫北"]:
    r.hinges(name)
for i in [-1, 0, 1]:
    for label, x, a, b, z in [
        ("皇极门", X + 6.86 * i, 132, 138, 0.18),
        ("宁寿门", X + 5 * i, 151, 167, 1.94),
        ("皇极殿", X + 42 / 9 * i, 206, 230, 1.94),
        ("宁寿宫北", X + 4.6 * i, 255, 261, 1.94),
    ]:
        hits = [
            r.first((x + u, a, z + v), (x + u, b, z + v))
            for u in [-0.431, 0, 0.431]
            for v in [0.25, 1.61, 2.51]
        ]
        r.check(label, "过门" + str(i), hits, not any(hits))
    name = "皇极门·券" + str(i)
    h = r.level(name, X + i * 6.86, 135, 0.4, 6)
    r.check(name, "券顶实高", h, near(h, 0.12 + 3.122 + (1.593 if i else 1.886)))
    for j in range(1, 9):
        x = X + 5 * i
        y = 152.5 - (j - 0.5) * 0.37
        h = r.level("宁寿门·南阶" + str(5 * i), x, y, 2, -2)
        r.check("宁寿门", "三出阶", (i, j, h), near(h, 1.74 - 0.18 * j))
for j in range(1, 9):
    h = r.level("宁寿·北接阶", X, 272.5 + (j - 0.5) * 0.37, 2, -2)
    r.check("北接阶", j, h, near(h, 1.74 - 0.18 * j))
for key, y, w, d, n, k in [
    ("宁寿门", 160, 25, 10, 5, 3),
    ("皇极殿", 218, 42, 18, 9, 5),
    ("宁寿宫", 252, 32.2, 13.62, 7, 3),
]:
    for s in [-1, 1]:
        for x, cy in [(X + (j / n - 0.5) * w, y + s * d / 2) for j in range(n + 1)] + [
            (X + s * w / 2, y + (j / k - 0.5) * d) for j in range(1, k)
        ]:
            post = r.level(key + "·柱网檐顶", x, cy, 1.684, 0.18)
            plinth = r.level("宁寿·连台与甬道", x, cy, 1.89, -0.212)
            r.check(
                key,
                "逐檐柱落座",
                (round(x, 3), round(cy, 3), post, plinth),
                near(post, 1.74) and near(plinth, 1.74),
            )
for j in [-0.51, 0, 0.51]:
    hits = [r.first((X + j + 4.6, 242, z), (X + j + 4.6, 251, z)) for z in [2, 3, 4]]
    stop = r.first((X + j, 242, 3), (X + j, 249, 3))
    r.check(
        "宁寿宫",
        "东次间开门、明间为窗",
        (j, hits, stop),
        not any(hits) and stop.startswith("宁寿宫南0"),
    )
rows = []
for j in range(32):
    y = 167.47 + j * 0.971
    for dx in [-5.69, 0, 5.69]:
        z = r.level("宁寿·连台与甬道", X + dx, y, 2.21, -1)
        hit = r.first((X + dx, y, 1.76), (X + dx, y, 3.71))
        rows.append((X + dx, y, z, hit, "通过" if near(z, 1.74) and not hit else "失败"))
r.check("甬道", "连接两台三线", len(rows), all(a[-1] == "通过" for a in rows))
csvfile("走行13", ["X", "Y", "标高", "遮挡", "判定"], rows)
dragons = [a for a in r.members() if a.get("类别") == "琉璃龙"]
r.check("九龙壁", "九龙分体", len(dragons), len(dragons) == 9)
for a in dragons:
    b = bounds(a)
    r.check(
        a.name,
        "色釉与起伏",
        (a["釉色"], b),
        a["釉色"] in [s.name for s in a.material_slots]
        and near(b[1][1], 117.44)
        and b[1][0] < 117.243,
    )
b = bounds(o["九龙壁·琉璃壁身"])
r.check("九龙壁", "底座长与脊高", b, near(b[0][1] - b[0][0], 29.4) and near(b[2][1], 3.62))
for key, z in [("寿台", 1.38), ("禄台", 7.45), ("福台", 12.83)]:
    for x in [-3, 0, 3]:
        base = r.level("畅音·" + key, E + x, 292, z + 0.537, -0.71)
        sight = r.first((E + x, 292, z + 0.46), (E + x, 303, z + 0.46))
        r.check(key, "南台向北开敞", (x, base, sight), near(base, z) and not sight)
for a in r.members():
    if a.get("类别") == "月台器物":
        z = bounds(a)[2][0]
        r.check(
            a.name,
            "器底与台面",
            z,
            near(z, 1.74)
            and near(r.level("宁寿·连台与甬道", a.location.x, a.location.y, 1.8, -0.125), 1.74),
        )
r.check(
    "月台",
    "器物数量",
    len([a for a in r.members() if a.get("类别") == "月台器物"]),
    len([a for a in r.members() if a.get("类别") == "月台器物"]) == 8,
)
r.finish(
    [
        "皇极殿·柱网檐顶",
        "宁寿宫·柱网檐顶",
        "九龙壁·龙5",
        "畅音·绿瓦黄剪边",
        "阅是楼·下层与月台",
        "皇极门·券0",
    ]
)
