"""Read saved meshes in the two distributed scenes. Positive Z is upward."""

import csv
from itertools import combinations
from math import pi

import bpy
from build import CITY, PALACE, ROOT
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def csvfile(name, columns, rows):
    with (ROOT / "logs" / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([columns] + rows)


def vals(p):
    return tuple(round(f, 5) for f in p)


def bounds(o):
    return [(min(a), max(a)) for a in zip(*(o.matrix_world @ Vector(p) for p in o.bound_box))]


def near(z, h, t=0.0002):
    return z is not None and abs(z - h) < t


class Review:
    def __init__(self, num):
        self.num = num
        self.rows = []
        self.load(PALACE)

    def load(self, file):
        bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False, use_scripts=False)
        self.scene = bpy.context.scene
        self.objects = self.scene.objects
        self.graph = bpy.context.evaluated_depsgraph_get()
        self.trees = {}

    def check(self, label, item, value, ok):
        self.rows.append((label, item, value, "通过" if ok else "失败"))
        if not ok:
            print("FAIL", label, item, str(value)[:320], flush=True)

    def cast(self, name, a, b):
        o = self.objects[name]
        if o.data not in self.trees:
            self.trees[o.data] = BVHTree.FromObject(o, self.graph)
        I = o.matrix_world.inverted()
        p = I @ Vector(a)
        v = I @ Vector(b) - p
        hit = self.trees[o.data].ray_cast(p, v.normalized(), v.length)[0]
        return o.matrix_world @ hit if hit is not None else None

    def level(self, name, x, y, z, dz):
        h = self.cast(name, (x, y, z), (x, y, z + dz))
        return round(h.z, 5) if h is not None else None

    def first(self, a, b):
        v = Vector(b) - Vector(a)
        result = self.scene.ray_cast(self.graph, Vector(a), v.normalized(), distance=v.length)
        return result[4].name if result[0] else ""

    def members(self):
        return sorted(
            [
                o
                for c in bpy.data.collections
                if c.name.startswith(str(self.num))
                for o in c.objects
            ],
            key=lambda o: o.name,
        )

    def inventory(self, receivers):
        rows = []
        for o in self.members():
            if "承点" not in o:
                continue
            name = o.name
            kind = o["类别"]
            above = kind in ("宫灯", "帷幔")
            z = bounds(o)[2][1 if above else 0]
            base = receivers(o)
            probes = []
            points = list(o["承点"])
            for x, y in zip(points[::2], points[1::2]):
                p = o.matrix_world @ Vector((x, y, 0))
                sign = 1 if above else -1
                h = self.level(base, p.x, p.y, z - 0.035 * sign, 0.061 * sign)
                a = self.level(name, p.x, p.y, z + 0.025 * sign, -0.049 * sign)
                probes.append((a, h))
                rows.append((name, kind, base, *vals((p.x, p.y, z)), a, h))
            self.check(
                name,
                "顶部支承" if above else "逐足接触",
                probes,
                all(near(a, z) and near(h, z) for a, h in probes),
            )
        csvfile(
            "接触点" + str(self.num),
            ["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"],
            rows,
        )

    def clearances(self, items):
        meshes = {}
        conflicts = []
        pairs = list(combinations(items, 2))
        for a, b in pairs:
            if any(
                u[1] <= v[0] + 0.0001 or v[1] <= u[0] + 0.0001
                for u, v in zip(bounds(a), bounds(b))
            ):
                continue
            for ob in (a, b):
                if ob not in meshes:
                    meshes[ob] = BVHTree.FromPolygons(
                        [ob.matrix_world @ v.co for v in ob.data.vertices],
                        [f.vertices[:] for f in ob.data.polygons],
                    )
            if meshes[a].overlap(meshes[b]):
                # A volume standing inside a shelf has coplanar contact with
                # the shelf. Check that both the seat and the space above it
                # are clear: retain any penetration and check the verticals.
                shelf, book = (a, b) if a.get("类别") == "书格" else (b, a)
                if shelf.get("类别") == "书格" and book.name.startswith(shelf.name + "·册"):
                    x, y, z = book.location
                    h = self.level(shelf.name, x, y, z + 0.02, -0.04)
                    if near(h, bounds(book)[2][0], 0.00001):
                        raised = BVHTree.FromPolygons(
                            [
                                book.matrix_world @ v.co + Vector((0, 0, 0.0001))
                                for v in book.data.vertices
                            ],
                            [p.vertices[:] for p in book.data.polygons],
                        )
                        if not meshes[shelf].overlap(raised):
                            continue
                conflicts.append((a.name, b.name))
        self.check(
            "陈设",
            "独立构件配对数、相交清单",
            (len(pairs), conflicts),
            len(pairs) > 0 and not conflicts,
        )

    def hinges(self, prefix):
        doors = [o for o in self.members() if o.name.startswith(prefix) and "开向" in o]
        initial = [o.matrix_world.copy() for o in doors]
        # Test motion against neighbours in their delivered poses, not a group
        # in which every leaf could conveniently move out of the way.
        moving = [o for o in doors if abs(o.rotation_euler.z - o["关闭角"]) > 0.2]
        fixed = [
            o
            for o in doors
            if o not in moving and any((o.location - t.location).length < 2.75 for t in moving)
        ]

        def world(o):
            return BVHTree.FromPolygons(
                [o.matrix_world @ v.co for v in o.data.vertices],
                [f.vertices[:] for f in o.data.polygons],
            )

        stationary = {o.name: world(o) for o in fixed}
        for n in (0, 15, 30, 45, 60, 75, 90):
            for o in doors:
                o.rotation_euler.z = o["关闭角"] - o["开向"] * pi * n / 180
            bpy.context.view_layer.update()
            bad = []
            transformed = {o.name: world(o) for o in moving}
            for key, mesh in transformed.items():
                for other, tree in {**stationary, **transformed}.items():
                    if key != other and mesh.overlap(tree):
                        bad.append((key, other))
            for o, T in zip(doors, initial):
                x = -o["半跨"] * o["开向"] * 0.51
                a, b = (o.matrix_world @ Vector((x, q, 0.8)) for q in (-0.21, 0.21))
                if (o.location - T.translation).length > 0.0001 or self.cast(
                    o.name, a, b
                ) is None:
                    bad.append(o.name)
            self.check(
                prefix,
                f"{n} 度轴点、裙板、入口转扇相交",
                (len(doors), len(moving), bad),
                bool(moving) and not bad,
            )
        for o, T in zip(doors, initial):
            o.matrix_world = T
        bpy.context.view_layer.update()

    def finish(self, items):
        def measures(name):
            o = self.objects[name]
            return (vals(o.location), vals(o.dimensions), len(o.data.polygons))

        recorded = {n: measures(n) for n in items}
        self.load(CITY)
        for name, expected in recorded.items():
            v = measures(name)
            self.check(
                name,
                "北京城链接、位置、尺寸和面数",
                v,
                v == expected and self.objects[name].library is not None,
            )
        csvfile("专项" + str(self.num), ["对象", "项目", "读数", "判定"], self.rows)
        failed = sum(r[-1] == "失败" for r in self.rows)
        print(len(self.rows), "checks", failed, "failed")
        if failed:
            raise RuntimeError("模型复测未通过")
