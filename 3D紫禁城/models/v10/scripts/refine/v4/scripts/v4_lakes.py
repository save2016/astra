
import bpy, bmesh, math, random
from mathutils import Vector

def _extract_islands(bm):
    bm.verts.ensure_lookup_table()
    visited = set()
    islands = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        iverts = []
        while stack:
            cur = stack.pop()
            iverts.append(cur)
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o.index not in visited:
                    visited.add(o.index)
                    stack.append(o)
        islands.append(iverts)
    return islands

def _island_stats(verts):
    xs = [v.co.x for v in verts]
    ys = [v.co.y for v in verts]
    zs = [v.co.z for v in verts]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    rx = 0.5 * (max(xs) - min(xs))
    ry = 0.5 * (max(ys) - min(ys))
    return cx, cy, rx, ry, min(zs), max(zs)

def _fit_ellipse_params(verts, cx, cy, z_top):
    # Take top ring vertices
    ring = [v.co for v in verts if abs(v.co.z - z_top) < 0.08]
    if len(ring) < 16:
        ring = [v.co for v in verts]
    # PCA for principal axes (rot_z, a, b)
    n = len(ring)
    sxx = sum((p.x - cx) ** 2 for p in ring) / n
    syy = sum((p.y - cy) ** 2 for p in ring) / n
    sxy = sum((p.x - cx) * (p.y - cy) for p in ring) / n
    rot = 0.5 * math.atan2(2.0 * sxy, sxx - syy)
    cr, sr = math.cos(-rot), math.sin(-rot)
    ux = [cr * (p.x - cx) - sr * (p.y - cy) for p in ring]
    uy = [sr * (p.x - cx) + cr * (p.y - cy) for p in ring]
    a = max(abs(x) for x in ux)
    b = max(abs(y) for y in uy)
    return rot, a, b

def _collect_obstacles(scene_objs, exclude_names):
    """Collect 2D points of buildings, walls, bridges, islands, dykes to protect."""
    outer_pts = []   # buildings, walls, corridors (water must not expand into these)
    bridge_pts = []  # bridges, dykes, piers (water edge must stay anchored near 1.0)
    island_pts = []  # lawn/hill islands inside lakes (water must not shrink into these)

    for o in scene_objs:
        if o.type != "MESH" or not o.data or o.name in exclude_names:
            continue
        nl = o.name.lower()
        if any(k in nl for k in ("water", "cypress", "willow", "bark", "outer_ground", "lotus", "grass")):
            continue
        mw = o.matrix_world
        verts = o.data.vertices
        step = max(1, len(verts) // 4000) if len(verts) > 4000 else 1
        if any(k in nl for k in ("bridge", "arch", "yongan")):
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                bridge_pts.append((p.x, p.y))
        elif any(k in nl for k in ("marble",)):
            # marble includes bridges, railings, and building plinths
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                if p.z < 3.5:
                    bridge_pts.append((p.x, p.y))
                outer_pts.append((p.x, p.y))
        elif any(k in nl for k in ("lawn", "hill")):
            # Only elevated islands (z > 0.35) matter for lake interior/dyke protection
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                if p.z > 0.35:
                    island_pts.append((p.x, p.y))
        elif any(k in nl for k in ("red_wall", "grey_wall", "red_wood", "yellow_tile", "green_tile", "pink_wall", "grey_stone", "caihua", "white_stupa")):
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                outer_pts.append((p.x, p.y))
    return outer_pts, bridge_pts, island_pts

def _build_extruded_poly(bm, pts_2d, z0, z1):
    """Add a clean extruded polygon (top, bottom, side skirt) to bmesh."""
    n = len(pts_2d)
    bot_v = [bm.verts.new((x, y, z0)) for (x, y) in pts_2d]
    top_v = [bm.verts.new((x, y, z1)) for (x, y) in pts_2d]
    # Center vertex for clean fan triangulation (avoids concave n-gon issues in EEVEE)
    cx = sum(x for x, _ in pts_2d) / n
    cy = sum(y for _, y in pts_2d) / n
    c_top = bm.verts.new((cx, cy, z1))
    c_bot = bm.verts.new((cx, cy, z0))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((c_top, top_v[i], top_v[j]))
        bm.faces.new((c_bot, bot_v[j], bot_v[i]))
        bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))

