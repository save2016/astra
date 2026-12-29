import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from court_test import Review, bounds, csvfile, near

r = Review(6)
objs = r.objects
r.check(
    "原内景", "移除合并件", "V10_Interior_Qianqing" in objs, "V10_Interior_Qianqing" not in objs
)


def support(o):
    name = o.name
    k = o["类别"]
    if k == "檐柱":
        return "InnerCourt_marble"
    if k == "宫灯":
        return "乾清·平顶梁架"
    if k == "帷幔":
        return "乾清罩·" + name.split("·")[1]
    if k == "熏炉":
        return name.replace("铜炉", "香几")
    if k == "图史与仪器":
        return name.replace("图史仪器", "图史案")
    if k in ["御座", "座屏"] or ("香几" in name or "足踏" in name):
        return "乾清·地平"
    return "乾清·金砖"


r.inventory(support)
columns = []
for o in r.members():
    if not o.name.startswith("乾清柱·"):
        continue
    x, y, z = o.location
    top = bounds(o)[2][1]
    hit = r.level("乾清·平顶梁架", x, y, top - 0.04, 0.08)
    a, b = [r.cast(o.name, (x + s, y, z + 0.56), (x, y, z + 0.56)).x for s in (-1, 1)]
    values = [round(i, 5) for i in (x, y, z, b - a, top)]
    columns.append([o.name, *values, hit])
    r.check(
        o.name,
        "柱心、直径、承梁",
        (*values, hit),
        near(top, hit) and 0.75 < b - a < 0.76 and near(x, (a + b) / 2),
    )
csvfile("乾清柱网", ["柱", "X", "Y", "础底", "直径", "柱顶", "梁底"], columns)
r.check(
    "面阔九间进深五间",
    "减去明间前金柱两根",
    len(columns),
    len(columns) == 58 and all(f"乾清柱·3-{i}" not in objs for i in (5, 6)),
)
for y, low in [
    (184, 2.5),
    (187, 2.6),
    (191.8, 3.15),
    (194.2, 3.15),
    (219, 2.6),
    (223, 2.6),
    (224.32, 2.6),
]:
    obj = "乾清·前后接阶与槛" if y > 224 else "InnerCourt_marble"
    z = r.level(obj, 0.013, y, 4, -2)
    r.check("轴线", str(y), z, near(z, low))
for s in [-1, 1]:
    for j in range(3):
        y = 205 + s * (13.3 + 0.37 * (j + 0.5))
        z = r.level("乾清·前后接阶与槛", 0.05, y, 4, -2)
        r.check("内阶", str(y), z, near(z, 2.6 + 0.55 * (3 - j) / 3))
    z = r.level("乾清·前后接阶与槛", 0.05, 205 + s * 9.45, 4, -2)
    r.check("槛", str(s), z, near(z, 3.418))
for x in [-0.51, 0, 0.51]:
    for y1, y2 in [(164, 203), (209, 225)]:
        hit = r.first((x, y1, 4.859), (x, y2, 4.859))
        r.check("前后通行", str((x, y1, y2)), hit, not hit)
for x in [-0.56, 0, 0.56]:
    hit = r.first((x, 194.2, 5.2), (0, 206.6, 4.97))
    r.check("原机位横移", str(x), hit, hit.startswith("乾清·御座"))
for x in (-6.25, 6.25):
    hits = [
        r.first((x + i * 0.018, 194.6, 6.765), (x + i * 0.018, 196.47, 6.765)) for i in range(31)
    ]
    r.check(
        "格心", "透光射线与命中 " + str(x), (hits.count(""), len(hits)), 0 < hits.count("") < 31
    )
r.check(
    "正大光明",
    "右起读序",
    objs["Plaque_ZhengDaGuangMing"].data.body,
    objs["Plaque_ZhengDaGuangMing"].data.body == "明光大正",
)
r.clearances(
    [
        o
        for o in r.members()
        if o.get("类别") in ("座屏", "熏炉", "案几", "图史与仪器", "御座", "宫灯", "内柱")
    ]
)
r.hinges("乾清")
r.finish(["乾清·地平", "乾清·内匾框", "乾清柱·4-5", "乾清灯·1-0", "乾清屏·3", "乾清·御座"])
