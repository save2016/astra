"""Original floor, furniture, headroom, door-to-stair route and all side treads."""

import sys
from math import pi
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from court_test import Review, csvfile, near

r = Review(9)
floor = "中和殿·四廊与金砖地"
r.inventory(lambda o: floor if o["类别"] == "地平" else "中和·地平")
r.clearances([o for o in r.members() if "承点" in o])
for tag, expected in [("天花", 225), ("地屏", 5), ("梁枋", 8), ("雕龙", 5)]:
    items = [o for o in r.members() if o.get("类别") == tag]
    r.check(
        tag,
        "数量与可见性",
        len(items),
        len(items) == expected and all(not o.hide_render for o in items),
    )
    if tag == "天花":
        r.check(
            tag, "复用同一网格", len({o.data for o in items}), len({o.data for o in items}) == 1
        )
for t, word in [
    ("御额", "允執厥中"),
    ("上联", "時乘六龍以御天所其無逸"),
    ("下联", "用敷五福而錫極彰厥有常"),
]:
    o = r.objects["中和·" + t + "题字"]
    r.check(
        t,
        "题文与实体字面",
        (o["题文"], len(o.data.polygons)),
        o["题文"] == word and len(o.data.polygons) > 100,
    )
for s in [-1, 1]:
    for t in [-1, 1]:
        x, y = s * 3.085, -15 + t * 3.085
        z = r.level("中和·内四柱", x, y, 8.42, 0.1)
        r.check(
            "内柱",
            "柱础落座",
            (x, y, z),
            near(z, 8.484) and near(r.level(floor, x, y, 8.55, -0.1), z),
        )
for y in [-21, -19, -17]:
    hits = [r.first((x, y, 8.49), (x, y, 10.55)) for x in [-1, 0, 1]]
    r.check("行礼区", y, hits, not any(hits))
for i, side in enumerate("南东北西"):
    R = Matrix.Rotation(i * pi / 2, 3, "Z")
    for j in [2, 3]:
        o = r.objects[f"中和殿·槅扇_{side}_1_{j}"]
        pts = [
            R.inverted() @ (o.matrix_world @ Vector(p) - Vector((0, -15, 0))) for p in o.bound_box
        ]
        clear = min(abs(p.x) for p in pts)
        r.check(
            side,
            "开扇距中线、柱础净距下界",
            (clear, 3.085 - 0.32 * 1.43 - max(abs(p.x) for p in pts)),
            clear > 1.25 and max(abs(p.x) for p in pts) < 2.62,
        )
    for off in [-6.17, -1.10, 1.10, 6.17] if not i % 2 else [0]:
        span = 1.22 if abs(off) == 1.10 else 0.82
        values = []
        start = 9.56 if side == "北" and abs(off) > 5 else 9.255
        for q in [start, 10.4, 12.24, 12.3 + span * 0.25, 12.3 + span * 0.75, 13.64]:
            x, y, _ = R @ Vector((off, -q, 0)) + Vector((0, -15, 0))
            hit = r.scene.ray_cast(r.graph, (x, y, 8.6), (0, 0, -1), distance=0.75)
            values.append(round(hit[1].z, 3) if hit[0] else None)
        r.check(
            side,
            f"门槛及踏面{off}",
            values,
            values == [8.4 if start == 9.56 else 8.497, 8.4, 8.4, 8.4, 8.2, 8],
        )
rows = []
for s in [-1, 1]:

    def test(x, y, h, s=s):
        hit = r.scene.ray_cast(r.graph, (s * x, y, h + 1.94), (0, 0, -1), distance=2.1)
        ok = hit[0] and near(hit[1].z, h)
        rows.append(
            (
                round(s * x, 4),
                y,
                round(h, 4),
                round(hit[1].z, 4),
                hit[4].name if hit[0] else "",
                "通过" if ok else "失败",
            )
        )
        return ok

    for j in range(3):
        for k in range(12):
            x = 16.8 + j * 4.8 + 3.8 * (k + 0.5) / 12
            h = 8 - (12 * j + k) * 8 / 36
            tests = [test(x, y, h) for y in [-22.08, -21.54, -20.92]]
            r.check(
                "东" if s > 0 else "西",
                f"连台第{12 * j + k + 1}步净空及标高",
                rows[-3:],
                all(tests),
            )
    for j in [0, 1]:
        tests = [test(20.6 + 4.8 * j + q, -21.5, 8 - (j + 1) * 8 / 3) for q in [0.05, 0.5, 0.95]]
        r.check("接阶", s, rows[-3:], all(tests))
    for dx in [-0.45, 0, 0.45]:
        route = [(14.55 + dx, -15 - 0.25 * j) for j in range(27)] + [
            (14.6 + 0.2 * j, -21.5 + dx) for j in range(11)
        ]
        tests = [test(x, y, 8) for x, y in route]
        r.check("折行", s, (dx, len(tests), sum(tests)), all(tests))
csvfile("侧阶9", ["X", "Y", "设计Z", "实测Z", "净空下首碰", "判定"], rows)
r.finish(["中和·御座", "中和·内四柱", "中和·御额题字", "中和·东象眼与边带", "中和·天花08-08"])
