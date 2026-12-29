"""Read-only checks against evaluated mesh surfaces in both second-pass files."""

import csv
import sys
from itertools import pairwise
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT

results = []


def check(area, feature, value, ok):
    results.append([area, feature, str(value), "通过" if ok else "失败"])
    if not ok:
        print("FAIL", area, feature, value)


def load(path):
    global scene, graph
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()


def cast(a, b):
    direction = Vector(b) - Vector(a)
    hit, v, _, i, o, _ = scene.ray_cast(
        graph, a, direction.normalized(), distance=direction.length
    )
    if not hit:
        return "", None, ""
    return o.name, round(v.z, 4), o.material_slots[o.data.polygons[i].material_index].name


def top(x, y):
    return cast((x, y, 46), (x, y, -2))


def positions(name, z, axis, at):
    """Cluster vertices in the plane of the shaft foot, independent of mesh order."""
    obj = scene.objects[name]
    values = []
    for v in obj.data.vertices:
        if abs(v.co.z - z) < 0.001 and abs(v.co[1 - axis] - at) < 0.55:
            values.append(v.co[axis])
    spans = []
    for u in sorted(values):
        if not spans or u - spans[-1][1] > 0.54:
            spans.append([u, u])
        else:
            spans[-1][1] = u
    return [round((a + b) / 2, 3) for a, b in spans]


def align(name, z, axis, at, expected, label):
    values = positions(name, z, axis, at)
    check(
        name,
        label,
        values,
        len(values) == len(expected)
        and all(abs(a - b) < 0.003 for a, b in zip(values, expected)),
    )
    return values


def clear(name, a, b):
    hits = [cast(a, b)[0], cast(b, a)[0]]
    check(name, f"{a} ↔ {b}", hits, not any(hits))


def baohe():
    for side in (-1, 1):
        g = cast((side * 30, 41.24, 26), (0, 41.24, 26))
        check(
            "保和殿",
            f"山花封护 X向{side}",
            g,
            g[0] == "保和殿·上檐歇山" and g[2].startswith("朱漆"),
        )
        e = cast((side * 30, 40, 19.95), (0, 40, 19.95))
        check("保和殿", f"重檐间围护 X向{side}", e, e[0] == "保和殿·下檐与五进深")
    top_z = top(0, 40)[1]
    check("保和殿", "正脊中心高于两侧坡面", top_z, top_z > top(0, 44)[1] > top(0, 50)[1])
    for level in ("上", "下"):
        name = f"保和殿·{level}檐四角九兽"
        o = scene.objects[name]
        # Each simplified animal has one isolated octagonal foot ring of radius .14.
        # Count foot level rings via the base ngon and quadrant.
        counts = [0] * 4
        for face in o.data.polygons:
            if (
                len(face.vertices) == 8
                and face.normal.z < -0.99
                and abs(face.area - 0.05544) < 0.001
            ):
                counts[int(face.center.x > 0) + 2 * int(face.center.y > 0)] += 1
        check(name, "逐角数底圈", counts, counts == [9] * 4)
    # Front columns belong to the existing batched object. New side columns
    # at +24 and -24 complete the five depth bays between the corner posts.
    align("OuterCourt_red_wood", 8.68, 0, 28, [-24 + i * 48 / 9 for i in range(10)], "前檐十柱")
    for x in (-24, 24):
        align(
            "保和殿·下檐与五进深", 8.64, 1, x, [-7.2, -2.4, 2.4, 7.2], f"X={x} 两角柱之间的四柱"
        )


def qinan():
    name = "钦安殿·五间三进深檐柱"
    for y in (-5.32, 5.32):
        align(name, 2.04, 0, y, [-10.535, -6.505, -2.355, 2.355, 6.505, 10.535], f"前后檐 {y}")
    align(name, 2.04, 1, 10.535, [-5.32, -3.67, 3.67, 5.32], "侧柱")
    align("钦安殿·三间抱厦", 2.04, 0, -8.89, [-6.505, -2.355, 2.355, 6.505], "三间前柱")
    plate = [top(x, 396 + y)[1] for x in (-4, 4) for y in (-0.8, 0.8)]
    check("钦安殿", "盝顶板四点等高", plate, max(plate) - min(plate) < 0.001)
    edges = [top(x, 396 + y)[1] for x, y in [(0, 1.81), (0, -1.81), (6.43, 0), (-6.43, 0)]]
    check("钦安殿", "四围脊均高于板面", edges, min(edges) > max(plate) + 0.12)
    hit = top(0, 396)
    check("钦安殿", "中央宝瓶与四围脊", hit, hit[0].endswith("宝瓶") and hit[1] > max(edges))


