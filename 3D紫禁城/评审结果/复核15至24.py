"""第 24 批总装抽测。只读，向标准输出打印测值，不改场景或历史日志。"""

import csv
import json
import sys
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1] / "Qing_Imperial_Palace"
CITY = ROOT / "scenes/北京城_对位.blend"
PALACE = ROOT / "blender/宫城_结构校核.blend"


def surface(name, x, y, *, bottom=False):
    """沿同一世界铅垂线，从下方或上方独立求指定网格的首个交点。"""
    obj = bpy.context.scene.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    inv = obj.matrix_world.inverted()
    sign = 1 if bottom else -1
    origin = inv @ Vector((x, y, -50 * sign))
    direction = inv.to_3x3() @ Vector((0, 0, sign))
    hit, point, _, _ = obj.ray_cast(origin, direction)
    if not hit:
        raise ValueError(f"未命中 {name} ({x}, {y})，请检查构件和测点")
    return (obj.matrix_world @ point).z


def plazas():
    with (ROOT / "logs/接触点17.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 8 or len({r["构件"] for r in rows}) != 8:
        raise ValueError("第 17 批应有 8 个不同构件")
    for r in rows:
        x, y = float(r["X"]), float(r["Y"])
        name, base = r["构件"], r["承体"]
        low = surface(name, x, y, bottom=True)
        top = surface(base, x, y)
        print(f"支承 {name} ({x:g},{y:g}) 底 {low:.5f} {base} 顶 {top:.5f} 差 {low-top:+.5f} m")


def roofs():
    points = [
        (0, -75, "太和殿·正脊", "太和殿·正吻拼缝与剑把脊饰"),
        (0, 296, "坤宁·重檐庑殿与正脊", "坤宁宫·索伦杆石座与正脊细部"),
        (-342, 41, "临溪亭", "慈宁宫花园·临溪亭宝顶与桥墩"),
        (-296, 409, "延春阁", "建福宫花园·延春阁宝顶与石磴"),
        (246, 417, "符望阁", "乾隆花园·符望阁高顶与石磴"),
        (48, 438.5, "御景·绿瓦黄剪边", "御花园·堆秀山御景亭宝顶与石灯细部"),
        (255, -165, "文渊阁·六间黑瓦绿剪边", "文华殿区·文渊阁脊饰方池栏板与碑亭细部"),
    ]
    graph = bpy.context.evaluated_depsgraph_get()
    for x, y, host, detail in points:
        main_z, new_z = surface(host, x, y), surface(detail, x, y)
        hit, p, _, _, obj, _ = bpy.context.scene.ray_cast(graph, (x, y, 50), (0, 0, -1))
        if not hit:
            raise ValueError(f"总装未命中 ({x},{y})")
        print(f"屋顶 ({x},{y}) {host} {main_z:.5f} 新件 {new_z:.5f} 首碰 {obj.name} {p.z:.5f} m")


def bounds(points):
    return tuple((min(axis), max(axis)) for axis in zip(*points))


def overlap(a, b):
    return tuple(min(ah, bh) - max(al, bl) for (al, ah), (bl, bh) in zip(a, b))


def scan(folder):
    """仅复现第 24 批相对库内第 16 批矩阵的新增候选，不自动判定穿模。"""
    with (ROOT / "logs/跨区碰撞矩阵16.csv").open(encoding="utf-8-sig") as f:
        previous = {(r["分区A"], r["分区B"]) for r in csv.DictReader(f)}
    if len(previous) != 85:
        raise ValueError("请使用评审基线原始矩阵，勿在已重写旧日志的副本内复现")
    modules = json.loads((ROOT / "layout/palace.json").read_text(encoding="utf-8"))["modules"]
    objects, boxes = {}, {}
    for name, groups in modules.items():
        objects[name] = {
            o: bounds(o.matrix_world @ Vector(p) for p in o.bound_box)
            for group in groups
            for o in bpy.data.collections[group].all_objects
            if o.type == "MESH" and not o.hide_viewport and not o.hide_render
        }
        boxes[name] = bounds(point for box in objects[name].values() for point in zip(*box))

    graph = bpy.context.evaluated_depsgraph_get()

    @lru_cache(maxsize=64)
    def tree(obj):
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.data
        return BVHTree.FromPolygons(
            [evaluated.matrix_world @ v.co for v in mesh.vertices],
            [p.vertices[:] for p in mesh.polygons],
        )

    pairs = [["编号", "分区A", "分区B", "X重叠m", "Y重叠m", "Z重叠m", "对象包围盒候选数", "有交叠报告的对象对数"]]
    hits = [["编号", "对象A", "对象B", "BVH交叠面报告数"]]
    for a, b in combinations(sorted(modules), 2):
        extents = overlap(boxes[a], boxes[b])
        if (a, b) in previous or min(extents) <= 0.01:
            continue
        key = f"P{len(pairs):02d}"
        candidates = reports = 0
        for left, lb in objects[a].items():
            for right, rb in objects[b].items():
                if min(overlap(lb, rb)) <= 0:
                    continue
                candidates += 1
                count = len(tree(left).overlap(tree(right)))
                if count:
                    reports += 1
                    hits.append([key, left.name, right.name, count])
        pairs.append([key, a, b, *(round(x, 3) for x in extents), candidates, reports])

    folder.mkdir(parents=True, exist_ok=False)
    for name, rows in [("跨区新增候选.csv", pairs), ("跨区对象复核表.csv", hits)]:
        with (folder / name).open("x", encoding="utf-8-sig", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
    print(f"新增 {len(pairs)-1} 对分区，其中 {len(hits)-1} 对对象有交叠报告")


if __name__ == "__main__":
    for path in (CITY, PALACE):
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        print("入口", path.name)
        if path == CITY:
            plazas()
        roofs()
    if "--" in sys.argv:
        output, = sys.argv[sys.argv.index("--") + 1:]
        scan(Path(output))
