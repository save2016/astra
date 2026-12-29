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

def get_mat(name):
    return bpy.data.materials.get(name)

def _xform(bm, verts, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=verts)

def add_box(bm, cx, cy, cz, sx, sy, sz, rot_z=0.0):
    """Place box at local (cx, cy, cz) then orbit around Z origin by rot_z."""
    res = bmesh.ops.create_cube(bm, size=1.0)
    m = Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    _xform(bm, res["verts"], m)

def add_cyl(bm, cx, cy, cz, r1, r2, h, segs=12, rot_z=0.0):
    """Place cylinder at local (cx, cy, cz) then orbit around Z origin by rot_z."""
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    m = Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Translation((cx, cy, cz))
    _xform(bm, res["verts"], m)

def add_xieshan_roof(bm_tile, bm_ridge, bm_gable, bm_gold,
                     cx, cy, z_eave, w, d, h,
                     gable_ratio=0.58, nx=14, ny=7, rot_z=0.0,
                     upturn=0.65, add_ribs=True, add_beasts=True):
    xform = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, 'Z')
    hw = w * 0.5
    hd = d * 0.5
    hr = (w * gable_ratio) * 0.5
    g_half_d = hd * 0.54

    def z_profile(u_slope):
        return h * (0.28 * u_slope + 0.72 * (u_slope ** 1.65))

    def build_slope_grid(eval_fn, nu, nv, flip=False):
        grid = []
        for i in range(nu + 1):
            u = i / nu
            row = []
            for j in range(nv + 1):
                v = j / nv
                pt = xform @ eval_fn(u, v)
                row.append(bm_tile.verts.new(pt))
            grid.append(row)
        for i in range(nu):
            for j in range(nv):
                v00, v10, v11, v01 = grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]
                try:
                    bm_tile.faces.new((v00, v01, v11, v10) if flip else (v00, v10, v11, v01))
                except ValueError:
                    pass
        for i in range(nu):
            p0 = grid[i][0].co
            p1 = grid[i+1][0].co
            b0 = bm_tile.verts.new(p0 - Vector((0, 0, 0.16)))
            b1 = bm_tile.verts.new(p1 - Vector((0, 0, 0.16)))
            try:
                bm_tile.faces.new((grid[i][0], grid[i+1][0], b1, b0))
            except ValueError:
                pass
        if add_ribs:
            for i in range(1, nu, 2):
                for j in range(nv):
                    p0 = grid[i][j].co
                    p1 = grid[i][j+1].co
                    mid = (p0 + p1) * 0.5 + Vector((0, 0, 0.04))
                    dv = p1 - p0
                    L = dv.length
                    if L > 0.05:
                        q = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                        res = bmesh.ops.create_cube(bm_tile, size=1.0)
                        _xform(bm_tile, res["verts"], Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.06, 0.06, L, 1.0)))
        return grid

    for sy in (-1.0, 1.0):
        def eval_fb(u, v, sy=sy):
            x_eave = -hw + 2.0 * hw * u
            x_ridge = -hr + 2.0 * hr * u
            x = x_eave * (1.0 - v) + x_ridge * v
            y = sy * hd * (1.0 - v)
            corner_f = max(0.0, (abs(x_eave) / max(hw, 1e-4) - 0.55) / 0.45) ** 2 * ((1.0 - v) ** 1.8)
            z = z_eave + z_profile(v) + corner_f * upturn
            return Vector((x, y, z))
        build_slope_grid(eval_fb, nx, ny, flip=(sy > 0))

    for sx in (-1.0, 1.0):
        def eval_lr(u, v, sx=sx):
            y_eave = -hd + 2.0 * hd * u
            y_top = -g_half_d + 2.0 * g_half_d * u
            y = y_eave * (1.0 - v) + y_top * v
            x = sx * (hw * (1.0 - v) + hr * v)
            corner_f = max(0.0, (abs(y_eave) / max(hd, 1e-4) - 0.55) / 0.45) ** 2 * ((1.0 - v) ** 1.8)
            z = z_eave + z_profile(v * 0.42) + corner_f * upturn
            return Vector((x, y, z))
        build_slope_grid(eval_lr, max(6, nx // 2), max(3, ny // 2), flip=(sx < 0))

        # Gable Triangle (山花)
        p_apex = xform @ Vector((sx * (hr - 0.08), 0.0, z_eave + h - 0.05))
        p_fl   = xform @ Vector((sx * (hr - 0.08), -g_half_d, z_eave + z_profile(0.42)))
        p_fr   = xform @ Vector((sx * (hr - 0.08),  g_half_d, z_eave + z_profile(0.42)))
        va = bm_gable.verts.new(p_apex)
        vl = bm_gable.verts.new(p_fl)
        vr = bm_gable.verts.new(p_fr)
        try:
            bm_gable.faces.new((va, vl, vr) if sx > 0 else (va, vr, vl))
        except ValueError:
            pass
        for sy in (-1.0, 1.0):
            p0 = xform @ Vector((sx * hr, 0.0, z_eave + h + 0.05))
            p1 = xform @ Vector((sx * hr, sy * g_half_d, z_eave + z_profile(0.42) + 0.05))
            mid = (p0 + p1) * 0.5
            dv = p1 - p0
            q = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
            res = bmesh.ops.create_cube(bm_ridge, size=1.0)
            _xform(bm_ridge, res["verts"], Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.20, 0.22, dv.length + 0.12, 1.0)))
            # Lower diagonal hip ridge (戗脊)
            p2 = xform @ Vector((sx * hw, sy * hd, z_eave + upturn + 0.05))
            for k in range(4):
                t0, t1 = k / 4.0, (k + 1) / 4.0
                q0 = p1.lerp(p2, t0); q1 = p1.lerp(p2, t1)
                q0.z -= 0.14 * math.sin(t0 * math.pi)
                q1.z -= 0.14 * math.sin(t1 * math.pi)
                md = (q0 + q1) * 0.5
                dd = q1 - q0
                qq = dd.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                res = bmesh.ops.create_cube(bm_ridge, size=1.0)
                _xform(bm_ridge, res["verts"], Matrix.Translation(md) @ qq @ Matrix.Diagonal((0.18, 0.18, dd.length + 0.06, 1.0)))
            if add_beasts:
                for bi in range(4):
                    bt = 0.72 + bi * 0.075
                    bp = p1.lerp(p2, bt)
                    bp.z += 0.18
                    res = bmesh.ops.create_cube(bm_ridge, size=1.0)
                    _xform(bm_ridge, res["verts"], Matrix.Translation(bp) @ Matrix.Diagonal((0.10, 0.10, 0.22 - bi * 0.02, 1.0)))
        res = bmesh.ops.create_cube(bm_gold, size=1.0)
        _xform(bm_gold, res["verts"], xform @ Matrix.Translation((sx * (hr + 0.02), 0.0, z_eave + h - 0.52)) @ Matrix.Diagonal((0.10, 0.24, 0.52, 1.0)))

    # Main ridge (正脊) + Chiwen (正吻)
    res = bmesh.ops.create_cube(bm_ridge, size=1.0)
    _xform(bm_ridge, res["verts"], xform @ Matrix.Translation((0.0, 0.0, z_eave + h + 0.16)) @ Matrix.Diagonal((hr * 2.0 + 0.35, 0.26, 0.34, 1.0)))
    for sx in (-1.0, 1.0):
        res = bmesh.ops.create_cube(bm_ridge, size=1.0)
        _xform(bm_ridge, res["verts"], xform @ Matrix.Translation((sx * (hr + 0.05), 0.0, z_eave + h + 0.42)) @ Matrix.Diagonal((0.28, 0.24, 0.45, 1.0)))

