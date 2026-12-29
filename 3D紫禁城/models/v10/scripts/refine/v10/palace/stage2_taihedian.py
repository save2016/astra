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

def make_or_get_mat(name, base_color, roughness=0.65, metallic=0.0):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return m

def _xform(bm, verts, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=verts)

def add_box(bm, cx, cy, cz, sx, sy, sz, rot_x=0.0, rot_z=0.0):
    res = bmesh.ops.create_cube(bm, size=1.0)
    m = Matrix.Translation((cx, cy, cz))
    if rot_z: m = m @ Matrix.Rotation(rot_z, 4, 'Z')
    if rot_x: m = m @ Matrix.Rotation(rot_x, 4, 'X')
    m = m @ Matrix.Diagonal((sx, sy, sz, 1.0))
    _xform(bm, res["verts"], m)

def add_cyl(bm, cx, cy, cz, r1, r2, h, segs=10, rot_x=0.0, rot_z=0.0):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    m = Matrix.Translation((cx, cy, cz))
    if rot_z: m = m @ Matrix.Rotation(rot_z, 4, 'Z')
    if rot_x: m = m @ Matrix.Rotation(rot_x, 4, 'X')
    _xform(bm, res["verts"], m)

def create_multimat_mesh(name, bm_by_mat, smooth_mats=()):
    """Combine multiple (material, bmesh) pairs into a single multi-material Mesh datablock."""
    me = bpy.data.meshes.new(name)
    bm_all = bmesh.new()
    mat_list = []
    for mat_idx, (mat, bm) in enumerate(bm_by_mat):
        if len(bm.verts) == 0:
            bm.free()
            continue
        mat_list.append(mat)
        idx = len(mat_list) - 1
        # Copy bm into bm_all with material_index = idx
        vmap = {}
        for v in bm.verts:
            vmap[v.index] = bm_all.verts.new(v.co)
        bm_all.verts.ensure_lookup_table()
        for f in bm.faces:
            try:
                nf = bm_all.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = idx
                if mat and mat.name in smooth_mats:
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

def build_dougong_mesh(mats):
    """One instanced multi-tier imperial dougong bracket set (柱头科/平身科斗拱), facing -Y."""
    bm_b = bmesh.new()
    bm_g = bmesh.new()
    bm_r = bmesh.new()
    bm_au = bmesh.new()
    # Cap block (坐斗)
    add_box(bm_b, 0.0, 0.0, 0.0, 0.34, 0.36, 0.22)
    # 1st tier cross arm (翘 + 华拱)
    add_box(bm_g, 0.0, -0.14, 0.18, 0.56, 0.52, 0.16)
    add_box(bm_r, 0.0, -0.26, 0.18, 0.18, 0.56, 0.18)
    # 2nd tier projecting cantilever (昂 + 瓜拱)
    add_box(bm_b, 0.0, -0.30, 0.36, 0.74, 0.68, 0.17)
    add_box(bm_au, 0.0, -0.58, 0.38, 0.22, 0.36, 0.15)
    # 3rd tier top beam bracket (万拱 + 耍头)
    add_box(bm_g, 0.0, -0.46, 0.54, 0.90, 0.84, 0.18)
    add_box(bm_au, 0.0, -0.84, 0.58, 0.24, 0.34, 0.18)
    # Small upturned tip (麻叶头)
    add_box(bm_r, 0.0, -0.96, 0.64, 0.16, 0.18, 0.14)
    return create_multimat_mesh("V10_Dougong_Mesh", [
        (mats["blue"], bm_b), (mats["green"], bm_g), (mats["crimson"], bm_r), (mats["gold"], bm_au)
    ])

