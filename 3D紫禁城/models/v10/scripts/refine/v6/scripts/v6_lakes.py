import bpy, bmesh, math, random, sys
from mathutils import Vector

sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes

_extract_islands = v5_lakes._extract_islands
_island_stats = v5_lakes._island_stats
_fit_ellipse_params = v5_lakes._fit_ellipse_params
_collect_obstacles = v5_lakes._collect_obstacles
_build_extruded_poly = v5_lakes._build_extruded_poly
_ang_diff = v5_lakes._ang_diff
ensure_matte_water_materials = v5_lakes.ensure_matte_water_materials


def _signed_ang_diff(th, center):
    return ((th - center + math.pi) % (2.0 * math.pi)) - math.pi


def _skewed_bump(th, center, sigma_l, sigma_r):
    d = _signed_ang_diff(th, center)
    sig = sigma_l if d < 0 else sigma_r
    if abs(d) > 3.5 * sig:
        return 0.0
    return math.exp(-0.5 * (d / sig) ** 2)


def _compute_constraints(cx, cy, a, b, rot, outer_pts, bridge_pts, island_pts, other_water_pts,
                         scene_key="", n_segs=160, is_kunming=False):
    icr, isr = math.cos(-rot), math.sin(-rot)
    max_r = max(a, b) * 1.60 + 50.0
    near_outer = [(x, y) for (x, y) in outer_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_other_w = [(x, y) for (x, y) in other_water_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_bridge = [(x, y) for (x, y) in bridge_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]
    near_island = [(x, y) for (x, y) in island_pts if abs(x - cx) < max_r and abs(y - cy) < max_r]

    pin_angles = []
    if is_kunming:
        # For Kunming Lake, pin ONLY genuine bridge landings (West Dyke north/south & 17-Arch Bridge east landing)
        # Seventeen-Arch Bridge: x in [104, 471], y in [-564, -516] -> east landing around (470, -540)
        # West Dyke: x in [-414, -333], y in [-655, 41] -> north landing (-340, 40), south landing (-410, -650)
        for (px, py) in [(470.0, -540.0), (-340.0, 40.0), (-410.0, -650.0)]:
            dx, dy = px - cx, py - cy
            lx = icr * dx - isr * dy
            ly = isr * dx + icr * dy
            pin_angles.append(math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi))
    else:
        for (x, y) in near_bridge:
            dx, dy = x - cx, y - cy
            lx = icr * dx - isr * dy
            ly = isr * dx + icr * dy
            q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
            if 0.84 <= q <= 1.16:
                pin_angles.append(math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi))

    max_q = [1.32] * n_segs
    min_q = [0.46] * n_segs

    for (x, y) in near_outer:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.88 <= q <= 1.50:
            ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
            bi = int(ang / (2 * math.pi) * n_segs) % n_segs
            buf_q = (12.0 if is_kunming else 8.5) / max(min(a, b), 20.0)
            allowed = max(0.86, q - buf_q)
            for off in range(-3, 4):
                idx = (bi + off) % n_segs
                if allowed < max_q[idx]:
                    max_q[idx] = allowed

    for (x, y) in near_other_w:
        dx, dy = x - cx, y - cy
        lx = icr * dx - isr * dy
        ly = isr * dx + icr * dy
        q = math.hypot(lx / max(a, 1.0), ly / max(b, 1.0))
        if 0.90 <= q <= 1.55:
            ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
            bi = int(ang / (2 * math.pi) * n_segs) % n_segs
            buf_q = 15.0 / max(min(a, b), 20.0)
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
        ang = math.atan2(ly / max(b, 1.0), lx / max(a, 1.0)) % (2 * math.pi)
        bi = int(ang / (2 * math.pi) * n_segs) % n_segs
        if 0.08 <= q <= 0.86:
            buf_q = 9.0 / max(min(a, b), 20.0)
            needed = min(1.00, q + buf_q)
            for off in range(-4, 5):
                idx = (bi + off) % n_segs
                if needed > min_q[idx]:
                    min_q[idx] = needed
        elif 0.94 <= q <= 1.45:
            buf_q = 6.0 / max(min(a, b), 20.0)
            allowed = max(0.90, q - buf_q)
            for off in range(-3, 4):
                idx = (bi + off) % n_segs
                if allowed < max_q[idx]:
                    max_q[idx] = allowed

    if is_kunming:
        # Ensure Nanhu Island (around x=130, y=-540) and West Dyke stay well inside water
        # While allowing deep bays/headlands along east, south, and west shores!
        for i in range(n_segs):
            th = 2.0 * math.pi * i / n_segs
            # North shore (near Long Corridor & Longevity Hill, th in [0.18*pi, 0.82*pi]):
            # keep gentle, do not expand into Long Corridor
            if 0.30 * math.pi <= th <= 0.82 * math.pi:
                max_q[i] = min(max_q[i], 1.00)
                min_q[i] = max(min_q[i], 0.86)
            else:
                # Allow substantial inward headlands & outward bays on east, south, and west shores
                min_q[i] = min(min_q[i], 0.62)
                max_q[i] = min(max_q[i], 1.24)

    return pin_angles, min_q, max_q


