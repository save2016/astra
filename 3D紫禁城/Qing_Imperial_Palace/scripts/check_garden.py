"""Check both stair traverses and the open garden gate in the actual linked model."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from court_test import Review, bounds, csvfile, near, vals

r = Review(8)
o = r.objects
rows = []
for side, s in [("西", -1), ("东", 1)]:
    name = "堆秀·" + side + "磴道"
    data = list(o[name]["踏心"])
    r.check(name, "踏步数", len(data) // 3, len(data) == 150)
    for j, (x, y, z) in enumerate(zip(data[::3], data[1::3], data[2::3])):
        z0 = (j + 1) * 0.198
        offsets = [(0, d) if 18 <= j < 32 else (d, 0) for d in (-0.36, 0, 0.36)]
        measured = [r.level(name, x + a, y + b, z0 + 0.18, -0.31) for a, b in offsets]
        clear = [
            r.first((x + a, y + b, z0 + 0.021), (x + a, y + b, z0 + 1.9)) for a, b in offsets
        ]
        rows.append((side, j + 1, *vals((x, y, z)), *measured, " ".join(k for k in clear if k)))
        r.check(
            name,
            f"第{j + 1}踏高程与三线净高1.90",
            (measured, clear),
            all(near(k, z0) for k in measured) and not any(clear),
        )
    for x, y, z in [(11.6, 437.05, 3.564), (5.3, 437.05, 6.336), (5.3, 444.31, 9.9)]:
        h = r.level(name, 48 + x * s, y, z + 0.1, -0.2)
        screen = r.first((48 + x * s, y, z + 0.05), (48 + x * s, y, z + 1.9))
        r.check(name, "转折平台" + str((x, y)), (h, screen), near(h, z) and not screen)
    screen = r.first((48 + s * 5.3, 444.31, 10.57), (48 + s * 3.12, 444.31, 10.57))
    r.check(name, "上亭转入", screen, not screen)
    for y in (438.5 - 2.34, 438.5 + 2.34):
        x = 48 + s * 2.34
        base = r.level("堆秀·岩洞与亭基", x, y, 10.02, -0.24)
        foot = r.level("御景·四柱与梁枋", x, y, 9.84, 0.122)
        r.check("御景亭", f"柱脚 {x},{y}", (base, foot), near(base, 9.9) and near(foot, 9.9))
    wing = "天一·朱扉" + str(s)
    studs = sum(1 for p in o[wing].data.polygons if len(p.vertices) == 8)
    r.check(wing, "门钉端盖数量", studs, studs == 162)
    hit = r.first((s * 18, 382, 1.812), (s * 26, 382, 1.812))
    r.check("钦安院", "东西便门" + side, hit, not hit)
    for i in range(3):
        y = 368 + s * (3.9 + 0.36 * (i + 0.5))
        z = r.level("天一·券门影壁", 0, y, 0.84, -0.743)
        r.check("天一门", "阶高" + str(y), z, near(z, 0.70 - 0.18 * i))
csvfile(
    "堆秀山东西磴道", ["方向", "级", "X", "Y", "设计Z", "左侧Z", "中心Z", "右侧Z", "阻挡"], rows
)
for x in (-0.6, 0, 0.6):
    for a, b, z in [(339, 363, 1.79), (363, 373, 2.24), (373, 382, 1.69)]:
        name = r.first((x, a, z), (x, b, z))
        r.check("御园轴线", str((x, a, b)), name, not name)
    hit = r.first((48 + x, 428.6, 1.6), (48 + x, 436.5, 1.6))
    r.check("堆秀洞", f"净深至Y436.5 X偏{x}", hit, not hit)
z = r.level("堆秀·洞顶石作", 48, 433.97, 2.5, 2)
r.check("堆秀洞", "中央顶托下皮", z, near(z, 3.406))
r.check(
    "御景亭",
    "四面槅扇",
    len([m for m in r.members() if m.name.startswith("御景槅")]),
    len([m for m in r.members() if m.name.startswith("御景槅")]) == 16,
)
roof = o["御景·绿瓦黄剪边"]
from roofs import JADE, TILE

mats = [roof.material_slots[f.material_index].name for f in roof.data.polygons]
r.check(
    "御景亭",
    "绿色面与黄瓦剪边",
    (mats.count(JADE), mats.count(TILE)),
    mats.count(JADE) > mats.count(TILE) > 0,
)
for j in range(15):
    tree = o[f"柏·{j:02}"]
    x, y, z = tree.location
    a = r.level(tree.name, x, y, -0.08, 0.5)
    h = bounds(tree)[2][1]
    r.check(tree.name, "根盘底高与冠顶", vals((a, h)), near(a, 0) and h > 7.7)
for j in range(19):
    for s in (-1, 1):
        x, y = s * 2.284, 351.02 + (j - 9) * 1.245
        level = r.level("御园·花石子", x, y, 0.318, -0.238)
        base = r.level("ImperialGarden_royal_walkway", x, y, 0.212, -0.137)
        r.check(
            "花石子", f"{s}排第{j + 1}组", (base, level), near(base, 0.16) and near(level, 0.209)
        )
r.finish(["天一·券门影壁", "御园·花石子", "御景·绿瓦黄剪边", "堆秀·叠石", "堆秀·东磴道", "柏·00"])
