"""Read the two saved scenes. CSV coordinates are in world metres unless marked local."""

import csv
import sys
from collections import Counter
from itertools import combinations, pairwise
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT

records = []


def check(obj, what, reading, expected):
    records.append((obj, what, str(reading), "通过" if expected else "失败"))
    if not expected:
        print("FAIL", obj, what, str(reading)[:230])


def log(name, columns, rows):
    with (ROOT / "logs" / name).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def load(path):
    global scene, graph, objs, trees
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    objs = {o.name: o for o in scene.objects}
    trees = {}


def tree(o):
    if o.data not in trees:
        trees[o.data] = BVHTree.FromObject(o, graph)
    return trees[o.data]


def hit(bvh, a, b):
    direction = Vector(b) - Vector(a)
    return bvh.ray_cast(a, direction.normalized(), direction.length)[0]


def cast(o, a, b):
    inv = o.matrix_world.inverted()
    p = hit(tree(o), inv @ Vector(a), inv @ Vector(b))
    return None if p is None else o.matrix_world @ p


def point(p):
    return tuple(round(c, 4) for c in p)


def ways():
    sections = []
    slabs = [o for k, o in objs.items() if k.endswith("·御路石")]
    check("三殿", "御路分石数量", len(slabs), len(slabs) == 8)
    for slab in sorted(slabs, key=lambda o: o.name):
        label = slab.name
        bvh = tree(slab)
        w, h = slab["width"], slab["length"]
        origin = slab.matrix_world
        heel = origin @ Vector((0, 0, 0))
        crest = origin @ Vector((0, h, 0))
        support = objs[label.replace("御路石", "踏跺与垂带")]
        check(
            label,
            "坡脚、坡顶世界坐标",
            (point(heel), point(crest)),
            crest.z > heel.z
            and abs(
                crest.z - (8.4 if label.startswith("中和") else 8 * (support["level"] + 1) / 3)
            )
            < 0.0002,
        )
        if label == "保和殿北·下层·御路石":
            # The plumb end faces make the buried back project beyond the exposed length.
            rim = [
                v.co.y
                for v in slab.data.vertices
                if abs(v.co.x + w / 2) < 0.0001 and abs(v.co.z) < 0.0001
            ]
            measured = max(rim) - min(rim)
            check(
                label,
                "露明斜长和宽度 m",
                (round(measured, 3), round(slab.dimensions.x, 3)),
                abs(measured - 16.57) < 0.001 and abs(slab.dimensions.x - 3.07) < 0.001,
            )
        for x in (-0.29 * w, 0, 0.29 * w):
            heights = []
            contacts = []
            for j in range(121):
                y = 0.001 + (h - 0.002) * j / 120
                surface = hit(bvh, (x, y, 0.65), (x, y, -0.03))
                assert surface is not None, (label, j, x)
                heights.append(surface.z)
                world = origin @ surface
                sections.append(
                    [label, round(x, 4), round(y, 4), *point(world), round(surface.z, 5)]
                )
                if j in (3, 60, 117):
                    p = origin @ Vector((x, y, 0))
                    back = cast(slab, (p.x, p.y, p.z - 3), (p.x, p.y, p.z - 0.01))
                    seat = cast(support, (p.x, p.y, p.z - 0.001), (p.x, p.y, p.z - 3))
                    contacts.append(round(seat.z - back.z, 4) if back and seat else None)
            check(
                label,
                f"法向起伏 X={x:.3f}，谷峰 m",
                (round(min(heights), 4), round(max(heights), 4)),
                max(heights) - min(heights) > 0.012 and max(heights) < 0.55,
            )
            check(
                label,
                f"石底承托 X={x:.3f}，下中上 m",
                contacts,
                all(c is not None and -0.001 <= c <= 0.025 for c in contacts),
            )
        del trees[slab.data]
    log("御路剖线.csv", ["对象", "局部横距", "斜面里程", "X", "Y", "Z", "离基面法向高"], sections)
    for o in sorted((o for o in objs.values() if "steps" in o), key=lambda o: o.name):
        levels = []
        d = o["run"]
        n = o["steps"]
        low = o["level"] * 8 / 3
        for k in range(n):
            y = (k + 0.5) * d / n
            x = o["half"] * 0.67
            point1 = hit(tree(o), (x, y, 10), (x, y, -1))
            levels.append(round(point1.z, 4))
        rises = [b - a for a, b in pairwise([low] + levels)]
        check(
            o.name,
            "踏面数、最小及最大级高、终点高程 m",
            [n, round(min(rises), 4), round(max(rises), 4), levels[-1]],
            min(rises) > 0 and max(rises) < 0.23 and abs(levels[-1] - low - 8 / 3) < 0.001,
        )
    for o in sorted(
        (o for o in objs.values() if o.name.startswith("中和殿") and "·踏跺" in o.name),
        key=lambda o: o.name,
    ):
        z = [round(hit(tree(o), (1.22, y, 9), (1.22, y, 7)).z, 3) for y in (0.22, 0.90)]
        check(o.name, "侧踏步标高 m", z, z == [8.2, 8.4])