def add_pyramidal_crown(bm_tile, bm_ridge, bm_gold, cx, cy, z_eave, w, h, nx=10, ny=6, upturn=0.75):
    hw = w * 0.5
    def z_prof(v):
        return h * (0.24 * v + 0.76 * (v ** 1.75))
    for side in range(4):
        rot = Matrix.Rotation(side * math.pi * 0.5, 4, 'Z')
        grid = []
        for i in range(nx + 1):
            u = i / nx
            row = []
            for j in range(ny + 1):
                v = j / ny
                x = (-hw + 2.0 * hw * u) * (1.0 - v)
                y = -hw * (1.0 - v)
                cf = max(0.0, (abs(2.0 * u - 1.0) - 0.5) / 0.5) ** 2 * ((1.0 - v) ** 1.8)
                z = z_eave + z_prof(v) + cf * upturn
                pt = Vector((cx, cy, 0.0)) + (rot @ Vector((x, y, z)))
                row.append(bm_tile.verts.new(pt))
            grid.append(row)
        for i in range(nx):
            for j in range(ny):
                try:
                    bm_tile.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
                except ValueError:
                    pass
        for j in range(ny):
            p0, p1 = grid[0][j].co, grid[0][j+1].co
            md = (p0 + p1) * 0.5 + Vector((0, 0, 0.06))
            dd = p1 - p0
            if dd.length > 0.02:
                qq = dd.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                res = bmesh.ops.create_cube(bm_ridge, size=1.0)
                _xform(bm_ridge, res["verts"], Matrix.Translation(md) @ qq @ Matrix.Diagonal((0.18, 0.18, dd.length + 0.05, 1.0)))
    zf = z_eave + h
    add_cyl(bm_gold, cx, cy, zf + 0.22, 0.55, 0.38, 0.44, 12)
    add_cyl(bm_gold, cx, cy, zf + 0.70, 0.36, 0.50, 0.52, 12)
    add_cyl(bm_gold, cx, cy, zf + 1.32, 0.48, 0.16, 0.74, 12)
    add_cyl(bm_gold, cx, cy, zf + 1.95, 0.14, 0.03, 0.58, 10)

