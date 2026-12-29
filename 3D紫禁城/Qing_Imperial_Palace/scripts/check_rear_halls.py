"""Inspect rear halls and outer circulation without removing the axis furniture."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from court_test import Review, bounds, csvfile, near


class Rear(Review):
    def members(self):
        return [
            o
            for c in bpy.data.collections
            if c.name.startswith(("A1_", "A2_", "A3_"))
            for o in c.objects
        ]


r = Rear(11)
items = r.members()
o = r.objects
B = 46 / 9
r.inventory(lambda a: a.get("承体", a.name[:2] + "·金砖"))
r.clearances([a for a in items if "承点" in a])
for name in ["交泰南", "交泰北", "坤宁南1·", "坤宁隔门"]:
    r.hinges(name)
for k, n in [
    ("宝盝", 25),
    ("钟", 1),
    ("漏", 1),
    ("炕", 3),
    ("柜", 2),
    ("吊搭", 17),
    ("板门", 8),
    ("天花", 528),
]:
    subset = [a for a in items if a.get("类别") == k]
    if k == "板门":
        # A bay contains a fixed sill/frame as well as two pivoted leaves.
        frames = [a.name for a in subset if "开向" not in a]
        r.check(
            "东次间",
            "固定槛框",
            frames,
            frames == ["坤宁南1··槛墙"] and not o[frames[0]].hide_render,
        )
        subset = [a for a in subset if "开向" in a]
        locations = [
            sum(a.name.startswith(prefix) for a in subset)
            for prefix in ("坤宁南1·", "坤宁隔门0", "坤宁隔门1", "坤宁隔门2")
        ]
        r.check(k, "四处各两扇", locations, locations == [2] * 4)
    r.check(
        k,
        "数量与可见性",
        len(subset),
        len(subset) == n and not any(a.hide_render for a in subset),
    )
boxes = [a for a in items if a.get("类别") == "宝盝"]
for key, n in [("东案", 8), ("后案", 9), ("西案", 8)]:
    group = [a for a in boxes if a["承体"] == "交泰·" + key]
    r.check(key, "盝数及承案", len(group), len(group) == n)
r.check(
    "宝盝", "独立对象共享网格", len({a.data for a in boxes}), len({a.data for a in boxes}) == 1
)
for name, sign in [("交泰·东铜壶刻漏", 1), ("交泰·西自鸣钟", -1)]:
    r.check(name, "东西对置", bounds(o[name])[0], sign * o[name].location.x > 5)
for name, body in [("交泰·无为额题字", "無為"), ("坤宁·东阁额题字", "福德相")]:
    r.check(
        name,
        "题字与轮廓",
        o[name]["题文"],
        o[name]["题文"] == body and len(o[name].data.polygons) > 50,
    )
for s in [-1, 1]:
    for j in range(10):
        x = -23 + j * B
        y = 296 + s * 10.5
        post = r.level("InnerCourt_red_wood", x, y, 3.18, 0.19)
        foot = r.level("InnerCourt_marble", x, y, 3.42, -0.2)
        r.check("坤宁九间", "原柱脚", (x, y, post, foot), near(post, 3.28) and near(foot, 3.28))
    for k in [-1.5, -0.5, 0.5, 1.5]:
        x, y = 23 * s, 296 + k * 4.2
        foot = r.level("坤宁·五进深侧柱与山墙", x, y, 2.96, 0.12)
        base = r.level("InnerCourt_marble", x, y, 3.12, -0.19)
        r.check("坤宁五进深", "两山柱脚", (x, y, foot, base), near(foot, 3) and near(base, 3))
    for j in [-1, 1]:
        x, y = 3 * s, 252 + j * 3
        z = r.level("交泰·内柱", x, y, 3.04, 0.16)
        r.check(
            "交泰内柱",
            "承面",
            (x, y, z),
            near(z, 3.062) and near(r.level("交泰·金砖", x, y, 3.1, -0.1), 3.062),
        )
    for dx in [-0.52, 0, 0.52]:
        hits = [
            r.first((dx, 252 + s * 13.8, h), (dx, 252 + s * 6.3, h)) for h in [3.4, 4.7, 6.22]
        ]
        r.check("交泰前后门", (s, dx), hits, not any(hits))
for x in [-0.54, 0, 0.54]:
    for h in [3.55, 4.88, 6.4]:
        a = r.first((x, 283, h), (x, 290, h))
        b = r.first((B + x, 283, h), (B + x, 294, h))
        r.check("坤宁门位", (x, h), (a, b), a.startswith("坤宁南0·") and not b)
for i in [-1, 0, 1]:
    profile = [
        r.level("坤宁·后檐三锅灶", B + i * 1.399 + x, 302.78, 4.42, -1) for x in [0, 0.596]
    ]
    r.check(
        "后檐灶",
        "锅心低于口沿",
        profile,
        near(profile[1], 4.238) and profile[0] < profile[1] - 0.12,
    )


def top(x, y, high=27):
    q = r.scene.ray_cast(r.graph, (x, y, high), (0, 0, -1), distance=high + 0.01)
    return (q[4].name, round(q[1].z, 4)) if q[0] else ("", -1)


h = top(0, 252)
r.check("交泰", "中心金顶", h, h[0] == "交泰·四角攒尖与金顶" and h[1] > 19.8)
levels = [top(x, 252 + y)[1] for x, y in [(-7, 0), (7, 0), (0, 7), (0, -7)]]
r.check("交泰", "四坡同距", levels, max(levels) - min(levels) < 0.001 and levels[0] > 12)
for s in [-1, 1]:
    q = [top(0, 296 + s * v)[1] for v in [0, 7, 12.9]]
    r.check("坤宁", "正脊及上下檐", q, q[0] > q[1] > q[2] > 11)
p = bounds(o["Plaque_坤宁宫_0_296"])
r.check("坤宁", "上层正中匾", p, p[0][0] < 0 < p[0][1] and 12.6 < p[2][0] < p[2][1] < 14.3)
rows = []


def route(label, points):
    hits = []
    for x, y, z in points:
        name, level = top(x, y, z + 1.95)
        ok = near(level, z, 0.00021)
        rows.append((label, round(x, 4), round(y, 4), z, level, name, "通过" if ok else "失败"))
        if not ok:
            hits.append((x, y, name, level))
    r.check(label, "自净高1.95米向下测踏面", (len(points), hits[:4]), not hits)


for dx in [-0.42, 0, 0.42]:
    for y in [236.22, 267.78, 280.22, 311.78]:
        route(f"栏口{y}偏{dx}", [(dx, y + j * 0.065, 2.6) for j in [-2, 0, 2]])
    for x, y, s in [(0, 240.2, -1), (0, 263.8, 1), (B, 284.7, -1), (0, 307.3, 1)]:
        route(
            f"接阶{y}偏{dx}",
            [
                (x + dx, y + s * q, z)
                for q, z in [(-0.15, 3), (0.21, 3), (0.63, 2.8), (1.09, 2.6)]
            ],
        )
    for s in [-1, 1]:
        route(f"绕交泰{s}偏{dx}", [(s * 13.71 + dx, 238 + 0.5 * j, 2.6) for j in range(57)])
        route(f"绕坤宁{s}偏{dx}", [(s * 25.81 + dx, 282 + 0.5 * j, 2.6) for j in range(57)])
        for y, max_x in [(238, 14), (266, 14), (282, 26), (310, 26)]:
            route(f"转折{(s, y, dx)}", [(s * 0.5 * j, y + dx, 2.6) for j in range(2 * max_x + 1)])
    for y in [225, 270, 317]:
        route(f"甬道{y}偏{dx}", [(dx, y + j * 0.25, 2.5) for j in range(17)])
    route(
        "坤宁门前九级" + str(dx),
        [(dx, 322 + (i + 0.5) * 4.7 / 9, 2.5 - (i + 1) * 1.5 / 9) for i in range(9)],
    )
csvfile("后三宫通道11", ["段", "X", "Y", "预计Z", "实测Z", "首碰", "判定"], rows)
r.finish(
    [
        "交泰·四角攒尖与金顶",
        "交泰·宝盝25",
        "交泰·东铜壶刻漏",
        "坤宁·后檐三锅灶",
        "坤宁·西南北向榻",
        "坤宁·重檐庑殿与正脊",
        "后三宫·连台收口与栏端",
    ]
)
