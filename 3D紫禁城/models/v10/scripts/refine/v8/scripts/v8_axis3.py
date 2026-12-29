import bpy, math, random, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t

out_blend = sys.argv[sys.argv.index("--") + 1]
lib = v4t.create_vegetation_library()
lib.update(v5t._create_v5_flower_beds())
rng = random.Random(8803)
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
    return n.startswith(("V4_", "V5_", "V6_", "V7", "V8")) and not n.startswith("V4_Arch")

def ground(x, y):
    hs = hits(x, y)
    if not hs:
        return None
    if hs[0][0] not in GROUND:
        return None
    if any(n == "Qingyiyuan_water" for n, z in hs):
        return None
    # do not sit on the corridor: corridor stone directly beneath within 1.2
    for n, z in hs[1:3]:
        if n in ("Qingyiyuan_dark_stone", "Qingyiyuan_caihua") and hs[0][1] - z < 1.6:
            return None
    return hs[0][1]

def near_structure(x, y, pad):
    for dx, dy in ((pad, 0), (-pad, 0), (0, pad), (0, -pad), (pad*0.7, pad*0.7), (-pad*0.7, pad*0.7), (pad*0.7, -pad*0.7), (-pad*0.7, -pad*0.7)):
        hs = hits(x + dx, y + dy)
        if not hs:
            continue
        n = hs[0][0]
        if n in GROUND or is_veg(n):
            continue
        return True
    return False

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)))

def near_label(x, y, pad=8.0):
    return any(a - pad <= x <= b + pad and c - pad <= y <= d + pad for a, b, c, d in labels)

occ = []
for o in bpy.data.objects:
    if o.type != "MESH" or not is_veg(o.name):
        continue
    p = o.matrix_world.translation
    is_tree = o.name.startswith(("V4_T", "V5_T", "V6_QY_T", "V7_T", "V7B_T", "V7C_T", "V8_T", "V8B_T")) or "Blossom" in o.name
    rad = max(o.dimensions.x, o.dimensions.y) * 0.40
    occ.append((p.x, p.y, max(rad, 1.8), is_tree))

def free(x, y, need):
    for px, py, rad, is_tree in occ:
        lim = need + rad * (0.85 if is_tree else 0.55)
        if (px - x) ** 2 + (py - y) ** 2 < lim ** 2:
            return False
    return True

counts = {"T": 0, "SH": 0, "FL": 0}
serial = 0
def add(kind, mesh, x, y, z, s):
    global serial
    v4t._place_instance(col, f"V8C_{kind}_{serial}", mesh, x, y, z, s, s, s, rng.uniform(0, 6.28))
    serial += 1
    counts[kind] += 1
    occ.append((x, y, 3.0 if kind != "T" else 4.0, kind == "T"))

AXIS = -40.0
pts = []
step = 3.2
y = 64.0
row = 0
while y <= 228.0:
    x = -108.0 + (step * 0.5 if row % 2 else 0.0)
    while x <= 28.0:
        pts.append((x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.7, 0.7)))
        x += step
    y += step * 0.86
    row += 1
rng.shuffle(pts)
skipped = {}
def skip(k):
    skipped[k] = skipped.get(k, 0) + 1

for x, y in pts:
    hill = 111.5 <= y <= 229.0 and -106.0 <= x <= 26.0
    shore = 60.0 <= y <= 108.5 and -102.0 <= x <= 22.0
    if not (hill or shore):
        skip("region"); continue
    if hill and abs(x - AXIS) < 4.6 and 133.0 <= y <= 162.0:
        skip("approach"); continue
    if shore and abs(x - AXIS) < 4.2:
        skip("approach"); continue
    if near_label(x, y, 8.0):
        skip("label"); continue
    z = ground(x, y)
    if z is None:
        skip("ground"); continue
    if near_structure(x, y, 2.2):
        skip("struct"); continue
    edge = hill and (x <= -88.0 or x >= 10.0) and not (150 <= y <= 188 and -94 < x < 14)
    if edge and rng.random() < 0.22 and free(x, y, 3.6):
        mesh = rng.choices([lib["sapling"], lib["blossom"], lib["broad_b"]], weights=[4, 4, 2])[0]
        add("T", mesh, x, y, z, rng.uniform(0.5, 0.72))
        continue
    if free(x, y, 1.7):
        if rng.random() < 0.72:
            fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
            add("FL", fm, x, y, z, rng.uniform(1.25, 1.7))
        else:
            add("SH", rng.choice([lib["shrub_a"], lib["shrub_b"]]), x, y, z, rng.uniform(1.1, 1.5))
    else:
        skip("occ")
print("V8C", counts, skipped)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
