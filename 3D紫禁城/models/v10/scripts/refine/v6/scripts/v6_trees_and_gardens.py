import bpy, bmesh, math, random, sys
from mathutils import Vector

sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v4/scripts")
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v4_trees_and_gardens as v4t
import v5_trees_and_gardens as v5t


def _create_imperial_curbed_beds():
    """Large, unmistakable schematic imperial garden flower beds with pale marble/stone curbs
    and lush colorful peony/chrysanthemum/azalea mounds for Cam_06_Imperial_Garden and inner gardens."""
    mats = {
        "curb":    v4t._make_mat("V6_MarbleCurb", (0.86, 0.84, 0.79), 0.82),
        "soil":    v4t._make_mat("V6_GardenSoil", (0.30, 0.24, 0.18), 0.94),
        "foliage": v4t._make_mat("V6_LushFoliage", (0.12, 0.30, 0.11), 0.86),
        "peony":   v4t._make_mat("V6_ImpPeonyPink", (0.92, 0.30, 0.48), 0.72),
        "crimson": v4t._make_mat("V6_ImpCrimson", (0.82, 0.12, 0.20), 0.72),
        "gold":    v4t._make_mat("V6_ImpGold", (0.96, 0.72, 0.08), 0.72),
        "orange":  v4t._make_mat("V6_ImpOrange", (0.92, 0.42, 0.10), 0.72),
        "lilac":   v4t._make_mat("V6_ImpLilac", (0.64, 0.38, 0.86), 0.74),
        "cream":   v4t._make_mat("V6_ImpCream", (0.96, 0.93, 0.84), 0.76),
    }
    beds = {}

    # 1. Grand Rectangular Imperial Peony Bed (6.4m x 3.8m, ~1.8m high)
    rng = random.Random(621)
    bm = bmesh.new()
    # Marble curb box + soil base
    bmesh.ops.create_cube(bm, size=1.0, matrix=math.nan if False else __import__("mathutils").Matrix.Translation((0, 0, 0.28)) @ __import__("mathutils").Matrix.Diagonal((6.4, 3.8, 0.56, 1.0)))
    for f in bm.faces:
        f.material_index = 0
    # Foliage cushion
    for k in range(14):
        ox = rng.uniform(-2.4, 2.4)
        oy = rng.uniform(-1.2, 1.2)
        v4t._add_ico_puff(bm, Vector((ox, oy, 0.82)), rng.uniform(0.95, 1.30), rng.uniform(0.85, 1.15), rng.uniform(0.45, 0.65), 2, sub=1, rough=0.14, rng=rng)
    # Prominent vivid peony/crimson/cream flower puffs on top
    for k in range(34):
        ox = rng.uniform(-2.6, 2.6)
        oy = rng.uniform(-1.35, 1.35)
        mi = rng.choices([3, 4, 5, 6], weights=[5, 4, 2, 2])[0]
        z = rng.uniform(1.05, 1.72) if abs(ox) < 1.8 else rng.uniform(0.90, 1.42)
        v4t._add_ico_puff(bm, Vector((ox, oy, z)), rng.uniform(0.48, 0.82), rng.uniform(0.48, 0.80), rng.uniform(0.36, 0.58), mi, sub=1, rough=0.10, rng=rng)
    beds["imp_rect_peony"] = v4t._build_mesh_from_bm(
        "V6_ImpBed_RectPeony", bm,
        [mats["curb"], mats["soil"], mats["foliage"], mats["peony"], mats["crimson"], mats["cream"], mats["lilac"]]
    )

    # 2. Grand Circular Imperial Peony & Gold Flower Mound (diameter ~5.6m, height ~1.9m)
    rng = random.Random(622)
    bm = bmesh.new()
    v4t._add_tapered_cyl(bm, Vector((0, 0, 0.0)), Vector((0, 0, 0.52)), 2.85, 2.75, 16, 0)
    v4t._add_tapered_cyl(bm, Vector((0, 0, 0.48)), Vector((0, 0, 0.62)), 2.55, 2.45, 16, 1)
    for k in range(10):
        a = 2 * math.pi * k / 10.0
        v4t._add_ico_puff(bm, Vector((1.55 * math.cos(a), 1.55 * math.sin(a), 0.85)), 1.05, 1.00, 0.55, 2, sub=1, rough=0.14, rng=rng)
    v4t._add_ico_puff(bm, Vector((0, 0, 1.05)), 1.55, 1.55, 0.72, 2, sub=1, rough=0.12, rng=rng)
    for k in range(30):
        a = rng.uniform(0, 2 * math.pi)
        rad = 2.35 * math.sqrt(rng.random())
        mi = rng.choices([3, 4, 5, 6], weights=[4, 4, 3, 2])[0]
        z = rng.uniform(1.22, 1.88) if rad < 1.3 else rng.uniform(0.95, 1.48)
        v4t._add_ico_puff(bm, Vector((rad * math.cos(a), rad * math.sin(a), z)),
                          rng.uniform(0.50, 0.84), rng.uniform(0.50, 0.84), rng.uniform(0.38, 0.60), mi, sub=1, rough=0.10, rng=rng)
    beds["imp_round_gold"] = v4t._build_mesh_from_bm(
        "V6_ImpBed_RoundGold", bm,
        [mats["curb"], mats["soil"], mats["foliage"], mats["gold"], mats["orange"], mats["peony"], mats["cream"]]
    )

    # 3. Grand Multi-Color Imperial Parterre (5.8m x 3.6m, ~1.75m high)
    rng = random.Random(623)
    bm = bmesh.new()
    M = __import__("mathutils").Matrix
    bmesh.ops.create_cube(bm, size=1.0, matrix=M.Translation((0, 0, 0.26)) @ M.Diagonal((5.8, 3.6, 0.52, 1.0)))
    for f in bm.faces:
        f.material_index = 0
    for k in range(12):
        ox = rng.uniform(-2.2, 2.2)
        oy = rng.uniform(-1.1, 1.1)
        v4t._add_ico_puff(bm, Vector((ox, oy, 0.78)), rng.uniform(0.95, 1.25), rng.uniform(0.85, 1.15), 0.55, 1, sub=1, rough=0.14, rng=rng)
    for k in range(34):
        ox = rng.uniform(-2.4, 2.4)
        oy = rng.uniform(-1.3, 1.3)
        mi = rng.choices([2, 3, 4, 5, 6], weights=[4, 4, 3, 3, 2])[0]
        v4t._add_ico_puff(bm, Vector((ox, oy, rng.uniform(0.98, 1.68))),
                          rng.uniform(0.48, 0.80), rng.uniform(0.48, 0.78), rng.uniform(0.36, 0.58), mi, sub=1, rough=0.10, rng=rng)
    beds["imp_parterre"] = v4t._build_mesh_from_bm(
        "V6_ImpBed_Parterre", bm,
        [mats["curb"], mats["foliage"], mats["peony"], mats["gold"], mats["lilac"], mats["crimson"], mats["cream"]]
    )
    return beds


