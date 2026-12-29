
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

rng = random.Random(2707 if scene_key == "qingyiyuan" else 2708)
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

# occupied points with exclusion radius
occ = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    nm = o.name
    if not nm.startswith(("V4_", "V5_", "V6_", "V7_")) or nm.startswith("V4_Arch"):
        continue
    p = o.matrix_world.translation
    is_tree = nm.startswith(("V4_T", "V5_T", "V6_QY_T", "V6_CD_T", "V7_T")) or "Blossom" in nm
    radius = max(o.dimensions.x, o.dimensions.y) * (0.38 if is_tree else 0.30)
    occ.append((p.x, p.y, max(radius, 2.0), is_tree))

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))

def near_label(x, y, pad):
    for a, b, c, d in labels:
        if a - pad <= x <= b + pad and c - pad <= y <= d + pad:
            return True
    return False

def free(x, y, need):
    for px, py, rad, is_tree in occ:
        lim = need + (rad if is_tree else rad * 0.45)
        if (px - x) ** 2 + (py - y) ** 2 < lim ** 2:
            return False
    return True

counts = {"T": 0, "SH": 0, "FL": 0}
serial = len([o for o in bpy.data.objects if o.name.startswith("V7_")])

def add(kind, mesh, x, y, z, s, sz=None):
    global serial
    sz = s if sz is None else sz
    ob = v4t._place_instance(col, f"V7B_{kind}_{serial}", mesh, x, y, z, s, s, sz, rng.uniform(0, 6.28))
    serial += 1
    counts[kind] += 1
    radius = max(ob.dimensions.x, ob.dimensions.y) * (0.38 if kind == "T" else 0.30)
    occ.append((x, y, max(radius, 2.0), kind == "T"))

sc = bpy.context.scene
if scene_key == "qingyiyuan":
    cam = bpy.data.objects["Cam_QY_02_FrontHill"]
    x0, x1, y0, y1 = -500.0, 480.0, 118.0, 245.0
else:
    cam = bpy.data.objects["Cam_CD_03_Lakes"]
    x0, x1, y0, y1 = -200.0, 1200.0, -1100.0, -500.0

def in_view(x, y, z):
    c = world_to_camera_view(sc, cam, Vector((x, y, z)))
    v = 1.0 - c.y
    if c.z <= 0:
        return False
    if scene_key == "qingyiyuan":
        return -0.03 <= c.x <= 1.03 and 0.38 <= v <= 0.78
    return -0.03 <= c.x <= 1.03 and 0.50 <= v <= 1.03

def reserved(x, y):
    if scene_key == "qingyiyuan":
        if -84.0 <= x <= 0.0 and 116.0 <= y <= 280.0:
            return True
        if 96.0 <= y <= 117.5:
            return True
    return False

def candidates(step):
    pts = []
    y = y0
    row = 0
    while y <= y1:
        x = x0 + (step * 0.5 if row % 2 else 0.0)
        while x <= x1:
            pts.append((x + rng.uniform(-step * 0.22, step * 0.22), y + rng.uniform(-step * 0.22, step * 0.22)))
            x += step
        y += step * 0.86
        row += 1
    rng.shuffle(pts)
    return pts

# trees, closer spacing
tree_need = 6.5 if scene_key == "qingyiyuan" else 9.0
for x, y in candidates(9.0 if scene_key == "qingyiyuan" else 14.0):
    if reserved(x, y) or near_label(x, y, 14.0):
        continue
    z = ground_z(x, y)
    if z is None or not in_view(x, y, z + 1.0):
        continue
    if not free(x, y, tree_need):
        continue
    mesh = rng.choices(
        [lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]],
        weights=[20, 18, 22, 12, 12, 16],
    )[0]
    r = rng.random()
    if r < 0.25:
        sz = rng.uniform(0.70, 0.95)
    elif r < 0.70:
        sz = rng.uniform(0.95, 1.35)
    else:
        sz = rng.uniform(1.35, 1.85)
    add("T", mesh, x, y, z, sz * rng.uniform(0.88, 1.12), sz)

# shrubs / flowers in gaps
for x, y in candidates(6.0 if scene_key == "qingyiyuan" else 9.0):
    if reserved(x, y) or near_label(x, y, 10.0):
        continue
    z = ground_z(x, y)
    if z is None or not in_view(x, y, z + 0.4):
        continue
    if not free(x, y, 3.2 if scene_key == "qingyiyuan" else 4.5):
        continue
    if rng.random() < 0.48:
        fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
        fs = rng.uniform(1.15, 1.85) if scene_key == "qingyiyuan" else rng.uniform(1.35, 2.10)
        add("FL", fm, x, y, z, fs, fs * 0.95)
    else:
        sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
        ss = rng.uniform(1.05, 1.90)
        add("SH", sm, x, y, z, ss, ss * 0.92)

print("V7B_FILL", counts)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
print("saved", out_blend)
