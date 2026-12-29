import bpy, bmesh, math, random, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
import v4_trees_and_gardens as v4t

def _create_v5_flower_beds():
    """Larger, vivid schematic flower beds that read clearly in both close-up and aerial cameras."""
    mats = {
        "soil":    v4t._make_mat("V5_SoilBed", (0.34, 0.28, 0.22), 0.94),
        "shrub":   v4t._make_mat("V5_FoliageGreen", (0.14, 0.29, 0.11), 0.88),
        "peony":   v4t._make_mat("V5_PeonyPink", (0.88, 0.34, 0.48), 0.78),
        "crimson": v4t._make_mat("V5_CrimsonRed", (0.78, 0.14, 0.22), 0.78),
        "gold":    v4t._make_mat("V5_MarigoldGold", (0.94, 0.68, 0.10), 0.78),
        "orange":  v4t._make_mat("V5_FlowerOrange", (0.90, 0.40, 0.12), 0.78),
        "lilac":   v4t._make_mat("V5_FlowerLilac", (0.62, 0.42, 0.82), 0.80),
        "cream":   v4t._make_mat("V5_FlowerCream", (0.94, 0.91, 0.82), 0.80),
    }
    beds = {}

    # 1. Grand Peony Flower Bed (牡丹花坛, ~5.5m wide)
    rng = random.Random(521)
    bm = bmesh.new()
    v4t._add_tapered_cyl(bm, Vector((0, 0, 0.0)), Vector((0, 0, 0.35)), 2.8, 2.6, 12, 0)
    for k in range(8):
        a = 2 * math.pi * k / 8.0
        v4t._add_ico_puff(bm, Vector((1.55 * math.cos(a), 1.55 * math.sin(a), 0.55)), 1.05, 0.95, 0.52, 1, sub=1, rough=0.14, rng=rng)
    v4t._add_ico_puff(bm, Vector((0, 0, 0.72)), 1.45, 1.45, 0.65, 1, sub=1, rough=0.12, rng=rng)
    for k in range(22):
        a = rng.uniform(0, 2 * math.pi)
        rad = 2.25 * math.sqrt(rng.random())
        mi = rng.choices([2, 3, 4], weights=[5, 3, 2])[0]
        z = rng.uniform(0.82, 1.38) if rad < 1.3 else rng.uniform(0.68, 1.08)
        v4t._add_ico_puff(bm, Vector((rad * math.cos(a), rad * math.sin(a), z)),
                          rng.uniform(0.48, 0.76), rng.uniform(0.48, 0.76), rng.uniform(0.35, 0.54), mi, sub=1, rough=0.10, rng=rng)
    beds["bed_peony"] = v4t._build_mesh_from_bm("V5_FlowerBed_Peony", bm, [mats["soil"], mats["shrub"], mats["peony"], mats["crimson"], mats["cream"]])

    # 2. Golden Chrysanthemum / Marigold Bed (金菊花坛, ~5.5m wide)
    rng = random.Random(522)
    bm = bmesh.new()
    v4t._add_tapered_cyl(bm, Vector((0, 0, 0.0)), Vector((0, 0, 0.35)), 2.7, 2.5, 12, 0)
    for k in range(7):
        a = 2 * math.pi * k / 7.0
        v4t._add_ico_puff(bm, Vector((1.45 * math.cos(a), 1.45 * math.sin(a), 0.55)), 1.0, 0.95, 0.50, 1, sub=1, rough=0.14, rng=rng)
    for k in range(22):
        a = rng.uniform(0, 2 * math.pi)
        rad = 2.2 * math.sqrt(rng.random())
        mi = rng.choices([2, 3, 4], weights=[5, 3, 2])[0]
        z = rng.uniform(0.75, 1.30)
        v4t._add_ico_puff(bm, Vector((rad * math.cos(a), rad * math.sin(a), z)),
                          rng.uniform(0.46, 0.74), rng.uniform(0.46, 0.74), rng.uniform(0.34, 0.52), mi, sub=1, rough=0.10, rng=rng)
    beds["bed_gold"] = v4t._build_mesh_from_bm("V5_FlowerBed_Gold", bm, [mats["soil"], mats["shrub"], mats["gold"], mats["orange"], mats["cream"]])

    # 3. Multi-Color Imperial Garden Flower Border (五彩花境, ~7.2m long x 4.4m wide)
    rng = random.Random(523)
    bm = bmesh.new()
    for k in range(9):
        ox = rng.uniform(-2.6, 2.6)
        oy = rng.uniform(-1.4, 1.4)
        v4t._add_ico_puff(bm, Vector((ox, oy, 0.50)), rng.uniform(1.0, 1.4), rng.uniform(0.9, 1.25), 0.52, 0, sub=1, rough=0.14, rng=rng)
    for k in range(28):
        ox = rng.uniform(-3.0, 3.0)
        oy = rng.uniform(-1.7, 1.7)
        mi = rng.choices([1, 2, 3, 4, 5], weights=[4, 3, 3, 2, 2])[0]
        v4t._add_ico_puff(bm, Vector((ox, oy, rng.uniform(0.72, 1.32))),
                          rng.uniform(0.50, 0.80), rng.uniform(0.48, 0.76), rng.uniform(0.36, 0.56), mi, sub=1, rough=0.10, rng=rng)
    beds["bed_mixed"] = v4t._build_mesh_from_bm("V5_FlowerBorder_Mixed", bm, [mats["shrub"], mats["peony"], mats["gold"], mats["lilac"], mats["crimson"], mats["cream"]])

    return beds