def drains():
    core = objs["三台连座与转角栏板"]
    spouts = sorted(
        [o for o in objs.values() if o.name.startswith("螭首_")], key=lambda o: o.name
    )
    check("三台", "螭首数", len(spouts), len(spouts) == 1142)
    rows = []
    pier_points = {point(o.location) for o in objs.values() if o.name.startswith("望柱_")}
    stage = Counter()
    for o in spouts:
        T = o.matrix_world
        level = int(o.name.split("_")[1])
        # A falling path from above the deck to the free end, through three lanes.
        post = objs["望柱" + o.name[2:]]
        assert (post.location - o.location).length < 0.001
        block = []
        for x in (-0.025, 0, 0.025):
            line = [
                (x, 0.35, 0.032),
                (x, 0.18, -0.061),
                (x, -0.214, -0.131),
                (x, -0.75, -0.191),
                (x, -1.21, -0.241),
            ]
            for a, b in pairwise(line):
                A, B = T @ Vector(a), T @ Vector(b)
                if (
                    hit(tree(o), a, b) or hit(tree(post), a, b) or hit(tree(core), A, B)
                ) is not None:
                    block.append((x, a))
        # Confirm a floor, top and cheeks, rather than reporting a completely absent outlet as open.
        walls = [
            hit(tree(o), (0, -0.75, -0.191), p)
            for p in [
                (0, -0.75, 0.13),
                (0, -0.75, -0.54),
                (0.32, -0.75, -0.191),
                (-0.32, -0.75, -0.191),
            ]
        ]
        entry = T @ Vector((0, 0.35, 0.032))
        exit_pt = T @ Vector((0, -1.16, -0.236))
        floor = hit(tree(core), T @ Vector((0, 0.18, 0.02)), T @ Vector((0, 0.18, -0.45)))
        ok = (
            not block
            and all(k is not None for k in walls)
            and floor is not None
            and exit_pt.z < floor.z < entry.z
        )
        rows.append(
            (o.name, level, *point(entry), *point(exit_pt), len(block), "通过" if ok else "失败")
        )
        stage[level] += int(ok)
    log(
        "螭首通道.csv",
        ["对象", "层", "入口X", "入口Y", "入口Z", "出口X", "出口Y", "出口Z", "阻断数", "判定"],
        rows,
    )
    for i in (1, 2, 3):
        count = sum(r[1] == i for r in rows)
        check(
            "三台",
            f"{i}层入口、咽喉、出水口",
            f"{stage[i]}/{count}",
            stage[i] == count and count > 0,
        )
    panels = [o for o in objs.values() if o.name.startswith("栏板_")]
    missed = []
    for o in panels:
        dims = o.matrix_world
        end = 0.5 + 0.136 / o.scale.x
        for dx in (-end, end):
            point1 = dims @ Vector((dx, 0, 0))
            if not any(
                (point1 - Vector(p)).length < 0.001 for p in close_posts(point1, pier_points)
            ):
                missed.append(o.name)
        if hit(tree(o), (0, 0.4, 0.055), (0, -0.4, 0.055)) is not None:
            missed.append(o.name)
    check(
        "三台",
        "板端与望柱、板下漏孔",
        f"{len(panels)} 跨，异常 {len(missed)} {missed[:3]}",
        not missed,
    )
    check(
        "三台",
        "栏板和螭首分别共享网格",
        len({o.data for o in panels + spouts}),
        len({o.data for o in panels + spouts}) == 2,
    )
    for sign in (-1, 1):
        a = (sign * 15.6, -15, 8.53)
        b = (sign * 17.3, -15, 8.53)
        barrier = scene.ray_cast(graph, a, (sign, 0, 0), distance=1.7)
        check(
            "中和殿",
            f"X方向 {sign} 门外临边防护",
            barrier[4].name if barrier[0] else "",
            barrier[0] and barrier[4].name.startswith(("栏板", "望柱")),
        )
        p = (sign * 15.6, -21.5, 8.5)
        clear = scene.ray_cast(graph, p, (sign, 0, 0), distance=2)
        check("连台", f"X方向 {sign} 偏南接阶开口", clear[0], not clear[0])


