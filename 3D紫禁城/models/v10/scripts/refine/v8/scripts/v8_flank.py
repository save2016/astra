import bpy, random, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t
out = sys.argv[sys.argv.index("--")+1]
lib = v4t.create_vegetation_library(); lib.update(v5t._create_v5_flower_beds())
rng = random.Random(8805)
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
trees = []
for o in bpy.data.objects:
    if o.type == "MESH" and veg(o.name):
        p = o.matrix_world.translation
        is_tree = o.name.startswith(("V4_T", "V5_T", "V6_QY_T", "V7_T", "V7B_T", "V7C_T")) or "Blossom" in o.name
        occ.append((p.x, p.y, max(o.dimensions.x, o.dimensions.y) * 0.34, is_tree))

def free(x, y, r):
    for a, b, c, t in occ:
        lim = r + c * (0.85 if t else 0.55)
        if (x-a)**2 + (y-b)**2 < lim**2:
            return False
    return True

labels = []
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        labels.append((min(c.x for c in cs)-8, max(c.x for c in cs)+8, min(c.y for c in cs)-8, max(c.y for c in cs)+8))

regions = [
    (-160, -100, 112, 150),  # left flank above corridor
    (-155, -100, 72, 109),   # left shore in front of corridor
    (22, 70, 116, 150),      # right flank above corridor
    (22, 80, 90, 109),       # right shore in front of corridor
    (-100, 24, 104, 110.5),  # strip just in front of corridor
]
pts = []
for xa, xb, ya, yb in regions:
    y = ya; row = 0
    while y <= yb:
        x = xa + (1.7 if row % 2 else 0)
        while x <= xb:
            pts.append((x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.5, 0.5)))
            x += 3.4
        y += 2.9
        row += 1
rng.shuffle(pts)
count = {"FL": 0, "SH": 0, "T": 0}
reasons = {}
serial = 0
for x, y in pts:
    if abs(x + 40) < 4.5 and y < 112:
        reasons["approach"] = reasons.get("approach", 0) + 1; continue
    if any(a <= x <= b and c <= y <= d for a, b, c, d in labels):
        reasons["label"] = reasons.get("label", 0) + 1; continue
    h = hits(x, y)
    if not h or h[0][0] not in ("Qingyiyuan_hill", "Qingyiyuan_grass", "Qingyiyuan_lawn"):
        reasons["top"] = reasons.get("top", 0) + 1; continue
    if any(n == "Qingyiyuan_water" for n, z in h):
        reasons["water"] = reasons.get("water", 0) + 1; continue
    if any(n in ("Qingyiyuan_dark_stone", "Qingyiyuan_caihua") and h[0][1] - z < 1.4 for n, z in h[1:3]):
        reasons["corridor"] = reasons.get("corridor", 0) + 1; continue
    # keep off buildings
    near_b = False
    for dx, dy in ((3,0),(-3,0),(0,3),(0,-3)):
        hh = hits(x+dx, y+dy)
        if hh and hh[0][0] not in ("Qingyiyuan_hill", "Qingyiyuan_grass", "Qingyiyuan_lawn", "Qingyiyuan_water") and not veg(hh[0][0]):
            near_b = True
    if near_b:
        reasons["building"] = reasons.get("building", 0) + 1; continue
    edge = (x < -125 or x > 40) and y > 114
    if edge and rng.random() < 0.18 and free(x, y, 3.2):
        mesh = rng.choice([lib["sapling"], lib["blossom"], lib["broad_b"]])
        s = rng.uniform(0.5, 0.7)
        v4t._place_instance(col, f"V8E_T_{serial}", mesh, x, y, h[0][1], s, s, s, rng.uniform(0, 6.28))
        count["T"] += 1; serial += 1
        occ.append((x, y, 2.4, True))
        continue
    if not free(x, y, 1.8):
        reasons["occ"] = reasons.get("occ", 0) + 1; continue
    if rng.random() < 0.72:
        mesh = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]]); kind = "FL"
    else:
        mesh = rng.choice([lib["shrub_a"], lib["shrub_b"]]); kind = "SH"
    s = rng.uniform(1.2, 1.6)
    v4t._place_instance(col, f"V8E_{kind}_{serial}", mesh, x, y, h[0][1], s, s, s, rng.uniform(0, 6.28))
    serial += 1; count[kind] += 1
    occ.append((x, y, 2.5, False))
print("FLANK", count, reasons)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
