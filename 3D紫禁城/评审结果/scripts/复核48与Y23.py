"""Blender 4.3.2 只读复核。输出本批后墙接触点、横剖采样、外园墙轴线与御路石实例，不保存场景。"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2] / "Qing_Imperial_Palace"
sys.path.insert(0, str(ROOT / "scripts"))


def palace(entry):
    print("复核入口", entry, flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / entry),
                             load_ui=False, use_scripts=False)
    deps = bpy.context.evaluated_depsgraph_get()
    wall_name = "养心殿后墙通道"
    column_name = "养心殿·前殿主圆柱"
    trees = {}
    materials = []
    for inst in deps.object_instances:
        obj = inst.object
        if obj.type != "MESH" or obj.hide_render or obj.hide_viewport:
            continue
        matrix = inst.matrix_world.copy()
        corners = [matrix @ Vector(p) for p in obj.bound_box]
        if any(max(p[i] for p in corners) < lo or min(p[i] for p in corners) > hi
               for i, (lo, hi) in enumerate([(-114, -82), (211, 212.5), (0, 7)])):
            continue
        mesh = obj.to_mesh()
        try:
            mesh.transform(matrix)
            if obj.name == wall_name:
                print("后墙面积 m²", round(sum(f.area for f in mesh.polygons), 4))
            mesh.calc_loop_triangles()
            if obj.name == wall_name:
                materials = [obj.material_slots[t.material_index].name for t in mesh.loop_triangles]
            tree = BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],
                                        [tuple(t.vertices) for t in mesh.loop_triangles],
                                        all_triangles=True)
            trees.setdefault(obj.name, []).append(tree)
        finally:
            obj.to_mesh_clear()

    wall, = trees[wall_name]
    pairs = [pair for t in trees[column_name] for pair in wall.overlap(t)]
    print("后墙与主圆柱相交三角形对数", len(pairs), Counter(materials[i] for i, _ in pairs))

    targets = []

    def probe(x, y, expected=None):
        # 从下向上取墙底，再从墙底上方 2 mm 向下取最近的其他物体。
        bottom = wall.ray_cast((x, y, 0), (0, 0, 1), 7)[0]
        if bottom is None:
            print("采点", x, y, "无墙体")
            return
        hits = []
        for name, group in trees.items():
            if name == wall_name:
                continue
            for tree in group:
                hit = tree.ray_cast((x, y, bottom.z + 0.002), (0, 0, -1), 7)[0]
                if hit is not None:
                    hits.append((hit.z, name))
        top, support = max(hits, default=(None, "未命中"))
        gap = None if top is None else round((bottom.z - top) * 1000, 3)
        if expected and top is not None:
            targets.append(Vector((x, y, (top + bottom.z) / 2)))
        print("采点", x, y, "墙底", round(bottom.z, 5), "承面", support,
              None if top is None else round(top, 5), "差值mm", gap,
              "表列承体" if expected else "", expected or "")

    with (ROOT / "logs/接触点48.csv").open(encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            if row["构件"] == wall_name:
                probe(float(row["X"]), float(row["Y"]), row["承体"])
    for x in (-108, -101, -95, -88):
        for y in (211.4, 211.7, 211.8, 212.08):
            probe(x, y)

    if entry.startswith("blender/"):
        # 只判断视线是否被挡，不把相机外的点或隐藏处当成画面瑕疵。
        for batch, shot in [(23, "332"), (28, "386"), (32, "426"), (48, "493")]:
            record = json.loads((ROOT / f"logs/机位{batch}.json").read_text(encoding="utf-8"))[shot]
            eye = Vector(record["eye"])
            for target in targets:
                ray = target - eye
                hit, pos, _, _, obj, _ = bpy.context.scene.ray_cast(
                    deps, eye, ray.normalized(), distance=ray.length - 0.001
                )
                print("视线", shot, "X", target.x, "首个遮挡", obj.name if hit else "未命中",
                      "遮挡物到目标m", round((target - pos).length, 3) if hit else None, flush=True)


def gardens():
    from ymy_y22_terrace_details import PLAN
    from ymy_y23_stagea_remove_yulushi import REMOVE_PLAN

    # 在发布模块内查找与两张方案表位置、尺寸均相符的独立八顶点部件。
    for module in sorted({r[0] for r in PLAN + REMOVE_PLAN}):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT / "modules/yuanmingyuan" / module),
                                 load_ui=False, use_scripts=False)
        for mod, name, x0, x1, y0, y1, z, w, d, h in PLAN + REMOVE_PLAN:
            if mod != module:
                continue
            center = Vector(((x0 + x1) / 2, (y0 + y1) / 2, z + 0.0004 + h / 2))
            half = Vector((w, d, h)) / 2
            bm = bmesh.new()
            bm.from_mesh(bpy.data.objects[name].data)
            count = 0
            for vertex in bm.verts:
                if vertex.tag:
                    continue
                group = [vertex]
                vertex.tag = True
                for v in group:
                    for edge in v.link_edges:
                        other = edge.other_vert(v)
                        if not other.tag:
                            other.tag = True
                            group.append(other)
                if len(group) != 8:
                    continue
                if all(abs(fn(v.co[i] for v in group) - target[i]) < 0.01
                       for i in range(3) for fn, target in ((min, center - half), (max, center + half))):
                    count += 1
            bm.free()
            print("御路石匹配数", name, count)


def perimeter():
    """用存盘园界侧面的上沿逐段匹配墙顶端边中点，独立测量轴线与厚度。"""
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "modules/yuanmingyuan/地形与水系.blend"),
                             load_ui=False, use_scripts=False)
    base = bpy.data.objects["YMY_Park_Footprint_Base"]
    wall = bpy.data.objects["YMY_Outer_Wall"]
    boundary = []
    for face in base.data.polygons:
        if abs(face.normal.z) < 0.01:
            verts = [base.matrix_world @ base.data.vertices[i].co for i in face.vertices]
            a, b = sorted(verts, key=lambda v: -v.z)[:2]
            boundary.append((a.xy, b.xy))

    matches, widths, offsets = [], [], []
    for face in wall.data.polygons:
        if face.normal.z < 0.99:
            continue
        pts = [wall.matrix_world @ wall.data.vertices[i].co for i in face.vertices]
        assert len(pts) == 4
        # 两种对边组合、两个方向，按双端最大残差选唯一最近园界段。
        choices = []
        for i in range(2):
            a, b, c, d = pts[i:] + pts[:i]
            p, q = (a.xy + b.xy) / 2, (c.xy + d.xy) / 2
            for k, (u, v) in enumerate(boundary):
                for x, y in ((u, v), (v, u)):
                    choices.append((max((p - x).length, (q - y).length), k, i))
        err, index, i = min(choices)
        matches.append(index)
        offsets.append(err)
        a, b, c, d = pts[i:] + pts[:i]
        widths.extend([(a - b).length, (c - d).length])
    print("外园墙段数", len(matches), "园界段数", len(boundary), "匹配园界段数", len(set(matches)),
          "最大端点偏差mm", round(max(offsets)*1000, 4),
          "最小/最大墙厚m", round(min(widths), 6), round(max(widths), 6))


def wood_faces(path):
    """从两代总装各取一次本地红木网格，面键不依赖顶点编号或绕序。"""
    with bpy.data.libraries.load(str(path)) as (_, target):
        target.objects = ["InnerCourt_red_wood"]
    obj, = target.objects
    mesh = obj.data
    coords = [tuple(round(c, 4) for c in obj.matrix_world @ v.co) for v in mesh.vertices]
    return Counter(tuple(sorted(coords[i] for i in face.vertices)) for face in mesh.polygons)


def compare_wood(previous):
    before = wood_faces(previous)
    after = wood_faces(ROOT / "blender/宫城_结构校核.blend")
    for label, faces in [("减少", before - after), ("增加", after - before)]:
        points = [point for face in faces for point in face]
        print("InnerCourt_red_wood", label, sum(faces.values()), "面，XYZ范围",
              [(min(axis), max(axis)) for axis in zip(*points)])


if __name__ == "__main__":
    if "--" in sys.argv:
        compare_wood(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
    perimeter()
    gardens()
    palace("blender/宫城_结构校核.blend")
    palace("scenes/北京城_对位.blend")