def _upgrade_forbidden_city_flowers(lib, seed_base=610):
    """Replace tiny V4_FL_* specks in forbidden_city_with_gardens with large, vivid,
    clearly readable imperial garden flower beds, and add well-placed flower beds
    inside the Imperial Garden (Cam_06_Imperial_Garden) without blocking roads, pavilions, or walls."""
    rng = random.Random(seed_base)
    imp_beds = _create_imperial_curbed_beds()
    col = bpy.data.collections.get("V6_Vegetation")
    if col is None:
        col = bpy.data.collections.new("V6_Vegetation")
        bpy.context.scene.collection.children.link(col)

    bed_list = [imp_beds["imp_rect_peony"], imp_beds["imp_round_gold"], imp_beds["imp_parterre"]]

    # 1. Replace every existing tiny V4_FL_* object with a large, prominent imperial flower bed at the same spot
    replaced_fl = 0
    existing_fl_pts = []
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name.startswith("V4_FL_"):
            loc = o.matrix_world.translation.copy()
            rot_z = o.rotation_euler.z
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
            bm_mesh = bed_list[replaced_fl % len(bed_list)]
            s = rng.uniform(1.05, 1.32)
            v4t._place_instance(col, f"V6_FL_{replaced_fl}", bm_mesh, loc.x, loc.y, max(0.0, loc.z), s, s, s * 1.05, rot_z)
            existing_fl_pts.append((loc.x, loc.y))
            replaced_fl += 1

    # 2. Build obstacle grid for the Imperial Garden courtyard (x in [-58, 58], y in [338, 448])
    # Block walls, buildings, walkways, water, rockeries, existing trees/flower beds
    min_x, max_x, min_y, max_y = -58.0, 58.0, 338.0, 448.0
    cell = 1.0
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

    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data:
            continue
        nl = o.name.lower()
        if any(k in nl for k in ("courtyard_stone", "outer_ground")):
            continue
        if o.name.startswith("V6_FL_"):
            p = o.matrix_world.translation
            mark_disk(p.x, p.y, 6.5)
            continue
        if o.name.startswith("V4_T_") or o.name.startswith("V4_SH_"):
            p = o.matrix_world.translation
            mark_disk(p.x, p.y, 4.0)
            continue
        # Buildings, walls, walkways, water, rockery inside Imperial Garden
        if any(k in nl for k in ("imperialgarden_", "royal_walkway", "innergardens_")):
            rad = 4.2 if "walkway" in nl else 3.8
            mw = o.matrix_world
            for v in o.data.vertices:
                p = mw @ v.co
                if min_x - 6 <= p.x <= max_x + 6 and min_y - 6 <= p.y <= max_y + 6:
                    mark_disk(p.x, p.y, rad)

    # Also keep the central N-S axial walkway (x in [-8, 8]) and E-W main path (y in [380, 392]) clear
    for ix in range(nx):
        x = min_x + ix * cell
        for iy in range(ny):
            y = min_y + iy * cell
            if abs(x) < 9.0 or (380.0 <= y <= 394.0 and abs(x) < 35.0):
                blocked[iy * nx + ix] = 1

    # Place additional prominent flower beds in open courtyard pockets visible in Cam_06_Imperial_Garden
    # Candidate zones: east & west flanks of the Imperial Garden (x in [-52,-14] and [14,52], y in [344,442])
    added_fl = 0
    cand_spots = [
        # West & East courtyard parterres clearly visible in Cam_06_Imperial_Garden
        (-36.0, 355.0), (-18.0, 358.0), (-44.0, 382.0), (-32.0, 405.0), (-18.0, 430.0),
        (18.0, 355.0),  (34.0, 358.0),  (46.0, 362.0),  (18.0, 376.0),  (38.0, 382.0),
        (46.0, 392.0),  (24.0, 406.0),  (42.0, 412.0),  (18.0, 428.0),  (34.0, 434.0),
        (-28.0, 370.0), (-46.0, 412.0), (28.0, 368.0),  (48.0, 378.0),  (26.0, 420.0),
    ]
    for (cx, cy) in cand_spots:
        # Search small neighborhood for an unblocked cell
        placed = False
        for dx, dy in [(0,0), (3,0), (-3,0), (0,3), (0,-3), (4,4), (-4,4), (4,-4), (-4,-4), (6,0), (-6,0), (0,6), (0,-6)]:
            px, py = cx + dx, cy + dy
            if not (min_x + 3 <= px <= max_x - 3 and min_y + 3 <= py <= max_y - 3):
                continue
            ix = int((px - min_x) / cell)
            iy = int((py - min_y) / cell)
            if blocked[iy * nx + ix]:
                continue
            bm_mesh = bed_list[(replaced_fl + added_fl) % len(bed_list)]
            s = rng.uniform(1.05, 1.38)
            rot_z = rng.choice([0.0, math.pi * 0.5]) if bm_mesh != imp_beds["imp_round_gold"] else rng.uniform(0, 6.28)
            v4t._place_instance(col, f"V6_FL_{replaced_fl + added_fl}", bm_mesh, px, py, 0.0, s, s, s * 1.08, rot_z)
            mark_disk(px, py, 7.5)
            added_fl += 1
            placed = True
            break

    # Also add 2 blooming pink blossom accent trees in open Imperial Garden corners if free
    added_t = 0
    for (bx, by) in [(-46.0, 356.0), (46.0, 356.0), (48.0, 405.0), (-48.0, 434.0)]:
        ix = int((bx - min_x) / cell)
        iy = int((by - min_y) / cell)
        if 0 <= ix < nx and 0 <= iy < ny and not blocked[iy * nx + ix]:
            v4t._place_instance(col, f"V6_T_Blossom_{added_t}", lib["blossom"], bx, by, 0.0, 1.15, 1.15, 1.15, rng.uniform(0, 6.28))
            mark_disk(bx, by, 6.0)
            added_t += 1

    return 0, added_t, 0, replaced_fl + added_fl


