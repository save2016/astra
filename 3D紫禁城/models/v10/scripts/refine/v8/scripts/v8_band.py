import bpy, random, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t
out = sys.argv[sys.argv.index("--")+1]
lib = v4t.create_vegetation_library(); lib.update(v5t._create_v5_flower_beds())
rng = random.Random(8804)
col = bpy.data.collections.get("V7_Vegetation")
deps = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene

def hits(x, y):
    origin = Vector((x, y, 600)); res = []
    for i in range(10):
        hit, loc, n, idx, obj, m = sc.ray_cast(deps, origin, Vector((0, 0, -1)))
        if not hit: break
        res.append((obj.name, loc.z))
        origin = loc + Vector((0, 0, -0.05))
    return res

def veg(n):
    return n.startswith(("V4_", "V5_", "V6_", "V7", "V8")) and not n.startswith("V4_Arch")

occ = []
for o in bpy.data.objects:
    if o.type == "MESH" and veg(o.name):
        p = o.matrix_world.translation
        occ.append((p.x, p.y, max(o.dimensions.x, o.dimensions.y) * 0.36))

def free(x, y, r):
    return all((x-a)**2 + (y-b)**2 >= (r+c)**2 for a, b, c in occ)

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs)-7, max(c.x for c in cs)+7, min(c.y for c in cs)-7, max(c.y for c in cs)+7))

count = {"FL": 0, "SH": 0}
serial = 0
pts = []
y = 103.0
row = 0
while y <= 111.0:
    x = -104.0 + (1.6 if row % 2 else 0)
    while x <= 26.0:
        pts.append((x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.5, 0.5)))
        x += 3.2
    y += 2.7
    row += 1
rng.shuffle(pts)
reasons = {}
def why(k):
    reasons[k] = reasons.get(k, 0) + 1
for x, y in pts:
    if abs(x + 40.0) < 4.2:
        why("approach"); continue
    if any(a <= x <= b and c <= y <= d for a, b, c, d in labels):
        why("label"); continue
    h = hits(x, y)
    if not h:
        why("none"); continue
    top = h[0][0]
    if top not in ("Qingyiyuan_hill", "Qingyiyuan_grass", "Qingyiyuan_lawn"):
        why("top:" + top); continue
    if any(n == "Qingyiyuan_water" for n, z in h):
        why("water"); continue
    # don't sit on the corridor roof: corridor stone just below the surface
    if any(n in ("Qingyiyuan_dark_stone", "Qingyiyuan_caihua") and h[0][1] - z < 1.2 for n, z in h[1:3]):
        why("corridor"); continue
    r = 2.0
    if not free(x, y, r):
        why("occ"); continue
    z = h[0][1]
    if rng.random() < 0.75:
        mesh = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
        kind = "FL"
    else:
        mesh = rng.choice([lib["shrub_a"], lib["shrub_b"]])
        kind = "SH"
    s = rng.uniform(1.2, 1.55)
    v4t._place_instance(col, f"V8D_{kind}_{serial}", mesh, x, y, z, s, s, s, rng.uniform(0, 6.28))
    serial += 1
    count[kind] += 1
    occ.append((x, y, 2.6))
print("BAND", count, reasons)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