def _compute_organic_lake(cx, cy, a, b, rot, seed, outer_pts, bridge_pts, island_pts, n_segs=120, amp=0.17):
    rng = random.Random(seed)
    # Multi-harmonic organic radial profile
    freqs = [2, 3, 4, 5, 6, 7]
    weights = [0.36, 0.28, 0.18, 0.10, 0.05, 0.03]
    phases = [rng.uniform(0, 2 * math.pi) for _ in freqs]
    signs = [rng.choice((-1, 1)) for _ in freqs]

    cr, sr = math.cos(rot), math.sin(rot)
    icr, isr = math.cos(-rot), math.sin(-rot)

    # Pre-filter obstacles near this lake
    max_r = max(a, b) * 1.45 + 30.0
    near_outer = [(x, y) for (x, y) in outer_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_bridge = [(x, y) for (x, y) in bridge_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_island = [(x, y) for (x, y) in island_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]

    # For each angle, find normalized distance q = sqrt((lx/a)^2 + (ly/b)^2) of nearby obstacles
    # Bridge/dyke shoreline crossings -> pin f(theta) near 1.0
    pin_angles = []
    for (x, y) in near_bridge:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.78 <= q <= 1.22:
            pin_angles.append(math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)))

    # Also check elevated islands/dykes near shoreline (like West Dyke in Qingyiyuan!)
    for (x, y) in near_island:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.85 <= q <= 1.15:
            pin_angles.append(math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)))

    # Max outward q allowed per angular bin (from buildings/walls outside the lake)
    max_q = [1.0 + amp * 1.35] * n_segs
    min_q = [1.0 - amp * 1.25] * n_segs

    for (x, y) in near_outer:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.92 <= q <= 1.45:
            ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
            bi = int(ang / (2 * math.pi) * n_segs) % n_segs
            # Keep at least 8m buffer
            buf_q = 8.5 / max(min(a, b), 20.0)
            allowed = max(0.88, q - buf_q)
            for off in range(-4, 5):
                idx = (bi + off) % n_segs
                if allowed < max_q[idx]:
                    max_q[idx] = allowed

    for (x, y) in near_island:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.10 <= q <= 0.92:
            ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
            bi = int(ang / (2 * math.pi) * n_segs) % n_segs
            buf_q = 9.0 / max(min(a, b), 20.0)
            needed = min(1.02, q + buf_q)
            for off in range(-4, 5):
                idx = (bi + off) % n_segs
                if needed > min_q[idx]:
                    min_q[idx] = needed

    # Build raw f(theta)
    fs = []
    for i in range(n_segs):
        th = 2.0 * math.pi * i / n_segs
        val = 0.0
        for k, w, ph, sg in zip(freqs, weights, phases, signs):
            val += sg * w * math.cos(k * th + ph)
        f = 1.0 + amp * val

        # Pin near bridges / shoreline dykes
        if pin_angles:
            min_da = min(abs(((th - pa + math.pi) % (2 * math.pi)) - math.pi) for pa in pin_angles)
            if min_da < 0.24:
                # Smoothly attenuate displacement to 0 at pin
                t = min_da / 0.24
                blend = t * t * (3.0 - 2.0 * t)
                f = 1.0 + (f - 1.0) * blend

        f = max(min_q[i], min(max_q[i], f))
        fs.append(f)

    # Smooth 4 passes for graceful organic curves
    for _ in range(4):
        fs = [0.25 * fs[(i - 1) % n_segs] + 0.5 * fs[i] + 0.25 * fs[(i + 1) % n_segs] for i in range(n_segs)]

    water_pts = []
    bank_pts = []
    for i in range(n_segs):
        th = 2.0 * math.pi * i / n_segs
        f = fs[i]
        lx = a * f * math.cos(th)
        ly = b * f * math.sin(th)
        wx = cx + cr * lx - sr * ly
        wy = cy + sr * lx + cr * ly
        water_pts.append((wx, wy))

        # Bank ring is +3.0m outward
        blx = (a * f + 3.0) * math.cos(th)
        bly = (b * f + 3.0) * math.sin(th)
        bx = cx + cr * blx - sr * bly
        by = cy + sr * blx + cr * bly
        bank_pts.append((bx, by))

    return water_pts, bank_pts

def ensure_matte_water_materials():
    for mat in bpy.data.materials:
        nl = mat.name.lower()
        if "water" in nl and mat.use_nodes and mat.node_tree:
            for n in mat.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = 1.0
                    if "Specular IOR Level" in n.inputs:
                        n.inputs["Specular IOR Level"].default_value = 0.0
                    if "Coat Weight" in n.inputs:
                        n.inputs["Coat Weight"].default_value = 0.0