def _fill_targeted_region(col, lib, bvh, is_free, rng, x_rng, y_rng, n_groves, n_flower_groups,
                          grove_sz, tree_zs_rng, fl_scale_rng, min_gdist, max_z, id_prefix,
                          start_t, start_sh, start_fl):
    """Targeted planting pass for specific under-populated camera foregrounds/slopes
    (e.g. Qingyiyuan FrontHill slope & Chengde Lakes foreground lawn)."""
    added_t = 0
    added_sh = 0
    added_fl = 0

    groves_placed = 0
    grove_centers = []
    attempts = 0
    while groves_placed < n_groves and attempts < n_groves * 40:
        attempts += 1
        gx = rng.uniform(*x_rng)
        gy = rng.uniform(*y_rng)
        if not is_free(gx, gy, water_pad=5.5):
            continue
        if any((gx - ox) ** 2 + (gy - oy) ** 2 < min_gdist ** 2 for (ox, oy) in grove_centers):
            continue
        gz0 = v4t._terrain_z(bvh, gx, gy, 0.0) if bvh else 0.0
        if gz0 > max_z:
            continue
        grove_centers.append((gx, gy))
        groves_placed += 1

        n_t = rng.randint(grove_sz[0], grove_sz[1])
        spread = rng.uniform(14.0, 30.0)
        for k in range(n_t):
            ang = rng.uniform(0, 2 * math.pi)
            rad = spread * math.sqrt(rng.random())
            tx = gx + rad * math.cos(ang)
            ty = gy + rad * math.sin(ang)
            if not is_free(tx, ty, water_pad=5.0):
                continue
            tgz = v4t._terrain_z(bvh, tx, ty, gz0) if bvh else gz0
            if tgz > max_z:
                continue
            mesh = rng.choices(
                [lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]],
                weights=[26, 24, 20, 12, 8, 10]
            )[0]
            if k == 0:
                zs = rng.uniform(tree_zs_rng[1] * 0.78, tree_zs_rng[1])
            elif k % 3 == 0:
                zs = rng.uniform(tree_zs_rng[0], tree_zs_rng[0] * 1.40)
            else:
                zs = rng.uniform(tree_zs_rng[0] * 1.15, tree_zs_rng[1] * 0.85)
            xys = zs * rng.uniform(0.82, 1.20)
            v4t._place_instance(
                col, f"{id_prefix}_T_{start_t + added_t}", mesh, tx, ty, tgz,
                xys, xys, zs, rng.uniform(0, 6.28),
                rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)
            )
            added_t += 1

        for _ in range(rng.randint(3, 6)):
            ang = rng.uniform(0, 2 * math.pi)
            rad = spread * rng.uniform(0.35, 1.15)
            sx = gx + rad * math.cos(ang)
            sy = gy + rad * math.sin(ang)
            if not is_free(sx, sy, water_pad=4.5):
                continue
            sgz = v4t._terrain_z(bvh, sx, sy, gz0) if bvh else gz0
            sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
            ss = rng.uniform(0.95, 1.90)
            v4t._place_instance(col, f"{id_prefix}_SH_{start_sh + added_sh}", sm, sx, sy, sgz, ss, ss, ss * 0.9, rng.uniform(0, 6.28))
            added_sh += 1

    fl_placed = 0
    fl_attempts = 0
    while fl_placed < n_flower_groups and fl_attempts < n_flower_groups * 35:
        fl_attempts += 1
        fx = rng.uniform(*x_rng)
        fy = rng.uniform(*y_rng)
        if not is_free(fx, fy, water_pad=5.0):
            continue
        fgz = v4t._terrain_z(bvh, fx, fy, 0.0) if bvh else 0.0
        if fgz > max_z:
            continue
        for j in range(rng.randint(2, 4)):
            jx = fx + rng.uniform(-8.0, 8.0) if j > 0 else fx
            jy = fy + rng.uniform(-8.0, 8.0) if j > 0 else fy
            if not is_free(jx, jy, water_pad=4.5):
                continue
            jgz = v4t._terrain_z(bvh, jx, jy, fgz) if bvh else fgz
            fm = rng.choice([lib["bed_peony"], lib["bed_gold"], lib["bed_mixed"]])
            fs = rng.uniform(*fl_scale_rng)
            v4t._place_instance(col, f"{id_prefix}_FL_{start_fl + added_fl}", fm, jx, jy, jgz, fs, fs, fs * 0.9, rng.uniform(0, 6.28))
            added_fl += 1
        if rng.random() < 0.50:
            bx, by = fx + rng.uniform(-6.0, 6.0), fy + rng.uniform(-6.0, 6.0)
            if is_free(bx, by, water_pad=4.5):
                bgz = v4t._terrain_z(bvh, bx, by, fgz) if bvh else fgz
                bs = rng.uniform(1.0, 1.80)
                v4t._place_instance(col, f"{id_prefix}_T_{start_t + added_t}", lib["blossom"], bx, by, bgz, bs, bs, bs, rng.uniform(0, 6.28))
                added_t += 1
        fl_placed += 1

    return added_t, added_sh, added_fl


