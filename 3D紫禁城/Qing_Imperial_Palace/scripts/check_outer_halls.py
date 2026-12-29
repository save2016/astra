"""Read the saved outer-court geometry without executing embedded scripts."""

import csv
import sys
from math import hypot, pi
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from ceramics import figure

results = []


def check(area, description, measured, ok):
    results.append((area, description, str(measured), "通过" if ok else "失败"))
    if not ok:
        print("FAIL", area, description, measured)


def load(file):
    global scene, graph
    bpy.ops.wm.open_mainfile(filepath=str(file), use_scripts=False, load_ui=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()


def ray(a, b):
    d = Vector(b) - Vector(a)
    ok, v, _, _, obj, _ = scene.ray_cast(graph, a, d.normalized(), distance=d.length)
    return (obj.name, round(v.z, 4)) if ok else ("", None)


def tops():
    return [
        ray((x, y, 44), (x, y, 8))
        for x, y in [(0, -75), (-14.7, -75), (14.7, -75), (0, -15), (0, 40)]
    ]


def ornaments():
    # Reconstruct order from position, and compare separate mesh silhouettes:
    # every figure has exactly one horizontal octagonal bedding pad.
    # The expected order is fixed here, not inferred from another eave.
    species = ("龙", "凤", "狮子", "天马", "海马", "狻猊", "押鱼", "獬豸", "斗牛", "行什")
    signatures = []
    for kind in species:
        v = figure(kind).points
        signatures.append(
            (
                len(v),
                round(max(p[2] for p in v), 3),
                round(sum(x * x + y * y for x, y, z in v), 1),
            )
        )
    for hall, number in [("太和殿", 10), ("保和殿", 9)]:
        for level in ("上", "下"):
            name = f"{hall}·{level}檐四角" + ("十兽" if number == 10 else "九兽")
            roof = (
                f"太和殿·{level}檐瓦面"
                if number == 10
                else ("保和殿·上檐歇山" if level == "上" else "保和殿·下檐与五进深")
            )
            cover = BVHTree.FromObject(scene.objects[roof], graph)
            mesh = scene.objects[name].data
            starts = []
            for face in mesh.polygons:
                if (
                    len(face.vertices) == 8
                    and face.normal.z < -0.99
                    and abs(face.area - 0.05544) < 0.001
                ):
                    starts.append((min(face.vertices), face.center.copy()))
            starts.sort(key=lambda p: p[0])
            corners = {key: [] for key in ("东南", "东北", "西南", "西北")}
            for i, (idx, p) in enumerate(starts):
                limit = starts[i + 1][0] if i < len(starts) - 1 else len(mesh.vertices)
                # Component count, top height and planar inertia are independent of yaw.
                coords = [mesh.vertices[j].co - p for j in range(idx, limit)]
                sig = (
                    len(coords),
                    round(max(v.z for v in coords), 3),
                    round(sum(v.x**2 + v.y**2 for v in coords), 1),
                )
                side = ("东" if p.x > 0 else "西") + ("北" if p.y > 0 else "南")
                hit = cover.ray_cast(p + Vector((0, 0, 0.6)), (0, 0, -1), 1.2)[0]
                corners[side].append((hypot(p.x, p.y), sig, round(hit.z - p.z, 4) if hit else -1))
            for side, items in corners.items():
                items.sort(reverse=True)
                record = [s for _, s, _ in items]
                check(
                    name,
                    side + " 数量、由外至内几何次序",
                    [species[signatures.index(x)] if x in signatures else "未知" for x in record],
                    len(set(record)) == number and record == signatures[:number],
                )
                depths = [h for _, _, h in items]
                check(
                    name,
                    side + " 各底座与脊面咬合深度 m",
                    depths,
                    len(depths) == number and all(0 <= h < 0.105 for h in depths),
                )


def taihe():
    for side in ("东", "西"):
        name = "太和殿·" + side + "正吻"
        obj = scene.objects[name]
        z = [(obj.matrix_world @ Vector(p)).z for p in obj.bound_box]
        check(
            name,
            "底、顶与高度 m",
            [round(x, 3) for x in [min(z), max(z), max(z) - min(z)]],
            abs(max(z) - 35.05) < 0.001 and abs(max(z) - min(z) - 3.4) < 0.001,
        )
    for z in (19.2, 20.1, 21.67, 26.0, 29.0):
        x = ray((-40, -75, z), (0, -75, z))[0]
        check("太和殿", f"西山面封护 Z={z}", x, x.startswith("太和殿"))
    for level, bays in [("下", 32), ("上", 28)]:
        for part, mult in [("和玺", 1), ("斗栱", 4)]:
            prefix = "太和殿" + level + part
            objs = [o for o in scene.objects if o.name.startswith(prefix)]
            check(
                prefix,
                "四面构件数、共用网格数",
                (len(objs), len({o.data for o in objs})),
                len(objs) == mult * bays and len({o.data for o in objs}) == 1,
            )
        o = scene.objects["太和殿·" + level + "檐瓦当滴水"]
        counts = [0, 0, 0, 0]
        w, d = (33.936, 19.936) if level == "下" else (30.633, 17.133)
        for face in o.data.polygons:
            if len(face.vertices) != 12:
                continue
            x, y, _ = face.center
            if abs(y) > d + 0.12:
                counts[0 if y < 0 else 2] += 1
            elif abs(x) > w + 0.12:
                counts[1 if x > 0 else 3] += 1
        check(
            o.name,
            "南、东、北、西瓦当外端面数",
            counts,
            counts == [round(w / 0.255) * 2 - 1, round(d / 0.255) * 2 - 1] * 2,
        )
    # Column foot and stone capital share Z=8.79. Count only the painted shaft discs.
    posts = scene.objects["太和殿·檐间围护与侧柱"]
    for side in (-30, 30):
        ys = sorted(
            round(f.center.y, 3)
            for f in posts.data.polygons
            if len(f.vertices) == 16
            and abs(f.center.x - side) < 0.001
            and abs(f.center.z - 8.79) < 0.001
            and posts.material_slots[f.material_index].name == "朱漆·柱"
        )
        check("太和殿", f"X={side} 侧面四根中柱的柱心局部 Y", ys, ys == [-9.6, -3.2, 3.2, 9.6])
    for x in (-0.8, 0, 0.8):
        check(
            "太和殿",
            f"南面入口净空 X={x}",
            ray((x, -99, 10.3), (x, -85, 10.3))[0],
            not ray((x, -99, 10.3), (x, -85, 10.3))[0],
        )
    old = [o.name for o in scene.objects if o.name.startswith("V10_THD_DG")]
    check("太和殿", "旧斗栱对象残留", len(old), not old)


def zhonghe():
    for i, side in enumerate(("南", "东", "北", "西")):
        pieces = [o for o in scene.objects if o.name.startswith("中和殿·槅扇_" + side)]
        check("中和殿", side + "面槅扇", len(pieces), len(pieces) == (12 if not i else 4))
        rotation = Matrix.Rotation(i * pi / 2, 3, "Z")
        hits = []
        for dx in (-1, 0, 1):
            for z in (9.8, 11.4, 13.25):
                a, b = [Vector((0, -15, 0)) + rotation @ Vector((dx, y, z)) for y in (-14, -6)]
                hits.extend([ray(a, b)[0], ray(b, a)[0]])
        check(
            "中和殿",
            side + "面三高三线双向通视，命中数",
            sum(bool(h) for h in hits),
            not any(hits),
        )
        for j in (-1, 1):
            a, b = [
                Vector((0, -15, 0)) + rotation @ Vector((j * 6.24, y, 10)) for y in (-10.6, -7)
            ]
            hit = ray(a, b)[0]
            check("中和殿", side + f"面次间围护 {j}", hit, hit.startswith("中和殿·"))
    hit = ray((0, -15, 36), (0, -15, 10))
    check("中和殿", "宝顶高度", hit, hit[0].endswith("攒尖") and 26 < hit[1] < 26.6)
    levels = [
        ray((x, -15 + y, 30), (x, -15 + y, 10))[1] for x, y in [(6, 0), (0, 6), (-6, 0), (0, -6)]
    ]
    check("中和殿", "四面同半径屋坡高度", levels, max(levels) - min(levels) < 0.01)
    # Keep all three probes on the original brick surface beneath the new dais.
    floor = scene.objects["中和殿·四廊与金砖地"]
    tree = BVHTree.FromObject(floor, graph)
    for x, y in [(0, -15), (5, -15), (0, -11)]:
        origin = floor.matrix_world.inverted() @ Vector((x, y, 9))
        point = tree.ray_cast(origin, (0, 0, -1), 2)[0]
        height = round((floor.matrix_world @ point).z, 4) if point is not None else None
        check(
            "中和殿",
            f"地坪接地 {x},{y}",
            (floor.name, height),
            height == 8.484,
        )


def closure():
    # Swing only the open pair on each side about their individual pivots.
    for side in "南东北西":
        for index, sign in ((2, -1), (3, 1)):
            o = scene.objects[f"中和殿·槅扇_{side}_1_{index}"]
            pivot = Matrix.Translation(o.matrix_world.translation)
            o.matrix_world = (
                pivot @ Matrix.Rotation(sign * pi / 2, 4, "Z") @ pivot.inverted() @ o.matrix_world
            )
    bpy.context.view_layer.update()
    for i, side in enumerate("南东北西"):
        rotation = Matrix.Rotation(i * pi / 2, 3, "Z")
        hits = []
        for dx in (-0.65, 0.65):
            for z in (9.5, 11.47, 13.4):
                a, b = [Vector((0, -15, 0)) + rotation @ Vector((dx, y, z)) for y in (-14, -6)]
                hits.extend([ray(a, b)[0], ray(b, a)[0]])
        check(
            "中和殿",
            side + "面中门闭合后双向命中槅扇",
            len([x for x in hits if x.startswith("中和殿·槅扇_" + side)]),
            all(x.startswith("中和殿·槅扇_" + side) for x in hits),
        )


load(PALACE)
ornaments()
taihe()
zhonghe()
original = tops()
closure()
load(CITY)
for a, b in zip(original, tops()):
    check("北京城链接", a[0], b, a == b and scene.objects[b[0]].library is not None)
with (ROOT / "logs/第三批外朝复测.csv").open("w", encoding="utf-8-sig", newline="") as file:
    out = csv.writer(file, lineterminator="\n")
    out.writerow(["部位", "检查", "实测", "判定"])
    out.writerows(results)
print(len(results), "checks,", sum(r[-1] == "失败" for r in results), "failures")
assert all(r[-1] == "通过" for r in results)
