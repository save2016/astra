import bpy, random, sys, math
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t

args = sys.argv[sys.argv.index("--") + 1:]
out_blend = args[0]
STEP = float(args[1]) if len(args) > 1 else 3.6
SEED = int(args[2]) if len(args) > 2 else 9901
SHORE_PAD = float(args[3]) if len(args) > 3 else 3.2
LABEL_PAD = float(args[4]) if len(args) > 4 else 3.0

lib = v4t.create_vegetation_library()
lib.update(v5t._create_v5_flower_beds())
rng = random.Random(SEED)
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

GROUND = ("Qingyiyuan_hill", "Qingyiyuan_lawn", "Qingyiyuan_grass")

def is_veg(n):
    return n.startswith(("V4_", "V5_", "V6_", "V7", "V8", "V9")) and not n.startswith("V4_Arch")

def ground(x, y):
    hs = hits(x, y)
    if not hs:
        return None
    # skip existing vegetation sitting on top
    k = 0
    while k < len(hs) and is_veg(hs[k][0]):
        k += 1
    if k >= len(hs):
        return None
    if hs[k][0] not in GROUND:
        return None
    if any(n == "Qingyiyuan_water" for n, z in hs):
        return None
    return hs[k][1]

def water_near(x, y, pad):
    for i in range(16):
        a = i * math.tau / 16
        for rr in (pad * 0.5, pad):
            hs = hits(x + rr * math.cos(a), y + rr * math.sin(a))
            if not hs:
                return True
            k = 0
            while k < len(hs) and is_veg(hs[k][0]):
                k += 1
            if k >= len(hs) or hs[k][0] == "Qingyiyuan_water":
                return True
            if any(n == "Qingyiyuan_water" for n, z in hs) and hs[k][0] not in GROUND:
                return True
    return False

def near_structure(x, y, pad):
    for dx, dy in ((pad, 0), (-pad, 0), (0, pad), (0, -pad), (pad*0.7, pad*0.7), (-pad*0.7, pad*0.7), (pad*0.7, -pad*0.7), (-pad*0.7, -pad*0.7)):
        hs = hits(x + dx, y + dy)
        if not hs:
            continue
        k = 0
        while k < len(hs) and is_veg(hs[k][0]):
            k += 1
        if k >= len(hs):
            continue
        n = hs[k][0]
        if n in GROUND or n == "Qingyiyuan_water":
            continue
        if n.startswith("Label_"):
            continue
        return True
    return False

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((o.name, min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))
print("LABELS", [(n, round(a,1), round(b,1), round(c,1), round(d,1)) for n, a, b, c, d in labels if -140 < a < 40 and 0 < c < 120])

def near_label(x, y, pad):
    return any(a - pad <= x <= b + pad and c - pad <= y <= d + pad for n, a, b, c, d in labels)

occ = []
for o in bpy.data.objects:
    if o.type != "MESH" or not is_veg(o.name):
        continue
    p = o.matrix_world.translation
    if not (-150 < p.x < 60 and -10 < p.y < 120):
        continue
    is_tree = o.name.startswith(("V4_T", "V5_T", "V6_QY_T", "V7_T", "V7B_T", "V7C_T", "V8_T", "V8B_T", "V8E_T")) or "Blossom" in o.name
    rad = max(o.dimensions.x, o.dimensions.y) * 0.40
    occ.append((p.x, p.y, max(rad, 1.8), is_tree))

def free(x, y, need):
    for px, py, rad, is_tree in occ:
        lim = need + rad * (0.85 if is_tree else 0.55)
        if (px - x) ** 2 + (py - y) ** 2 < lim ** 2:
            return False
    return True

counts = {"SH": 0, "FL": 0}
serial = 0
def add(kind, mesh, x, y, z, s):
    global serial
    v4t._place_instance(col, f"V9_{kind}_{serial}", mesh, x, y, z, s, s, s, rng.uniform(0, 6.28))
    serial += 1
    counts[kind] += 1
    occ.append((x, y, 3.0, False))

# promontory: triangular tip below the long corridor, roughly x -125..-5, y 6..66
pts = []
row = 0
y = 6.0
while y <= 66.0:
    x = -128.0 + (STEP * 0.5 if row % 2 else 0.0)
    while x <= -4.0:
        pts.append((x + rng.uniform(-0.55, 0.55), y + rng.uniform(-0.5, 0.5)))
        x += STEP
    y += STEP * 0.86
    row += 1
rng.shuffle(pts)
skipped = {}
def skip(k):
    skipped[k] = skipped.get(k, 0) + 1

for x, y in pts:
    if near_label(x, y, LABEL_PAD):
        skip("label"); continue
    z = ground(x, y)
    if z is None:
        skip("ground"); continue
    if water_near(x, y, SHORE_PAD):
        skip("shore"); continue
    if near_structure(x, y, 2.4):
        skip("struct"); continue
    if not free(x, y, 1.6):
        skip("occ"); continue
    if rng.random() < 0.74:
        fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
        add("FL", fm, x, y, z, rng.uniform(1.25, 1.65))
    else:
        add("SH", rng.choice([lib["shrub_a"], lib["shrub_b"]]), x, y, z, rng.uniform(1.15, 1.5))

print("V9", counts, skipped, "step", STEP, "shore", SHORE_PAD, "labelpad", LABEL_PAD)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