def strip_old_corner_towers():
    corners = [(sx * 376.5, sy * 476.5) for sx in (-1.0, 1.0) for sy in (-1.0, 1.0)]
    removed = 0
    for obj in list(bpy.data.objects):
        if obj.type != 'MESH' or not obj.name.startswith("OuterDefenses_"):
            continue
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        del_faces = []
        for f in bm.faces:
            c = obj.matrix_world @ f.calc_center_median()
            if c.z > 10.98:
                for kx, ky in corners:
                    if abs(c.x - kx) < 10.5 and abs(c.y - ky) < 10.5:
                        del_faces.append(f)
                        break
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context='FACES')
            bm.to_mesh(me)
            me.update()
            removed += len(del_faces)
        bm.free()
    print(f"[Stage1] Stripped {removed} old corner tower faces from OuterDefenses_*")

def build_corner_tower_meshes():
    mats = {
        "red_wall": get_mat("PalaceRedWall"),
        "red_wood": get_mat("VermilionWood"),
        "marble": get_mat("WhiteMarble") or get_mat("CarvedMarble"),
        "carved_marble": get_mat("CarvedMarble") or get_mat("WhiteMarble"),
        "yellow_tile": get_mat("YellowGlazedTile"),
        "yellow_ridge": get_mat("YellowGlazedRidge") or get_mat("YellowGlazedTile"),
        "caihua": get_mat("CaihuaBlueGreen"),
        "gold": get_mat("GildedGold"),
        "dark_wood": get_mat("DarkNanmu"),
        "window_paper": get_mat("WindowPaper"),
    }
    bms = {k: bmesh.new() for k in mats}

    # 1. Wall-top crenellated parapet (城台女儿墙与垛口) on all 4 sides around 18x18 bastion
    half_p = 8.70
    add_box(bms["carved_marble"], 0, 0, 0.08, 17.8, 17.8, 0.16)
    for rot_deg in (0, 90, 180, 270):
        rz = math.radians(rot_deg)
        add_box(bms["red_wall"], 0, -half_p, 0.55, 17.8, 0.52, 0.96, rot_z=rz)
        add_box(bms["yellow_tile"], 0, -half_p, 1.08, 17.9, 0.64, 0.14, rot_z=rz)
        for ci in range(-4, 5):
            add_box(bms["red_wall"], ci * 1.95, -half_p, 1.38, 1.10, 0.48, 0.48, rot_z=rz)
            add_box(bms["carved_marble"], ci * 1.95, -half_p, 1.65, 1.18, 0.54, 0.08, rot_z=rz)

    # 2. Cross-shaped white marble podium (十字形汉白玉台基, z=0..1.0)
    add_box(bms["marble"], 0, 0, 0.50, 9.6, 9.6, 1.00)
    add_box(bms["marble"], 0, 0, 0.50, 14.6, 6.0, 1.00)
    add_box(bms["marble"], 0, 0, 0.50, 6.0, 14.6, 1.00)
    add_box(bms["carved_marble"], 0, 0, 1.02, 9.9, 9.9, 0.14)
    add_box(bms["carved_marble"], 0, 0, 1.02, 14.9, 6.3, 0.14)
    add_box(bms["carved_marble"], 0, 0, 1.02, 6.3, 14.9, 0.14)
    # Marble balustrades & corner posts around cross podium
    for rot_deg in (0, 90, 180, 270):
        rz = math.radians(rot_deg)
        # End rail of wing
        add_box(bms["marble"], 0, -7.25, 1.48, 5.8, 0.18, 0.72, rot_z=rz)
        for px in (-2.9, -1.0, 1.0, 2.9):
            add_box(bms["marble"], px, -7.25, 1.56, 0.24, 0.24, 0.92, rot_z=rz)
            add_box(bms["carved_marble"], px, -7.25, 2.06, 0.28, 0.28, 0.16, rot_z=rz)
        # Inner corner posts
        add_box(bms["marble"], -4.75, -4.75, 1.56, 0.24, 0.24, 0.92, rot_z=rz)
        add_box(bms["carved_marble"], -4.75, -4.75, 2.06, 0.28, 0.28, 0.16, rot_z=rz)

    # 3. Ground Floor Cross Body (一层十字主体 + 四面抱厦 + 20红柱 + 隔扇门窗)
    z1 = 1.08
    h1 = 3.85
    add_box(bms["red_wall"], 0, 0, z1 + h1 * 0.5, 8.2, 8.2, h1)
    add_box(bms["red_wall"], 0, 0, z1 + h1 * 0.5, 12.8, 4.6, h1)
    add_box(bms["red_wall"], 0, 0, z1 + h1 * 0.5, 4.6, 12.8, h1)
    for rot_deg in (0, 90, 180, 270):
        rz = math.radians(rot_deg)
        # Projecting wing end lattice facade (y = -6.45)
        add_box(bms["window_paper"], 0, -6.45, z1 + 2.38, 3.8, 0.12, 1.95, rot_z=rz)
        add_box(bms["red_wood"], 0, -6.52, z1 + 1.38, 4.0, 0.14, 0.14, rot_z=rz)
        add_box(bms["red_wood"], 0, -6.52, z1 + 2.38, 4.0, 0.10, 0.09, rot_z=rz)
        add_box(bms["red_wood"], 0, -6.52, z1 + 3.38, 4.0, 0.14, 0.14, rot_z=rz)
        for mx in (-1.3, -0.45, 0.45, 1.3):
            add_box(bms["red_wood"], mx, -6.52, z1 + 2.38, 0.10, 0.14, 2.0, rot_z=rz)
        # Wing side flanks (x = +/-2.34, y = -5.2)
        for sx in (-1, 1):
            add_box(bms["window_paper"], sx * 2.35, -5.25, z1 + 2.38, 0.12, 1.65, 1.85, rot_z=rz)
            add_box(bms["red_wood"], sx * 2.40, -5.25, z1 + 2.38, 0.10, 0.10, 1.85, rot_z=rz)
        # Perimeter vermilion columns (5 per side = 20 columns total around cross!)
        for (cx_c, cy_c) in [(-2.35, -6.75), (-0.82, -6.75), (0.82, -6.75), (2.35, -6.75), (-4.35, -4.35)]:
            add_cyl(bms["red_wood"], cx_c, cy_c, z1 + h1 * 0.5, 0.22, 0.20, h1, 10, rot_z=rz)
            add_cyl(bms["marble"], cx_c, cy_c, z1 + 0.14, 0.30, 0.26, 0.28, 10, rot_z=rz)

    # 1st-tier Painted Architrave (彩画额枋) + Dougong brackets (斗拱)
    z_ch1 = z1 + h1 + 0.25
    add_box(bms["caihua"], 0, 0, z_ch1, 9.2, 9.2, 0.65)
    add_box(bms["caihua"], 0, 0, z_ch1, 14.0, 5.4, 0.65)
    add_box(bms["caihua"], 0, 0, z_ch1, 5.4, 14.0, 0.65)
    for rot_deg in (0, 90, 180, 270):
        rz = math.radians(rot_deg)
        for dx in (-2.2, -1.1, 0.0, 1.1, 2.2):
            add_box(bms["caihua"], dx, -7.18, z_ch1 + 0.30, 0.28, 0.62, 0.40, rot_z=rz)
            add_box(bms["gold"], dx, -7.45, z_ch1 + 0.38, 0.22, 0.20, 0.18, rot_z=rz)

    # 4. 1st (Lower) Cross-Shaped Intersecting Eaves (重檐下檐, 抱厦歇山裙檐)
    z_e1 = z_ch1 + 0.46
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e1, w=17.4, d=8.2, h=2.65, gable_ratio=0.64, nx=14, ny=6, rot_z=0.0, upturn=0.72)
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e1, w=17.4, d=8.2, h=2.65, gable_ratio=0.64, nx=14, ny=6, rot_z=math.pi*0.5, upturn=0.72)
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e1 + 0.08, w=12.6, d=12.6, h=2.45, gable_ratio=0.42, nx=10, ny=5, rot_z=0.0, upturn=0.68, add_beasts=False)

    # 5. Middle Story Cross Body (二层十字主体 + 四面窗棂 + 柱 + 彩画斗拱)
    z2 = z_e1 + 2.02
    h2 = 2.60
    add_box(bms["red_wall"], 0, 0, z2 + h2 * 0.5, 6.8, 6.8, h2)
    add_box(bms["red_wall"], 0, 0, z2 + h2 * 0.5, 10.4, 3.8, h2)
    add_box(bms["red_wall"], 0, 0, z2 + h2 * 0.5, 3.8, 10.4, h2)
    for rot_deg in (0, 90, 180, 270):
        rz = math.radians(rot_deg)
        add_box(bms["window_paper"], 0, -5.26, z2 + 1.32, 2.8, 0.10, 1.32, rot_z=rz)
        add_box(bms["red_wood"], 0, -5.32, z2 + 1.32, 2.9, 0.10, 0.08, rot_z=rz)
        for mx in (-0.9, 0.0, 0.9):
            add_box(bms["red_wood"], mx, -5.32, z2 + 1.32, 0.09, 0.12, 1.36, rot_z=rz)
        for cx_c in (-1.8, 1.8):
            add_cyl(bms["red_wood"], cx_c, -5.36, z2 + h2 * 0.5, 0.18, 0.16, h2, 8, rot_z=rz)
        for dx in (-1.6, -0.8, 0.0, 0.8, 1.6):
            add_box(bms["caihua"], dx, -5.65, z2 + h2 + 0.32, 0.24, 0.52, 0.34, rot_z=rz)
            add_box(bms["gold"], dx, -5.88, z2 + h2 + 0.38, 0.18, 0.18, 0.15, rot_z=rz)

    z_ch2 = z2 + h2 + 0.20
    add_box(bms["caihua"], 0, 0, z_ch2, 7.6, 7.6, 0.54)
    add_box(bms["caihua"], 0, 0, z_ch2, 11.2, 4.4, 0.54)
    add_box(bms["caihua"], 0, 0, z_ch2, 4.4, 11.2, 0.54)

    # 6. 2nd (Middle) Iconic Intersecting Cross-Gable Roof (十字脊歇山顶)
    z_e2 = z_ch2 + 0.40
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e2, w=14.4, d=7.0, h=3.2, gable_ratio=0.68, nx=14, ny=6, rot_z=0.0, upturn=0.80)
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e2, w=14.4, d=7.0, h=3.2, gable_ratio=0.68, nx=14, ny=6, rot_z=math.pi*0.5, upturn=0.80)
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e2 + 0.12, w=10.4, d=10.4, h=2.7, gable_ratio=0.38, nx=10, ny=5, rot_z=0.0, upturn=0.70, add_beasts=False)

    # 7. 3rd (Top) Upper Clerestory + Cross-Gable + Steep Pyramidal Crown & Tall Gilded Finial
    z3 = z_e2 + 2.45
    h3 = 1.40
    add_box(bms["red_wall"], 0, 0, z3 + h3 * 0.5, 4.2, 4.2, h3)
    add_box(bms["caihua"], 0, 0, z3 + h3 + 0.14, 4.8, 4.8, 0.40)
    z_e3 = z3 + h3 + 0.34
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e3 - 0.12, w=8.8, d=4.8, h=2.1, gable_ratio=0.56, nx=10, ny=5, rot_z=0.0, upturn=0.68)
    add_xieshan_roof(bms["yellow_tile"], bms["yellow_ridge"], bms["dark_wood"], bms["gold"],
                     0, 0, z_e3 - 0.12, w=8.8, d=4.8, h=2.1, gable_ratio=0.56, nx=10, ny=5, rot_z=math.pi*0.5, upturn=0.68)
    add_pyramidal_crown(bms["yellow_tile"], bms["yellow_ridge"], bms["gold"],
                        0, 0, z_e3 + 0.55, w=7.2, h=3.4, nx=10, ny=6, upturn=0.78)

    meshes = {}
    total_polys = 0
    for k, bm in bms.items():
        if len(bm.verts) > 0:
            me = bpy.data.meshes.new(f"V10_CornerTower_{k}_Mesh")
            bm.to_mesh(me)
            if k in ("red_wood", "gold"):
                for p in me.polygons:
                    p.use_smooth = True
            if mats[k]:
                me.materials.append(mats[k])
            me.update()
            meshes[k] = me
            total_polys += len(me.polygons)
        bm.free()
    print(f"[Stage1] Built shared CornerTower mesh set: {total_polys} polys per tower (instanced x4)")
    return meshes, total_polys

