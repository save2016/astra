
import bpy, math, random, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t

args = sys.argv[sys.argv.index("--") + 1:]
scene_key = args[0]
out_blend = args[1]

lib = v4t.create_vegetation_library()
lib.update(v5t._create_v5_flower_beds())
print("LIB", sorted(lib.keys()))

rng = random.Random(1707 if scene_key == "qingyiyuan" else 1708)
col = bpy.data.collections.get("V7_Vegetation")
if col is None:
    col = bpy.data.collections.new("V7_Vegetation")
    bpy.context.scene.collection.children.link(col)

deps = bpy.context.evaluated_depsgraph_get()
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.data and not o.hide_render]
trees = [(o, BVHTree.FromObject(o, deps)) for o in mesh_objs]

def top_hit(x, y):
    best = None
    for o, t in trees:
        hit = t.ray_cast(Vector((x, y, 600.0)), Vector((0, 0, -1.0)), 1000.0)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best = (hit[0].z, o.name)
    return best

def ground_z(x, y):
    h = top_hit(x, y)
    if h is None:
        return None
    nl = h[1].lower()
    if nl.startswith(("v4_", "v5_", "v6_", "v7_")):
        return None
    if any(k in nl for k in ("grass", "lawn", "hill", "outer_ground")):
        return h[0]
    return None

existing = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(("V4_", "V5_", "V6_", "V7_")):
        continue
    p = o.matrix_world.translation
    nm = o.name
    if nm.startswith("V4_Arch"):
        continue
    is_tree = ("_T" in nm[:7]) or ("Blossom" in nm)
    rad = max(o.dimensions.x, o.dimensions.y) * 0.42
    existing.append([p.x, p.y, rad, is_tree])

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))

def near_label(x, y, pad):
    for x0, x1, y0, y1 in labels:
        if x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad:
            return True
    return False

def clear_of_existing(x, y, need, trees_only=False):
    for px, py, rad, is_tree in existing:
        if trees_only and not is_tree:
            continue
        if (px - x) ** 2 + (py - y) ** 2 < (need + rad * 0.35) ** 2:
            return False
    return True

counts = {"T": 0, "SH": 0, "FL": 0}

def add(kind, mesh, x, y, z, s, sz=None):
    sz = s if sz is None else sz
    ob = v4t._place_instance(col, f"V7_{kind}_{counts[kind]}", mesh, x, y, z, s, s, sz, rng.uniform(0, 6.28))
    counts[kind] += 1
    rad = max(ob.dimensions.x, ob.dimensions.y) * 0.42
    existing.append([x, y, rad, kind == "T"])
    return ob

sc = bpy.context.scene

if scene_key == "qingyiyuan":
    cam = bpy.data.objects["Cam_QY_02_FrontHill"]
    x0, x1, y0, y1 = -520.0, 500.0, 116.0, 250.0
    step = 11.0
    tree_gap = 15.0
    min_exist_tree = 13.0
elif scene_key == "chengde_bishushanzhuang":
    cam = bpy.data.objects["Cam_CD_03_Lakes"]
    x0, x1, y0, y1 = -250.0, 1250.0, -1120.0, -480.0
    step = 16.0
    tree_gap = 20.0
    min_exist_tree = 18.0
else:
    raise SystemExit("bad scene")

def in_view(x, y, z):
    c = world_to_camera_view(sc, cam, Vector((x, y, z)))
    v = 1.0 - c.y
    if scene_key == "qingyiyuan":
        return -0.02 <= c.x <= 1.02 and 0.36 <= v <= 0.80 and c.z > 0
    return -0.02 <= c.x <= 1.02 and 0.48 <= v <= 1.02 and c.z > 0

def reserved(x, y):
    if scene_key == "qingyiyuan":
        # central axis path and courtyard in front of the halls
        if -82.0 <= x <= -2.0 and 116.0 <= y <= 275.0:
            return True
        # long corridor band
        if 98.0 <= y <= 118.0:
            return True
    return False

candidates = []
y = y0
row = 0
while y <= y1:
    x = x0 + (step * 0.5 if row % 2 else 0.0)
    while x <= x1:
        jx = x + rng.uniform(-step * 0.28, step * 0.28)
        jy = y + rng.uniform(-step * 0.28, step * 0.28)
        candidates.append((jx, jy))
        x += step
    y += step * 0.86
    row += 1

rng.shuffle(candidates)
n_tree = 0
tree_pts = []
for x, y in candidates:
    if reserved(x, y) or near_label(x, y, 16.0):
        continue
    z = ground_z(x, y)
    if z is None or not in_view(x, y, z + 1.0):
        continue
    if not clear_of_existing(x, y, min_exist_tree, trees_only=True):
        continue
    if any((x - px) ** 2 + (y - py) ** 2 < tree_gap ** 2 for px, py in tree_pts):
        continue
    mesh = rng.choices(
        [lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]],
        weights=[22, 20, 20, 12, 12, 14],
    )[0]
    # varied heights
    r = rng.random()
    if r < 0.28:
        sz = rng.uniform(0.55, 0.85)
    elif r < 0.72:
        sz = rng.uniform(0.85, 1.25)
    else:
        sz = rng.uniform(1.25, 1.70)
    sxy = sz * rng.uniform(0.85, 1.15)
    add("T", mesh, x, y, z, sxy, sz)
    tree_pts.append((x, y))
    n_tree += 1

# shrubs and flower clusters in remaining gaps
shrub_gap = 7.5 if scene_key == "qingyiyuan" else 10.0
extra = []
y = y0
row = 0
step2 = step * 0.62
while y <= y1:
    x = x0 + (step2 * 0.5 if row % 2 else 0.0)
    while x <= x1:
        extra.append((x + rng.uniform(-2.5, 2.5), y + rng.uniform(-2.5, 2.5)))
        x += step2
    y += step2 * 0.86
    row += 1
rng.shuffle(extra)

for x, y in extra:
    if reserved(x, y) or near_label(x, y, 12.0):
        continue
    z = ground_z(x, y)
    if z is None or not in_view(x, y, z + 0.5):
        continue
    if not clear_of_existing(x, y, shrub_gap, trees_only=False):
        continue
    if rng.random() < 0.42:
        fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
        fs = rng.uniform(0.85, 1.45) if scene_key == "qingyiyuan" else rng.uniform(1.05, 1.75)
        add("FL", fm, x, y, z, fs, fs * 0.95)
    else:
        sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
        ss = rng.uniform(0.85, 1.65)
        add("SH", sm, x, y, z, ss, ss * 0.9)

print("V7_FILL", counts)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
print("saved", out_blend)
