"""Check delivered Baohe meshes including open bays on both sides."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from court_test import Review, bounds, near


class Hall(Review):
    def members(self):
        return list(bpy.data.collections["A0_保和殿减柱与陈设"].objects)


r = Hall(10)
o = r.objects
r.inventory(lambda a: "保和·金砖" if a["类别"] in ("金柱", "地平") else "保和·地平")
r.clearances([a for a in r.members() if "承点" in a])
for k, n in [("金柱", 10), ("天花", 540), ("槅扇", 60), ("板门", 4), ("地屏", 7), ("雕龙", 7)]:
    items = [a for a in r.members() if a.get("类别") == k]
    r.check(
        k, "数量与可见性", len(items), len(items) == n and all(not a.hide_render for a in items)
    )
for s in [-1, 1]:
    for i in range(10):
        x = -24 + 48 * i / 9
        y = 40 + 12 * s
        foot = r.level("OuterCourt_marble", x, y, 9, -0.6)
        post = r.level("OuterCourt_red_wood", x, y, 8.63, 0.12)
        r.check("原檐柱", "柱础衔接", (x, y, foot, post), near(foot, 8.68) and near(post, 8.68))
    for j in [-1, 0, 1]:
        x = j * 48 / 9
        name = f"保和·接阶{s}_{j}"
        levels = [r.level(name, x, 40 + s * (12.8 + q), 8.63, -0.76) for q in [0.21, 0.64]]
        r.check(name, "前后踏跺", levels, levels == [8.4, 8.2])
    for i in range(8):
        x = -24 + (i + 1) * 48 / 9
        y = 40 + 7.2 * s
        skip = s == -1 and 0 < i < 7
        # The surviving shafts have couplets and partitions in front.
        # Probe the actual shaft, but test absence against the complete hall.
        key = f"保和金柱·{s}_{i}"
        probes = []
        for h in (9.2, 11.4, 13.73):
            a, b = (x, y - 1, h), (x, y + 1, h)
            if skip:
                probes.append(r.first(a, b))
            else:
                contact = r.cast(key, a, b)
                probes.append(key if contact is not None and 0.35 < y - contact.y < 0.40 else "")
        r.check(
            "减柱",
            f"X={x} Y={y}",
            probes,
            (key not in o if skip else key in o)
            and all(not a if skip else a.startswith("保和金柱") for a in probes),
        )
    for j in [-1, 0, 1] if s < 0 else [0]:
        hits = [
            r.first((x + j * 48 / 9, 40 + s * 14, z), (x + j * 48 / 9, 40 + s * 7.98, z))
            for x in [-0.54, 0, 0.54]
            for z in [8.76, 10.2, 12.8]
        ]
        r.check("入口", (s, j), hits, not any(hits))
    hits = [r.first((s * 16, 40, z), (s * 21, 40, z)) for z in [9, 10, 11.83]]
    r.check("暖阁", s, hits, not any(hits))
for y in [33.55, 36, 38.5, 40.75]:
    for z in [9.26, 10.6, 13.32]:
        hit = r.first((-17.5, y, z), (17.5, y, z))
        r.check("宴仪横向净空", (y, z), hit, not hit)
for i in range(1, 7):
    name = "保和·天花梁" + str(i)
    bb = bounds(o[name])
    r.check(name, "进深及底高", bb, bb[1][1] - bb[1][0] > 18.7 and near(bb[2][0], 15.181))
for k, t in [
    ("御额", "皇建有極"),
    ("上联", "祖訓昭垂我後嗣子孫尚克欽承有永"),
    ("下联", "天心降鑒惟萬方臣庶當思容保無疆"),
]:
    a = o["保和·" + k + "题字"]
    r.check(k, "题文与字面", a["题文"], a["题文"] == t and len(a.data.polygons) > 100)
for name in ["保和南", "保和北", "暖阁门"]:
    r.hinges(name)
r.finish(
    [
        "保和·御额题字",
        "保和·地平",
        "保和·御座",
        "保和·金砖",
        "保和·东暖阁毗卢帽与隔墙",
        "保和金柱·1_4",
    ]
)
