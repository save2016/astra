
import bpy, math, random, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t

out_blend = sys.argv[sys.argv.index("--") + 1]
lib = v4t.create_vegetation_library()
lib.update(v5t._create_v5_flower_beds())
rng = random.Random(4707)
col = bpy.data.collections.get("V7_Vegetation")

deps = bpy.context.evaluated_depsgraph_get()
bvhs = [(o, BVHTree.FromObject(o, deps)) for o in bpy.data.objects if o.type == "MESH" and o.data and not o.hide_render]

def ground_z(x, y):
    best = None
    for o, t in bvhs:
        hit = t.ray_cast(Vector((x, y, 600.0)), Vector((0, 0, -1.0)), 1000.0)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best = (hit[0].z, o.name)
    if best is None:
        return None
    nl = best[1].lower()
    if nl.startswith(("v4_", "v5_", "v6_", "v7")):
        return None
    if any(k in nl for k in ("grass", "lawn", "hill", "outer_ground")):
        return best[0]
    return None

occ = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(("V4_", "V5_", "V6_", "V7")) or o.name.startswith("V4_Arch"):
        continue
    p = o.matrix_world.translation
    is_tree = o.name.startswith(("V4_T", "V5_T", "V6_QY_T", "V7_T", "V7B_T", "V7C_T")) or "Blossom" in o.name
    occ.append((p.x, p.y, 5.5 if is_tree else 2.4, is_tree))

def free(x, y, need):
    for px, py, rad, is_tree in occ:
        lim = need + rad
        if (px - x) ** 2 + (py - y) ** 2 < lim ** 2:
            return False
    return True

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))

def near_label(x, y, pad=12.0):
    return any(a-pad <= x <= b+pad and c-pad <= y <= d+pad for a,b,c,d in labels)

def reserved(x, y):
    # axis, gate, courtyard and hall footprints
    if -92.0 <= x <= 12.0 and 116.0 <= y <= 250.0:
        return True
    if 98.0 <= y <= 117.0:
        return True
    return False

counts = {"T": 0, "SH": 0, "FL": 0}
serial = 0

def add(kind, mesh, x, y, z, s):
    global serial
    v4t._place_instance(col, f"V7D_{kind}_{serial}", mesh, x, y, z, s, s, s, rng.uniform(0, 6.28))
    serial += 1
    counts[kind] += 1
    occ.append((x, y, 5.0 if kind == "T" else 2.2, kind == "T"))

regions = [(-230, -94, 128, 205), (14, 250, 128, 205)]
for xa, xb, ya, yb in regions:
    step = 7.0
    y = ya
    row = 0
    pts = []
    while y <= yb:
        x = xa + (step * 0.5 if row % 2 else 0)
        while x <= xb:
            pts.append((x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6)))
            x += step
        y += step * 0.86
        row += 1
    rng.shuffle(pts)
    for x, y in pts:
        if reserved(x, y) or near_label(x, y):
            continue
        z = ground_z(x, y)
        if z is None:
            continue
        if free(x, y, 4.0):
            mesh = rng.choices([lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["blossom"], lib["sapling"]], weights=[18, 16, 22, 12, 20, 12])[0]
            sz = rng.choice([rng.uniform(0.8, 1.05), rng.uniform(1.05, 1.4), rng.uniform(1.4, 1.8)])
            add("T", mesh, x, y, z, sz)
        elif free(x, y, 1.6):
            if rng.random() < 0.55:
                fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
                add("FL", fm, x, y, z, rng.uniform(1.2, 1.8))
            else:
                sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
                add("SH", sm, x, y, z, rng.uniform(1.1, 1.8))

print("V7D", counts)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
