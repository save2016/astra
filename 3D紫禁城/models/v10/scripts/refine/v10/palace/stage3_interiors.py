import bpy, bmesh, math
from mathutils import Vector, Matrix

def get_or_create_collection(name):
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        return col
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col

def make_or_get_mat(name, base_color, roughness=0.55, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m

def _xform(bm, verts, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=verts)

def add_box(bm, cx, cy, cz, sx, sy, sz, rot_x=0.0, rot_y=0.0, rot_z=0.0):
    res = bmesh.ops.create_cube(bm, size=1.0)
    m = Matrix.Translation((cx, cy, cz))
    if rot_z: m = m @ Matrix.Rotation(rot_z, 4, 'Z')
    if rot_y: m = m @ Matrix.Rotation(rot_y, 4, 'Y')
    if rot_x: m = m @ Matrix.Rotation(rot_x, 4, 'X')
    m = m @ Matrix.Diagonal((sx, sy, sz, 1.0))
    _xform(bm, res["verts"], m)

def add_cyl(bm, cx, cy, cz, r1, r2, h, segs=12, rot_x=0.0, rot_y=0.0, rot_z=0.0):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    m = Matrix.Translation((cx, cy, cz))
    if rot_z: m = m @ Matrix.Rotation(rot_z, 4, 'Z')
    if rot_y: m = m @ Matrix.Rotation(rot_y, 4, 'Y')
    if rot_x: m = m @ Matrix.Rotation(rot_x, 4, 'X')
    _xform(bm, res["verts"], m)

def add_sphere(bm, cx, cy, cz, r, segs=10, rings=8):
    res = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    _xform(bm, res["verts"], Matrix.Translation((cx, cy, cz)))

def add_tube_path(bm, pts, radius, segs=8):
    """Sweep a segmented tube along a 3D polyline (for coiled dragons on columns & caisson)."""
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        dv = p1 - p0
        L = dv.length
        if L < 1e-4:
            continue
        mid = (p0 + p1) * 0.5
        q = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        r0 = radius * (0.7 + 0.3 * math.sin(i / max(1, len(pts) - 1) * math.pi))
        res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=r0, depth=L * 1.15)
        _xform(bm, res["verts"], Matrix.Translation(mid) @ q)

def create_multimat_mesh(name, bm_by_mat, smooth_names=()):
    me = bpy.data.meshes.new(name)
    bm_all = bmesh.new()
    mat_list = []
    for mat, bm in bm_by_mat:
        if len(bm.verts) == 0:
            bm.free()
            continue
        mat_list.append(mat)
        idx = len(mat_list) - 1
        vmap = {v.index: bm_all.verts.new(v.co) for v in bm.verts}
        bm_all.verts.ensure_lookup_table()
        for f in bm.faces:
            try:
                nf = bm_all.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = idx
                if mat and mat.name in smooth_names:
                    nf.smooth = True
            except ValueError:
                pass
        bm.free()
    bm_all.to_mesh(me)
    bm_all.free()
    for m in mat_list:
        me.materials.append(m)
    me.update()
    return me

def strip_old_interiors():
    """Remove old Interiors_* mesh objects & lights from 05_Interiors while keeping the 3D Plaque text objects!"""
    col = bpy.data.collections.get("05_Interiors")
    if not col:
        return
    removed = 0
    for obj in list(col.objects):
        if obj.name.startswith("Plaque_"):
            continue  # keep 正大光明 & 中正仁和 text objects intact!
        if obj.type in ('MESH', 'LIGHT'):
            bpy.data.objects.remove(obj, do_unlink=True)
            removed += 1
    print(f"[Stage3] Cleared {removed} old interior mesh/light objects (kept Plaque_* text)")

def add_light(col, name, loc, energy, color, radius=1.8, ltype='POINT', rot=(0,0,0), size=2.0):
    ld = bpy.data.lights.new(name, type=ltype)
    ld.energy = energy
    ld.color = color
    if ltype == 'POINT':
        ld.shadow_soft_size = radius
    elif ltype == 'AREA':
        ld.size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = rot
    col.objects.link(lo)
    return lo

def add_detailed_throne(bm_frame, bm_gold, bm_silk, bm_dark, cx, cy, z_base, scale=1.0, n_panels=7):
    s = scale
    # Sumeru throne plinth & footstool (脚踏)
    add_box(bm_dark,  cx, cy, z_base + 0.22 * s, 2.15 * s, 1.48 * s, 0.44 * s)
    add_box(bm_gold,  cx, cy, z_base + 0.48 * s, 2.25 * s, 1.56 * s, 0.14 * s)
    add_box(bm_gold,  cx, cy - 1.05 * s, z_base + 0.14 * s, 1.18 * s, 0.52 * s, 0.28 * s)
    add_box(bm_silk,  cx, cy - 1.05 * s, z_base + 0.30 * s, 1.05 * s, 0.42 * s, 0.06 * s)
    # Seat cushion & backrest pillow (明黄锦垫)
    add_box(bm_silk,  cx, cy - 0.05 * s, z_base + 0.64 * s, 1.72 * s, 1.18 * s, 0.20 * s)
    add_box(bm_silk,  cx, cy + 0.42 * s, z_base + 1.15 * s, 1.25 * s, 0.22 * s, 0.55 * s)
    # Sculpted curved dragon armrests (扶手)
    for sx in (-1.0, 1.0):
        add_box(bm_frame, cx + sx * 0.96 * s, cy + 0.05 * s, z_base + 0.96 * s, 0.18 * s, 1.28 * s, 0.62 * s)
        add_box(bm_gold,  cx + sx * 0.96 * s, cy - 0.05 * s, z_base + 1.30 * s, 0.22 * s, 1.38 * s, 0.14 * s)
        add_sphere(bm_gold, cx + sx * 0.96 * s, cy - 0.68 * s, z_base + 1.32 * s, 0.13 * s, 8, 6)
    # High stepped carved backrest (靠背)
    add_box(bm_frame, cx, cy + 0.60 * s, z_base + 1.38 * s, 1.85 * s, 0.22 * s, 1.50 * s)
    add_box(bm_gold,  cx, cy + 0.56 * s, z_base + 2.22 * s, 1.45 * s, 0.26 * s, 0.34 * s)
    add_box(bm_gold,  cx, cy + 0.56 * s, z_base + 2.48 * s, 0.72 * s, 0.24 * s, 0.24 * s)

    # Multi-panel carved folding screen (屏风) behind throne
    pw = 0.88 * s
    for pi in range(n_panels):
        off = pi - (n_panels - 1) * 0.5
        ang = -off * 0.10
        px = cx + off * (pw * 0.96)
        py = cy + 1.28 * s - abs(off) * 0.14 * s
        ph = (3.55 - abs(off) * 0.26) * s
        add_box(bm_frame, px, py, z_base + ph * 0.5, pw * 0.95, 0.14 * s, ph, rot_z=ang)
        add_box(bm_dark,  px, py - 0.06 * s, z_base + ph * 0.52, pw * 0.74, 0.08 * s, ph * 0.78, rot_z=ang)
        # Carved gilded dragon crest & inner medallion on each panel
        add_box(bm_gold,  px, py - 0.08 * s, z_base + ph * 0.95, pw * 0.88, 0.10 * s, 0.22 * s, rot_z=ang)
        add_box(bm_gold,  px, py - 0.09 * s, z_base + ph * 0.55, pw * 0.42, 0.06 * s, ph * 0.38, rot_z=ang)