def upgrade_trees_and_fill_gardens(scene_key, water_polys, seed_base=600):
    rng = random.Random(seed_base)
    lib = v4t.create_vegetation_library()
    beds = _create_v5_flower_beds()
    lib.update(beds)

    col = bpy.data.collections.get("V5_Vegetation")
    if col is None:
        col = bpy.data.collections.new("V5_Vegetation")
        bpy.context.scene.collection.children.link(col)

    w_bboxes = []
    for poly in water_polys:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        w_bboxes.append((min(xs), max(xs), min(ys), max(ys), poly))

    terrain_objs = [
        o for o in bpy.data.objects
        if o.type == "MESH" and o.data
        and any(o.name.lower().endswith(s) for s in ("_lawn", "_hill", "_grass"))
    ]
    bvh = v4t._build_terrain_bvh(terrain_objs) if terrain_objs else None

    # Exact water BVH built from the newly reshaped *_water meshes!
    water_mesh_objs = [
        o for o in bpy.data.objects
        if o.type == "MESH" and o.data and "water" in o.name.lower()
    ]
    bvh_water = v4t._build_terrain_bvh(water_mesh_objs) if water_mesh_objs else None

    def _hit_z(tree, x, y):
        if tree is None:
            return None
        hit = tree.ray_cast(Vector((x, y, 500.0)), Vector((0.0, 0.0, -1.0)), 600.0)
        return hit[0].z if hit[0] is not None else None

    def _pt_in_water(x, y):
        wz = _hit_z(bvh_water, x, y)
        if wz is None:
            return False
        tz = _hit_z(bvh, x, y)
        # Land/island only overrides water if terrain is clearly ABOVE the water surface!
        if tz is not None and tz > wz + 0.18:
            return False
        return True

    def is_in_water(x, y, pad=0.0):
        if _pt_in_water(x, y):
            return True
        if pad > 0.0:
            for k in range(8):
                a = k * (math.pi * 0.25)
                if _pt_in_water(x + pad * math.cos(a), y + pad * math.sin(a)):
                    return True
        return False

    # 1. Replace existing uniform trees with varied-height detailed linked meshes
    willow_centers = []
    old_tree_objs = []
    bark_objs = []
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.data:
            continue
        nl = o.name.lower()
        if nl.endswith("_willow"):
            willow_centers.extend(v4t._extract_willow_centers(o))
            old_tree_objs.append(o)
        elif nl.endswith("_cypress"):
            old_tree_objs.append(o)
        elif nl.endswith("_bark"):
            bark_objs.append(o)
            old_tree_objs.append(o)

    replaced = 0
    existing_pts = []
    for bobj in bark_objs:
        trunks = v4t._extract_bark_positions(bobj)
        for (tx, ty, tz, th) in trunks:
            if is_in_water(tx, ty, pad=2.0):
                continue
            is_willow = any((tx - wx) ** 2 + (ty - wy) ** 2 < 9.0 for (wx, wy) in willow_centers)
            if is_willow:
                mesh = lib["willow"]
                zs = rng.uniform(0.85, 1.65)
                xys = zs * rng.uniform(0.90, 1.18)
            else:
                if scene_key == "forbidden_city_with_gardens":
                    mesh = rng.choices([lib["pine"], lib["cypress"], lib["broad_a"], lib["blossom"]], weights=[4, 4, 2, 1])[0]
                    zs = rng.uniform(0.70, 1.65)
                else:
                    mesh = rng.choices(
                        [lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]],
                        weights=[25, 25, 20, 14, 9, 7]
                    )[0]
                    zs = rng.uniform(0.65, 2.25)
                xys = zs * rng.uniform(0.78, 1.22)
            gz = v4t._terrain_z(bvh, tx, ty, tz) if bvh else tz
            if bvh and abs(gz - tz) > 4.0 and tz > 0.2:
                gz = tz
            v4t._place_instance(
                col, f"V5_T_{replaced}", mesh, tx, ty, gz,
                xys, xys, zs, rng.uniform(0, 2 * math.pi),
                rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)
            )
            existing_pts.append((tx, ty, gz))
            replaced += 1

    for o in old_tree_objs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)

    added_trees = 0
    added_shrubs = 0
    added_flowers = 0

    if scene_key == "forbidden_city_with_gardens":
        # Richer, clearly readable peony & gold flower beds beside palace garden trees
        for idx, (tx, ty, tz) in enumerate(existing_pts):
            if idx % 2 == 0:
                ang = rng.uniform(0, 2 * math.pi)
                fx, fy = tx + 3.8 * math.cos(ang), ty + 3.8 * math.sin(ang)
                if not is_in_water(fx, fy, pad=2.0):
                    fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
                    s = rng.uniform(0.45, 0.72)
                    v4t._place_instance(col, f"V5_FL_{added_flowers}", fm, fx, fy, tz, s, s, s, rng.uniform(0, 6.28))
                    added_flowers += 1
            if idx % 3 == 0:
                ang = rng.uniform(0, 2 * math.pi)
                sx, sy = tx + 2.8 * math.cos(ang), ty + 2.8 * math.sin(ang)
                if not is_in_water(sx, sy, pad=2.0):
                    sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
                    s = rng.uniform(0.65, 1.05)
                    v4t._place_instance(col, f"V5_SH_{added_shrubs}", sm, sx, sy, tz, s, s, s, rng.uniform(0, 6.28))
                    added_shrubs += 1
        return replaced, added_trees, added_shrubs, added_flowers

    # Valid bounds
    if scene_key == "jingshan_huangcheng_beijing":
        valid_objs = [o for o in terrain_objs if any(k in o.name.lower() for k in ("jingshan", "huangcheng"))]
    else:
        valid_objs = terrain_objs

    if not valid_objs:
        return replaced, added_trees, added_shrubs, added_flowers

    min_x, max_x = 1e9, -1e9
    min_y, max_y = 1e9, -1e9
    for o in valid_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if p.x < min_x: min_x = p.x
            if p.x > max_x: max_x = p.x
            if p.y < min_y: min_y = p.y
            if p.y > max_y: max_y = p.y

    min_x += 18.0; max_x -= 18.0; min_y += 18.0; max_y -= 18.0
    if max_x <= min_x or max_y <= min_y:
        return replaced, added_trees, added_shrubs, added_flowers

    cell = 6.0
    nx = int((max_x - min_x) / cell) + 1
    ny = int((max_y - min_y) / cell) + 1
    blocked = bytearray(nx * ny)

    def mark_disk(cx, cy, rad):
        r_c = int(math.ceil(rad / cell))
        ix0 = max(0, int((cx - min_x) / cell) - r_c)
        ix1 = min(nx - 1, int((cx - min_x) / cell) + r_c)
        iy0 = max(0, int((cy - min_y) / cell) - r_c)
        iy1 = min(ny - 1, int((cy - min_y) / cell) + r_c)
        for iy in range(iy0, iy1 + 1):
            row = iy * nx
            for ix in range(ix0, ix1 + 1):
                blocked[row + ix] = 1

    # Mark all obstacles (buildings, walls, roads, bridges, courtyards, hutongs, labels)
    for o in bpy.data.objects:
        if o.type == "FONT" or o.name.startswith("Label_"):
            p = o.matrix_world.translation
            mark_disk(p.x, p.y, 18.0)
            continue
        if o.type != "MESH" or not o.data:
            continue
        nl = o.name.lower()
        if any(k in nl for k in ("lawn", "hill", "grass", "outer_ground", "v5_t_", "v5_sh_", "v5_fl_", "v4_t_", "water")):
            continue
        rad = 11.0 if any(k in nl for k in ("wall", "wood", "tile", "marble", "pink", "grey_stone", "stupa", "hutong")) else 7.5
        mw = o.matrix_world
        verts = o.data.vertices
        step = max(1, len(verts) // 6000) if len(verts) > 6000 else 1
        for i in range(0, len(verts), step):
            p = mw @ verts[i].co
            if min_x - rad <= p.x <= max_x + rad and min_y - rad <= p.y <= max_y + rad:
                mark_disk(p.x, p.y, rad)

    valid_bvh = v4t._build_terrain_bvh(valid_objs)

    def is_free(x, y, water_pad=5.5):
        if x < min_x or x > max_x or y < min_y or y > max_y:
            return False
        ix = int((x - min_x) / cell)
        iy = int((y - min_y) / cell)
        if blocked[iy * nx + ix]:
            return False
        # Must actually sit on valid garden lawn/hill (prevents trees outside L-shaped garden walls!)
        if _hit_z(valid_bvh, x, y) is None:
            return False
        if is_in_water(x, y, pad=water_pad):
            return False
        return True

    # Much richer fill budgets so aerial views look lush and natural instead of bare!
    cfg = {
        "nanyuan":                     (580, 175, 160, (8, 15), (1.20, 3.00), (1.35, 2.25)),
        "chengde_bishushanzhuang":     (420, 140, 140, (5, 11), (0.95, 2.65), (1.15, 1.90)),
        "yuanmingyuan":                (390, 185, 165, (5, 10), (0.85, 2.45), (1.10, 1.85)),
        "qingyiyuan":                  (270, 135, 130, (4, 9),  (0.80, 2.35), (1.05, 1.75)),
        "jingmingyuan_yuquanshan":     (250, 125, 120, (4, 9),  (0.80, 2.30), (1.00, 1.70)),
        "jingyiyuan_xiangshan":        (260, 120, 80,  (5, 10), (0.80, 2.35), (1.00, 1.70)),
        "changchunyuan":               (230, 130, 125, (4, 9),  (0.80, 2.25), (1.00, 1.70)),
        "beihai_xiyuan":               (170, 105, 115, (4, 8),  (0.75, 2.15), (0.95, 1.55)),
        "jingshan_huangcheng_beijing": (105, 55,  85,  (4, 8),  (0.80, 2.20), (0.95, 1.55)),
    }
    n_groves, n_flower_groups, n_shore_willows, grove_sz, tree_zs_rng, fl_scale_rng = cfg.get(
        scene_key, (200, 100, 100, (4, 8), (0.80, 2.20), (1.0, 1.65))
    )

    # A) Lakeshore weeping willows, shoreline shrubs & blossom trees along newly reshaped irregular banks
    shore_candidates = []
    for poly in water_polys:
        if len(poly) < 32:
            continue
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        for i in range(0, len(poly), 2):
            px, py = poly[i]
            # Outward normal via adjacent vertices
            p_prev = poly[(i - 1) % len(poly)]
            p_next = poly[(i + 1) % len(poly)]
            tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            # Try both perpendiculars and pick the one NOT in water
            tlen = math.hypot(tx, ty)
            if tlen < 1e-4:
                continue
            nx1, ny1 = ty / tlen, -tx / tlen
            off = rng.uniform(7.5, 15.0)
            sx, sy = px + nx1 * off, py + ny1 * off
            if is_in_water(sx, sy, pad=2.0):
                sx, sy = px - nx1 * off, py - ny1 * off
            if is_free(sx, sy, water_pad=4.5):
                shore_candidates.append((sx, sy))

    rng.shuffle(shore_candidates)
    placed_shore = []
    for (sx, sy) in shore_candidates:
        if len(placed_shore) >= n_shore_willows:
            break
        if any((sx - ox) ** 2 + (sy - oy) ** 2 < 20.0 ** 2 for (ox, oy) in placed_shore):
            continue
        gz = v4t._terrain_z(bvh, sx, sy, 0.0) if bvh else 0.0
        if gz > 10.0:
            continue
        for k in range(rng.randint(1, 3)):
            jx = sx + rng.uniform(-7.0, 7.0) if k > 0 else sx
            jy = sy + rng.uniform(-7.0, 7.0) if k > 0 else sy
            if not is_free(jx, jy, water_pad=4.5):
                continue
            jgz = v4t._terrain_z(bvh, jx, jy, gz) if bvh else gz
            mesh = rng.choices([lib["willow"], lib["blossom"], lib["broad_a"]], weights=[6, 2, 2])[0]
            zs = rng.uniform(0.90, 1.95)
            xys = zs * rng.uniform(0.92, 1.18)
            v4t._place_instance(col, f"V5_T_{replaced + added_trees}", mesh, jx, jy, jgz, xys, xys, zs, rng.uniform(0, 6.28))
            added_trees += 1
        # Add lakeside flower bed on ~40% of shoreline spots
        if rng.random() < 0.42:
            fx, fy = sx + rng.uniform(-7.0, 7.0), sy + rng.uniform(-7.0, 7.0)
            if is_free(fx, fy, water_pad=4.5):
                fgz = v4t._terrain_z(bvh, fx, fy, gz) if bvh else gz
                fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
                fs = rng.uniform(*fl_scale_rng)
                v4t._place_instance(col, f"V5_FL_{added_flowers}", fm, fx, fy, fgz, fs, fs, fs * 0.85, rng.uniform(0, 6.28))
                added_flowers += 1
        placed_shore.append((sx, sy))

    # B) Dense, natural multi-height woodland groves across empty lawns & hills
    groves_placed = 0
    grove_centers = []
    min_gdist = 36.0 if scene_key in ("nanyuan", "chengde_bishushanzhuang", "yuanmingyuan") else 26.0
    attempts = 0
    max_attempts = n_groves * 28

    while groves_placed < n_groves and attempts < max_attempts:
        attempts += 1
        gx = rng.uniform(min_x, max_x)
        gy = rng.uniform(min_y, max_y)
        if not is_free(gx, gy, water_pad=6.0):
            continue
        if any((gx - ox) ** 2 + (gy - oy) ** 2 < min_gdist ** 2 for (ox, oy) in grove_centers):
            continue

        grove_centers.append((gx, gy))
        groves_placed += 1
        gz0 = v4t._terrain_z(bvh, gx, gy, 0.0) if bvh else 0.0

        # Pick a dominant height tier for this grove + mix tall & short trees for clear aerial silhouette!
        n_t = rng.randint(grove_sz[0], grove_sz[1])
        spread = rng.uniform(18.0, 42.0) if scene_key in ("nanyuan", "chengde_bishushanzhuang", "yuanmingyuan") else rng.uniform(14.0, 28.0)

        for k in range(n_t):
            ang = rng.uniform(0, 2 * math.pi)
            rad = spread * math.sqrt(rng.random())
            tx = gx + rad * math.cos(ang)
            ty = gy + rad * math.sin(ang)
            if not is_free(tx, ty, water_pad=5.5):
                continue
            tgz = v4t._terrain_z(bvh, tx, ty, gz0) if bvh else gz0
            if tgz > 4.0:
                mesh = rng.choices([lib["pine"], lib["cypress"], lib["broad_a"], lib["sapling"], lib["blossom"]], weights=[34, 30, 18, 10, 8])[0]
            else:
                mesh = rng.choices([lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]], weights=[22, 22, 22, 16, 10, 8])[0]
            # Strong height contrast: tall anchor trees + medium + low saplings
            if k == 0 or (k == 1 and n_t >= 7):
                zs = rng.uniform(tree_zs_rng[1] * 0.78, tree_zs_rng[1])
            elif k % 3 == 0:
                zs = rng.uniform(tree_zs_rng[0], tree_zs_rng[0] * 1.45)
            else:
                zs = rng.uniform(tree_zs_rng[0] * 1.2, tree_zs_rng[1] * 0.82)
            xys = zs * rng.uniform(0.80, 1.22)
            v4t._place_instance(
                col, f"V5_T_{replaced + added_trees}", mesh, tx, ty, tgz,
                xys, xys, zs, rng.uniform(0, 6.28),
                rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)
            )
            added_trees += 1

        # Understory shrubs around each grove
        for _ in range(rng.randint(3, 6)):
            ang = rng.uniform(0, 2 * math.pi)
            rad = spread * rng.uniform(0.45, 1.18)
            sx = gx + rad * math.cos(ang)
            sy = gy + rad * math.sin(ang)
            if not is_free(sx, sy, water_pad=5.0):
                continue
            sgz = v4t._terrain_z(bvh, sx, sy, gz0) if bvh else gz0
            sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
            ss = rng.uniform(0.90, 1.95)
            v4t._place_instance(col, f"V5_SH_{added_shrubs}", sm, sx, sy, sgz, ss, ss, ss * 0.9, rng.uniform(0, 6.28))
            added_shrubs += 1

    # C) Prominent colorful garden flower beds & blossom clusters (readable from aerial & close cameras!)
    fl_placed = 0
    fl_attempts = 0
    while fl_placed < n_flower_groups and fl_attempts < n_flower_groups * 24:
        fl_attempts += 1
        fx = rng.uniform(min_x, max_x)
        fy = rng.uniform(min_y, max_y)
        if not is_free(fx, fy, water_pad=5.5):
            continue
        fgz = v4t._terrain_z(bvh, fx, fy, 0.0) if bvh else 0.0
        if fgz > 14.0:
            continue
        # Place a cluster of 2-4 large flower beds + optional pink blossom tree
        for j in range(rng.randint(2, 4)):
            jx = fx + rng.uniform(-9.0, 9.0) if j > 0 else fx
            jy = fy + rng.uniform(-9.0, 9.0) if j > 0 else fy
            if not is_free(jx, jy, water_pad=5.0):
                continue
            jgz = v4t._terrain_z(bvh, jx, jy, fgz) if bvh else fgz
            fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
            fs = rng.uniform(*fl_scale_rng)
            v4t._place_instance(col, f"V5_FL_{added_flowers}", fm, jx, jy, jgz, fs, fs, fs * 0.85, rng.uniform(0, 6.28))
            added_flowers += 1
        if rng.random() < 0.45:
            bx = fx + rng.uniform(-7.0, 7.0)
            by = fy + rng.uniform(-7.0, 7.0)
            if is_free(bx, by, water_pad=5.0):
                bgz = v4t._terrain_z(bvh, bx, by, fgz) if bvh else fgz
                bs = rng.uniform(1.0, 1.85)
                v4t._place_instance(col, f"V5_T_{replaced + added_trees}", lib["blossom"], bx, by, bgz, bs, bs, bs, rng.uniform(0, 6.28))
                added_trees += 1
        fl_placed += 1

    return replaced, added_trees, added_shrubs, added_flowers
