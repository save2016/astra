"""Re-open saved assets, sample actual evaluated geometry, leave both files untouched."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools

from build import CITY, MASTER, PALACE, ROOT
from gates import GATES
from layout_files import files, layout
from river import BRIDGES, centre

from modules import library_file

log = []


def check(label, sample, value, ok):
    log.append((label, sample, value, "通过" if ok else "失败"))
    if not ok:
        print("FAIL", label, sample, value)


def load(path, cameras):
    global scene, graph
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    # A city must have exactly one direct link to the palace assembly.
    # Geometry can now be owned by that assembly or by a declared library.
    libs = {library_file(lib): lib for lib in bpy.data.libraries}
    expected = set(files("palace"))
    if path == PALACE:
        expected.remove(PALACE)
    assert set(libs) == expected and len(libs) == len(bpy.data.libraries)
    assert all(
        lib.filepath.startswith("//") and not lib.is_missing and file.is_file()
        for file, lib in libs.items()
    )
    if path == CITY:
        assert [lib for lib in bpy.data.libraries if not lib.parent] == [libs[PALACE]]
        assert scene.collection.children[MASTER].library == libs[PALACE]
    else:
        assert not scene.collection.children[MASTER].library
    config, folder, _ = layout("palace")
    owner = {
        c: libs[folder / (k + ".blend")] for k, cols in config["modules"].items() for c in cols
    }
    for group in scene.collection.children[MASTER].children:
        target = owner.get(group.name, libs.get(PALACE))
        assert group.library == target and all(o.library == target for o in group.objects), (
            group.name
        )
    n = sum(o.type == "CAMERA" for o in scene.objects)
    check(path.stem, "原机位数", n, n == cameras)
    for font in bpy.data.fonts:
        if font.filepath != "<builtin>":
            target = Path(bpy.path.abspath(font.filepath, library=font.library))
            check(
                path.stem,
                "字体",
                font.filepath,
                font.filepath.startswith("//") and target.is_file(),
            )
    text_objects = [o for o in scene.objects if o.type == "FONT"]
    valid = 0
    for obj in text_objects:
        mesh = obj.to_mesh()
        valid += bool(mesh and mesh.vertices)
        obj.to_mesh_clear()
    expected = 36 if path == PALACE else 80
    check(path.stem, "中文网格非空", valid, valid == len(text_objects) == expected)
    labels = [o for o in scene.objects if o.name.startswith("Label_")]
    check(path.stem, "说明文字停用", len(labels), all(o.hide_render for o in labels))
    check(
        path.stem,
        "宫城母版数量",
        sum(c.name == MASTER for c in scene.collection.children),
        sum(c.name == MASTER for c in scene.collection.children) == 1,
    )
    heights = []
    for x, y in [(i * 376.5, j * 476.5) for i in (-1, 1) for j in (-1, 1)] + [
        (0, -75),
        (0, -474),
        (0, 476),
        (376, -220),
        (-376, -220),
    ]:
        ok, v, _, _, obj, _ = scene.ray_cast(graph, (x, y, 60), (0, 0, -1), distance=61)
        assert ok
        heights.append(round(v.z, 4))
        check(
            path.stem,
            f"({x},{y}) 顶高",
            heights[-1],
            obj.library == owner.get(obj.users_collection[0].name, libs.get(PALACE))
            and obj in scene.collection.children[MASTER].all_objects.values(),
        )
    return heights


def probe(a, b):
    dr = Vector(b) - Vector(a)
    ok, _v, _n, _i, obj, _mat = scene.ray_cast(graph, a, dr.normalized(), distance=dr.length)
    return obj.name if ok else ""


def test_passage(label, a, b, axis=0, offsets=(-0.55, 0, 0.55), blocked=False):
    hits = []
    for dx in offsets:
        start, end = list(a), list(b)
        start[axis] += dx
        end[axis] += dx
        hits.extend((probe(start, end), probe(end, start)))
    count = sum(bool(h) for h in hits)
    check(
        label,
        f"{a} → {b}",
        f"双向命中 {count}/{len(hits)} " + ",".join(sorted(set(hits))),
        count == (len(hits) if blocked else 0),
    )


def gates():
    for name, x, y, angle, w, d, h, step in GATES:
        for u in (-step, 0, step):
            for z in (1.65, 3):
                if x == 0:
                    test_passage(name, (u, y - 20, z), (u, y + 20, z))
                else:
                    test_passage(name, (x - 20, y + u, z), (x + 20, y + u, z), axis=1)
    for sign in (-1, 1):
        test_passage("掖门", (sign * 34.75, -503, 1.65), (sign * 34.75, -450, 1.65))
        for z in (1.65, 4, 8):
            test_passage(
                "午门接墙",
                (sign * 57, -541, z),
                (sign * 57, -451, z),
                offsets=[round(i * 0.05, 4) for i in range(-100, 101)]
                + [round(i * 0.05 + 0.017, 4) for i in range(-100, 100)],
                blocked=True,
            )
            test_passage(
                "神武门接墙",
                (sign * 23.0, 445, z),
                (sign * 23.0, 495, z),
                offsets=[round(i * 0.05, 4) for i in range(-20, 21)]
                + [round(i * 0.05 + 0.017, 4) for i in range(-20, 20)],
                blocked=True,
            )
            for y in (-241.5, -198.5):
                test_passage(
                    "东西接墙",
                    (sign * 350, y, z),
                    (sign * 405, y, z),
                    axis=1,
                    offsets=[round(i * 0.05, 4) for i in range(-20, 21)]
                    + [round(i * 0.05 + 0.017, 4) for i in range(-20, 20)],
                    blocked=True,
                )
    for label, x, y1, y2, z in [
        ("太和门", 0, -363, -303, 4),
        ("乾清门", 0, 120, 160, 4),
        ("养心门", -98, 151, 181, 1.65),
        ("前殿至后寝", -98, 210, 229, 3),
        ("坤宁门", 0, 316, 350, 3),
        ("太和至中和", 0, -55, -34, 8.55),
        ("中和至保和", 0, 7, 24, 8.55),
    ]:
        test_passage(label, (x, y1, z), (x, y2, z))
    # Test the closed configuration only in memory.
    leaves = [
        o for o in scene.objects if o.parent and o.parent.name.endswith(("门轴", "门轴.001"))
    ]
    check("城门", "门扇数", len(leaves), len(leaves) == 28)
    for o in leaves:
        o.rotation_euler.z = 0
    bpy.context.view_layer.update()
    for name, x, y, angle, w, d, h, step in GATES:
        for u in (-step, 0, step):
            if x == 0:
                test_passage(
                    name + "关门",
                    (u, y - 20, 1.65),
                    (u, y + 20, 1.65),
                    offsets=(-0.55, 0.55),
                    blocked=True,
                )
            else:
                test_passage(
                    name + "关门",
                    (x - 20, y + u, 1.65),
                    (x + 20, y + u, 1.65),
                    1,
                    (-0.55, 0.55),
                    True,
                )
    for sign in (-1, 1):
        test_passage(
            "掖门关门",
            (sign * 34.75, -503, 1.65),
            (sign * 34.75, -450, 1.65),
            offsets=(-0.55, 0.55),
            blocked=True,
        )


def bridges():
    for x in BRIDGES:
        y = centre(x)
        name = f"金水桥_{x:+d}"
        obj = scene.objects[name]
        bvh = BVHTree.FromObject(obj, graph)
        for lane in (-1.6, 0, 1.6):
            levels = [
                bvh.ray_cast((lane, max(-8.999, min(i / 20, 8.999)), 4), (0, 0, -1), 6)[0]
                for i in range(-180, 181)
            ]
            assert all(v is not None for v in levels), (
                name,
                lane,
                [i - 180 for i, v in enumerate(levels) if v is None][:12],
            )
            step = max(abs(a.z - b.z) for a, b in itertools.pairwise(levels))
            check(
                name,
                f"距中线 {lane} m，沿桥每 5 cm 最大高差",
                round(step, 5),
                step < 0.015 and abs(levels[180].z - 1.33) < 0.001,
            )
        for sign in (-1, 1):

            def surface(s, x=x, y=y, sign=sign):
                return scene.ray_cast(graph, (x, y + sign * s, 2), (0, 0, -1), distance=5)[1].z

            dz = abs(surface(8.99) - surface(9.01))
            check(name, "桥头两侧各 1 cm 采样 " + str(sign), round(dz, 5), dz < 0.002)
        test_passage(name + "券下", (x - 5, y, -0.2), (x + 5, y, -0.2), axis=1)
        ok, v, _, _, obj, _ = scene.ray_cast(graph, (x, y, 0.50), (0, 0, -1), distance=2)
        check(
            name,
            "拱下首碰水面",
            round(v.z, 4),
            ok and obj.name == "内金水河水体" and abs(v.z + 0.83) < 0.001,
        )


def support():
    for name, points in [
        ("内廷接阶与台身", [(-105, 225), (-98, 216), (-98, 225), (-90, 225)]),
        ("三台连座与转角栏板", [(0, -45), (0, 13), (9, -45), (-9, 13)]),
    ]:
        bvh = BVHTree.FromObject(scene.objects[name], graph)
        for x, y in points:
            z = 1.2 if name.startswith("内") else 8
            upper = bvh.ray_cast((x, y, z + 0.1), (0, 0, -1))[0]
            lower = bvh.ray_cast((x, y, -1), (0, 0, 1))[0]
            check(
                name,
                f"({x},{y}) 新增体底/顶",
                f"{lower.z:.4f}/{upper.z:.4f}",
                abs(upper.z - z) < 0.001 and lower.z < z - 1,
            )
    # No empty band below the upper deck in either inter-hall space.
    bodies = [
        BVHTree.FromObject(scene.objects[key], graph)
        for key in ("OuterCourt_marble", "三台连座与转角栏板")
    ]
    for y in (-45, 13):
        for z in (1.1, 4, 6.5, 7.9):
            # Intersect the structural meshes directly. Surface mouldings sit
            # in front of the core and cannot prove it exists behind them.
            limits = []
            for sign in (-1, 1):
                hits = [tree.ray_cast((50 * sign, y, z), (-sign, 0, 0), 50)[0] for tree in bodies]
                limits.append(max([sign * v.x for v in hits if v is not None], default=0))
            check("连台承托半宽", f"Y={y} Z={z}", str(limits), min(limits) > 16.7)


main = load(PALACE, 15)
bridges()
support()
gates()
city = load(CITY, 6)
check(
    "两场景",
    "四角四门及太和殿最大顶高差",
    max(abs(a - b) for a, b in zip(main, city)),
    main == city,
)
test_passage("北京城午门", (0, -510, 1.65), (0, -451, 1.65))

(ROOT / "logs").mkdir(exist_ok=True)
with (ROOT / "logs/几何复测.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["对象", "测试点或区间（米）", "测量", "结果"])
    writer.writerows(log)
print("Checks", len(log), "Failed", sum(r[-1] == "失败" for r in log))
assert all(r[-1] == "通过" for r in log)