def build_geshan_bay_mesh(mats, bay_w=5.4545, col_h=8.2):
    """One instanced 格扇 (lattice door/window) bay for Taihedian south facade, local origin at bay center & floor z=0."""
    bm_r = bmesh.new()
    bm_au = bmesh.new()
    bm_p = bmesh.new()
    bm_sh = bmesh.new()

    inner_w = bay_w - 0.86  # clear between columns
    # 4 tall door/window leaves per bay (四扇格扇)
    n_leaves = 4
    lw = inner_w / n_leaves
    # Outer bay wooden frame (槛框)
    add_box(bm_r, 0.0, -0.06, 0.12, inner_w + 0.1, 0.24, 0.24)         # threshold (门槛)
    add_box(bm_r, 0.0, -0.06, col_h * 0.43, inner_w + 0.1, 0.22, 0.20) # middle rail (中槛)
    add_box(bm_r, 0.0, -0.06, col_h * 0.83, inner_w + 0.1, 0.22, 0.20) # upper rail (上槛)
    add_box(bm_r, 0.0, -0.06, col_h * 0.96, inner_w + 0.1, 0.22, 0.18) # top lintel

    for i in range(n_leaves):
        lx = -inner_w * 0.5 + (i + 0.5) * lw
        # Lower carved dado panel (裙板) with recessed dark shadow & gilded molding frame (绦环板)
        add_box(bm_r, lx, -0.05, col_h * 0.21, lw - 0.08, 0.16, col_h * 0.39)
        add_box(bm_sh, lx, -0.14, col_h * 0.18, lw - 0.34, 0.04, col_h * 0.24)
        add_box(bm_au, lx, -0.15, col_h * 0.35, lw - 0.28, 0.05, 0.22)  # gilded waist panel (绦环板)
        add_box(bm_r, lx - lw * 0.5 + 0.05, -0.12, col_h * 0.48, 0.09, 0.18, col_h * 0.92)
        add_box(bm_r, lx + lw * 0.5 - 0.05, -0.12, col_h * 0.48, 0.09, 0.18, col_h * 0.92)
        # Upper lattice window (格心) with translucent paper backing + crisp grid & diamond mullions
        add_box(bm_p, lx, 0.02, col_h * 0.63, lw - 0.16, 0.06, col_h * 0.38)
        # Vertical mullions inside leaf
        for vx in (-0.28, 0.0, 0.28):
            add_box(bm_r, lx + vx * lw, -0.11, col_h * 0.63, 0.055, 0.08, col_h * 0.38)
        # Horizontal mullions inside leaf (5 rows -> crisp lattice rhythm!)
        for hi in range(5):
            hz = col_h * (0.48 + hi * 0.075)
            add_box(bm_r, lx, -0.11, hz, lw - 0.12, 0.08, 0.055)
        # Transom lattice (横披窗) between 0.83 and 0.96
        add_box(bm_p, lx, 0.02, col_h * 0.895, lw - 0.16, 0.06, col_h * 0.11)
        add_box(bm_r, lx, -0.11, col_h * 0.895, 0.055, 0.08, col_h * 0.11)
        add_box(bm_r, lx, -0.11, col_h * 0.895, lw - 0.12, 0.08, 0.05)

    # Gilded spandrel brackets (雀替) at top left & right of bay (placed at column line y=-2.8 relative to y_wall)
    for sx in (-1.0, 1.0):
        add_box(bm_au, sx * (bay_w * 0.5 - 0.72), -2.80, col_h - 0.15, 0.85, 0.26, 0.52)
        add_box(bm_r,  sx * (bay_w * 0.5 - 0.62), -2.80, col_h - 0.45, 0.55, 0.22, 0.26)

    return create_multimat_mesh("V10_GeshanBay_Mesh", [
        (mats["crimson"], bm_r), (mats["gold"], bm_au), (mats["paper"], bm_p), (mats["crimson_dark"], bm_sh)
    ])