def apply_stage3():
    strip_old_interiors()
    col = get_or_create_collection("V10_Interiors")

    # Balanced schematic interior materials (压低非主体反光，突出宝座与藻井主体!)
    mats = {
        "gold_hero":  make_or_get_mat("V10_GoldHero",   (0.86, 0.66, 0.18), roughness=0.28, metallic=0.80),
        "gold_satin": make_or_get_mat("V10_GoldSatin",  (0.68, 0.52, 0.18), roughness=0.52, metallic=0.42),
        "nanmu":      make_or_get_mat("V10_DarkNanmu",  (0.18, 0.09, 0.05), roughness=0.58, metallic=0.04),
        "nanmu_mid":  make_or_get_mat("V10_MidNanmu",   (0.32, 0.17, 0.09), roughness=0.55, metallic=0.02),
        "red_lacq":   make_or_get_mat("V10_RedLacquer", (0.46, 0.07, 0.05), roughness=0.46, metallic=0.04),
        "silk_yel":   make_or_get_mat("V10_ImpSilkYel", (0.86, 0.68, 0.14), roughness=0.72, metallic=0.0),
        "silk_red":   make_or_get_mat("V10_ImpSilkRed", (0.58, 0.08, 0.07), roughness=0.74, metallic=0.0),
        "bronze":     make_or_get_mat("V10_AgedBronze", (0.24, 0.20, 0.13), roughness=0.42, metallic=0.68),
        "cloisonne":  make_or_get_mat("V10_Cloisonne",  (0.08, 0.28, 0.42), roughness=0.38, metallic=0.25),
        "ivory":      make_or_get_mat("V10_IvoryWhite", (0.84, 0.81, 0.74), roughness=0.58, metallic=0.0),
        "caisson_bg": make_or_get_mat("V10_CaissonBlue",(0.05, 0.18, 0.28), roughness=0.62, metallic=0.05),
        "caihua":     bpy.data.materials.get("CaihuaBlueGreen") or make_or_get_mat("V10_Caihua", (0.06, 0.28, 0.24), 0.6),
        "plaque_b":   bpy.data.materials.get("PlaqueBlue") or make_or_get_mat("V10_PlaqueB", (0.08, 0.16, 0.34), 0.4),
        "paper_glow": make_or_get_mat("V10_WindowGlow", (0.98, 0.93, 0.80), roughness=0.85, emission=(1.0, 0.92, 0.74), emission_strength=1.35),
        "lantern":    make_or_get_mat("V10_LanternGlow",(1.00, 0.85, 0.52), roughness=0.60, emission=(1.0, 0.78, 0.38), emission_strength=2.2),
        "ink_black":  make_or_get_mat("V10_InkSlate",   (0.07, 0.07, 0.08), roughness=0.42, metallic=0.05),
        "book_blue":  make_or_get_mat("V10_BookBlue",   (0.09, 0.16, 0.32), roughness=0.76, metallic=0.0),
        "celadon":    make_or_get_mat("V10_Celadon",    (0.56, 0.70, 0.60), roughness=0.28, metallic=0.05),
        "stone_dark": make_or_get_mat("V10_StoneBase",  (0.28, 0.27, 0.26), roughness=0.72, metallic=0.0),
    }

    total_added_polys = 0

    # =========================================================================
    # 1. TAIHEDIAN INTERIOR (太和殿内景 - Ceremonial Scale, Coiled-Dragon Caisson, Dragon Columns)
    #    Center (0, -75), floor z = 8.65, ceiling z = 16.70
    # =========================================================================
    ty, tzf = -75.0, 8.65
    z_ceil = tzf + 8.05
    bms1 = {k: bmesh.new() for k in ("gold_hero", "gold_satin", "nanmu", "red_lacq", "silk_yel", "bronze", "cloisonne", "ivory", "caisson_bg", "caihua", "stone_dark")}

    # 6 Monumental Gilded Dragon-Wrapped Columns (沥粉贴金盘龙柱) with sculpted helical dragons!
    for gx in (-5.2, 5.2):
        for gy in (ty - 5.2, ty + 0.8, ty + 6.8):
            # Carved dark stone octagonal column base (柱础)
            add_cyl(bms1["stone_dark"], gx, gy, tzf + 0.24, 0.82, 0.72, 0.48, 8)
            add_cyl(bms1["gold_satin"], gx, gy, tzf + 0.56, 0.66, 0.60, 0.18, 12)
            # Satin-gold column shaft (压低反光)
            add_cyl(bms1["gold_satin"], gx, gy, tzf + 4.35, 0.54, 0.50, 7.6, 16)
            # True 3D helical golden dragon coiling 2.4 turns up the column!
            pts = []
            n_pts = 32
            for k in range(n_pts):
                t = k / (n_pts - 1)
                ang = t * 2.4 * 2.0 * math.pi + (0.0 if gx < 0 else math.pi)
                r = 0.58 - t * 0.04
                zz = tzf + 1.0 + t * 5.8
                pts.append(Vector((gx + r * math.cos(ang), gy + r * math.sin(ang), zz)))
            add_tube_path(bms1["gold_hero"], pts, radius=0.11, segs=7)
            # Sculpted dragon head & crest near top of coil facing inward
            head_p = pts[-1]
            add_sphere(bms1["gold_hero"], head_p.x, head_p.y, head_p.z + 0.06, 0.19, 8, 6)
            add_box(bms1["red_lacq"], gx, gy, tzf + 7.75, 1.25, 1.25, 0.36)  # capital collar

    # Secondary vermilion interior columns (establish grand hall colonnade depth)
    for rx in (-15.0, -10.2, 10.2, 15.0):
        for ry in (ty - 5.2, ty + 0.8, ty + 6.8):
            add_cyl(bms1["stone_dark"], rx, ry, tzf + 0.20, 0.65, 0.58, 0.40, 8)
            add_cyl(bms1["red_lacq"],   rx, ry, tzf + 4.25, 0.45, 0.41, 7.7, 12)

    # 7-Step Sumeru Throne Dais (须弥座七级高台 - warm red lacquer waist + satin gold trim, NOT mirror glare!)
    dais_h = 1.85
    add_box(bms1["red_lacq"],   0, ty + 1.8, tzf + dais_h * 0.50, 9.2, 6.4, dais_h)
    add_box(bms1["gold_satin"], 0, ty + 1.8, tzf + 0.18,          9.5, 6.7, 0.36)  # bottom plinth
    add_box(bms1["gold_satin"], 0, ty + 1.8, tzf + dais_h - 0.14, 9.5, 6.7, 0.28)  # top cornice
    add_box(bms1["nanmu"],      0, ty + 1.8, tzf + dais_h + 0.05, 8.8, 6.0, 0.10)  # dark polished dais deck
    # Dais perimeter carved gilded balustrade railings (宝座台基栏杆)
    for sx in (-1.0, 1.0):
        # Side rails
        add_box(bms1["gold_satin"], sx * 4.55, ty + 1.8, tzf + dais_h + 0.52, 0.14, 6.1, 0.82)
        for py in (ty - 1.2, ty + 0.3, ty + 1.8, ty + 3.3, ty + 4.8):
            add_box(bms1["gold_hero"], sx * 4.55, py, tzf + dais_h + 0.60, 0.20, 0.20, 1.08)
        # Front corner rail segments
        add_box(bms1["gold_satin"], sx * 4.05, ty - 1.35, tzf + dais_h + 0.52, 1.05, 0.14, 0.82)

    # Triple 7-step dais stairs with satin-gold treads, red-lacquer risers & sloped handrails!
    for sx_st in (-2.75, 0.0, 2.75):
        for s in range(7):
            frac = (s + 1) / 7.0
            sy_pos = ty - 1.4 - (1.0 - frac) * 2.2
            sh = dais_h * frac
            add_box(bms1["red_lacq"],   sx_st, sy_pos, tzf + sh * 0.5, 1.42, 0.34, sh)
            add_box(bms1["gold_satin"], sx_st, sy_pos, tzf + sh + 0.03, 1.48, 0.38, 0.06)
        for side in (-1.0, 1.0):
            add_box(bms1["gold_satin"], sx_st + side * 0.78, ty - 2.5, tzf + dais_h * 0.5 + 0.35, 0.12, 2.65, 0.16, rot_x=math.atan2(dais_h, 2.2))

    # Hero Dragon Throne & 7-panel gilded screen
    add_detailed_throne(bms1["gold_satin"], bms1["gold_hero"], bms1["silk_yel"], bms1["nanmu"],
                        0.0, ty + 1.5, tzf + dais_h + 0.08, scale=1.22, n_panels=7)

    # Flanking Ceremonial Furnishings on & beside the Dais:
    # 1) Pair of Cloisonné & Bronze Incense Burners (甪端/宝鼎香炉)
    for sx in (-1.0, 1.0):
        bx, by, bz = sx * 3.45, ty + 0.35, tzf + dais_h + 0.10
        add_box(bms1["nanmu"],      bx, by, bz + 0.25, 0.72, 0.72, 0.50)
        add_cyl(bms1["bronze"],     bx, by, bz + 0.75, 0.28, 0.36, 0.50, 12)
        add_cyl(bms1["cloisonne"],  bx, by, bz + 1.18, 0.36, 0.32, 0.42, 12)
        add_cyl(bms1["gold_hero"],  bx, by, bz + 1.54, 0.30, 0.10, 0.32, 12)
        add_sphere(bms1["gold_hero"], bx, by, bz + 1.78, 0.10, 8, 6)
    # 2) Pair of Gilded Standing Cranes (仙鹤烛台) on dais
    for sx in (-1.0, 1.0):
        cx_c, cy_c, cz_c = sx * 2.35, ty - 0.55, tzf + dais_h + 0.10
        add_cyl(bms1["nanmu"],     cx_c, cy_c, cz_c + 0.16, 0.32, 0.28, 0.32, 10)
        add_cyl(bms1["gold_satin"],cx_c - 0.08, cy_c, cz_c + 0.68, 0.035, 0.03, 0.78, 8)
        add_cyl(bms1["gold_satin"],cx_c + 0.08, cy_c, cz_c + 0.68, 0.035, 0.03, 0.78, 8)
        add_sphere(bms1["gold_hero"], cx_c, cy_c, cz_c + 1.22, 0.24, 10, 8)
        add_cyl(bms1["gold_hero"], cx_c, cy_c - 0.14, cz_c + 1.62, 0.06, 0.045, 0.68, 8, rot_x=0.20)
        add_box(bms1["gold_hero"], cx_c, cy_c - 0.30, cz_c + 1.94, 0.08, 0.28, 0.07)
    # 3) Pair of Caparisoned White Elephants Carrying Auspicious Vases (太平有象) flanking front dais stairs!
    for sx in (-1.0, 1.0):
        ex, ey, ez = sx * 4.25, ty - 3.0, tzf
        add_box(bms1["red_lacq"],   ex, ey, ez + 0.28, 1.15, 1.55, 0.56)  # lacquered plinth
        add_box(bms1["gold_satin"], ex, ey, ez + 0.58, 1.22, 1.62, 0.08)
        # Elephant legs & body
        for lx in (-0.28, 0.28):
            for ly in (-0.38, 0.38):
                add_cyl(bms1["ivory"], ex + lx, ey + ly, ez + 0.92, 0.13, 0.11, 0.64, 8)
        add_box(bms1["ivory"],      ex, ey, ez + 1.48, 0.78, 1.18, 0.68)
        add_sphere(bms1["ivory"],   ex, ey - 0.66, ez + 1.56, 0.34, 10, 8)  # head
        add_cyl(bms1["ivory"],      ex, ey - 0.92, ez + 1.24, 0.09, 0.05, 0.68, 8, rot_x=-0.35)  # trunk
        add_box(bms1["silk_yel"],   ex, ey, ez + 1.72, 0.84, 0.62, 0.36)    # imperial saddle cloth
        add_cyl(bms1["cloisonne"],  ex, ey, ez + 2.18, 0.20, 0.14, 0.56, 10) # auspicious vase (宝瓶)
        add_cyl(bms1["gold_hero"],  ex, ey, ez + 2.50, 0.14, 0.20, 0.14, 10)

    # Deep Multi-Tier Coffered Caisson Ceiling with 3D Coiled Dragon & Xuanyuan Mirror (蟠龙藻井与轩辕镜)!
    # Main ceiling slab with coffered beams
    add_box(bms1["caihua"], 0, ty, z_ceil + 0.20, 54.0, 26.0, 0.35)
    for by_off in (-5.2, 0.8, 6.8):
        add_box(bms1["caihua"],     0, ty + by_off, z_ceil - 0.45, 52.0, 0.85, 0.92)
        add_box(bms1["gold_satin"], 0, ty + by_off, z_ceil - 0.92, 52.0, 0.90, 0.08)

    # Caisson centered above throne at (0, ty + 0.8, z_ceil)
    ccx, ccy = 0.0, ty + 0.8
    # Tier 1: Outer square coffered frame (井口方框) dropping down so Cam_08 sees deep recessed structure!
    for sx in (-1.0, 1.0):
        add_box(bms1["nanmu"],      ccx + sx * 4.5, ccy, z_ceil - 0.55, 0.65, 9.6, 1.15)
        add_box(bms1["gold_satin"], ccx + sx * 4.2, ccy, z_ceil - 1.12, 0.72, 9.6, 0.12)
    for sy in (-1.0, 1.0):
        add_box(bms1["nanmu"],      ccx, ccy + sy * 4.5, z_ceil - 0.55, 9.6, 0.65, 1.15)
        add_box(bms1["gold_satin"], ccx, ccy + sy * 4.2, z_ceil - 1.12, 9.6, 0.72, 0.12)
    # Deep blue-green coffered backing inside square well
    add_box(bms1["caisson_bg"], ccx, ccy, z_ceil - 0.05, 8.6, 8.6, 0.12)
    # Tier 2: Octagonal stepped coffered ring with 8 radial gilded ribs & miniature dougong blocks!
    for oi in range(8):
        ang = oi * math.pi / 4.0
        # 8 perimeter octagonal beam segments + gilded dougong teeth
        rx = ccx + 3.45 * math.cos(ang)
        ry = ccy + 3.45 * math.sin(ang)
        add_box(bms1["gold_satin"], rx, ry, z_ceil - 0.68, 0.42, 2.95, 0.56, rot_z=ang)
        add_box(bms1["red_lacq"],   ccx + 2.65 * math.cos(ang), ccy + 2.65 * math.sin(ang), z_ceil - 0.42, 0.36, 2.25, 0.45, rot_z=ang)
        # Radial coffered ribs converging to center dome
        add_box(bms1["gold_hero"],  ccx + 2.2 * math.cos(ang), ccy + 2.2 * math.sin(ang), z_ceil - 0.36, 2.8, 0.16, 0.22, rot_z=ang)
        # Miniature brackets around octagon
        for bi in (-1, 0, 1):
            a2 = ang + bi * 0.16
            add_box(bms1["gold_hero"], ccx + 3.15 * math.cos(a2), ccy + 3.15 * math.sin(a2), z_ceil - 0.92, 0.22, 0.22, 0.26, rot_z=a2)
    # Tier 3: Recessed circular golden dome + 3D Coiled Golden Dragon (盘龙) + Suspended Xuanyuan Mirror (轩辕镜)!
    add_cyl(bms1["caisson_bg"], ccx, ccy, z_ceil - 0.18, 2.15, 1.85, 0.30, 16)
    d_pts = []
    for k in range(36):
        t = k / 35.0
        ang = t * 2.2 * 2.0 * math.pi
        rad = 1.75 * (1.0 - t * 0.72)
        zz = z_ceil - 0.38 - t * 0.55
        d_pts.append(Vector((ccx + rad * math.cos(ang), ccy + rad * math.sin(ang), zz)))
    add_tube_path(bms1["gold_hero"], d_pts, radius=0.18, segs=8)
    # Dragon head dipping downward at center clutching the Xuanyuan Mirror!
    add_sphere(bms1["gold_hero"], ccx, ccy - 0.25, z_ceil - 1.05, 0.32, 10, 8)
    add_cyl(bms1["gold_hero"],    ccx, ccy,        z_ceil - 1.55, 0.05, 0.05, 1.10, 8)  # gilt chain/rod
    add_sphere(bms1["gold_hero"], ccx, ccy,        z_ceil - 2.10, 0.30, 12, 10)         # 轩辕镜 orb!

    me1 = create_multimat_mesh("V10_Interior_Taihedian_Mesh", [(mats[k], bms1[k]) for k in bms1],
                               smooth_names=("V10_GoldHero", "V10_GoldSatin", "V10_RedLacquer", "V10_AgedBronze", "V10_Cloisonne", "V10_IvoryWhite"))
    o1 = bpy.data.objects.new("V10_Interior_Taihedian", me1)
    col.objects.link(o1)
    total_added_polys += len(me1.polygons)

    # Balanced Taihedian interior lighting (key on throne + warm uplight on caisson, softer fill so stairs don't blow out)
    add_light(col, "V10_Light_THD_Throne",  (0.0, ty - 2.5, tzf + 5.0), 3200.0, (1.0, 0.84, 0.58), 2.4)
    add_light(col, "V10_Light_THD_Caisson", (0.0, ty - 1.5, z_ceil - 2.2), 2800.0, (1.0, 0.82, 0.50), 2.0)
    add_light(col, "V10_Light_THD_FillL",   (-8.5, ty - 4.0, tzf + 4.2), 1400.0, (1.0, 0.88, 0.70), 3.0)
    add_light(col, "V10_Light_THD_FillR",   ( 8.5, ty - 4.0, tzf + 4.2), 1400.0, (1.0, 0.88, 0.70), 3.0)

    # =========================================================================
    # 2. QIANQING PALACE INTERIOR (乾清宫内景 - Carved Nanmu Partitions/隔扇, Curtains, Palace Lanterns, Depth!)
    #    Center (0, 205), floor z = 3.22, ceiling z = 10.27
    # =========================================================================
    qy, qzf = 205.0, 3.22
    qz_c = qzf + 7.05
    bms2 = {k: bmesh.new() for k in ("gold_hero", "gold_satin", "nanmu", "nanmu_mid", "red_lacq", "silk_yel", "silk_red", "cloisonne", "caihua", "plaque_b", "paper_glow", "lantern", "stone_dark")}

    # Columns (satin gold central 4 + vermilion outer 4, with stone bases)
    for gx in (-4.4, 4.4):
        for gy in (qy - 4.2, qy + 4.2):
            add_cyl(bms2["stone_dark"], gx, gy, qzf + 0.18, 0.62, 0.56, 0.36, 8)
            add_cyl(bms2["gold_satin"], gx, gy, qzf + 3.65, 0.44, 0.40, 6.9, 14)
    for rx in (-10.5, 10.5):
        for ry in (qy - 4.2, qy + 4.2):
            add_cyl(bms2["stone_dark"], rx, ry, qzf + 0.16, 0.54, 0.48, 0.32, 8)
            add_cyl(bms2["red_lacq"],   rx, ry, qzf + 3.65, 0.38, 0.35, 6.9, 12)

    # Lower 3-Step Dark Nanmu & Gold Dais (distinct inner-court scale & darker wood palette!)
    qd_h = 1.08
    add_box(bms2["nanmu"],      0, qy + 1.6, qzf + qd_h * 0.50, 7.6, 5.2, qd_h)
    add_box(bms2["gold_satin"], 0, qy + 1.6, qzf + qd_h - 0.08, 7.8, 5.4, 0.16)
    add_box(bms2["nanmu_mid"],  0, qy + 1.6, qzf + qd_h + 0.04, 7.2, 4.8, 0.08)
    # Central 3 steps with imperial yellow silk carpet runner (御毯)
    for s in range(4):
        frac = (s + 1) / 4.0
        sy_pos = qy - 1.0 - (1.0 - frac) * 1.6
        sh = qd_h * frac
        add_box(bms2["nanmu"],    0, sy_pos, qzf + sh * 0.5, 2.3, 0.42, sh)
        add_box(bms2["silk_yel"], 0, sy_pos, qzf + sh + 0.03, 1.5, 0.44, 0.05)
    # Dais carved wooden side balustrades
    for sx in (-1.0, 1.0):
        add_box(bms2["nanmu"],      sx * 3.72, qy + 1.6, qzf + qd_h + 0.42, 0.14, 4.9, 0.72)
        add_box(bms2["gold_satin"], sx * 3.72, qy + 1.6, qzf + qd_h + 0.78, 0.18, 5.0, 0.08)

    # Dark Nanmu + Gold Throne & 5-Panel Screen
    add_detailed_throne(bms2["nanmu"], bms2["gold_hero"], bms2["silk_yel"], bms2["nanmu_mid"],
                        0.0, qy + 1.35, qzf + qd_h + 0.08, scale=1.0, n_panels=5)

    # ICONIC QIANQING DIFFERENTIATORS:
    # 1) Multi-Bay Carved Nanmu Lattice Partition Screens (落地罩/隔扇) on Left & Right creating deep receding space!
    for sx in (-1.0, 1.0):
        # Foreground flanking partition screen with open arched doorway (x = +/-5.0, running Y = 198..209)
        px = sx * 5.0
        # Tall outer posts & carved lattice transom above opening
        for py in (qy - 5.8, qy - 1.5, qy + 3.8):
            add_box(bms2["nanmu"], px, py, qzf + 3.4, 0.24, 0.24, 6.8)
        add_box(bms2["nanmu"], px, qy - 1.0, qzf + 5.7, 0.22, 10.2, 2.2)
        # Carved latticework grid inside upper transom (隔扇花罩)
        for gy_g in range(-4, 5):
            add_box(bms2["gold_satin"], px, qy - 1.0 + gy_g * 1.1, qzf + 5.7, 0.26, 0.08, 1.9)
        for gz_g in (5.0, 5.7, 6.4):
            add_box(bms2["gold_satin"], px, qy - 1.0, qzf + gz_g, 0.26, 9.8, 0.08)
        # Carved lower half-screen panels on the back half (y = qy - 1.5 .. qy + 3.8), leaving front bay open!
        add_box(bms2["nanmu_mid"], px, qy + 1.15, qzf + 1.05, 0.18, 5.1, 2.1)
        add_box(bms2["nanmu"],     px, qy + 1.15, qzf + 3.40, 0.16, 5.1, 2.6)
        add_box(bms2["paper_glow"],px, qy + 1.15, qzf + 3.40, 0.06, 4.5, 2.1)
        for mi in range(-2, 3):
            add_box(bms2["nanmu"], px, qy + 1.15 + mi * 0.95, qzf + 3.40, 0.20, 0.08, 2.4)

        # Back-wall lattice partition screens (后檐隔扇) flanking the throne bay (x = +/-6.8 .. +/-10.2, y = qy + 4.4)
        for bi in range(4):
            bx = sx * (5.6 + bi * 1.35)
            add_box(bms2["nanmu"],     bx, qy + 4.4, qzf + 3.3, 1.28, 0.18, 6.6)
            add_box(bms2["nanmu_mid"], bx, qy + 4.35, qzf + 1.2, 1.05, 0.14, 2.0)
            add_box(bms2["paper_glow"],bx, qy + 4.38, qzf + 3.6, 1.02, 0.06, 2.5)
            for mz in (2.8, 3.6, 4.4):
                add_box(bms2["nanmu"], bx, qy + 4.34, qzf + mz, 1.15, 0.12, 0.07)

        # Draped Crimson & Gold Silk Curtains (御帷/帷幔) framing the central throne bay!
        add_box(bms2["silk_red"],  sx * 3.85, qy - 4.05, qzf + 3.6, 1.15, 0.24, 6.2)
        add_box(bms2["gold_satin"],sx * 3.32, qy - 4.00, qzf + 3.6, 0.14, 0.26, 6.2)
        add_box(bms2["silk_red"],  0.0,       qy - 4.05, qzf + 6.35, 8.6, 0.26, 0.85)  # top pelmet valance

        # Standing Hexagonal Palace Lanterns (落地宫灯) flanking the dais steps!
        lx, ly = sx * 3.15, qy - 2.35
        add_cyl(bms2["nanmu"],     lx, ly, qzf + 0.16, 0.36, 0.30, 0.32, 6)
        add_cyl(bms2["nanmu"],     lx, ly, qzf + 1.45, 0.07, 0.06, 2.40, 8)
        add_cyl(bms2["lantern"],   lx, ly, qzf + 2.95, 0.34, 0.38, 0.72, 6)  # warm glowing lantern shade
        add_cyl(bms2["gold_hero"], lx, ly, qzf + 3.36, 0.42, 0.12, 0.24, 6)  # lantern cap
        add_cyl(bms2["gold_hero"], lx, ly, qzf + 2.55, 0.36, 0.22, 0.16, 6)  # lantern base
        add_box(bms2["silk_red"],  lx, ly, qzf + 2.28, 0.08, 0.08, 0.42)     # red tassel

        # Tall Cloisonné Vases (景泰蓝大瓶) on carved stands on dais corners
        vx, vy = sx * 2.85, qy + 0.35
        add_box(bms2["nanmu"],     vx, vy, qzf + qd_h + 0.36, 0.56, 0.56, 0.72)
        add_cyl(bms2["cloisonne"], vx, vy, qzf + qd_h + 1.15, 0.20, 0.30, 0.88, 12)
        add_cyl(bms2["cloisonne"], vx, vy, qzf + qd_h + 1.78, 0.14, 0.18, 0.42, 12)
        add_cyl(bms2["gold_hero"], vx, vy, qzf + qd_h + 2.02, 0.20, 0.20, 0.08, 12)

        # Backlit side-wall latticed windows (侧向窗棂) at x = +/-11.5 casting warm depth!
        add_box(bms2["paper_glow"], sx * 11.4, qy - 0.5, qzf + 3.2, 0.12, 8.5, 3.8)
        for wy in range(-3, 4):
            add_box(bms2["nanmu"], sx * 11.32, qy - 0.5 + wy * 1.25, qzf + 3.2, 0.18, 0.10, 3.8)

    # Ceiling, painted beams & "正大光明" plaque frame (keeps existing Plaque_ZhengDaGuangMing text!)
    add_box(bms2["caihua"], 0, qy, qz_c, 45.0, 20.0, 0.30)
    for by_off in (-4.2, 1.0, 4.2):
        add_box(bms2["caihua"], 0, qy + by_off, qz_c - 0.45, 44.0, 0.72, 0.80)
    add_box(bms2["gold_hero"], 0, qy + 0.85, qz_c - 1.15, 3.6, 0.20, 1.35)
    add_box(bms2["plaque_b"],  0, qy + 0.75, qz_c - 1.15, 3.2, 0.08, 1.02)

    me2 = create_multimat_mesh("V10_Interior_Qianqing_Mesh", [(mats[k], bms2[k]) for k in bms2],
                               smooth_names=("V10_GoldHero", "V10_GoldSatin", "V10_RedLacquer", "V10_Cloisonne"))
    o2 = bpy.data.objects.new("V10_Interior_Qianqing", me2)
    col.objects.link(o2)
    total_added_polys += len(me2.polygons)

    add_light(col, "V10_Light_QQG_Main",   (0.0, qy - 3.2, qzf + 4.4), 2800.0, (1.0, 0.85, 0.60), 2.2)
    add_light(col, "V10_Light_QQG_Plaque", (0.0, qy - 1.4, qzf + 5.6), 1400.0, (1.0, 0.84, 0.56), 1.6)
    add_light(col, "V10_Light_QQG_SideL",  (-8.5, qy - 0.5, qzf + 3.4), 2400.0, (1.0, 0.90, 0.72), 2.5)
    add_light(col, "V10_Light_QQG_SideR",  ( 8.5, qy - 0.5, qzf + 3.4), 1600.0, (1.0, 0.86, 0.66), 2.5)

    # =========================================================================
    # 3. YANGXIN HALL INTERIOR (养心殿内景 - Imperial Study: Detailed Desk/御案, Memorials/奏折, Brushes/Inkstone, Side Chambers & Curtains!)
    #    Center (-98, 205), floor z = 1.66, ceiling z = 6.76
    # =========================================================================
    yx, yy, yzf = -98.0, 205.0, 1.66
    yz_c = yzf + 5.10
    bms3 = {k: bmesh.new() for k in ("gold_hero", "gold_satin", "nanmu", "nanmu_mid", "red_lacq", "silk_yel", "silk_red", "ivory", "ink_black", "book_blue", "celadon", "caihua", "plaque_b", "paper_glow", "lantern")}

    # Intimate warm nanmu columns
    for dx in (-3.6, 3.6):
        for dy in (-2.5, 2.5):
            add_cyl(bms3["nanmu"], yx + dx, yy + dy, yzf + 2.55, 0.28, 0.26, 5.1, 12)

    # Low intimate dais (地平, h = 0.55m) with carved dark nanmu rim & warm wood floor
    yd_h = 0.55
    add_box(bms3["nanmu"],     yx, yy + 1.1, yzf + yd_h * 0.5, 6.2, 4.4, yd_h)
    add_box(bms3["nanmu_mid"], yx, yy + 1.1, yzf + yd_h + 0.03, 5.9, 4.1, 0.06)
    # 2 low front steps with yellow silk carpet
    add_box(bms3["nanmu"],     yx, yy - 1.35, yzf + 0.14, 2.2, 0.50, 0.28)
    add_box(bms3["silk_yel"],  yx, yy - 1.35, yzf + 0.29, 1.5, 0.52, 0.04)

    # Intimate study throne & 5-panel warm wooden screen behind desk
    add_detailed_throne(bms3["nanmu"], bms3["gold_hero"], bms3["silk_yel"], bms3["nanmu_mid"],
                        yx, yy + 1.75, yzf + yd_h + 0.05, scale=0.80, n_panels=5)

    # HERO FEATURE: IMPERIAL WORKING DESK (御案) at (yx, yy - 0.10, z = yzf + yd_h + 0.06)
    # Desk top at z_desk = yzf + yd_h + 0.92 ≈ 3.13m (clearly visible from Cam_10 at z=3.3 and side view!)
    dx0, dy0, dz0 = yx, yy - 0.10, yzf + yd_h + 0.05
    desk_h = 0.88
    z_top = dz0 + desk_h
    # Carved nanmu desk legs, apron panels & tabletop
    add_box(bms3["nanmu"],     dx0, dy0, z_top - 0.05, 2.65, 1.08, 0.10)  # tabletop
    add_box(bms3["nanmu_mid"], dx0, dy0 - 0.44, dz0 + desk_h * 0.46, 2.35, 0.12, desk_h * 0.78)  # front carved apron
    add_box(bms3["nanmu"],     dx0, dy0 - 0.48, dz0 + desk_h * 0.46, 1.95, 0.06, desk_h * 0.56)  # recessed panel
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_box(bms3["nanmu"], dx0 + sx * 1.18, dy0 + sy * 0.44, dz0 + desk_h * 0.5, 0.14, 0.14, desk_h)
    # Imperial Yellow Silk Desk Runner & Front Frontal (明黄缎桌围)
    add_box(bms3["silk_yel"],  dx0, dy0,        z_top + 0.015, 1.95, 1.02, 0.03)
    add_box(bms3["silk_yel"],  dx0, dy0 - 0.52, dz0 + desk_h * 0.52, 1.55, 0.05, desk_h * 0.82)
    add_box(bms3["gold_hero"], dx0, dy0 - 0.55, dz0 + desk_h * 0.52, 0.65, 0.03, 0.42)  # embroidered dragon medallion on cloth

    # DESK OBJECTS (案头理政陈设 - scaled slightly generously so they read cleanly at 1248×702!):
    # 1) Opened Memorial (摊开的朱批奏折) in center + vermilion brush resting beside it
    add_box(bms3["ivory"],     dx0 - 0.05, dy0 - 0.10, z_top + 0.04, 0.52, 0.36, 0.02)
    add_box(bms3["silk_red"],  dx0 - 0.32, dy0 - 0.10, z_top + 0.045, 0.06, 0.36, 0.025) # red border cover
    add_box(bms3["silk_red"],  dx0 + 0.22, dy0 - 0.10, z_top + 0.045, 0.06, 0.36, 0.025)
    add_box(bms3["ink_black"], dx0 - 0.05, dy0 - 0.10, z_top + 0.055, 0.34, 0.22, 0.008) # calligraphy lines
    # 2) Stacked Memorials (奏折堆 - yellow & crimson folded memorials) on left of desk!
    for mi in range(5):
        add_box(bms3["silk_yel"] if mi % 2 == 0 else bms3["silk_red"],
                dx0 - 0.82 + (mi % 2) * 0.03, dy0 - 0.05, z_top + 0.04 + mi * 0.042, 0.30, 0.42, 0.036, rot_z=mi * 0.06)
    # 3) Stacked Blue-Bound Thread Books (线装典籍) on far left of desk!
    for bi in range(4):
        add_box(bms3["book_blue"], dx0 - 1.12, dy0 + 0.18, z_top + 0.04 + bi * 0.048, 0.26, 0.36, 0.040, rot_z=-0.08 + bi * 0.04)
        add_box(bms3["ivory"],     dx0 - 1.12, dy0 + 0.18, z_top + 0.04 + bi * 0.048, 0.24, 0.34, 0.028, rot_z=-0.08 + bi * 0.04)
    # 4) Inkstone (端砚) & Inkstick (墨锭) right of center!
    add_box(bms3["ink_black"], dx0 + 0.48, dy0 - 0.08, z_top + 0.045, 0.28, 0.36, 0.045)
    add_box(bms3["ink_black"], dx0 + 0.68, dy0 - 0.14, z_top + 0.04,  0.05, 0.22, 0.035, rot_z=0.35)
    # 5) Carved Wooden Brush Rack (笔架) with 4 hanging Writing Brushes (毛笔) + Celadon Brush Pot (笔筒)!
    rx_b, ry_b = dx0 + 0.82, dy0 + 0.22
    add_box(bms3["nanmu"], rx_b - 0.22, ry_b, z_top + 0.22, 0.04, 0.08, 0.42)
    add_box(bms3["nanmu"], rx_b + 0.22, ry_b, z_top + 0.22, 0.04, 0.08, 0.42)
    add_box(bms3["nanmu"], rx_b,        ry_b, z_top + 0.42, 0.54, 0.05, 0.05)  # top crossbar
    add_box(bms3["nanmu"], rx_b,        ry_b, z_top + 0.03, 0.54, 0.14, 0.05)  # rack base
    for b_i in range(4):
        bx_p = rx_b - 0.15 + b_i * 0.10
        add_cyl(bms3["red_lacq"], bx_p, ry_b, z_top + 0.25, 0.015, 0.015, 0.30, 6)
        add_cyl(bms3["ivory"],    bx_p, ry_b, z_top + 0.08, 0.018, 0.005, 0.07, 6) # brush tip
    # Celadon brush pot (笔筒) & Tea Cup (茶盏) on right side
    add_cyl(bms3["celadon"], dx0 + 1.12, dy0 + 0.02, z_top + 0.14, 0.08, 0.085, 0.24, 10)
    add_cyl(bms3["red_lacq"],dx0 + 1.10, dy0 + 0.02, z_top + 0.30, 0.015, 0.015, 0.22, 6, rot_x=0.18)
    add_cyl(bms3["red_lacq"],dx0 + 1.14, dy0 + 0.04, z_top + 0.29, 0.015, 0.015, 0.20, 6, rot_y=-0.22)
    add_cyl(bms3["celadon"], dx0 + 0.96, dy0 - 0.28, z_top + 0.06, 0.055, 0.065, 0.09, 10)  # tea cup
    # 6) Gilded Imperial Jade Seal Box (玉玺宝匣) on left-back of desk!
    add_box(bms3["gold_hero"], dx0 - 0.56, dy0 + 0.26, z_top + 0.12, 0.24, 0.24, 0.20)
    add_box(bms3["silk_yel"],  dx0 - 0.56, dy0 + 0.26, z_top + 0.23, 0.26, 0.26, 0.04)

    # SIDE CHAMBER OPENINGS (东暖阁/西暖阁花罩门洞) & CURTAINS (垂帘) & CURIO SHELVES (博古架)!
    for sx in (-1.0, 1.0):
        px = yx + sx * 4.85
        # Open carved wooden archway partition (落地花罩) with lattice transom & side jambs (NOT a solid blocking wall!)
        add_box(bms3["nanmu"], px, yy - 3.6, yzf + 2.55, 0.26, 0.26, 5.1)
        add_box(bms3["nanmu"], px, yy + 3.6, yzf + 2.55, 0.26, 0.26, 5.1)
        add_box(bms3["nanmu"], px, yy,       yzf + 4.35, 0.24, 7.4,  1.45)  # carved transom beam
        # Open lattice fretwork in transom
        for gy_l in range(-3, 4):
            add_box(bms3["nanmu_mid"], px, yy + gy_l * 1.0, yzf + 4.35, 0.28, 0.08, 1.25)
        # Side wooden dado pillars framing a wide 4.2m central archway into East & West Warm Chambers!
        for sy_p in (-2.9, 2.9):
            add_box(bms3["nanmu_mid"], px, yy + sy_p, yzf + 1.85, 0.20, 1.35, 3.7)
            add_box(bms3["paper_glow"],px, yy + sy_p, yzf + 2.45, 0.06, 0.95, 1.6)

        # Flanking Wooden Curio Cabinets / Bookshelves (博古架/多宝格) inside central bay back corners!
        bx_s, by_s = yx + sx * 3.85, yy + 3.45
        add_box(bms3["nanmu"], bx_s, by_s + 0.24, yzf + 1.55, 1.55, 0.08, 3.1)
        add_box(bms3["nanmu"], bx_s - 0.74, by_s, yzf + 1.55, 0.08, 0.52, 3.1)
        add_box(bms3["nanmu"], bx_s + 0.74, by_s, yzf + 1.55, 0.08, 0.52, 3.1)
        add_box(bms3["nanmu"], bx_s, by_s, yzf + 3.08, 1.55, 0.54, 0.08)
        for sz_sh in (0.6, 1.3, 2.0, 2.7):
            add_box(bms3["nanmu_mid"], bx_s, by_s - 0.05, yzf + sz_sh, 1.45, 0.50, 0.07)
        # Books, scrolls & celadon vases sitting on shelves!
        add_box(bms3["book_blue"], bx_s - 0.35, by_s - 0.06, yzf + 0.80, 0.42, 0.30, 0.32)
        add_cyl(bms3["celadon"],   bx_s + 0.30, by_s - 0.06, yzf + 1.55, 0.11, 0.08, 0.38, 10)
        add_box(bms3["silk_yel"],  bx_s - 0.25, by_s - 0.06, yzf + 2.18, 0.48, 0.28, 0.24)
        add_cyl(bms3["gold_hero"], bx_s + 0.28, by_s - 0.06, yzf + 2.22, 0.10, 0.13, 0.32, 10)

    # EAST WARM CHAMBER (东暖阁, right side x > yx + 4.85): Yellow Silk Curtains (垂帘) & Kang Daybed (暖阁罗汉床)!
    # Gathered yellow silk curtains flanking the East Warm Chamber archway!
    add_box(bms3["silk_yel"], yx + 5.15, yy - 1.55, yzf + 2.05, 0.18, 1.15, 3.6)
    add_box(bms3["silk_yel"], yx + 5.15, yy + 1.55, yzf + 2.05, 0.18, 1.15, 3.6)
    add_box(bms3["silk_red"], yx + 5.15, yy,        yzf + 3.62, 0.20, 4.30, 0.48)  # valance
    # Warm kang daybed glimpsed inside East Warm Chamber
    add_box(bms3["nanmu"],    yx + 7.2, yy + 0.5, yzf + 0.38, 2.2, 3.4, 0.76)
    add_box(bms3["silk_yel"], yx + 7.2, yy + 0.5, yzf + 0.80, 2.0, 3.1, 0.12)
    add_box(bms3["nanmu_mid"],yx + 7.2, yy + 0.5, yzf + 1.05, 0.85, 0.65, 0.38)  # kang low table (炕几)

    # WEST WARM CHAMBER (西暖阁, left side x < yx - 4.85): Curio Shelf + Backlit Latticed Side Window (窗棂侧光)!
    add_box(bms3["silk_red"],   yx - 5.15, yy - 1.55, yzf + 2.05, 0.16, 0.95, 3.6)
    add_box(bms3["silk_red"],   yx - 5.15, yy + 1.55, yzf + 2.05, 0.16, 0.95, 3.6)
    add_box(bms3["paper_glow"], yx - 8.2,  yy + 0.2,  yzf + 2.4,  0.12, 5.4,  2.8) # backlit exterior lattice window
    for wy in range(-2, 3):
        add_box(bms3["nanmu"],  yx - 8.12, yy + 0.2 + wy * 1.1, yzf + 2.4, 0.16, 0.08, 2.8)

    # Warm study ceiling, beams & "中正仁和" plaque frame (keeps Plaque_ZhongZhengRenHe text!)
    add_box(bms3["caihua"],    yx, yy, yz_c, 28.0, 11.5, 0.25)
    add_box(bms3["nanmu"],     yx, yy - 2.5, yz_c - 0.30, 26.0, 0.42, 0.45)
    add_box(bms3["nanmu"],     yx, yy + 2.5, yz_c - 0.30, 26.0, 0.42, 0.45)
    add_box(bms3["gold_hero"], yx, yy + 0.85, yz_c - 0.85, 2.8, 0.16, 1.05)
    add_box(bms3["plaque_b"],  yx, yy + 0.77, yz_c - 0.85, 2.5, 0.08, 0.80)

    me3 = create_multimat_mesh("V10_Interior_Yangxin_Mesh", [(mats[k], bms3[k]) for k in bms3],
                               smooth_names=("V10_GoldHero", "V10_GoldSatin", "V10_Celadon"))
    o3 = bpy.data.objects.new("V10_Interior_Yangxin", me3)
    col.objects.link(o3)
    total_added_polys += len(me3.polygons)

    add_light(col, "V10_Light_YXD_Main",   (yx,       yy - 2.2, yzf + 3.4), 1900.0, (1.0, 0.86, 0.62), 1.8)
    add_light(col, "V10_Light_YXD_Desk",   (yx - 0.6, yy - 0.6, yzf + 2.4),  850.0, (1.0, 0.90, 0.70), 1.2)
    add_light(col, "V10_Light_YXD_WestW",  (yx - 6.8, yy + 0.0, yzf + 2.8), 1800.0, (1.0, 0.93, 0.78), 2.0)
    add_light(col, "V10_Light_YXD_EastC",  (yx + 6.2, yy + 0.2, yzf + 2.8), 1100.0, (1.0, 0.82, 0.52), 1.8)

    print(f"[Stage3] Built 3 refined interiors: THD={len(me1.polygons)}, QQG={len(me2.polygons)}, YXD={len(me3.polygons)}, total={total_added_polys} polys")
    return len(me1.polygons), len(me2.polygons), len(me3.polygons)