def close_posts(pos, points):
    return (p for p in points if abs(p[0] - pos.x) < 0.002 and abs(p[1] - pos.y) < 0.002)


def objects():
    pieces = sorted([o for o in scene.objects if "器类" in o], key=lambda o: o.name)
    counts = Counter(o["器类"] for o in pieces)
    for kind, count in [
        ("鼎式香炉", 18),
        ("铜鹤", 2),
        ("铜龟", 2),
        ("日晷", 1),
        ("嘉量", 1),
        ("铜缸", 4),
    ]:
        check(kind, "工程中独立可编辑对象", counts[kind], counts[kind] == count)
    bounds = {}
    inventory = []
    for o in pieces:
        metal_contacts(o)
        T = o.matrix_world
        corners = [T @ Vector(p) for p in o.bound_box]
        lo = Vector([min(p[i] for p in corners) for i in range(3)])
        hi = Vector([max(p[i] for p in corners) for i in range(3)])
        bounds[o.name] = (lo, hi)
        contacts = []
        # Measure the stone seat against the actual ground / terrace and then
        # the metal itself against the profiled seat.
        expected = (
            0
            if o["器类"] == "铜缸"
            else (8 * ("下中上".index(o.name[-2]) + 1) / 3 if o["器类"] == "鼎式香炉" else 8)
        )
        check(o.name, "世界座底与目标台面 m", round(lo.z, 3), abs(lo.z - expected) < 0.001)
        support = objs["宫城地坪与金水河岸" if o["器类"] == "铜缸" else "三台连座与转角栏板"]
        for dx, dy in [(0, 0), (-0.33, 0.25), (0.33, -0.25)]:
            p = T @ Vector((dx, dy, 0))
            foot = cast(o, (p.x, p.y, p.z - 0.061), (p.x, p.y, p.z + 0.12))
            deck = cast(support, (p.x, p.y, p.z + 0.13), (p.x, p.y, p.z - 0.15))
            contacts.append(round(foot.z - deck.z, 5) if foot and deck else None)
        check(
            o.name,
            "座底减地面标高 m",
            contacts,
            all(c is not None and abs(c) < 0.001 for c in contacts),
        )
        check(
            o.name,
            "中轴净空与左右位置",
            point(o.location),
            min(abs(hi.x), abs(lo.x)) > 2.7 and (o.location.x > 0) == ("东" in o.name),
        )
        inventory.append(
            [
                o.name,
                o["器类"],
                *point(o.location),
                round(hi.z - lo.z, 3),
                round(o.rotation_euler.z, 4),
                o["依据"],
            ]
        )
    log(
        "月台器物清单.csv",
        ["物件", "类别", "X", "Y", "座底Z", "通高", "绕Z转角弧度", "定位依据"],
        inventory,
    )
    clashes = []
    for a, b in combinations(bounds, 2):
        x, y = bounds[a]
        u, v = bounds[b]
        if all(min(y[i], v[i]) > max(x[i], u[i]) for i in range(3)):
            clashes.append((a, b))
    check("月台", "不同器物世界包围盒相交", clashes, not clashes)


def compare():
    return [
        (k, point(objs[k].location), point(objs[k].dimensions))
        for k in [
            "铜鹤·东",
            "嘉量·西",
            "保和殿北·下层·御路石",
            "中和殿南·御路石",
            "螭首_1_00_4_03",
            "三台连座与转角栏板",
        ]
    ]