def build_balustrade_panel_mesh(mats, seg_len=2.6):
    """One instanced carved white marble balustrade panel +望柱 post with lotus finial + 螭首 dragon spout."""
    bm_m = bmesh.new()
    bm_sh = bmesh.new()
    bm_cr = bmesh.new()

    # Ground curb (地栿)
    add_box(bm_cr, 0.0, 0.0, 0.08, seg_len, 0.30, 0.16)
    # Recessed inner stone panel (华板) - slightly darker shadow stone for crisp relief reading!
    add_box(bm_sh, 0.0, 0.0, 0.52, seg_len - 0.36, 0.16, 0.68)
    # Raised inner carved relief frame (净瓶/云纹框)
    add_box(bm_cr, 0.0, -0.08, 0.52, seg_len - 0.68, 0.06, 0.44)
    add_box(bm_sh, 0.0, -0.10, 0.52, seg_len - 0.92, 0.04, 0.28)
    # Top coping rail (寻杖)
    add_box(bm_cr, 0.0, 0.0, 0.92, seg_len, 0.30, 0.14)
    # Newel post (望柱) at left end (-seg_len*0.5)
    px = -seg_len * 0.5
    add_box(bm_cr, px, 0.0, 0.58, 0.30, 0.30, 1.16)
    add_box(bm_sh, px, 0.0, 1.18, 0.34, 0.34, 0.08)   # neck shadow ring
    add_cyl(bm_cr, px, 0.0, 1.38, 0.18, 0.11, 0.32, 8) # carved lotus/dragon finial (柱头)
    add_cyl(bm_cr, px, 0.0, 1.56, 0.09, 0.03, 0.12, 8)
    # Projecting 螭首 (carved dragon-head drainage gargoyle) sticking out at -Y below the post!
    add_box(bm_cr, px, -0.58, -0.22, 0.24, 0.95, 0.22)
    add_box(bm_sh, px, -0.96, -0.28, 0.20, 0.26, 0.16) # snout shadow underside

    return create_multimat_mesh("V10_BalustradeSeg_Mesh", [
        (mats["marble"], bm_m), (mats["marble_shadow"], bm_sh), (mats["marble_cream"], bm_cr)
    ])

