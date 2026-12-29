
import bpy, bmesh, math
from mathutils import Vector, Matrix


_CUBE_CO = [
    Vector((-0.5, -0.5, -0.5)), Vector((0.5, -0.5, -0.5)), Vector((0.5, 0.5, -0.5)), Vector((-0.5, 0.5, -0.5)),
    Vector((-0.5, -0.5,  0.5)), Vector((0.5, -0.5,  0.5)), Vector((0.5, 0.5,  0.5)), Vector((-0.5, 0.5,  0.5)),
]
_CUBE_FACES = [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]

def _add_box_mat(bm, m):
    vs = [bm.verts.new(m @ c) for c in _CUBE_CO]
    for f in _CUBE_FACES:
        bm.faces.new((vs[f[0]], vs[f[1]], vs[f[2]], vs[f[3]]))

def _add_box(bm, cx, cy, cz, sx, sy, sz, rot_z=0.0):
    m = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1.0))
    _add_box_mat(bm, m)

def _add_sloped_beam(bm, p0, p1, w, h):
    d = p1 - p0
    L = d.length
    if L < 0.1:
        return
    mid = (p0 + p1) * 0.5
    ang_z = math.atan2(d.y, d.x)
    horiz = math.hypot(d.x, d.y)
    pitch = -math.atan2(d.z, max(horiz, 1e-4))
    m = (Matrix.Translation(mid) @ Matrix.Rotation(ang_z, 4, 'Z')
         @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Diagonal((L, w, h, 1.0)))
    _add_box_mat(bm, m)

