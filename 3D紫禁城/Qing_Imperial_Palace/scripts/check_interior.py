"""Read the finished files, sample geometry in world metres and leave both files untouched."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT

checks = []
pillars = []
feet = []


def write(name, head, rows):
    with (ROOT / "logs" / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head] + rows)


def test(label, what, result, ok):
    checks.append([label, what, result, "通过" if ok else "失败"])
    if not ok:
        print("FAIL", label, what, result)


def read(file):
    global objects, graph, scene, trees
    bpy.ops.wm.open_mainfile(filepath=str(file), use_scripts=False, load_ui=False)
    scene = bpy.context.scene
    objects = scene.objects
    graph = bpy.context.evaluated_depsgraph_get()
    trees = {}


def ray(o, p, q):
    if o.data not in trees:
        trees[o.data] = BVHTree.FromObject(o, graph)
    I = o.matrix_world.inverted()
    a = I @ Vector(p)
    v = I @ Vector(q) - a
    hit = trees[o.data].ray_cast(a, v.normalized(), v.length)[0]
    return o.matrix_world @ hit if hit is not None else None


def height(o, x, y, z, dz):
    p = ray(o, (x, y, z), (x, y, z + dz))
    return round(p.z, 5) if p is not None else None


def first(a, b):
    d = Vector(b) - Vector(a)
    result = scene.ray_cast(graph, Vector(a), d.normalized(), distance=d.length)
    return result[4].name if result[0] else ""


def near(a, b, eps=0.00015):
    return a is not None and abs(a - b) < eps


def spans(o):
    vs = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return [(min(k), max(k)) for k in zip(*vs)]


def names(prefix):
    return sorted(o.name for o in objects if o.name.startswith(prefix))


def point(p):
    return tuple(round(k, 5) for k in p)


def columns():
    # Test axes from the recorded ratios, not the generator's X and Y globals.
    xref = [
        sign * w * 60 / 186.95
        for sign in (-1, 1)
        for w in (13.175, 30.475, 47.775, 65.075, 82.375, 93.475)
    ]
    for r, off in enumerate(
        [
            -16,
            -40.695 * 32 / 103.59,
            -17.425 * 32 / 103.59,
            17.425 * 32 / 103.59,
            40.695 * 32 / 103.59,
            16,
        ]
    ):
        for j, x in enumerate(sorted(xref)):
            side = j in (0, 11) and r not in (0, 5)
            outer = side or r in (0, 5)
            gold = j in (5, 6) and r in (2, 3, 4)
            tag = f"{r + 1:02}-{j + 1:02}"
            name = (
                "太和殿·檐间围护与侧柱"
                if side
                else ("檐柱" if outer else "盘龙金柱" if gold else "内朱柱") + "·" + tag
            )
            ob = objects[name]
            y = -75 + (-16 + r * 6.4 if side else off)
            bottom = 8.55 if outer else 8.67
            top = 17.03 if outer else 20.64

            # Intersect both sides of the shaft above the foot ring.
            def line(i, sg, x=x, y=y, bottom=bottom, ob=ob):
                pt = Vector((x, y, bottom + 0.57))
                start = pt.copy()
                start[i] += sg
                return ray(ob, start, pt)[i]

            hits = [[line(i, s) for s in (-1, 1)] for i in (0, 1)]
            ax, ay = [sum(t) / 2 for t in hits]
            width = hits[0][1] - hits[0][0]
            dx = ax - x
            dy = ay - y
            floor = objects["OuterCourt_marble" if outer else "金砖地坪"]
            floor_z = height(floor, ax + 0.043, ay + 0.053, bottom + 0.061, -0.2)
            z0 = height(ob, ax, ay, bottom - 0.15, 0.3)
            z1 = height(ob, ax, ay, top + 0.1, -0.23)
            # Probe the structural cap directly above the post axis.
            # The outward decorated fascia sits below the cap.
            cap = height(objects["太和殿·承顶梁架"], ax, ay, top - 0.05, 0.27)
            values = point([ax, ay, width, z0, z1, dx, dy, ay + 75 - off])
            pillars.append([tag, name, *values, floor_z, cap])
            test(
                tag,
                "柱心、柱径、底顶与承托",
                (*values, floor_z, cap),
                abs(dx) < 0.0002
                and abs(dy) < 0.0002
                and near(width, 1 if gold else 0.94 if not outer else 0.9, 0.005)
                and near(z0, bottom)
                and near(floor_z, bottom)
                and near(z1, top + (0.04 if side else 0))
                and cap is not None
                and near(cap, z1),
            )
            if gold:
                dragon = objects["沥粉云龙·" + tag]
                radii = [v.co.xy.length for v in dragon.data.vertices]
                test(
                    tag,
                    "沥粉径向范围和朝向",
                    point([min(radii), max(radii), dragon.rotation_euler.z]),
                    min(radii) < 0.5 < max(radii) < 0.63 and dragon.rotation_euler.z * x < 0,
                )
    write(
        "太和殿柱网",
        [
            "列号",
            "对象",
            "中心X",
            "中心Y",
            "直径",
            "底Z",
            "顶Z",
            "工程偏X",
            "工程偏Y",
            "相对折算进深偏Y",
            "下承Z",
            "上承下缘Z",
        ],
        pillars,
    )


def support(name, receiver, points, z):
    ob = objects[name]
    readings = []
    for x, y in points:
        a, b, _ = ob.matrix_world @ Vector((x, y, 0))
        floor = height(objects[receiver], a, b, z + 0.021, -0.069)
        low = height(ob, a, b, z - 0.036, 0.084)
        readings.append((floor, low))
        feet.append([name, receiver, round(a, 5), round(b, 5), floor, low])
    test(name, "逐足与承面接触", readings, all(near(f, z) and near(l, z) for f, l in readings))


def furniture():
    for prefix, num in [
        ("围屏·第", 7),
        ("围屏云龙·", 14),
        ("金扉·", 40),
        ("金锁窗·", 16),
        ("盘龙金柱·", 6),
        ("沥粉云龙·", 6),
        ("天花团花·", 296),
        ("V10_Interior_Taihedian", 0),
        ("V10_THD_Geshan_Bay", 0),
    ]:
        test(prefix, "独立件数", len(names(prefix)), len(names(prefix)) == num)
    key = "地平·须弥台"
    support(key, "金砖地坪", [(x, y) for x in (-3.17, 3.17) for y in (-3.13, 3.13)], 8.67)
    for j in (-1, 0, 1):
        ob = objects["地平·七级" + str(j)]
        levels = [height(ob, 2.07 * j, -78.37 - (6.5 - k) * 0.344, 11.03, -3) for k in range(7)]
        test(
            ob.name,
            "七级踏面",
            levels,
            all(near(v, 8.95 + i * 0.28) for i, v in enumerate(levels)),
        )
    for name in names("围屏·第"):
        support(name, key, [(-0.314, 0), (0.314, 0)], 10.63)
    for name in names(("仙鹤·", "甪端·", "香亭·", "宝象·")):
        base = name.startswith("宝象")
        support(
            name,
            "金砖地坪" if base else key,
            [(0, 0), (0.097, 0.021), (-0.092, 0.05)],
            8.67 if base else 10.63,
        )
    support("御座·髹金大椅", key, [(x, y) for x in (-0.704, 0.704) for y in (-0.41, 0.41)], 10.63)
    support("御座·承足", key, [(x, y) for x in (-0.45, 0.45) for y in (-0.188, 0.188)], 10.63)
    write("殿内落座", ["实物", "承面", "X", "Y", "承面Z", "足底Z"], feet)
    chair = objects["御座·髹金大椅"]
    h = spans(chair)[2][1] - 10.63
    w = max(v.co.x for v in chair.data.vertices if 0.412 < v.co.z < 0.491) * 2
    seat = height(chair, 0.705, -74.28, 11.2, -0.2)
    stool = height(objects["御座·承足"], 0, -75.15, 11.21, -0.4)
    test(
        "御座",
        "通高、座宽、座面和踏高",
        point([h, w, seat - 10.63, stool - 10.63]),
        near(h, 1.725, 0.006) and near(w, 1.585) and near(seat, 11.12) and near(stool, 10.93),
    )
    bounds = [spans(objects[n]) for n in names("围屏·第")]
    free = [
        min(b[0][0] for b in bounds) + 3.24,
        3.24 - max(b[0][1] for b in bounds),
        -71.63 - max(b[1][1] for b in bounds),
        bounds[3][1][0] - spans(chair)[1][1],
    ]
    test("围屏", "东西至栏、背距台边、中扇距椅", point(free), min(free) > 0.11)
    for x in [-1.48, 0, 1.48]:
        hit = first((x, -86, 11.83), (0, -73.89, 11.63))
        test("门内", "御座视线 " + str(x), hit, hit.startswith("御座"))
    for x in [-0.83, 0, 0.83]:
        hit = first((x, -93, 10.313), (x, -81.53, 10.313))
        test("门中", "通视 " + str(x), hit, not hit)
    for j in range(3):
        z = height(objects["太和南门外接阶"], 0, -91.8 - (2.5 - j) * 0.35, 9, -1.2)
        test("南阶", str(j + 1), z, near(z, 8 + 0.55 * (j + 1) / 3))
    for name, y, z in [
        ("OuterCourt_marble", -90, 8.55),
        ("太和南门槛", -87.57, 8.827),
        ("金砖地坪", -86.87, 8.67),
    ]:
        v = height(objects[name], 0.073, y, 9, -1)
        test(name, "门内外实测Z", v, near(v, z))
    for x in (-20, -7, 0, 7, 20):
        for y in (-84, -75, -66):
            hit = first((x, y, 17.57), (x, y, 24))
            test("天花", f"顶面封闭 {x},{y}", hit, hit.startswith(("天花", "藻井")))
    pearl = objects["藻井·悬珠"]
    gap = spans(pearl)[2][0] - spans(chair)[2][1]
    offset = pearl.location.y - chair.location.y
    test(
        "藻井", "相对御座偏心Y与垂向净高", point([offset, gap]), near(offset, -0.72) and gap > 7.8
    )
    roof = height(objects["太和殿·上檐瓦面"], 0, -75, 22.371, 1)
    top = spans(objects["藻井·方井八角圆顶"])[2][1]
    test("藻井", "顶背、上檐底", [round(top, 4), roof], roof is not None and roof - top > 0.2)


def interference():
    # Test actual triangles, including hidden parts of the roof. Exclude the
    # designed ceiling-to-beam bedding plane, where adjacent faces touch.
    world = {}

    def mesh(name):
        if name not in world:
            o = objects[name]
            verts = [o.matrix_world @ v.co for v in o.data.vertices]
            faces = [
                p.vertices[:]
                for p in o.data.polygons
                if name != "太和殿·承顶梁架" or max(verts[i].z for i in p.vertices) > 20.641
            ]
            world[name] = BVHTree.FromPolygons(verts, faces)
        return world[name]

    for name in ("太和殿·上檐瓦面", "太和殿·下檐瓦面", "太和殿·承顶梁架"):
        for part in ("藻井·方井八角圆顶", "藻井·悬珠", "藻井·俯首蟠龙"):
            # Isolate the caisson from the flat ceiling slab that rests on the beams.
            if name == "太和殿·承顶梁架" and part == "藻井·方井八角圆顶":
                o = objects[part]
                verts = [o.matrix_world @ v.co for v in o.data.vertices]
                faces = [
                    p.vertices[:]
                    for p in o.data.polygons
                    if max(verts[i].z for i in p.vertices) > 20.641
                ]
                other = BVHTree.FromPolygons(verts, faces)
            else:
                other = mesh(part)
            count = len(mesh(name).overlap(other))
            test(name, "与" + part + "相交面配对数（不含平顶搭接）", count, count == 0)
    assets = names(
        (
            "围屏·第",
            "仙鹤·",
            "宝象·",
            "甪端·",
            "香亭·",
            "地平·七",
            "御座·髹",
            "盘龙金柱·",
            "御座·承足",
        )
    )
    from itertools import combinations

    pairs = list(combinations(assets, 2))
    clashes = [(a, b) for a, b in pairs if mesh(a).overlap(mesh(b))]
    test("礼器与柱台", "对象配对数及穿插", (len(pairs), clashes), not clashes)
    from math import cos, pi, sin

    o = objects["藻井·方井八角圆顶"]
    missed = []
    for j in range(64):
        a = (j + 0.37) * pi / 32
        for k in range(1, 87):
            r = k * 0.05
            if height(o, r * cos(a), -75 + r * sin(a), 19.55, 3) is None:
                missed.append((j, k))
    test("藻井", "5504 条竖向探针未封口数与前十处", (len(missed), missed[:10]), not missed)


def linked():
    return {
        name: (point(objects[name].location), point(objects[name].dimensions))
        for name in (
            "太和南门槛",
            "盘龙金柱·03-06",
            "御座·髹金大椅",
            "围屏·第4扇",
            "宝象·西",
            "藻井·悬珠",
        )
    }


read(PALACE)
columns()
furniture()
interference()
expected = linked()
read(CITY)
for n, v in linked().items():
    test(n, "北京城链接坐标与尺寸", v, objects[n].library is not None and expected[n] == v)
write("第五批内景复测", ["对象", "检查", "读数", "判定"], checks)
failed = sum(row[-1] != "通过" for row in checks)
print(len(checks), "checks", failed, "failed")
if failed:
    raise RuntimeError("专项未通过")
