import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from court_test import Review, bounds, near

r = Review(7)
objs = r.objects


def support(o):
    name = o.name
    if name.startswith("御案·"):
        return "养心·御案"
    if name.startswith("养心·熏炉"):
        return name.replace("熏炉", "香几")
    if name in ("养心·宝座", "养心·御案") or name.startswith("养心·香几"):
        return "养心·地平"
    if name.startswith(("养心明灯", "养心暖阁帘")):
        return "养心·罩枋与平顶"
    if name == "养心·炕桌":
        return "养心·西南炕"
    if name == "养心·法帖书匣":
        return "养心·炕桌"
    if name.startswith("养心·西阁案") and name != "养心·西阁案":
        return "养心·西阁案"
    if name.startswith("养心·东案瓶"):
        return "养心·东长几"
    if "格·" in name or "随墙格" in name and name.count("·") == 2:
        return name.rsplit("·", 1)[0]
    if name.startswith("养寝床帘"):
        return "养寝·架子床" + name.split("·")[1]
    if name.startswith(("养寝宫灯", "养寝门帘")):
        return "养寝·隔断梁顶"
    if name.startswith("养寝·床几瓷"):
        return name.replace("瓷", "")
    if name.startswith("养寝"):
        return "InnerCourt_marble"
    return "养心殿·前殿隔扇及梁枋"


r.inventory(support)
r.check(
    "养心殿", "合并内景残留", "V10_Interior_Yangxin" in objs, "V10_Interior_Yangxin" not in objs
)
r.check(
    "匾文",
    "右起",
    objs["Plaque_ZhongZhengRenHe"].data.body,
    objs["Plaque_ZhongZhengRenHe"].data.body == "和仁正中",
)
for prefix, num in [
    ("养寝·架子床", 2),
    ("养寝床帘", 2),
    ("御案·毛笔", 2),
    ("养心座后槅", 4),
    ("养心前槅", 42),
]:
    found = [o for o in r.members() if o.name.startswith(prefix)]
    r.check(prefix, "实物计数", len(found), len(found) == num)
for x in (-0.6, 0, 0.6):
    for a, b, z in [(187, 201, 3.3), (210, 229, 3)]:
        name = r.first((-98 + x, a, z), (-98 + x, b, z))
        r.check("前后过门", str((x, a, b)), name, not name)
    name = r.first((-98 + x, 198.2, 3.3), (-98, 207.22, 3.45))
    r.check("原机位", str(x), name, name.startswith("养心·宝座"))
for y, name, h in [
    (196, "养心殿·偏西两间抱厦", 1.75),
    (203, "养心殿·前殿隔扇及梁枋", 1.87),
    (210, "养心殿·前殿隔扇及梁枋", 1.87),
    (212, "养心·罩枋与平顶", 1.751),
    (214, "InnerCourt_marble", 1.6),
    (223, "InnerCourt_marble", 1.6),
]:
    z = r.level(name, -98, y, 2, -0.85)
    r.check("轴线标高", str(y), z, near(z, h))
for s in (-1, 1):
    name = "御案·毛笔" + str(s)
    x = objs[name].location.x
    pen = r.level(name, x, 205.034, 3.23, 0.121)
    rest = r.level("御案·玉笔架", x, 205.034, 3.31, -0.134)
    r.check(name, "笔架与笔杆Z", (rest, pen), near(rest, pen, 0.002))
for o in r.members():
    if o.get("类别") == "架子床":
        z = bounds(o)[2][1]
        ceiling = r.level("养寝·隔断梁顶", o.location.x, o.location.y, z + 0.001, 3)
        r.check(o.name, "床顶至天花", (z, ceiling), ceiling and ceiling - z > 1)
r.clearances(
    [
        o
        for o in r.members()
        if o.get("类别")
        in (
            "书格",
            "案几",
            "架子床",
            "榻",
            "宫灯",
            "御座",
            "青花瓷",
            "掐丝珐琅",
            "砚台",
            "折奏",
            "印盒",
            "线装书",
            "熏炉",
            "笔架",
        )
    ]
)
r.hinges("养")
r.finish(
    ["养心·御案", "御案·展开折本", "养心·宝座", "养寝·架子床1", "养心·西南炕", "养寝·随墙格-1"]
)