def metal_contacts(o):
    """Sample the actual metal feet and stone under them, in object space."""
    from math import cos, pi, sin

    kind = o["器类"]
    if kind == "日晷":
        # Stone disk with a bronze gnomon. Check the tilted polar axis.
        ray = Vector((0, 0.767, 0.642))
        before = Vector((0, 0, 2.09)) - ray * 0.8
        after = Vector((0, 0, 2.09)) + ray * 0.8
        p = hit(tree(o), before, after)
        q = hit(tree(o), after, before)
        length = (p - q).length if p and q else 0
        check(o.name, "晷针沿极轴的首尾间距 m", round(length, 3), 1.32 < length < 1.43)
        return
    if kind == "鼎式香炉":
        samples = [(0.304 * cos(a), 0.304 * sin(a), 0.60) for a in (-pi / 2, pi / 6, 5 * pi / 6)]
    elif kind == "铜龟":
        samples = [(0.395 * s, 0.462 * t * 1.132, 0.81) for s in (-1, 1) for t in (-1, 1)]
    elif kind == "铜鹤":
        samples = [(0.113 * s, 0.013, 0.74) for s in (-1, 1)]
    elif kind == "铜缸":
        samples = [(x, 0, 0.46) for x in (-0.48, 0, 0.48)]
    else:
        samples = [(x, 0, 0.87) for x in (-0.21, 0, 0.21)]
    pts = [v.co.copy() for v in o.data.vertices]
    metal = []
    stone = []
    for f in o.data.polygons:
        slot = o.material_slots[f.material_index].name
        if "铜" in slot:
            metal.append(list(f.vertices))
        elif "汉白玉" in slot:
            stone.append(list(f.vertices))
    metal_tree = BVHTree.FromPolygons(pts, metal)
    seat_tree = BVHTree.FromPolygons(pts, stone)
    distances = []
    for x, y, z in samples:
        above = (x, y, z + 0.08)
        below = (x, y, z - 0.08)
        base = hit(metal_tree, below, above)
        top = hit(seat_tree, above, below)
        distances.append(round(base.z - top.z, 5) if base and top else None)
    check(
        o.name,
        "金属与石座接触差 m",
        distances,
        all(v is not None and abs(v) < 0.002 for v in distances),
    )


def approaches():
    core = objs["三台连座与转角栏板"]
    levels = []
    for name in ("太和殿南", "保和殿北"):
        for i, s in enumerate("下中上"):
            label = name + "·" + s + "层"
            o = objs[label + "·踏跺与垂带"]
            m = o.matrix_world
            z = (i + 1) * 8 / 3
            for end, height in [(o["run"] + 0.10, z), (-0.1, z - 8 / 3)]:
                receiver = core if height > 0.01 else objs["宫城地坪与金水河岸"]
                hits = []
                for x in (-3.25, 0, 3.25):
                    p = m @ Vector((x, end, height))
                    q = cast(receiver, p + Vector((0, 0, 0.08)), p - Vector((0, 0, 0.15)))
                    hits.append(round(q.z - height, 4) if q else None)
                check(
                    label,
                    "平台衔接高差 m " + ("坡顶" if end > 0 else "坡脚"),
                    hits,
                    all(v is not None and abs(v) < 0.005 for v in hits),
                )
            for sign in (-1, 1):
                a = m @ Vector((sign * 3.75, o["run"] + 0.6, z + 0.87))
                b = m @ Vector((sign * 3.75, o["run"] - 0.6, z + 0.87))
                delta = b - a
                levels.append(
                    not scene.ray_cast(graph, a, delta.normalized(), distance=delta.length)[0]
                )
    check("南北主阶", "六段踏步两侧落地处无横栏", sum(levels), all(levels))


def rail_joints():
    for i in range(3):
        rails = [o for o in objs.values() if o.name.startswith(f"栏板_{i + 1}_")]
        posts = [o for o in objs.values() if o.name.startswith(f"望柱_{i + 1}_")]
        nearest = KDTree(len(posts))
        for k, post in enumerate(posts):
            nearest.insert(post.location, k)
        nearest.balance()
        # A rounded coordinate can split one physical post at a half-centimetre
        # boundary. Assign endpoints to the actual shaft with a 1 mm residual limit.
        count = Counter()
        residual = 0
        for o in rails:
            half = 0.5 + 0.136 / o.scale.x
            for direction in (-1, 1):
                pos = o.matrix_world @ Vector((direction * half, 0, 0))
                _, k, distance = nearest.find(pos)
                residual = max(distance, residual)
                count[k] += 1
        check(
            "第" + str(i + 1) + "层",
            "板端最大对位误差 m、未连接柱数",
            (round(residual, 6), len(posts) - len(count)),
            residual < 0.001 and len(posts) == len(count),
        )
        # Five south, three north and two offset side flights each have two free ends.
        degrees = Counter(count.values())
        check(
            "第" + str(i + 1) + "层",
            "连续节点数、开口端数、异常岔点数",
            (degrees[2], degrees[1], sum(v for k, v in degrees.items() if k > 2)),
            degrees[1] == 20 and max(degrees) == 2,
        )


load(PALACE)
ways()
approaches()
rail_joints()
drains()
objects()
a = compare()
load(CITY)
for p, q in zip(a, compare(), strict=True):
    check("北京城链接", p[0], q[1:], p == q and bool(objs[p[0]].library))
log("第四批石作复测.csv", ["对象", "检查", "读数", "判定"], records)
print(len(records), "checks", sum(r[-1] == "失败" for r in records), "failed")
assert all(r[-1] == "通过" for r in records)