def _compute_kunming_lake(cx, cy, a, b, rot, seed, outer_pts, bridge_pts, island_pts, other_water_pts, n_segs=180):
    """Dedicated natural shoreline for Qingyiyuan Kunming Lake:
    obvious bays & headlands on east, south, and west shores while preserving
    West Dyke, six arched bridges, Nanhu Island, Seventeen-Arch Bridge, and north Long Corridor."""
    rng = random.Random(seed)
    pin_angles, min_q, max_q = _compute_constraints(
        cx, cy, a, b, rot, outer_pts, bridge_pts, island_pts, other_water_pts,
        scene_key="qingyiyuan", n_segs=n_segs, is_kunming=True
    )

    # Carefully placed asymmetric headlands (negative) & bays (positive) around Kunming Lake
    # Angles in ellipse parameter th (0=East, pi/2=North, pi=West, 3pi/2=South):
    # North shore is [0.18pi, 0.82pi] (~32..148 deg) -> keep gentle
    # East shore: [-0.28pi, 0.18pi] (note 17-Arch east landing is around (-0.15pi))
    # South shore: [1.18pi, 1.72pi] (note West Dyke south is around 1.26pi)
    # West shore: [0.82pi, 1.20pi]
    features = [
        # (angle_rad, amplitude, sigma_l, sigma_r)
        # Northeast gentle shoreline inside East Palace Gate road (no overflow!)
        (0.16 * math.pi,  -0.10, 0.18, 0.16),
        # Mid-east bay north of Kuoru Pavilion
        (0.02 * math.pi,  +0.08, 0.14, 0.14),
        # East shore prominent headland at Kuoru Pavilion / 17-Arch Bridge east landing (keeps pavilion & landing dry!)
        (1.78 * math.pi,  -0.33, 0.14, 0.15),
        # Southeast deep sweeping bay south of 17-Arch Bridge
        (1.66 * math.pi,  +0.22, 0.18, 0.16),
        # South-southeast broad headland (Xiuyi Bridge / South Dyke area)
        (1.52 * math.pi,  -0.24, 0.18, 0.22),
        # South-central cove east of West Dyke
        (1.42 * math.pi,  +0.16, 0.15, 0.18),
        # Southwest bay west of West Dyke
        (1.16 * math.pi,  +0.22, 0.18, 0.16),
        # West shore asymmetric headland (Zaoyuan / West Garden promontory)
        (1.01 * math.pi,  -0.26, 0.18, 0.14),
        # Northwest wide bay below West Hill
        (0.87 * math.pi,  +0.19, 0.14, 0.18),
        # Subtle north-shore undulation near Long Corridor
        (0.45 * math.pi,  -0.06, 0.22, 0.20),
        (0.65 * math.pi,  -0.05, 0.18, 0.16),
    ]

    freqs = [2, 3, 5, 7, 11]
    weights = [0.05, 0.045, 0.035, 0.025, 0.015]
    phases = [rng.uniform(0, 2 * math.pi) for _ in freqs]

    cr, sr = math.cos(rot), math.sin(rot)
    fs = []
    for i in range(n_segs):
        th = 2.0 * math.pi * i / n_segs
        f = 1.0
        for k, w, ph in zip(freqs, weights, phases):
            f += w * math.cos(k * th + ph)
        for (ang, amp, sl, sr_s) in features:
            f += amp * _skewed_bump(th, ang, sl, sr_s)

        if pin_angles:
            min_da = min(_ang_diff(th, pa) for pa in pin_angles)
            if min_da < 0.11:
                t = min_da / 0.11
                blend = t * t * (3.0 - 2.0 * t)
                f = 1.0 + (f - 1.0) * blend

        # Hard safety caps: keep NE dike/road dry (0.06..0.32 pi -> q<=0.74) and Kuoru Pavilion/17-Arch east landing dry (1.71..1.85 pi -> q<=0.67)
        if 0.06 * math.pi <= th <= 0.32 * math.pi:
            f = min(f, 0.74)
        if 1.71 * math.pi <= th <= 1.85 * math.pi:
            f = min(f, 0.67)
        f = max(min_q[i], min(max_q[i], f))
        fs.append(f)

    for _ in range(2):
        fs = [0.22 * fs[(i - 1) % n_segs] + 0.56 * fs[i] + 0.22 * fs[(i + 1) % n_segs] for i in range(n_segs)]

    water_pts, bank_pts = [], []
    for i in range(n_segs):
        th = 2.0 * math.pi * i / n_segs
        f = fs[i]
        lx, ly = a * f * math.cos(th), b * f * math.sin(th)
        water_pts.append((cx + cr * lx - sr * ly, cy + sr * lx + cr * ly))
        blx, bly = (a * f + 3.2) * math.cos(th), (b * f + 3.2) * math.sin(th)
        bank_pts.append((cx + cr * blx - sr * bly, cy + sr * blx + cr * bly))
    return water_pts, bank_pts


