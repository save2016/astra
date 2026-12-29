
import bpy, math, random, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t

args = sys.argv[sys.argv.index("--") + 1:]
scene_key, out_blend = args[0], args[1]
lib = v4t.create_vegetation_library()
lib.update(v5t._create_v5_flower_beds())
rng = random.Random(3707 if scene_key == "qingyiyuan" else 3708)
col = bpy.data.collections.get("V7_Vegetation")
if col is None:
    col = bpy.data.collections.new("V7_Vegetation")
    bpy.context.scene.collection.children.link(col)

deps = bpy.context.evaluated_depsgraph_get()
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.data and not o.hide_render]
bvhs = [(o, BVHTree.FromObject(o, deps)) for o in mesh_objs]

def ground_z(x, y):
    best = None
    for o, t in bvhs:
        hit = t.ray_cast(Vector((x, y, 600.0)), Vector((0, 0, -1.0)), 1000.0)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best = (hit[0].z, o.name)
    if best is None:
        return None
    nl = best[1].lower()
    if nl.startswith(("v4_", "v5_", "v6_", "v7_")):
        return None
    if any(k in nl for k in ("grass", "lawn", "hill", "outer_ground")):
        return best[0]
    return None

tree_pts = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    nm = o.name
    if nm.startswith(("V4_T", "V5_T", "V6_QY_T", "V6_CD_T", "V7_T", "V7B_T")) or "Blossom" in nm:
        p = o.matrix_world.translation
        tree_pts.append((p.x, p.y))

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))

def near_label(x, y, pad=16.0):
    return any(a - pad <= x <= b + pad and c - pad <= y <= d + pad for a, b, c, d in labels)

serial = 0
added = 0

def add_tree(x, y, z):
    global serial, added
    mesh = rng.choices(
        [lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]],
        weights=[18, 16, 22, 14, 12, 18],
    )[0]
    r = rng.random()
    if r < 0.22:
        sz = rng.uniform(0.75, 1.00)
    elif r < 0.68:
        sz = rng.uniform(1.00, 1.40)
    else:
        sz = rng.uniform(1.40, 1.90)
    v4t._place_instance(col, f"V7C_T_{serial}", mesh, x, y, z, sz * rng.uniform(0.9, 1.15), sz * rng.uniform(0.9, 1.15), sz, rng.uniform(0, 6.28))
    serial += 1
    added += 1
    tree_pts.append((x, y))

if scene_key == "qingyiyuan":
    regions = [(-470, -95, 132, 245), (-5, 460, 132, 245), (-470, 460, 118, 136)]
    spacing = 13.5
    min_tree = 8.0
else:
    regions = [(-180, 1150, -1080, -820)]
    spacing = 18.0
    min_tree = 11.0

for (xa, xb, ya, yb) in regions:
    y = ya
    row = 0
    while y <= yb:
        x = xa + (spacing * 0.5 if row % 2 else 0.0)
        while x <= xb:
            jx = x + rng.uniform(-3.0, 3.0)
            jy = y + rng.uniform(-3.0, 3.0)
            x += spacing
            if scene_key == "qingyiyuan" and -88.0 <= jx <= 2.0:
                continue
            if scene_key == "qingyiyuan" and jy < 118.0:
                continue
            if near_label(jx, jy):
                continue
            z = ground_z(jx, jy)
            if z is None:
                continue
            if any((jx - px) ** 2 + (jy - py) ** 2 < min_tree ** 2 for px, py in tree_pts):
                continue
            add_tree(jx, jy, z)
        y += spacing * 0.86
        row += 1

print("V7C_TREES", added)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