def yangxin():
    p = align("养心殿·前殿主圆柱", 1.99, 0, -6, [-18, -6, 6, 18], "前檐主柱")
    align("养心殿·前殿主圆柱", 1.99, 0, 6, [-18, -6, 6, 18], "后檐主柱")
    align("养心殿·前殿主圆柱", 1.99, 1, 18, [-6, -2, 2, 6], "进深")
    q = align("养心殿·前檐六方柱", 1.99, 0, -6, [-14.6, -9.4, -2.6, 2.6, 9.4, 14.6], "方柱位置")
    widths = [round(b - a, 3) for a, b in pairwise(sorted(p + q))]
    check("养心殿", "小间轴距，中宽侧窄", widths, widths == [3.4, 5.2, 3.4] * 3)
    align(
        "养心殿·偏西两间抱厦", 1.99, 0, -10.14, [-18, -14.6, -9.4, -6, -2.6, 2.6, 6], "偏西六小间"
    )
    for dx in (-0.6, 0, 0.6):
        clear("养心殿入口", (-98 + dx, 187, 3.3), (-98 + dx, 201, 3.3))
    platform = BVHTree.FromObject(scene.objects["养心殿·前殿隔扇及梁枋"], graph)
    for x in sorted(p + q):
        contact = platform.ray_cast((x, -6, 1.801), (0, 0, -1), 0.21)[0]
        check(
            "养心殿",
            f"柱脚承台 X={x - 98}",
            round(contact.z, 4) if contact else None,
            contact is not None and abs(contact.z - 1.75) < 0.001,
        )
        # Count actual shaft edges crossing the horizontal section, ignoring bases and caps.
        obj = scene.objects["养心殿·前殿主圆柱" if x in p else "养心殿·前檐六方柱"]
        count = 0
        for edge in obj.data.edges:
            a, b = [obj.data.vertices[idx].co for idx in edge.vertices]
            if abs(a.x - x) < 0.5 and abs(a.y + 6) < 0.5 and (a.z - 3.5) * (b.z - 3.5) < 0:
                count += 1
        check("养心殿", f"前檐柱身水平剖面边数 X={x - 98}", count, count == (16 if x in p else 4))


def wenhua():
    for name, w, d, z in [
        ("文华门", 23, 8, 1.62),
        ("文华殿", 30, 14, 1.98),
        ("主敬殿", 28, 11.6, 1.98),
        ("本仁殿", 22, 8.4, 0.95),
        ("集义殿", 22, 8.4, 0.95),
        ("传心殿", 21, 9.9, 0.95),
    ]:
        align(name, z + 0.24, 0, -d / 2, [w * (j / 5 - 0.5) for j in range(6)], "五间前柱")
    align(
        "文渊阁·六间黑瓦绿剪边", 1.29, 0, -5.93, [-15.6 + j * 5.2 for j in range(7)], "六间前柱"
    )
    clear("文华门中道", (255, -277, 3.2), (255, -258, 3.2))
    clear("文华殿至主敬殿", (255, -235, 3.6), (255, -199, 3.6))
    for y in (-216, -213, -210):
        hit = cast((255, y, 4.1), (255, y, 12))
        check("穿廊", f"Y={y} 有屋盖", hit, hit[0].startswith("文华殿区·穿廊顶"))
    for x in (246, 264):
        hit = top(x, -183)
        check("阁前方池", f"X={x} 水面无遮挡", hit, hit[2] == "River_Water")
    check("石桥", "池心有石桥", top(255, -183), top(255, -183)[2] == "WhiteMarble")
    check(
        "文渊阁",
        "青砖封山与绿剪边",
        top(255, -165),
        {"藏书阁·绿剪边", "山墙·青砖", "藏书阁·玄瓦"}
        <= {m.name for m in scene.objects["文渊阁·六间黑瓦绿剪边"].data.materials},
    )
    for name in ["文华殿", "主敬殿", "集义殿", "本仁殿"]:
        o = scene.objects[name]
        # Count assigned faces, not just material slots.
        used = {o.material_slots[f.material_index].name for f in o.data.polygons}
        check(
            name, "黄色屋面", o.location[:], "琉璃·黄釉" in used and "GreenGlazedTile" not in used
        )
    check(
        "文华殿院组",
        "配殿东西次序及朝向",
        "东本仁，西集义",
        scene.objects["本仁殿"].location.x > 255 > scene.objects["集义殿"].location.x
        and all(
            (scene.objects[k].matrix_world.to_quaternion() @ Vector((0, -1, 0))).x * sgn > 0.99
            for k, sgn in (("本仁殿", -1), ("集义殿", 1))
        ),
    )
    clear("景行门中道", (330, -284, 2), (330, -268, 2))


def heights():
    return [
        top(x, y)
        for x, y in [(0, 40), (0, 396), (255, -225), (255, -202), (255, -165), (-98, 205)]
    ]


load(PALACE)
baohe()
qinan()
yangxin()
wenhua()
base = heights()
load(CITY)
for a, b in zip(base, heights()):
    check("北京城对位", a[0], b, a == b and scene.objects[b[0]].library is not None)
with (ROOT / "logs/第二批形制复测.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["部位", "测试（柱位为构件局部坐标，米）", "读数", "结论"])
    w.writerows(results)
print(len(results), "checks,", sum(row[-1] == "失败" for row in results), "failures")
assert all(row[-1] == "通过" for row in results)