def _compute_natural_lake(cx, cy, a, b, rot, seed, lake_idx, outer_pts, bridge_pts, island_pts,
                          other_water_pts, scene_key="", n_segs=160):
    """Asymmetric natural lake generator:
    - NO 4-lobed clovers / symmetric flowers!
    - Cycles through distinct natural lake archetypes (kidney, gourd, crescent-cove, tapered-bay,
      asym-meander, double-cove) with irregular lobe counts (1-3 peninsulas, 1-3 bays),
      non-uniform angular spacing, and skewed asymmetric widths/depths."""
    rng = random.Random(seed)
    pin_angles, min_q, max_q = _compute_constraints(
        cx, cy, a, b, rot, outer_pts, bridge_pts, island_pts, other_water_pts,
        scene_key=scene_key, n_segs=n_segs, is_kunming=False
    )

    # Distinct natural archetypes so neighboring lakes NEVER share a silhouette
    archetypes = ["kidney", "gourd", "tapered_bay", "meander", "wide_cove", "hook_pond"]
    arch = archetypes[(lake_idx + (seed % 7)) % len(archetypes)]

    # Base harmonic warp: emphasize k=1,2,3 (asymmetric macro shape) and small k=5,6,7 (natural bank ripples)
    # Deliberately keep k=4 tiny so 4-lobed clover symmetry NEVER emerges!
    freqs = [1, 2, 3, 5, 6, 7, 9]
    if arch == "kidney":
        weights = [0.10, 0.14, 0.11, 0.05, 0.035, 0.025, 0.015]
        n_pen, n_bay = 1, 2
    elif arch == "gourd":
        weights = [0.08, 0.18, 0.08, 0.05, 0.03, 0.025, 0.015]
        n_pen, n_bay = 2, 2
    elif arch == "tapered_bay":
        weights = [0.13, 0.10, 0.13, 0.05, 0.04, 0.025, 0.015]
        n_pen, n_bay = 2, 3
    elif arch == "meander":
        weights = [0.09, 0.12, 0.15, 0.06, 0.035, 0.025, 0.015]
        n_pen, n_bay = 3, 2
    elif arch == "wide_cove":
        weights = [0.12, 0.13, 0.09, 0.05, 0.04, 0.03, 0.015]
        n_pen, n_bay = 2, 2
    else:  # hook_pond
        weights = [0.14, 0.11, 0.12, 0.055, 0.03, 0.025, 0.015]
        n_pen, n_bay = 1, 3

    phases = [rng.uniform(0, 2 * math.pi) for _ in freqs]
    signs = [rng.choice((-1, 1)) for _ in freqs]

    # Place peninsulas and bays at genuinely IRREGULAR angles (never evenly spaced 2pi/N)
    features = []
    used_angles = []

    def pick_angle(min_sep):
        for _ in range(30):
            ang = rng.uniform(0, 2 * math.pi)
            if pin_angles and min(_ang_diff(ang, p) for p in pin_angles) < 0.26:
                continue
            if used_angles and min(_ang_diff(ang, u) for u in used_angles) < min_sep:
                continue
            return ang
        return None

    # Special asymmetric placement for gourd (two opposite-ish unequal pinches) or kidney (one deep wide cove)
    if arch == "kidney":
        pa = pick_angle(0.5)
        if pa is not None:
            # One broad, deep asymmetric peninsula creating a natural kidney bend
            features.append((pa, -rng.uniform(0.28, 0.38), rng.uniform(0.28, 0.42), rng.uniform(0.18, 0.30)))
            used_angles.append(pa)
            # Add one minor secondary headland at a non-opposite angle
            pa2 = (pa + rng.uniform(1.6, 2.5) * rng.choice((-1, 1))) % (2 * math.pi)
            if not pin_angles or min(_ang_diff(pa2, p) for p in pin_angles) >= 0.24:
                features.append((pa2, -rng.uniform(0.14, 0.22), rng.uniform(0.14, 0.22), rng.uniform(0.18, 0.28)))
                used_angles.append(pa2)
    elif arch == "gourd":
        pa = pick_angle(0.5)
        if pa is not None:
            features.append((pa, -rng.uniform(0.24, 0.34), rng.uniform(0.22, 0.34), rng.uniform(0.16, 0.26)))
            used_angles.append(pa)
            # Opposite-ish unequal pinch (offset by pi + skew so it's asymmetric)
            pa2 = (pa + math.pi + rng.uniform(-0.45, 0.45)) % (2 * math.pi)
            if not pin_angles or min(_ang_diff(pa2, p) for p in pin_angles) >= 0.24:
                features.append((pa2, -rng.uniform(0.16, 0.28), rng.uniform(0.16, 0.26), rng.uniform(0.22, 0.34)))
                used_angles.append(pa2)
    else:
        for k in range(n_pen):
            pa = pick_angle(0.75 if n_pen <= 2 else 0.62)
            if pa is None:
                continue
            # Strongly varied depth and asymmetric left/right widths!
            depth = rng.uniform(0.24, 0.36) if k == 0 else rng.uniform(0.13, 0.26)
            sl = rng.uniform(0.16, 0.36)
            sr_s = rng.uniform(0.14, 0.34)
            features.append((pa, -depth, sl, sr_s))
            used_angles.append(pa)

    for k in range(n_bay):
        ba = pick_angle(0.55)
        if ba is None:
            continue
        height = rng.uniform(0.16, 0.27) if k == 0 else rng.uniform(0.10, 0.20)
        sl = rng.uniform(0.18, 0.38)
        sr_s = rng.uniform(0.16, 0.36)
        features.append((ba, +height, sl, sr_s))
        used_angles.append(ba)

    cr, sr = math.cos(rot), math.sin(rot)
    fs = []
    for i in range(n_segs):
        th = 2.0 * math.pi * i / n_segs
        val = 0.0
        for k, w, ph, sg in zip(freqs, weights, phases, signs):
            val += sg * w * math.cos(k * th + ph)
        f = 1.0 + val

        for (ang, amp, sl, sr_s) in features:
            f += amp * _skewed_bump(th, ang, sl, sr_s)

        if pin_angles:
            min_da = min(_ang_diff(th, pa) for pa in pin_angles)
            if min_da < 0.14:
                t = min_da / 0.14
                blend = t * t * (3.0 - 2.0 * t)
                f = 1.0 + (f - 1.0) * blend

        f = max(min_q[i], min(max_q[i], f))
        fs.append(f)

    # Smooth slightly so coastlines are organic and never jagged
    for _ in range(2):
        fs = [0.22 * fs[(i - 1) % n_segs] + 0.56 * fs[i] + 0.22 * fs[(i + 1) % n_segs] for i in range(n_segs)]

    water_pts, bank_pts = [], []
    for i in range(n_segs):
        th = 2.0 * math.pi * i / n_segs
        f = fs[i]
        lx, ly = a * f * math.cos(th), b * f * math.sin(th)
        water_pts.append((cx + cr * lx - sr * ly, cy + sr * lx + cr * ly))
        blx, bly = (a * f + 3.0) * math.cos(th), (b * f + 3.0) * math.sin(th)
        bank_pts.append((cx + cr * blx - sr * bly, cy + sr * blx + cr * bly))
    return water_pts, bank_pts