def upgrade_trees_and_fill_gardens(scene_key, water_polys, seed_base=600):
    if scene_key == "forbidden_city_with_gardens":
        lib = v4t.create_vegetation_library()
        return _upgrade_forbidden_city_flowers(lib, seed_base=seed_base)

    # Run the base v5 vegetation pass (replaces uniform trees, adds shoreline willows, groves, flowers)
    rep, add_t, add_sh, add_fl = v5t.upgrade_trees_and_fill_gardens(scene_key, water_polys, seed_base=seed_base)

    # Targeted extra fill for Qingyiyuan FrontHill (Cam_QY_02_FrontHill) and Chengde foreground (Cam_CD_03_Lakes)
    if scene_key not in ("qingyiyuan", "chengde_bishushanzhuang"):
        return rep, add_t, add_sh, add_fl

    rng = random.Random(seed_base + 777)
    lib = v4t.create_vegetation_library()
    lib.update(v5t._create_v5_flower_beds())
    col = bpy.data.collections.get("V5_Vegetation")
    if col is None:
        col = bpy.data.collections.new("V5_Vegetation")
        bpy.context.scene.collection.children.link(col)

    terrain_objs = [
        o for o in bpy.data.objects
        if o.type == "MESH" and o.data
        and any(o.name.lower().endswith(s) for s in ("_lawn", "_hill", "_grass"))
    ]
    bvh = v4t._build_terrain_bvh(terrain_objs) if terrain_objs else None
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

    # Build obstacle grid over the targeted region
    if scene_key == "qingyiyuan":
        # Longevity Hill front slope (visible in Cam_QY_02_FrontHill)
        x_rng, y_rng = (-520.0, 460.0), (108.0, 390.0)
    else:
        # Chengde Lakes foreground & lakeside lawn (visible in Cam_CD_03_Lakes)
        x_rng, y_rng = (260.0, 1220.0), (-1260.0, -320.0)

    min_x, max_x = x_rng
    min_y, max_y = y_rng
    cell = 5.0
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
        rad = 11.0 if any(k in nl for k in ("wall", "wood", "tile", "marble", "pink", "grey_stone", "stupa", "bridge")) else 7.5
        mw = o.matrix_world
        verts = o.data.vertices
        step = max(1, len(verts) // 6000) if len(verts) > 6000 else 1
        for i in range(0, len(verts), step):
            p = mw @ verts[i].co
            if min_x - rad <= p.x <= max_x + rad and min_y - rad <= p.y <= max_y + rad:
                mark_disk(p.x, p.y, rad)

    def is_free(x, y, water_pad=5.0):
        if x < min_x or x > max_x or y < min_y or y > max_y:
            return False
        ix = int((x - min_x) / cell)
        iy = int((y - min_y) / cell)
        if blocked[iy * nx + ix]:
            return False
        if _hit_z(bvh, x, y) is None:
            return False
        if is_in_water(x, y, pad=water_pad):
            return False
        return True

    if scene_key == "qingyiyuan":
        dt, dsh, dfl = _fill_targeted_region(
            col, lib, bvh, is_free, rng, x_rng, y_rng,
            n_groves=75, n_flower_groups=48, grove_sz=(4, 8),
            tree_zs_rng=(0.85, 2.25), fl_scale_rng=(1.10, 1.85),
            min_gdist=20.0, max_z=52.0, id_prefix="V6_QY",
            start_t=rep + add_t, start_sh=add_sh, start_fl=add_fl
        )
    else:
        dt, dsh, dfl = _fill_targeted_region(
            col, lib, bvh, is_free, rng, x_rng, y_rng,
            n_groves=95, n_flower_groups=58, grove_sz=(5, 10),
            tree_zs_rng=(1.00, 2.55), fl_scale_rng=(1.25, 2.15),
            min_gdist=24.0, max_z=25.0, id_prefix="V6_CD",
            start_t=rep + add_t, start_sh=add_sh, start_fl=add_fl
        )

    return rep, add_t + dt, add_sh + dsh, add_fl + dfl
