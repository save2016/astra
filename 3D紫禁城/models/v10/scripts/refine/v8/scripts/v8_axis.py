import bpy, math, random, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t

args = sys.argv[sys.argv.index("--") + 1:]
out_blend = args[0]
seed = int(args[1]) if len(args) > 1 else 8801
lib = v4t.create_vegetation_library()
lib.update(v5t._create_v5_flower_beds())
rng = random.Random(seed)
col = bpy.data.collections.get("V7_Vegetation")
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene

def hits(x, y):
    origin = Vector((x, y, 600.0)); out = []
    for i in range(14):
        hit, loc, nrm, idx, obj, mat = sc.ray_cast(deps, origin, Vector((0, 0, -1)), distance=1200)
        if not hit:
            break
        out.append((obj.name, loc.z))
        origin = loc + Vector((0, 0, -0.05))
    return out

def ground(x, y):
    hs = hits(x, y)
    if not hs:
        return None
    top_name, top_z = hs[0]
    if top_name.startswith(("V4_", "V5_", "V6_", "V7", "V8")) and not top_name.startswith("V4_Arch"):
        return None  # already planted
    if any(n.startswith("Qingyiyuan_water") for n, z in hs):
        return None
    base = None
    for n, z in hs:
        if n in ("Qingyiyuan_hill", "Qingyiyuan_lawn", "Qingyiyuan_grass"):
            base = (n, z); break
    if base is None:
        return None
    # top must be the ground itself (not a roof, path, wall)
    if top_name not in ("Qingyiyuan_hill", "Qingyiyuan_lawn", "Qingyiyuan_grass"):
        return None
    return top_z

def near_structure(x, y, pad):
    for dx, dy in ((pad, 0), (-pad, 0), (0, pad), (0, -pad), (pad*0.7, pad*0.7), (-pad*0.7, pad*0.7), (pad*0.7, -pad*0.7), (-pad*0.7, -pad*0.7)):
        hs = hits(x + dx, y + dy)
        for n, z in hs[:1]:
            if n in ("Qingyiyuan_hill", "Qingyiyuan_lawn", "Qingyiyuan_grass"):
                continue
            if n.startswith(("V4_", "V5_", "V6_", "V7", "V8")) and not n.startswith("V4_Arch"):
                continue
            return True
    return False

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))

def near_label(x, y, pad=9.0):
    return any(a - pad <= x <= b + pad and c - pad <= y <= d + pad for a, b, c, d in labels)

occ = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(("V4_", "V5_", "V6_", "V7", "V8")) or o.name.startswith("V4_Arch"):
        continue
    p = o.matrix_world.translation
    is_tree = o.name.startswith(("V4_T", "V5_T", "V6_QY_T", "V7_T", "V7B_T", "V7C_T", "V8_T")) or "Blossom" in o.name
    rad = max(o.dimensions.x, o.dimensions.y) * 0.42
    occ.append((p.x, p.y, max(rad, 2.0), is_tree))

def free(x, y, need):
    for px, py, rad, is_tree in occ:
        lim = need + rad * (0.75 if not is_tree else 0.8)
        if (px - x) ** 2 + (py - y) ** 2 < lim ** 2:
            return False
    return True

counts = {"T": 0, "SH": 0, "FL": 0}
serial = 0

def add(kind, mesh, x, y, z, s):
    global serial
    v4t._place_instance(col, f"V8_{kind}_{serial}", mesh, x, y, z, s, s, s, rng.uniform(0, 6.28))
    serial += 1
    counts[kind] += 1
    occ.append((x, y, 3.2 if kind == "FL" else (2.8 if kind == "SH" else 4.5), kind == "T"))

AXIS = -40.0

def in_region(x, y):
    # central bare lawn on the hill, and the shore lawn in front of the corridor on the axis
    if 118.5 <= y <= 229.0 and -104.0 <= x <= 24.0:
        return "hill"
    if 62.0 <= y <= 106.5 and -100.0 <= x <= 20.0:
        return "shore"
    return None

def approach(x, y):
    # narrow readable approach straight down the axis, kept as lawn
    if abs(x - AXIS) < 5.0 and 133.0 <= y <= 163.0:
        return True
    if abs(x - AXIS) < 4.5 and 64.0 <= y <= 108.0:
        return True
    return False

def edge_zone(x, y):
    # outer sides of the bare axis, where a few small trees are allowed
    if y < 119 or y > 226:
        return False
    if 150.0 <= y <= 188.0:
        return x <= -94.0 or x >= 14.0
    return x <= -86.0 or x >= 8.0

pts = []
step = 5.2
y = 62.0
row = 0
while y <= 229.0:
    x = -106.0 + (step * 0.5 if row % 2 else 0.0)
    while x <= 26.0:
        pts.append((x + rng.uniform(-1.3, 1.3), y + rng.uniform(-1.3, 1.3)))
        x += step
    y += step * 0.86
    row += 1
rng.shuffle(pts)

skipped = {"region": 0, "approach": 0, "label": 0, "ground": 0, "struct": 0, "occ": 0}
for x, y in pts:
    reg = in_region(x, y)
    if reg is None:
        skipped["region"] += 1; continue
    if approach(x, y):
        skipped["approach"] += 1; continue
    if near_label(x, y, 10.0 if reg == "shore" else 8.0):
        skipped["label"] += 1; continue
    z = ground(x, y)
    if z is None:
        skipped["ground"] += 1; continue
    if near_structure(x, y, 4.0):
        skipped["struct"] += 1; continue
    if edge_zone(x, y) and rng.random() < 0.30 and free(x, y, 4.2):
        mesh = rng.choices([lib["sapling"], lib["blossom"], lib["broad_b"], lib["cypress"]], weights=[35, 35, 15, 15])[0]
        add("T", mesh, x, y, z, rng.uniform(0.55, 0.8))
        continue
    if free(x, y, 2.6):
        if rng.random() < 0.68:
            fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
            add("FL", fm, x, y, z, rng.uniform(1.15, 1.6))
        else:
            sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
            add("SH", sm, x, y, z, rng.uniform(1.05, 1.55))
    else:
        skipped["occ"] += 1

print("V8", counts, skipped)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