def apply_stage2():
    col = get_or_create_collection("V10_TaihedianDetail")

    mats = {
        "blue": make_or_get_mat("V10_CaihuaBlue", (0.04, 0.13, 0.34), roughness=0.62),
        "green": make_or_get_mat("V10_CaihuaGreen", (0.04, 0.28, 0.20), roughness=0.62),
        "crimson": make_or_get_mat("V10_DoorCrimson", (0.38, 0.05, 0.04), roughness=0.55),
        "crimson_dark": make_or_get_mat("V10_DoorCrimsonDark", (0.22, 0.03, 0.025), roughness=0.62),
        "marble_shadow": make_or_get_mat("V10_MarbleShadow", (0.60, 0.59, 0.56), roughness=0.78),
        "marble_cream": make_or_get_mat("V10_MarbleCream", (0.85, 0.83, 0.79), roughness=0.65),
        "gold": bpy.data.materials.get("GildedGold") or make_or_get_mat("V10_Gold", (0.82, 0.64, 0.18), 0.35, 0.75),
        "paper": bpy.data.materials.get("WindowPaper") or make_or_get_mat("V10_Paper", (0.90, 0.87, 0.78), 0.85),
        "shadow": bpy.data.materials.get("DarkShadow") or make_or_get_mat("V10_Shadow", (0.08, 0.05, 0.04), 0.90),
        "marble": bpy.data.materials.get("WhiteMarble") or make_or_get_mat("V10_Marble", (0.86, 0.85, 0.82), 0.62),
        "yellow_tile": bpy.data.materials.get("YellowGlazedTile"),
        "yellow_ridge": bpy.data.materials.get("YellowGlazedRidge") or bpy.data.materials.get("YellowGlazedTile"),
    }

    # Coordinates of Taihedian
    cx, cy, z0 = 0.0, -75.0, 8.0
    w, d, col_h, bays_x = 60.0, 32.0, 8.2, 11
    zf = z0 + 0.55  # 8.55
    y_f = cy - d * 0.5  # -91.0
    y_wall = y_f + 2.8  # -88.2
    bay_w = w / bays_x  # 5.4545
    col_xs = [-w * 0.5 + i * bay_w for i in range(bays_x + 1)]

    added_polys = 0

    # --- 1. Instanced 格扇 (Lattice Doors/Windows) across 10 side bays + framed open central bay ---
    me_geshan = build_geshan_bay_mesh(mats, bay_w=bay_w, col_h=col_h)
    mid_bay = bays_x // 2
    for bi in range(bays_x):
        if bi == mid_bay:
            continue
        bx = (col_xs[bi] + col_xs[bi + 1]) * 0.5
        obj = bpy.data.objects.new(f"V10_THD_Geshan_Bay{bi:02d}", me_geshan)
        obj.location = (bx, y_wall - 0.14, zf)
        col.objects.link(obj)
    added_polys += len(me_geshan.polygons)  # unique mesh polys

    # --- 2. Instanced Dougong Bracket Sets under BOTH Lower Eave & Upper Eave ---
    me_dg = build_dougong_mesh(mats)
    # Lower eave south face (z_dg = 17.85, y = y_f - 0.45)
    z_dg1 = zf + col_h + 1.05  # ~17.80
    n_dg_lower = 44  # 4 per bay across 11 bays = 45 sets
    for i in range(n_dg_lower + 1):
        lx = -w * 0.5 + i * (w / n_dg_lower)
        obj = bpy.data.objects.new(f"V10_THD_DG1_S_{i:02d}", me_dg)
        obj.location = (lx, y_f - 0.35, z_dg1)
        col.objects.link(obj)
    # Lower eave west & east flanks (visible in oblique Cam_03!)
    for sx, rz in [(-1.0, -math.pi * 0.5), (1.0, math.pi * 0.5)]:
        for j in range(17):
            ly = y_f + j * (d / 16.0)
            obj = bpy.data.objects.new(f"V10_THD_DG1_{'W' if sx<0 else 'E'}_{j:02d}", me_dg)
            obj.location = (sx * (w * 0.5 + 0.35), ly, z_dg1)
            obj.rotation_euler = (0.0, 0.0, rz)
            col.objects.link(obj)

    # Upper eave south face (up_w = 53.0, up_d = 26.0, y_u = cy - 13.0 = -88.0, z_dg2 = 22.05)
    up_w, up_d = 53.0, 26.0
    y_uf = cy - up_d * 0.5
    z_dg2 = 21.85
    n_dg_upper = 36
    for i in range(n_dg_upper + 1):
        lx = -up_w * 0.5 + i * (up_w / n_dg_upper)
        obj = bpy.data.objects.new(f"V10_THD_DG2_S_{i:02d}", me_dg)
        obj.location = (lx, y_uf - 0.30, z_dg2)
        obj.scale = (0.92, 0.92, 0.92)
        col.objects.link(obj)
    for sx, rz in [(-1.0, -math.pi * 0.5), (1.0, math.pi * 0.5)]:
        for j in range(13):
            ly = y_uf + j * (up_d / 12.0)
            obj = bpy.data.objects.new(f"V10_THD_DG2_{'W' if sx<0 else 'E'}_{j:02d}", me_dg)
            obj.location = (sx * (up_w * 0.5 + 0.30), ly, z_dg2)
            obj.rotation_euler = (0.0, 0.0, rz)
            obj.scale = (0.92, 0.92, 0.92)
            col.objects.link(obj)
    added_polys += len(me_dg.polygons)

    # --- 3. Painted Architrave (和玺彩画额枋), Tile Ends (瓦当/滴水), Ridge Beasts (正吻与十走兽) ---
    bm_b, bm_g, bm_r, bm_au = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    bm_yt, bm_yr = bmesh.new(), bmesh.new()

    # Lower & Upper Hexi Caihua (和玺彩画) color blocks on South, West, East beams
    z_beam1 = zf + col_h + 0.55  # 17.30
    for bi in range(bays_x):
        bx = (col_xs[bi] + col_xs[bi + 1]) * 0.5
        # Distinct cobalt blue outer fields + malachite green inner band + gilded line trim + crimson/gold 枋心!
        add_box(bm_b,  bx, y_f - 0.62, z_beam1 + 0.24, bay_w - 0.20, 0.14, 0.52)  # upper blue architrave (大额枋)
        add_box(bm_g,  bx, y_f - 0.62, z_beam1 - 0.26, bay_w - 0.20, 0.14, 0.42)  # lower green architrave (小额枋)
        add_box(bm_au, bx, y_f - 0.68, z_beam1 + 0.00, bay_w - 0.25, 0.10, 0.10)  # golden horizontal divider (金线)
        add_box(bm_au, bx, y_f - 0.68, z_beam1 + 0.52, bay_w - 0.25, 0.10, 0.08)  # top gold trim
        # Central 枋心 (gilded-framed crimson/blue dragon medallion)
        add_box(bm_r if bi % 2 == 0 else bm_g, bx, y_f - 0.67, z_beam1 + 0.24, bay_w * 0.36, 0.10, 0.36)
        add_box(bm_au, bx - bay_w * 0.19, y_f - 0.69, z_beam1 + 0.24, 0.10, 0.10, 0.42)
        add_box(bm_au, bx + bay_w * 0.19, y_f - 0.69, z_beam1 + 0.24, 0.10, 0.10, 0.42)
        # Pillar-head golden collar (箍头)
        add_box(bm_au, col_xs[bi], y_f - 0.68, z_beam1, 0.52, 0.16, 1.05)
    add_box(bm_au, col_xs[-1], y_f - 0.68, z_beam1, 0.52, 0.16, 1.05)

    # Upper clerestory Caihua color blocks (z ≈ 21.6)
    n_ubays = 9
    ubw = up_w / n_ubays
    for bi in range(n_ubays):
        bx = -up_w * 0.5 + (bi + 0.5) * ubw
        add_box(bm_b,  bx, y_uf - 0.56, 21.95, ubw - 0.18, 0.14, 0.44)
        add_box(bm_g,  bx, y_uf - 0.56, 21.52, ubw - 0.18, 0.14, 0.34)
        add_box(bm_au, bx, y_uf - 0.62, 21.74, ubw - 0.22, 0.10, 0.08)
        add_box(bm_r,  bx, y_uf - 0.61, 21.95, ubw * 0.34, 0.10, 0.28)

    # Sculpted Tile Ends (瓦当/勾头 cylindrical discs + 滴水 drip tips) along BOTH south eaves!
    def add_eave_tile_ends(y_edge, z_base, half_w, upturn, count):
        for i in range(count + 1):
            u = i / count
            lx = -half_w + 2.0 * half_w * u
            cf = max(0.0, (abs(lx) / half_w - 0.65) / 0.35) ** 2
            lz = z_base + cf * upturn
            # Round tile-end disc (瓦当) facing -Y
            add_cyl(bm_yr, lx, y_edge - 0.06, lz + 0.06, 0.11, 0.11, 0.16, segs=6, rot_x=math.pi*0.5)
            # Alternating drip tile (滴水) hanging slightly below
            if i < count:
                mx = lx + (half_w / count)
                add_box(bm_yt, mx, y_edge - 0.06, lz - 0.08, 0.16, 0.10, 0.14)

    add_eave_tile_ends(y_edge=-94.94, z_base=18.62, half_w=33.90, upturn=0.85, count=110)
    add_eave_tile_ends(y_edge=-92.13, z_base=22.90, half_w=30.60, upturn=1.05, count=100)

    # Sculpted Chiwen (正吻) at both ends of upper main ridge (x = +/-14.54, y = -75, z = 32.84)
    for sx in (-1.0, 1.0):
        kx = sx * 14.54
        add_box(bm_yr, kx, cy, 33.45, 0.85, 0.62, 1.35)
        add_box(bm_au, kx - sx * 0.25, cy, 34.25, 0.65, 0.45, 0.65) # dragon tail curl
        add_box(bm_yr, kx + sx * 0.28, cy, 33.85, 0.45, 0.45, 0.70) # dorsal crest

    # 10 Stepped Ridge Beasts (仙人走兽) on the front hip ridges of BOTH lower & upper eaves!
    # Lower front hips: from corner (+/-33.94, -94.94, 19.54) upward along hip
    for sx in (-1.0, 1.0):
        # Lower roof front corner ridge beasts (8 beasts) - flush on curved hip ridge
        p0 = Vector((sx * 33.5, -94.5, 19.15))
        p1 = Vector((sx * 29.5, -90.5, 19.85))
        for bi in range(8):
            t = bi / 7.0
            bp = p0.lerp(p1, t)
            bp.z -= 0.18 * math.sin(t * math.pi)
            h_b = 0.44 if bi == 0 else (0.34 - bi * 0.02)
            add_box(bm_yr, bp.x, bp.y, bp.z + h_b * 0.45, 0.20, 0.20, h_b)
        # Upper roof front corner ridge beasts (10 beasts) - flush on curved hip ridge
        q0 = Vector((sx * 30.2, -91.7, 23.62))
        q1 = Vector((sx * 24.6, -86.1, 25.35))
        for bi in range(10):
            t = bi / 9.0
            bp = q0.lerp(q1, t)
            bp.z -= 0.24 * math.sin(t * math.pi)
            h_b = 0.52 if bi == 0 else (0.40 - bi * 0.018)
            add_box(bm_yr, bp.x, bp.y, bp.z + h_b * 0.45, 0.22, 0.22, h_b)

    # Marble column bases (鼓形柱础) with dark shadow groove on all 12 front columns
    bm_ms, bm_mc = bmesh.new(), bmesh.new()
    for lx in col_xs:
        add_box(bm_mc, lx, y_f, zf + 0.09, 1.32, 1.32, 0.18)
        add_cyl(bm_ms, lx, y_f, zf + 0.22, 0.58, 0.54, 0.10, 12)
        add_cyl(bm_mc, lx, y_f, zf + 0.32, 0.54, 0.48, 0.14, 12)

    # --- 4. Three-Tier Marble Terrace Stonework Detail (须弥座束腰、栏板望柱螭首、踏步与丹陛御路) ---
    # 3 tiers: (z_bot, z_top, tw, td)
    tier_h = 8.0 / 3.0
    me_bal = build_balustrade_panel_mesh(mats, seg_len=2.6)
    added_polys += len(me_bal.polygons)

    for ti in range(3):
        tw = 84.0 - ti * 5.6
        td = 62.0 - ti * 5.6
        zb = ti * tier_h
        zt = zb + tier_h
        ys = cy - td * 0.5  # south edge of tier

        # Recessed Sumeru waist shadow groove (须弥座束腰) & cornice bands along South, West, East!
        add_box(bm_ms, 0.0, ys - 0.06, zb + tier_h * 0.50, tw + 0.12, 0.14, tier_h * 0.38)
        add_box(bm_mc, 0.0, ys - 0.14, zt - 0.14, tw + 0.36, 0.30, 0.26)  # projecting top lotus cornice (上枭)
        add_box(bm_mc, 0.0, ys - 0.14, zb + 0.18, tw + 0.36, 0.30, 0.30)  # projecting base plinth (圭角)
        for sx in (-1.0, 1.0):
            add_box(bm_ms, sx * (tw * 0.5 + 0.06), cy, zb + tier_h * 0.50, 0.14, td + 0.12, tier_h * 0.38)
            add_box(bm_mc, sx * (tw * 0.5 + 0.14), cy, zt - 0.14, 0.30, td + 0.36, 0.26)

        # Instanced carved balustrade segments + 望柱 + 螭首 along South face (outside gap_half=11.5)
        gap_half = 11.5
        seg_w = 2.6
        for sx in (-1.0, 1.0):
            x_start = sx * gap_half
            x_end = sx * (tw * 0.5 - 0.25)
            span = abs(x_end - x_start)
            n_seg = max(1, int(round(span / seg_w)))
            actual_w = span / n_seg
            for si in range(n_seg):
                mx = x_start + sx * ((si + 0.5) * actual_w)
                obj = bpy.data.objects.new(f"V10_THD_Bal_T{ti}_{'E' if sx>0 else 'W'}_{si:02d}", me_bal)
                obj.location = (mx, ys + 0.12, zt)
                obj.scale = (actual_w / seg_w, 1.0, 1.0)
                col.objects.link(obj)
        # West & East flank balustrades (first 10 segments near south corner visible in Cam_03)
        for sx, rz in [(-1.0, -math.pi * 0.5), (1.0, math.pi * 0.5)]:
            n_side = int(round(td / seg_w))
            actual_w = td / n_side
            for si in range(n_side):
                my = ys + (si + 0.5) * actual_w
                obj = bpy.data.objects.new(f"V10_THD_BalSide_T{ti}_{'W' if sx<0 else 'E'}_{si:02d}", me_bal)
                obj.location = (sx * (tw * 0.5 - 0.12), my, zt)
                obj.rotation_euler = (0.0, 0.0, rz)
                obj.scale = (actual_w / seg_w, 1.0, 1.0)
                col.objects.link(obj)

    # --- 5. Triple South Stairs: Crisp Step Riser Shadow Strips & Sculpted Carved Dragon Ramp (丹陛御路) ---
    # Stairs run from y_top = -100.4 southward by run = 11.6m to y = -112.0, height 0..8.0
    y_top = -100.4
    run = 8.0 * 1.45  # 11.6
    n_steps = 24
    # Trim oversized tall vertical box cheek walls in OuterCourt_marble above the stair slope
    oc_m = bpy.data.objects.get("OuterCourt_marble")
    if oc_m and oc_m.type == 'MESH':
        bm_oc = bmesh.new()
        bm_oc.from_mesh(oc_m.data)
        cheek_xs = (-8.02, -2.38, -2.02, 2.02, 2.38, 8.02)
        del_f = []
        for f in bm_oc.faces:
            c = oc_m.matrix_world @ f.calc_center_median()
            if -112.5 < c.y < -100.3 and c.z > 0.3:
                if any(abs(c.x - cx_k) < 0.35 for cx_k in cheek_xs):
                    del_f.append(f)
        if del_f:
            bmesh.ops.delete(bm_oc, geom=del_f, context='FACES')
            bm_oc.to_mesh(oc_m.data)
            oc_m.data.update()
        bm_oc.free()

    # Flanking stair flights at exact lx = -5.2 and +5.2 (sw = 5.2)
    for lx in (-5.2, 5.2):
        for s in range(n_steps):
            frac = (s + 1) / n_steps
            sy_pos = y_top - run * (1.0 - frac + 0.5 / n_steps)
            sh = 8.0 * frac
            add_box(bm_ms, lx, sy_pos - (run / n_steps) * 0.5 - 0.03, sh - 0.15, 5.14, 0.06, 0.26)
            add_box(bm_mc, lx, sy_pos, sh + 0.02, 5.18, run / n_steps + 0.04, 0.05)

    # Central Carved Dragon Ramp (御路石, lx = 0, sw = 3.6, sloped from (y=-112.0, z=0) to (y=-100.4, z=8.0))
    ang = math.atan2(8.0, run)
    diag = math.hypot(run, 8.0)
    ramp_mid = Vector((0.0, y_top - run * 0.5, 4.0))
    for sx in (-1.0, 1.0):
        add_box(bm_mc, sx * 1.66, ramp_mid.y, ramp_mid.z + 0.28, 0.32, diag, 0.18, rot_x=ang)
        add_box(bm_ms, sx * 1.44, ramp_mid.y, ramp_mid.z + 0.24, 0.16, diag - 0.4, 0.12, rot_x=ang)
    add_box(bm_ms, 0.0, ramp_mid.y, ramp_mid.z + 0.21, 2.75, diag - 0.4, 0.10, rot_x=ang)
    for ri in range(10):
        t = (ri + 0.5) / 10.0
        ry = (y_top - run) + t * run
        rz = t * 8.0 + 0.30
        add_box(bm_mc, 0.0, ry, rz, 2.45, 0.38, 0.12, rot_x=ang)
        add_cyl(bm_mc, 0.0, ry, rz + 0.04, 0.58, 0.46, 0.14, segs=10, rot_x=ang)
        add_box(bm_mc, -0.82, ry - 0.22, rz - 0.12, 0.68, 0.28, 0.10, rot_x=ang)
        add_box(bm_mc,  0.82, ry - 0.22, rz - 0.12, 0.68, 0.28, 0.10, rot_x=ang)

    # Proper sloped cheek walls (斜垂带石) with coping caps & shadow underside!
    for cheek_x in (-8.02, -2.20, 2.20, 8.02):
        for si in range(12):
            t0 = si / 12.0; t1 = (si + 1) / 12.0
            tm = 0.5 * (t0 + t1)
            cy_s = (y_top - run) + tm * run
            ch = max(0.5, tm * 8.0 + 0.45)
            add_box(bm_mc, cheek_x, cy_s, ch * 0.5, 0.46, run / 12.0 + 0.04, ch)
        add_box(bm_mc, cheek_x, ramp_mid.y, ramp_mid.z + 0.52, 0.54, diag + 0.25, 0.16, rot_x=ang)
        add_box(bm_ms, cheek_x, ramp_mid.y, ramp_mid.z + 0.38, 0.50, diag + 0.15, 0.10, rot_x=ang)

    me_static = create_multimat_mesh("V10_THD_ArchDetail_Mesh", [
        (mats["blue"], bm_b), (mats["green"], bm_g), (mats["crimson"], bm_r),
        (mats["gold"], bm_au), (mats["yellow_tile"], bm_yt), (mats["yellow_ridge"], bm_yr),
        (mats["marble_shadow"], bm_ms), (mats["marble_cream"], bm_mc)
    ])
    obj_st = bpy.data.objects.new("V10_THD_ArchDetail", me_static)
    col.objects.link(obj_st)
    added_polys += len(me_static.polygons)

    print(f"[Stage2] Built Taihedian close-up detail: {added_polys} unique polys (plus instanced dougong/geshan/balustrades)")
    return added_polys

def render_cam(cam_obj, out_path, res_x=1248, res_y=702):
    s = bpy.context.scene
    s.camera = cam_obj
    s.render.resolution_x = res_x
    s.render.resolution_y = res_y
    s.render.resolution_percentage = 100
    s.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    apply_stage2()
    out_dir = "/workspace/Qing_Imperial_Palace/refine/v10/palace/renders"
    c03 = bpy.data.objects["Cam_03_Taihedian_Detail"]
    c03.data.clip_start = 5.0
    c02 = bpy.data.objects["Cam_02_Central_Axis"]
    c02.data.clip_start = 10.0
    render_cam(c03, f"{out_dir}/taihedian_cam03_after.png")
    render_cam(c02, f"{out_dir}/taihedian_cam02_after.png")
    print("[Stage2] Renders complete.")
