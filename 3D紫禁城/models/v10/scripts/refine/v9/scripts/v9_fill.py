import bpy, random, sys, math
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t

args = sys.argv[sys.argv.index("--") + 1:]
out_blend = args[0]
STEP = float(args[1]) if len(args) > 1 else 2.2
SEED = int(args[2]) if len(args) > 2 else 9902
SHORE_PAD = float(args[3]) if len(args) > 3 else 2.4
LABEL_PAD = float(args[4]) if len(args) > 4 else 2.6
PREFIX = args[5] if len(args) > 5 else "V9B"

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

def top_is_bare_ground(x, y):
    hs = hits(x, y)
    if not hs:
        return None
    if hs[0][0] not in GROUND:
        return None
    if any(n == "Qingyiyuan_water" for n, z in hs):
        return None
    return hs[0][1]

def water_near(x, y, pad):
    for i in range(12):
        a = i * math.tau / 12
        for rr in (pad,):
            hs = hits(x + rr * math.cos(a), y + rr * math.sin(a))
            if not hs:
                return True
            k = 0
            while k < len(hs) and is_veg(hs[k][0]):
                k += 1
            if k >= len(hs) or hs[k][0] == "Qingyiyuan_water":
                return True
    # also straight down: water below surface means offshore
    hs = hits(x, y)
    if any(n == "Qingyiyuan_water" for n, z in hs):
        return True
    return False

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))

def near_label(x, y, pad):
    return any(a - pad <= x <= b + pad and c - pad <= y <= d + pad for a, b, c, d in labels)

def near_structure(x, y, pad):
    for dx, dy in ((pad, 0), (-pad, 0), (0, pad), (0, -pad)):
        hs = hits(x + dx, y + dy)
        if not hs:
            continue
        k = 0
        while k < len(hs) and (is_veg(hs[k][0]) or hs[k][0].startswith("Label_")):
            k += 1
        if k >= len(hs):
            continue
        n = hs[k][0]
        if n in GROUND or n == "Qingyiyuan_water":
            continue
        # dark stone shore lip is allowed nearby; buildings are not
        if n == "Qingyiyuan_dark_stone" and hs[k][1] < 1.2:
            continue
        return True
    return False

occ = []
for o in bpy.data.objects:
    if o.type != "MESH" or not is_veg(o.name):
        continue
    p = o.matrix_world.translation
    if not (-150 < p.x < 60 and -10 < p.y < 120):
        continue
    occ.append((p.x, p.y))

def nearest(x, y):
    best = 1e9
    for px, py in occ:
        d = (px - x) ** 2 + (py - y) ** 2
        if d < best:
            best = d
    return math.sqrt(best)

counts = {"SH": 0, "FL": 0}
serial = 0
pts = []
row = 0
y = 5.0
while y <= 70.0:
    x = -130.0 + (STEP * 0.5 if row % 2 else 0.0)
    while x <= -2.0:
        pts.append((x + rng.uniform(-0.35, 0.35), y + rng.uniform(-0.35, 0.35)))
        x += STEP
    y += STEP * 0.86
    row += 1
# place larger gaps first
pts.sort(key=lambda p: -nearest(p[0], p[1]))
skipped = {}
def skip(k):
    skipped[k] = skipped.get(k, 0) + 1

for x, y in pts:
    if near_label(x, y, LABEL_PAD):
        skip("label"); continue
    z = top_is_bare_ground(x, y)
    if z is None:
        skip("notbare"); continue
    if nearest(x, y) < 2.6:
        skip("close"); continue
    if water_near(x, y, SHORE_PAD):
        skip("shore"); continue
    if near_structure(x, y, 2.2):
        skip("struct"); continue
    if rng.random() < 0.74:
        fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
        kind = "FL"
        s = rng.uniform(1.25, 1.65)
    else:
        fm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
        kind = "SH"
        s = rng.uniform(1.15, 1.5)
    v4t._place_instance(col, f"{PREFIX}_{kind}_{serial}", fm, x, y, z, s, s, s, rng.uniform(0, 6.28))
    serial += 1
    counts[kind] += 1
    occ.append((x, y))

print("FILL", counts, skipped)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