def render_cam(cam_obj, out_path, res_x=1248, res_y=702):
    s = bpy.context.scene
    s.camera = cam_obj
    s.render.resolution_x = res_x
    s.render.resolution_y = res_y
    s.render.resolution_percentage = 100
    s.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

def make_temp_cam(name, loc, target, lens=24.0, clip_start=0.5):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = clip_start
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return cam_obj

if __name__ == "__main__":
    apply_stage3()
    out_dir = "/workspace/Qing_Imperial_Palace/refine/v10/palace/renders"
    # Render existing 3 interior cams (front views) + 3 dedicated side views!
    for cname, fname, cs in [
        ("Cam_08_Interior_Taihedian", "interior_taihedian_front.png", 1.0),
        ("Cam_09_Interior_Qianqing",  "interior_qianqing_front.png",  1.0),
        ("Cam_10_Interior_Yangxin",   "interior_yangxin_front.png",   0.5),
    ]:
        c = bpy.data.objects[cname]
        c.data.clip_start = cs
        render_cam(c, f"{out_dir}/{fname}")

    # Dedicated Side Views showing depth, caisson/columns, partitions, and study desk!
    c_thd_s = make_temp_cam("Tmp_THD_Side", (-8.6, -83.5, 12.2), (0.5, -73.8, 12.8), lens=24.0, clip_start=0.8)
    c_qqg_s = make_temp_cam("Tmp_QQG_Side", (-7.2,  197.2,  5.6), (0.6, 205.8,  5.7), lens=24.0, clip_start=0.5)
    c_yxd_s = make_temp_cam("Tmp_YXD_Side", (-101.8, 201.4, 3.85), (-97.6, 205.2, 3.15), lens=26.0, clip_start=0.4)
    render_cam(c_thd_s, f"{out_dir}/interior_taihedian_side.png")
    render_cam(c_qqg_s, f"{out_dir}/interior_qianqing_side.png")
    render_cam(c_yxd_s, f"{out_dir}/interior_yangxin_side.png")
    print("[Stage3] Renders complete.")
