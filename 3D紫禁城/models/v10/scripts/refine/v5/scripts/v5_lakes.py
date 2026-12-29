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
    ring = [v.co for v in verts if abs(v.co.z - z_top) < 0.08]
    if len(ring) < 16:
        ring = [v.co for v in verts]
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
    outer_pts = []
    bridge_pts = []
    island_pts = []

    for o in scene_objs:
        if o.type == "FONT" or o.name.startswith("Label_"):
            p = o.matrix_world.translation
            outer_pts.append((p.x, p.y))
            continue
        if o.type != "MESH" or not o.data or o.name in exclude_names:
            continue
        nl = o.name.lower()
        if any(k in nl for k in ("water", "cypress", "willow", "bark", "outer_ground", "lotus", "grass")):
            continue
        mw = o.matrix_world
        verts = o.data.vertices
        step = max(1, len(verts) // 5000) if len(verts) > 5000 else 1
        if any(k in nl for k in ("bridge", "arch", "yongan")):
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                bridge_pts.append((p.x, p.y))
        elif "marble" in nl:
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                if p.z < 3.5:
                    bridge_pts.append((p.x, p.y))
                outer_pts.append((p.x, p.y))
        elif any(k in nl for k in ("lawn", "hill")):
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                if p.z > 0.35:
                    island_pts.append((p.x, p.y))
        elif any(k in nl for k in ("red_wall", "grey_wall", "red_wood", "yellow_tile", "green_tile", "pink_wall", "grey_stone", "caihua", "white_stupa", "hutong")):
            for i in range(0, len(verts), step):
                p = mw @ verts[i].co
                outer_pts.append((p.x, p.y))
    return outer_pts, bridge_pts, island_pts

def _build_extruded_poly(bm, pts_2d, z0, z1, cx=None, cy=None):
    n = len(pts_2d)
    if cx is None or cy is None:
        cx = sum(p[0] for p in pts_2d) / n
        cy = sum(p[1] for p in pts_2d) / n
    bot_v = [bm.verts.new((x, y, z0)) for (x, y) in pts_2d]
    top_v = [bm.verts.new((x, y, z1)) for (x, y) in pts_2d]
    top_c = bm.verts.new((cx, cy, z1))
    bot_c = bm.verts.new((cx, cy, z0))
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
        except ValueError:
            pass
        try:
            bm.faces.new((top_c, top_v[i], top_v[j]))
        except ValueError:
            pass
        try:
            bm.faces.new((bot_c, bot_v[j], bot_v[i]))
        except ValueError:
            pass

def _ang_diff(a, b):
    return abs(((a - b + math.pi) % (2.0 * math.pi)) - math.pi)

def _compute_dramatic_lake(cx, cy, a, b, rot, seed, outer_pts, bridge_pts, island_pts,
                           other_water_pts, scene_key="", n_segs=160, amp=0.28):
    rng = random.Random(seed)
    freqs = [2, 3, 4, 5, 7, 9, 11]
    weights = [0.28, 0.22, 0.16, 0.11, 0.10, 0.08, 0.05]
    phases = [rng.uniform(0, 2 * math.pi) for _ in freqs]
    signs = [rng.choice((-1, 1)) for _ in freqs]

    cr, sr = math.cos(rot), math.sin(rot)
    icr, isr = math.cos(-rot), math.sin(-rot)

    max_r = max(a, b) * 1.55 + 40.0
    near_outer = [(x, y) for (x, y) in outer_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_other_w = [(x, y) for (x, y) in other_water_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_bridge = [(x, y) for (x, y) in bridge_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_island = [(x, y) for (x, y) in island_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]

    # Pin ONLY genuine bridge crossings
    pin_angles = []
    for (x, y) in near_bridge:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.84 <= q <= 1.16:
            pin_angles.append(math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi))

    if scene_key == "qingyiyuan" and a > 500:
        for (x, y) in near_island:
            if x < cx - 180.0:
                dx, dy = x - cx, y - cy
                lx = icr * dx - isr * dy
                ly = isr * dx + icr * dy
                q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
                if 0.86 <= q <= 1.14:
                    pin_angles.append(math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi))

    max_q = [1.34] * n_segs
    min_q = [0.42] * n_segs

    # Outer buildings, walls, labels -> cap max_q
    for (x, y) in near_outer:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.90 <= q <= 1.50:
            ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
            bi = int(ang / (2 * math.pi) * n_segs) % n_segs
            buf_q = 8.5 / max(min(a, b), 20.0)
            allowed = max(0.88, q - buf_q)
            for off in range(-3, 4):
                idx = (bi + off) % n_segs
                if allowed < max_q[idx]:
                    max_q[idx] = allowed

    # Neighboring lakes -> never merge into each other!
    for (x, y) in near_other_w:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.92 <= q <= 1.55:
            ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
            bi = int(ang / (2 * math.pi) * n_segs) % n_segs
            buf_q = 14.0 / max(min(a, b), 20.0)
            allowed = max(0.90, q - buf_q)
            for off in range(-4, 5):
                idx = (bi + off) % n_segs
                if allowed < max_q[idx]:
                    max_q[idx] = allowed

    # Interior islands set min_q; exterior hills cap max_q only
    for (x, y) in near_island:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
        bi = int(ang / (2 * math.pi) * n_segs) % n_segs
        if 0.08 <= q <= 0.88:
            buf_q = 8.5 / max(min(a, b), 20.0)
            needed = min(1.02, q + buf_q)
            for off in range(-4, 5):
                idx = (bi + off) % n_segs
                if needed > min_q[idx]:
                    min_q[idx] = needed
        elif 0.94 <= q <= 1.45:
            buf_q = 5.5 / max(min(a, b), 20.0)
            allowed = max(0.92, q - buf_q)
            for off in range(-3, 4):
                idx = (bi + off) % n_segs
                if allowed < max_q[idx]:
                    max_q[idx] = allowed

    # Non-overlapping, deep curved peninsulas & distinct bays!
    is_kunming = (scene_key == "qingyiyuan" and a > 500)
    n_pen = 3 if is_kunming else 4
    n_bay = 2 if is_kunming else 3
    peninsulas = []
    bays = []
    used_angles = []

    base_off = rng.uniform(0, 2 * math.pi)
    for k in range(n_pen):
        for _ in range(12):
            pa = (base_off + k * (2.0 * math.pi / n_pen) + rng.uniform(-0.30, 0.30)) % (2.0 * math.pi)
            if pin_angles and min(_ang_diff(pa, p) for p in pin_angles) < 0.24:
                continue
            if used_angles and min(_ang_diff(pa, u) for u in used_angles) < 0.50:
                continue
            depth = rng.uniform(0.22, 0.32) if is_kunming else rng.uniform(0.36, 0.52)
            sigma = rng.uniform(0.11, 0.17)
            peninsulas.append((pa, depth, sigma))
            used_angles.append(pa)
            break

    for k in range(n_bay):
        for _ in range(12):
            ba = (base_off + (k + 0.5) * (2.0 * math.pi / n_bay) + rng.uniform(-0.28, 0.28)) % (2.0 * math.pi)
            if pin_angles and min(_ang_diff(ba, p) for p in pin_angles) < 0.24:
                continue
            if used_angles and min(_ang_diff(ba, u) for u in used_angles) < 0.45:
                continue
            height = rng.uniform(0.16, 0.24) if is_kunming else rng.uniform(0.20, 0.32)
            sigma = rng.uniform(0.13, 0.20)
            bays.append((ba, height, sigma))
            used_angles.append(ba)
            break

    fs = []
    for i in range(n_segs):
        th = 2.0 * math.pi * i / n_segs
        val = 0.0
        for k, w, ph, sg in zip(freqs, weights, phases, signs):
            val += sg * w * math.cos(k * th + ph)
        f = 1.0 + amp * val

        for (pa, depth, sigma) in peninsulas:
            d = _ang_diff(th, pa)
            if d < 3.5 * sigma:
                f -= depth * math.exp(-0.5 * (d / sigma) ** 2)

        for (ba, height, sigma) in bays:
            d = _ang_diff(th, ba)
            if d < 3.5 * sigma:
                f += height * math.exp(-0.5 * (d / sigma) ** 2)

        if pin_angles:
            min_da = min(_ang_diff(th, pa) for pa in pin_angles)
            if min_da < 0.14:
                t = min_da / 0.14
                blend = t * t * (3.0 - 2.0 * t)
                f = 1.0 + (f - 1.0) * blend

        f = max(min_q[i], min(max_q[i], f))
        fs.append(f)

    for _ in range(1):
        fs = [0.20 * fs[(i - 1) % n_segs] + 0.60 * fs[i] + 0.20 * fs[(i + 1) % n_segs] for i in range(n_segs)]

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

def reshape_scene_lakes(scene_key, seed_base=500):
    ensure_matte_water_materials()
    all_water_polys = []
    reshaped_count = 0

    water_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.lower().endswith("_water")]
    if not water_objs:
        return all_water_polys, 0

    ds_by_prefix = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.lower().endswith("_dark_stone"):
            ds_by_prefix[o.name[:-11]] = o

    outer_pts, bridge_pts, island_pts = _collect_obstacles(bpy.data.objects, {o.name for o in water_objs})

    for wobj in water_objs:
        prefix = wobj.name[:-6]
        dsobj = ds_by_prefix.get(prefix)

        bm_w = bmesh.new()
        bm_w.from_mesh(wobj.data)
        w_islands = _extract_islands(bm_w)

        # Precompute sampled vertices per island so each lake knows where neighboring lakes are
        isl_samples = [[(v.co.x, v.co.y) for v in iv[::2]] for iv in w_islands]

        bm_d = None
        d_islands = []
        if dsobj is not None:
            bm_d = bmesh.new()
            bm_d.from_mesh(dsobj.data)
            d_islands = _extract_islands(bm_d)

        new_water_polys = []
        new_bank_polys = []
        w_verts_to_del = []
        d_verts_to_del = []

        for idx, iverts in enumerate(w_islands):
            cx, cy, rx, ry, z0, z1 = _island_stats(iverts)
            n = len(iverts)
            if n >= 64 and rx >= 35.0 and ry >= 35.0:
                rot, a, b = _fit_ellipse_params(iverts, cx, cy, z1)
                amp = 0.28 if scene_key in ("chengde_bishushanzhuang", "nanyuan", "changchunyuan", "yuanmingyuan", "jingmingyuan_yuquanshan", "jingyiyuan_xiangshan") else 0.24
                if scene_key == "qingyiyuan" and a > 500:
                    amp = 0.20
                other_w = []
                for j, pts in enumerate(isl_samples):
                    if j != idx:
                        other_w.extend(pts)
                w_pts, b_pts = _compute_dramatic_lake(
                    cx, cy, a, b, rot, seed_base + idx * 53,
                    outer_pts, bridge_pts, island_pts, other_w,
                    scene_key=scene_key, n_segs=160, amp=amp
                )
                new_water_polys.append((w_pts, z0, z1, cx, cy))
                all_water_polys.append(w_pts)
                w_verts_to_del.extend(iverts)
                reshaped_count += 1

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
                        new_bank_polys.append((b_pts, dz0, dz1, cx, cy))
                        d_verts_to_del.extend(dverts)
            else:
                xs = [v.co.x for v in iverts]; ys = [v.co.y for v in iverts]
                x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                all_water_polys.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

        if new_water_polys:
            bmesh.ops.delete(bm_w, geom=w_verts_to_del, context='VERTS')
            for pts, z0, z1, lcx, lcy in new_water_polys:
                _build_extruded_poly(bm_w, pts, z0, z1, lcx, lcy)
            bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
            bm_w.to_mesh(wobj.data)
            wobj.data.update()
        bm_w.free()

        if bm_d is not None:
            if new_bank_polys:
                bmesh.ops.delete(bm_d, geom=d_verts_to_del, context='VERTS')
                for pts, dz0, dz1, lcx, lcy in new_bank_polys:
                    _build_extruded_poly(bm_d, pts, dz0, dz1, lcx, lcy)
                bmesh.ops.recalc_face_normals(bm_d, faces=bm_d.faces)
                bm_d.to_mesh(dsobj.data)
                dsobj.data.update()
            bm_d.free()

    return all_water_polys, reshaped_count