def reshape_scene_lakes(scene_key, seed_base=600):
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
                other_w = []
                for j, pts in enumerate(isl_samples):
                    if j != idx:
                        other_w.extend(pts)

                # Preserve Yuanmingyuan Fuhai's EXACT approved v5 outline verbatim from v5_fuhai.json!
                if scene_key == "yuanmingyuan" and a > 250 and b > 250 and abs(cx - 100.0) < 80 and abs(cy - 65.0) < 80:
                    import json as _json
                    with open("/workspace/Qing_Imperial_Palace/refine/v6/scripts/v5_fuhai.json", "r") as _f:
                        _fh = _json.load(_f)
                    w_pts = [(p[0], p[1]) for p in _fh["water"]["pts"]]
                    b_pts = [(p[0], p[1]) for p in _fh["bank"]["pts"]] if _fh.get("bank") else [(p[0], p[1]) for p in w_pts]
                elif scene_key == "qingyiyuan" and a > 500 and b > 300:
                    w_pts, b_pts = _compute_kunming_lake(
                        cx, cy, a, b, rot, seed_base + idx * 71,
                        outer_pts, bridge_pts, island_pts, other_w, n_segs=180
                    )
                else:
                    w_pts, b_pts = _compute_natural_lake(
                        cx, cy, a, b, rot, seed_base + idx * 73, idx,
                        outer_pts, bridge_pts, island_pts, other_w,
                        scene_key=scene_key, n_segs=160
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