def _extract_roof_components(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    visited = set()
    roofs = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        pts = []
        while stack:
            cur = stack.pop()
            pts.append(cur.co.copy())
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o.index not in visited:
                    visited.add(o.index)
                    stack.append(o)
        if len(pts) < 12:
            continue
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        z0, z1 = min(zs), max(zs)
        w = x1 - x0; d = y1 - y0; h = z1 - z0
        # Filter to standalone building roofs (exclude walls, corridors, bridges, lake banks)
        if z0 < 2.3 or h < 0.85 or h > 16.0:
            continue
        if w < 4.0 or d < 4.0 or w > 72.0 or d > 72.0:
            continue
        # Exclude very long thin corridor roof slabs (aspect > 5.5)
        if max(w, d) / max(min(w, d), 0.1) > 5.5:
            continue
        # Guard against two separate adjacent roofs accidentally touching into one component
        top_pts = [p for p in pts if p.z >= z1 - 0.25]
        if top_pts:
            tx0 = min(p.x for p in top_pts); tx1 = max(p.x for p in top_pts)
            ty0 = min(p.y for p in top_pts); ty1 = max(p.y for p in top_pts)
            if (tx1 - tx0) > w * 0.88 and (ty1 - ty0) > d * 0.88:
                continue
        # Detect whether corners exist (square vs round/octagonal pavilion)
        cx_r, cy_r = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        corner_hits = sum(1 for p in pts if abs(p.x - cx_r) > w * 0.42 and abs(p.y - cy_r) > d * 0.42)
        is_round = (corner_hits == 0)
        roofs.append({
            "cx": cx_r, "cy": cy_r,
            "x0": x0, "x1": x1, "y0": y0, "y1": y1,
            "w": w, "d": d, "z0": z0, "z1": z1, "h": h,
            "is_round": is_round,
        })
    bm.free()
    return roofs

def _get_or_create_mat(name, color, rough=0.7, metal=0.0):
    for m in bpy.data.materials:
        if m.name == name or m.name.startswith(name + "."):
            return m
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

def _find_mat(keywords, fallback_name, fallback_color, rough=0.7, metal=0.0):
    for m in bpy.data.materials:
        nl = m.name.lower()
        if any(k in nl for k in keywords):
            return m
    return _get_or_create_mat(fallback_name, fallback_color, rough, metal)

def _flush_bm(name, bm, mat, col):
    if len(bm.verts) == 0:
        bm.free()
        return None
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob

def enhance_standalone_buildings(scene_key):
    """
    Add schematic architectural detail to standalone halls, pavilions, gates, and western buildings:
    - Prominent roof main ridge, hip ridges, ridge finials (吻兽), roof tile ribs (瓦垄)
    - Under-eave dougong bracket frieze (斗拱), imperial plaques (匾额)
    - Front facade lattice window/door mullions (隔扇门窗)
    - White marble entrance stairs (台阶) & terrace balustrade posts (望柱)
    """
    col = bpy.data.collections.get("V4_ArchDetail")
    if col is None:
        col = bpy.data.collections.new("V4_ArchDetail")
        bpy.context.scene.collection.children.link(col)

    mat_marble = _find_mat(["whitemarble", "marble"], "V4_Marble", (0.86, 0.85, 0.81), 0.55)
    mat_ridge_y = _find_mat(["yellowridge", "yellowglazed"], "V4_YellowRidge", (0.78, 0.58, 0.14), 0.35)
    mat_ridge_g = _find_mat(["greenglazed"], "V4_GreenRidge", (0.14, 0.36, 0.22), 0.35)
    mat_ridge_d = _find_mat(["darkstone"], "V4_GreyRidge", (0.36, 0.37, 0.39), 0.72)
    mat_wood = _find_mat(["vermilionwood", "red_wood"], "V4_VermilionWood", (0.52, 0.10, 0.08), 0.55)
    mat_caihua = _find_mat(["caihua"], "V4_Caihua", (0.12, 0.34, 0.36), 0.6)
    mat_gold = _find_mat(["gildedgold", "gold"], "V4_Gold", (0.85, 0.68, 0.20), 0.28, 0.75)
    mat_plaque = _find_mat(["plaqueblue"], "V4_PlaqueBlue", (0.06, 0.11, 0.24), 0.4)
    mat_darkwin = _get_or_create_mat("V4_WesternWindow", (0.14, 0.16, 0.20), 0.55)

    bm_m = bmesh.new()
    bm_ry = bmesh.new()
    bm_rg = bmesh.new()
    bm_rd = bmesh.new()
    bm_w = bmesh.new()
    bm_ch = bmesh.new()
    bm_g = bmesh.new()
    bm_pb = bmesh.new()
    bm_dw = bmesh.new()

    # Collect ground/plinth Z reference via marble & red_wood objects (rough lookup)
    # In Forbidden City & Beijing, skip core palace collections that already have high detail
    skip_prefixes = ("OuterCourt", "InnerCourt", "OuterDefenses", "Interiors", "Beijing")

    roof_objs = []
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data:
            continue
        if any(o.name.startswith(sp + "_") for sp in skip_prefixes):
            continue
        nl = o.name.lower()
        if nl.endswith("_yellow_tile"):
            roof_objs.append((o, "yellow"))
        elif nl.endswith("_green_tile"):
            roof_objs.append((o, "green"))
        elif nl.endswith("_dark_stone"):
            roof_objs.append((o, "grey"))

    # Deduplicate overlapping double-eave roofs (keep top roof for ridge/finials, lower roof for eave/stairs)
    all_roofs = []
    for obj, kind in roof_objs:
        for r in _extract_roof_components(obj):
            r["kind"] = kind
            all_roofs.append(r)

    # Group stacked roofs at same (cx, cy) within 2.5m
    clusters = []
    for r in sorted(all_roofs, key=lambda x: x["z1"], reverse=True):
        placed = False
        for cl in clusters:
            if math.hypot(r["cx"] - cl[0]["cx"], r["cy"] - cl[0]["cy"]) < 2.5:
                cl.append(r)
                placed = True
                break
        if not placed:
            clusters.append([r])

    enhanced_count = 0
    for cl in clusters:
        top = max(cl, key=lambda x: x["z1"])
        bot = min(cl, key=lambda x: x["z0"])
        kind = top["kind"]
        bm_r = bm_ry if kind == "yellow" else (bm_rg if kind == "green" else bm_rd)

        cx, cy = top["cx"], top["cy"]
        w, d = top["w"], top["d"]
        z_eave = top["z0"]
        z_peak = top["z1"]
        is_square = (max(w, d) / max(min(w, d), 0.1)) < 1.22

        # 1) Roof ridges, finials & tile ribs on top roof
        if is_square:
            if top.get("is_round", False):
                # Round / octagonal pavilion roof: 8 radial ribs staying strictly inside radius
                rad = 0.46 * min(w, d)
                for k in range(8):
                    a = 2.0 * math.pi * k / 8.0
                    p0 = Vector((cx, cy, z_peak + 0.05))
                    p1 = Vector((cx + rad * math.cos(a), cy + rad * math.sin(a), z_eave + 0.12))
                    _add_sloped_beam(bm_r, p0, p1, 0.14, 0.16)
            else:
                # Square pavilion / pyramidal roof: 4 hip ridges + tiered gilded finial (宝顶)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        p0 = Vector((cx, cy, z_peak + 0.08))
                        p1 = Vector((cx + sx * w * 0.45, cy + sy * d * 0.45, z_eave + 0.15))
                        _add_sloped_beam(bm_r, p0, p1, 0.18, 0.22)
                        _add_box(bm_r, p1.x, p1.y, p1.z + 0.14, 0.24, 0.24, 0.24)
            _add_box(bm_g, cx, cy, z_peak + 0.32, 0.48, 0.48, 0.48)
            _add_box(bm_g, cx, cy, z_peak + 0.72, 0.28, 0.28, 0.50)
        else:
            # Hip / gable hall roof
            horiz_x = (w >= d)
            L_major = w if horiz_x else d
            L_minor = d if horiz_x else w
            ridge_len = max(1.0, L_major - L_minor * 0.78)
            half_r = ridge_len * 0.5

            if horiz_x:
                # Main ridge along X
                _add_box(bm_r, cx, cy, z_peak + 0.18, ridge_len + 0.3, 0.36, 0.42)
                # Ridge end finials (正吻/螭吻)
                for s in (-1, 1):
                    fx = cx + s * (half_r + 0.10)
                    _add_box(bm_r, fx, cy, z_peak + 0.58, 0.42, 0.38, 0.65)
                    if kind == "yellow":
                        _add_box(bm_g, fx, cy, z_peak + 0.88, 0.32, 0.28, 0.28)
                    # Hip ridges to corners
                    for sy in (-1, 1):
                        p0 = Vector((cx + s * half_r, cy, z_peak + 0.12))
                        p1 = Vector((cx + s * w * 0.46, cy + sy * d * 0.46, z_eave + 0.14))
                        _add_sloped_beam(bm_r, p0, p1, 0.18, 0.22)
                        _add_box(bm_r, p1.x, p1.y, p1.z + 0.12, 0.24, 0.24, 0.24)
                # Subtle roof tile ribs (瓦垄) on front & back slopes
                rib_step = 1.6 if w > 18 else 1.3
                n_ribs = min(28, max(4, int(ridge_len / rib_step)))
                for i in range(n_ribs + 1):
                    rx = cx - half_r + i * (ridge_len / n_ribs)
                    for sy in (-1, 1):
                        p0 = Vector((rx, cy + sy * 0.15, z_peak + 0.04))
                        p1 = Vector((rx, cy + sy * (d * 0.47), z_eave + 0.10))
                        _add_sloped_beam(bm_r, p0, p1, 0.08, 0.09)
            else:
                # Main ridge along Y
                _add_box(bm_r, cx, cy, z_peak + 0.18, 0.36, ridge_len + 0.3, 0.42)
                for s in (-1, 1):
                    fy = cy + s * (half_r + 0.10)
                    _add_box(bm_r, cx, fy, z_peak + 0.58, 0.38, 0.42, 0.65)
                    if kind == "yellow":
                        _add_box(bm_g, cx, fy, z_peak + 0.88, 0.28, 0.32, 0.28)
                    for sx in (-1, 1):
                        p0 = Vector((cx, cy + s * half_r, z_peak + 0.12))
                        p1 = Vector((cx + sx * w * 0.46, cy + s * d * 0.46, z_eave + 0.14))
                        _add_sloped_beam(bm_r, p0, p1, 0.18, 0.22)
                        _add_box(bm_r, p1.x, p1.y, p1.z + 0.12, 0.24, 0.24, 0.24)
                rib_step = 1.6 if d > 18 else 1.3
                n_ribs = min(28, max(4, int(ridge_len / rib_step)))
                for i in range(n_ribs + 1):
                    ry = cy - half_r + i * (ridge_len / n_ribs)
                    for sx in (-1, 1):
                        p0 = Vector((cx + sx * 0.15, ry, z_peak + 0.04))
                        p1 = Vector((cx + sx * (w * 0.47), ry, z_eave + 0.10))
                        _add_sloped_beam(bm_r, p0, p1, 0.08, 0.09)

        # 2) Under-eave dougong brackets (斗拱), facade lattice, plaque & marble stairs on lowest roof
        bw, bd = bot["w"], bot["d"]
        bz_eave = bot["z0"]
        # Estimate body dimensions (roof overhangs body by ~2.4m total on each axis)
        body_w = max(3.2, bw - 2.6)
        body_d = max(3.2, bd - 2.6)
        # Estimate ground Z (halls have col_h ~ 3.4 - 5.2m, so ground is ~bz_eave - 4.8m, clamped >= 0.0)
        est_col_h = 3.6 if max(body_w, body_d) < 9.0 else 4.6
        z_ground = max(0.0, bz_eave - est_col_h - 0.9)

        horiz_b = (body_w >= body_d)
        # Dougong brackets along front & back eaves
        z_dg = bz_eave - 0.28
        if horiz_b:
            n_dg = max(4, min(20, int(body_w / 1.55)))
            for i in range(n_dg + 1):
                lx = cx - body_w * 0.5 + i * (body_w / n_dg)
                for sy in (-1, 1):
                    ly = cy + sy * (body_d * 0.5 + 0.18)
                    _add_box(bm_ch, lx, ly, z_dg, 0.34, 0.85, 0.46)
                    if kind == "yellow" and i % 2 == 0:
                        _add_box(bm_g, lx, ly + sy * 0.36, z_dg + 0.10, 0.24, 0.22, 0.20)
            # Imperial plaque centered on south eave for halls >= 11m
            if body_w >= 11.0:
                py = cy - body_d * 0.5 - 0.48
                _add_box(bm_g, cx, py, z_dg - 0.38, 2.3, 0.18, 0.95)
                _add_box(bm_pb, cx, py - 0.05, z_dg - 0.38, 1.95, 0.14, 0.72)
            # Front facade lattice mullions (隔扇门窗棂)
            if body_w >= 8.0 and not is_square:
                fy = cy - body_d * 0.5 + min(1.8, body_d * 0.12) - 0.18
                z_mid = z_ground + 0.4 + est_col_h * 0.55
                n_mul = max(4, min(16, int(body_w / 1.4)))
                for i in range(1, n_mul):
                    mx = cx - body_w * 0.46 + i * (body_w * 0.92 / n_mul)
                    _add_box(bm_w, mx, fy, z_mid, 0.11, 0.16, est_col_h * 0.55)
            # White marble entrance stairs & balustrade posts for flat-ground halls
            if body_w >= 10.5 and z_ground < 1.5:
                stair_w = min(6.0, max(2.8, body_w * 0.24))
                sy_base = cy - body_d * 0.5 - 0.85
                for step_i in range(3):
                    sz = z_ground + 0.12 + step_i * 0.13
                    sy_s = sy_base - (2 - step_i) * 0.48
                    _add_box(bm_m, cx, sy_s, sz * 0.5 + z_ground * 0.5, stair_w, 0.52, max(0.14, sz - z_ground))
                # Side stair curbs (垂带)
                for sx in (-1, 1):
                    _add_box(bm_m, cx + sx * (stair_w * 0.5 + 0.22), sy_base - 0.50, z_ground + 0.35, 0.36, 1.65, 0.58)
                # Terrace balustrade posts (望柱) along front corners
                n_posts = max(4, min(10, int(body_w / 3.2)))
                for i in range(n_posts + 1):
                    px = cx - (body_w * 0.5 + 0.65) + i * ((body_w + 1.3) / n_posts)
                    if abs(px - cx) < stair_w * 0.5 + 0.6:
                        continue
                    _add_box(bm_m, px, cy - body_d * 0.5 - 0.68, z_ground + 0.72, 0.22, 0.22, 0.85)
        else:
            # Rotated hall (major axis along Y)
            n_dg = max(4, min(20, int(body_d / 1.55)))
            for i in range(n_dg + 1):
                ly = cy - body_d * 0.5 + i * (body_d / n_dg)
                for sx in (-1, 1):
                    lx = cx + sx * (body_w * 0.5 + 0.18)
                    _add_box(bm_ch, lx, ly, z_dg, 0.85, 0.34, 0.46)
                    if kind == "yellow" and i % 2 == 0:
                        _add_box(bm_g, lx + sx * 0.36, ly, z_dg + 0.10, 0.22, 0.24, 0.20)
            if body_d >= 10.5 and z_ground < 1.5:
                stair_w = min(5.0, max(2.4, body_d * 0.24))
                sx_base = cx - body_w * 0.5 - 0.85
                for step_i in range(3):
                    sz = z_ground + 0.12 + step_i * 0.13
                    sx_s = sx_base - (2 - step_i) * 0.48
                    _add_box(bm_m, sx_s, cy, sz * 0.5 + z_ground * 0.5, 0.52, stair_w, max(0.14, sz - z_ground))

        enhanced_count += 1

    # 3) Western buildings (西洋楼 in Yuanmingyuan): add windows, cornices, pediments, stairs
    pink_obj = bpy.data.objects.get("Yuanmingyuan_pink_wall")
    if pink_obj and pink_obj.type == "MESH":
        bm_p = bmesh.new()
        bm_p.from_mesh(pink_obj.data)
        bm_p.verts.ensure_lookup_table()
        visited = set()
        for v in bm_p.verts:
            if v.index in visited:
                continue
            stack = [v]; visited.add(v.index); pts = []
            while stack:
                cur = stack.pop(); pts.append(cur.co.copy())
                for e in cur.link_edges:
                    o = e.other_vert(cur)
                    if o.index not in visited:
                        visited.add(o.index); stack.append(o)
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            w = max(xs) - min(xs); d = max(ys) - min(ys); h = max(zs) - min(zs)
            if w < 6.0 or h < 3.5:
                continue
            cx = 0.5 * (min(xs) + max(xs)); cy = 0.5 * (min(ys) + max(ys))
            z0, z1 = min(zs), max(zs)
            # Classical cornice molding
            _add_box(bm_m, cx, cy, z1 + 0.25, w + 1.4, d + 1.4, 0.55)
            # Two stories of framed classical windows on south & north faces
            n_win = max(3, int(w / 4.2))
            stories = 2 if h > 7.5 else 1
            for st in range(stories):
                wz = z0 + (st + 0.55) * (h / stories)
                wh = (h / stories) * 0.48
                for i in range(n_win):
                    wx = min(xs) + (i + 0.5) * (w / n_win)
                    for sy in (-1, 1):
                        wy = cy + sy * (d * 0.5 + 0.08)
                        _add_box(bm_m, wx, wy, wz, 1.9, 0.22, wh + 0.45)
                        _add_box(bm_dw, wx, wy + sy * 0.06, wz, 1.4, 0.16, wh)
            # Classical triangular pediment on main facade (if main hall w > 18)
            if w > 18.0:
                py = min(ys) - 0.65
                _add_box(bm_m, cx, py, z1 + 0.9, w * 0.36, 0.8, 1.2)
                _add_box(bm_m, cx, py, z1 + 1.75, w * 0.22, 0.8, 0.8)
                # Formal front staircase
                for si in range(4):
                    _add_box(bm_m, cx, min(ys) - 1.2 - si * 0.85, z0 - 0.2 - si * 0.22, 9.0 + si * 0.6, 0.9, 0.45)
        bm_p.free()

    _flush_bm("V4_Arch_Marble", bm_m, mat_marble, col)
    _flush_bm("V4_Arch_YellowRidge", bm_ry, mat_ridge_y, col)
    _flush_bm("V4_Arch_GreenRidge", bm_rg, mat_ridge_g, col)
    _flush_bm("V4_Arch_GreyRidge", bm_rd, mat_ridge_d, col)
    _flush_bm("V4_Arch_Wood", bm_w, mat_wood, col)
    _flush_bm("V4_Arch_Caihua", bm_ch, mat_caihua, col)
    _flush_bm("V4_Arch_Gold", bm_g, mat_gold, col)
    _flush_bm("V4_Arch_Plaque", bm_pb, mat_plaque, col)
    _flush_bm("V4_Arch_WesternWin", bm_dw, mat_darkwin, col)

    return enhanced_count