def reshape_scene_lakes(scene_key, seed_base=400):
    """
    Reshape circular/elliptical lakes in *_water and matching *_dark_stone bank rings.
    Returns list of 2D water polygons (including unchanged rectangular ponds) for tree exclusion.
    """
    ensure_matte_water_materials()
    all_water_polys = []
    reshaped_count = 0

    water_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.lower().endswith("_water")]
    if not water_objs:
        return all_water_polys, 0

    # Find dark_stone objects by prefix
    ds_by_prefix = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.lower().endswith("_dark_stone"):
            ds_by_prefix[o.name[:-11]] = o

    exclude_names = set(o.name for o in water_objs) | set(ds_by_prefix.values())
    outer_pts, bridge_pts, island_pts = _collect_obstacles(bpy.data.objects, {o.name for o in water_objs})

    for wobj in water_objs:
        prefix = wobj.name[:-6]
        dsobj = ds_by_prefix.get(prefix)

        bm_w = bmesh.new()
        bm_w.from_mesh(wobj.data)
        w_islands = _extract_islands(bm_w)

        # Load dark_stone if present
        bm_d = None
        d_islands = []
        if dsobj is not None:
            bm_d = bmesh.new()
            bm_d.from_mesh(dsobj.data)
            d_islands = _extract_islands(bm_d)

        # Check which water islands are circular/elliptical lakes
        new_water_polys = []
        new_bank_polys = []
        w_verts_to_del = []
        d_verts_to_del = []

        for idx, iverts in enumerate(w_islands):
            cx, cy, rx, ry, z0, z1 = _island_stats(iverts)
            n = len(iverts)
            # Elliptical lake criteria: >= 64 verts and both radii >= 35m
            if n >= 64 and rx >= 35.0 and ry >= 35.0:
                rot, a, b = _fit_ellipse_params(iverts, cx, cy, z1)
                # Slightly more organic amplitude for Chengde/Nanyuan/Yuanmingyuan/Changchunyuan
                amp = 0.21 if scene_key in ("chengde_bishushanzhuang", "nanyuan", "changchunyuan", "yuanmingyuan") else 0.16
                if scene_key == "qingyiyuan" and a > 500:
                    amp = 0.13  # Kunming Lake: graceful bays while preserving Long Corridor & West Dyke
                w_pts, b_pts = _compute_organic_lake(
                    cx, cy, a, b, rot, seed_base + idx * 37,
                    outer_pts, bridge_pts, island_pts, n_segs=120, amp=amp
                )
                new_water_polys.append((w_pts, z0, z1))
                all_water_polys.append(w_pts)
                w_verts_to_del.extend(iverts)
                reshaped_count += 1

                # Match corresponding dark_stone bank ring
                if bm_d is not None:
                    best_di = None
                    best_dist = 1e9
                    for di, dverts in enumerate(d_islands):
                        if len(dverts) < 60:
                            continue
                        dcx, dcy, drx, dry, dz0, dz1 = _island_stats(dverts)
                        if dz1 > 1.2:
                            continue
                        dist = math.hypot(dcx - cx, dcy - cy)
                        if dist < 4.0 and abs(drx - rx) < 8.0 and abs(dry - ry) < 8.0:
                            if dist < best_dist:
                                best_dist = dist
                                best_di = (di, dverts, dz0, dz1)
                    if best_di is not None:
                        _, dverts, dz0, dz1 = best_di
                        new_bank_polys.append((b_pts, dz0, dz1))
                        d_verts_to_del.extend(dverts)
            else:
                # Keep non-elliptical water (ponds/moats/canals) as bounding box poly for exclusion
                xs = [v.co.x for v in iverts]; ys = [v.co.y for v in iverts]
                x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                all_water_polys.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

        if new_water_polys:
            bmesh.ops.delete(bm_w, geom=w_verts_to_del, context='VERTS')
            for pts, z0, z1 in new_water_polys:
                _build_extruded_poly(bm_w, pts, z0, z1)
            bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
            bm_w.to_mesh(wobj.data)
            wobj.data.update()
        bm_w.free()

        if bm_d is not None:
            if new_bank_polys:
                bmesh.ops.delete(bm_d, geom=d_verts_to_del, context='VERTS')
                for pts, dz0, dz1 in new_bank_polys:
                    _build_extruded_poly(bm_d, pts, dz0, dz1)
                bmesh.ops.recalc_face_normals(bm_d, faces=bm_d.faces)
                bm_d.to_mesh(dsobj.data)
                dsobj.data.update()
            bm_d.free()

    return all_water_polys, reshaped_count