def apply_stage1():
    strip_old_corner_towers()
    col = get_or_create_collection("V10_CornerTowers")
    meshes, polys_per = build_corner_tower_meshes()
    corners = [("SW", -376.5, -476.5), ("SE", 376.5, -476.5), ("NW", -376.5, 476.5), ("NE", 376.5, 476.5)]
    for tag, kx, ky in corners:
        for k, me in meshes.items():
            obj = bpy.data.objects.new(f"V10_CornerTower_{tag}_{k}", me)
            obj.location = (kx, ky, 11.0)
            col.objects.link(obj)
    return polys_per

def render_cam(cam_obj, out_path, res_x=1248, res_y=702):
    s = bpy.context.scene
    s.camera = cam_obj
    s.render.resolution_x = res_x
    s.render.resolution_y = res_y
    s.render.resolution_percentage = 100
    s.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

def make_temp_cam(name, loc, target, lens=35.0, clip_start=1.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = clip_start
    cam_data.clip_end = 3500.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return cam_obj

if __name__ == "__main__":
    apply_stage1()
    out_dir = "/workspace/Qing_Imperial_Palace/refine/v10/palace/renders"
    cam07 = bpy.data.objects["Cam_07_CornerTower_Moat"]
    cam07.data.clip_start = 10.0
    render_cam(cam07, f"{out_dir}/corner_cam07_after.png")
    c_front = make_temp_cam("Tmp_Corner_Front", (-376.5, -526.0, 20.5), (-376.5, -476.5, 19.5), lens=35.0)
    c_obliq = make_temp_cam("Tmp_Corner_Oblique", (-418.0, -518.0, 25.0), (-376.5, -476.5, 19.0), lens=35.0)
    c_top   = make_temp_cam("Tmp_Corner_Top", (-376.5, -488.0, 66.0), (-376.5, -476.5, 18.0), lens=42.0)
    render_cam(c_front, f"{out_dir}/corner_front.png")
    render_cam(c_obliq, f"{out_dir}/corner_oblique.png")
    render_cam(c_top,   f"{out_dir}/corner_top.png")
    print("[Stage1] Fixed renders complete.")
