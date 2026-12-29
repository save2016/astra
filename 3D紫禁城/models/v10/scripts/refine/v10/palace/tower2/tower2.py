import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

OUT = "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2"

def mat(name):
    return bpy.data.materials.get(name)

def rot4(i):
    return Matrix.Rotation(i * math.pi * 0.5, 4, 'Z')

def add_box(bm, cx, cy, cz, sx, sy, sz, M=None):
    res = bmesh.ops.create_cube(bm, size=1.0)
    m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    if M is not None:
        m = M @ m
    bmesh.ops.transform(bm, matrix=m, verts=res["verts"])

def add_cyl(bm, cx, cy, cz, r1, r2, h, segs=10, M=None):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    m = Matrix.Translation((cx, cy, cz))
    if M is not None:
        m = M @ m
    bmesh.ops.transform(bm, matrix=m, verts=res["verts"])

def add_beam(bm, p0, p1, w, h, M=None):
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.length
    if L < 1e-4:
        return
    q = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    res = bmesh.ops.create_cube(bm, size=1.0)
    m = Matrix.Translation((p0 + p1) * 0.5) @ q @ Matrix.Diagonal((w, h, L * 1.02, 1.0))
    if M is not None:
        m = M @ m
    bmesh.ops.transform(bm, matrix=m, verts=res["verts"])

def face(bm, pts, M=None):
    vs = []
    for p in pts:
        v = Vector(p)
        if M is not None:
            v = M @ v
        vs.append(bm.verts.new(v))
    try:
        return bm.faces.new(vs)
    except ValueError:
        return None

def solid_from_rings(bm, rings, M=None, cap_bottom=True, cap_top=True):
    """rings: list of closed loops of 3D points, same length. Connect consecutive rings."""
    vr = []
    for ring in rings:
        row = []
        for p in ring:
            v = Vector(p)
            if M is not None:
                v = M @ v
            row.append(bm.verts.new(v))
        vr.append(row)
    n = len(rings[0])
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new((vr[k][i], vr[k][j], vr[k+1][j], vr[k+1][i]))
            except ValueError:
                pass
    if cap_bottom:
        try: bm.faces.new(list(reversed(vr[0])))
        except ValueError: pass
    if cap_top:
        try: bm.faces.new(vr[-1])
        except ValueError: pass

# ---------------------------------------------------------------- cross plan
def cross_outline(a, e, c):
    """CCW outline of a cross: arms half-width a reaching e, centre half-size c (c>a)."""
    return [(-a, -e), (a, -e), (a, -c), (c, -c), (c, -a), (e, -a), (e, a), (c, a), (c, c), (a, c),
            (a, e), (-a, e), (-a, c), (-c, c), (-c, a), (-e, a), (-e, -a), (-c, -a), (-c, -c), (-a, -c)]

OUTER_CORNERS = set()

def is_arm_tip_corner(p, a, e):
    x, y = p
    return (abs(abs(x) - a) < 1e-3 and abs(abs(y) - e) < 1e-3) or (abs(abs(x) - e) < 1e-3 and abs(abs(y) - a) < 1e-3)

def cross_prism(bm, a, e, c, z0, z1):
    ring0 = [(x, y, z0) for x, y in cross_outline(a, e, c)]
    ring1 = [(x, y, z1) for x, y in cross_outline(a, e, c)]
    solid_from_rings(bm, [ring0, ring1])

# ---------------------------------------------------------------- roofs
def profile(v, h):
    """concave roof curve: v=0 at eave, v=1 at top"""
    return h * (0.30 * v + 0.70 * v ** 1.7)

def skirt_roof(bm_tile, a_e, e_e, c_e, a_t, e_t, c_t, z_eave, z_top, upturn=0.55, thick=0.18, steps=4):
    """Lower half-slope skirt (半坡腰檐) following the cross outline."""
    out = cross_outline(a_e, e_e, c_e)
    top = cross_outline(a_t, e_t, c_t)
    n = len(out)
    rings = []
    for s in range(steps + 1):
        v = s / steps
        ring = []
        for i in range(n):
            x = out[i][0] * (1 - v) + top[i][0] * v
            y = out[i][1] * (1 - v) + top[i][1] * v
            z = z_eave + profile(v, z_top - z_eave)
            if is_arm_tip_corner(out[i], a_e, e_e):
                z += upturn * (1 - v) ** 2.2
            ring.append((x, y, z))
        rings.append(ring)
    solid_from_rings(bm_tile, rings, cap_bottom=False, cap_top=True)
    # eave fascia
    low = [(x, y, z - thick) for x, y, z in rings[0]]
    solid_from_rings(bm_tile, [low, rings[0]], cap_bottom=True, cap_top=False)
    return rings

def xieshan(bm_tile, bm_ridge, bm_gable, M, L_out, L_in, hw, hr, z_eave, h,
            gable_base=0.50, upturn=0.45, end_out=True, end_in=False,
            ridge=True, nx=8, ny=5, thick=0.16, beasts=False, bm_beast=None):
    """歇山 roof. Ridge runs along local Y from -L_out (outer, -Y) to +L_in.
    Main slopes face +-X. Gable ends at -Y (outer) and optionally +Y."""
    zr = z_eave + h
    zg = z_eave + profile(gable_base, h)  # height of gable bottom / hip start

    def up(x, y, v):
        # corner lift near outer corners
        fx = max(0.0, (abs(x) / hw - 0.55) / 0.45) ** 2
        fy = 0.0
        if y < 0:
            fy = max(0.0, (-y / L_out - 0.6) / 0.4)
        else:
            fy = max(0.0, (y / L_in - 0.6) / 0.4)
        return upturn * fx * (fy ** 1.5) * ((1 - v) ** 1.5)

    def grid_surface(fn, nu, nv):
        g = []
        for i in range(nu + 1):
            row = []
            for j in range(nv + 1):
                row.append(fn(i / nu, j / nv))
            g.append(row)
        for i in range(nu):
            for j in range(nv):
                face(bm_tile, [g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]], M)
        return g

    # main slopes (+X and -X): param u along Y, v from eave (0) to ridge (1)
    for sx in (-1, 1):
        def fn(u, v, sx=sx):
            y = -L_out + (L_out + L_in) * u
            # ridge ends are inset for gable ends
            y_r0 = -L_out + (0.0 if not end_out else hr * 0.0)
            x_e = sx * hw
            x_r = sx * 0.0
            x = x_e * (1 - v) + x_r * v
            z = z_eave + profile(v, h) + up(x_e, y, v)
            return (x, y, z)
        grid_surface(fn, nx, ny)

    # ends
    for (sgn, L, has_gable) in ((-1, L_out, end_out), (1, L_in, end_in)):
        if has_gable:
            # hip skirt beyond gable: from end eave (y=sgn*L) up to gable plane
            yg = sgn * (L - 0.55)
            def fn(u, v, sgn=sgn, L=L, yg=yg):
                # u across X, v from end eave 0 to gable 1
                x_e = -hw + 2 * hw * u
                x_g = (-hw * 0.62) + 2 * hw * 0.62 * u
                x = x_e * (1 - v) + x_g * v
                y = sgn * L * (1 - v) + yg * v
                z = z_eave + profile(v * gable_base, h) + up(x_e, sgn * L, v * gable_base)
                return (x, y, z)
            grid_surface(fn, nx, 2)
            # gable triangle (山花), slightly in front of plane
            xg = hw * 0.62
            yg2 = yg + sgn * (-0.02)
            face(bm_gable, [(0, yg2, zr - 0.05), (-xg, yg2, zg), (xg, yg2, zg)] if sgn < 0 else [(0, yg2, zr - 0.05), (xg, yg2, zg), (-xg, yg2, zg)], M)
            # fill above hip up to gable sides: vertical walls from hip top edges to gable edges
            # barge boards (博风) along gable slopes
            for sx in (-1, 1):
                add_beam(bm_ridge, (0, yg2 + sgn * -0.06, zr + 0.12), (sx * (xg + 0.25), yg2 + sgn * -0.06, zg - 0.05), 0.16, 0.26, M)
                # 垂脊 + 戗脊 from gable corner down to outer corner
                p_top = Vector((sx * xg, yg, zg + 0.08))
                p_end = Vector((sx * hw, sgn * L, z_eave + upturn + 0.08))
                add_beam(bm_ridge, p_top, p_end, 0.18, 0.2, M)
            if beasts and bm_beast is not None:
                for sx in (-1, 1):
                    p_top = Vector((sx * xg, yg, zg + 0.08))
                    p_end = Vector((sx * hw, sgn * L, z_eave + upturn + 0.08))
                    for bi, t in enumerate((0.55, 0.72, 0.88)):
                        p = p_top.lerp(p_end, t)
                        add_box(bm_beast, p.x, p.y, p.z + 0.16, 0.12, 0.12, 0.26 - bi * 0.03, M)
        else:
            # plain hip end
            def fn(u, v, sgn=sgn, L=L):
                x_e = -hw + 2 * hw * u
                x = x_e * (1 - v)
                y = sgn * L * (1 - v) + sgn * (L - hr) * v
                z = z_eave + profile(v, h) + up(x_e, sgn * L, v)
                return (x, y, z)
            grid_surface(fn, nx, ny)
    if ridge:
        add_beam(bm_ridge, (0, -L_out + (0.55 if end_out else hr), zr + 0.14), (0, L_in - (0.55 if end_in else hr), zr + 0.14), 0.28, 0.32, M)
        # 正吻 at gable ends
        for (sgn, L, has_gable) in ((-1, L_out, end_out), (1, L_in, end_in)):
            if has_gable:
                yy = sgn * (L - 0.55)
                add_box(bm_ridge, 0, yy, zr + 0.42, 0.26, 0.34, 0.62, M)

def build():
    mats = {
        "red_wall": mat("PalaceRedWall"),
        "red_wood": mat("VermilionWood"),
        "marble": mat("WhiteMarble"),
        "carved_marble": mat("CarvedMarble") or mat("WhiteMarble"),
        "yellow_tile": mat("YellowGlazedTile"),
        "yellow_ridge": mat("YellowRidge") or mat("YellowGlazedTile"),
        "caihua": mat("CaihuaBlueGreen"),
        "gold": mat("GildedGold"),
        "gable": mat("PalaceRedWall"),
        "window_paper": mat("WindowPaper"),
    }
    bms = {k: bmesh.new() for k in mats}

    # ---------- platform parapet (kept from stage 1) ----------
    half_p = 8.70
    add_box(bms["carved_marble"], 0, 0, 0.08, 17.8, 17.8, 0.16)
    for i in range(4):
        M = rot4(i)
        add_box(bms["red_wall"], 0, -half_p, 0.55, 17.8, 0.52, 0.96, M)
        add_box(bms["yellow_tile"], 0, -half_p, 1.08, 17.9, 0.64, 0.14, M)
        for ci in range(-4, 5):
            add_box(bms["red_wall"], ci * 1.95, -half_p, 1.38, 1.10, 0.48, 0.48, M)
            add_box(bms["carved_marble"], ci * 1.95, -half_p, 1.65, 1.18, 0.54, 0.08, M)

    # ---------- cross podium + balustrade ----------
    A_P, E_P, C_P = 3.15, 7.45, 4.95
    cross_prism(bms["marble"], A_P, E_P, C_P, 0.0, 0.95)
    cross_prism(bms["carved_marble"], A_P + 0.15, E_P + 0.15, C_P + 0.15, 0.95, 1.08)
    for i in range(4):
        M = rot4(i)
        add_box(bms["marble"], 0, -(E_P + 0.05), 1.45, 2 * A_P - 0.2, 0.16, 0.62, M)
        for px in (-A_P + 0.15, -1.0, 1.0, A_P - 0.15):
            add_box(bms["marble"], px, -(E_P + 0.05), 1.52, 0.22, 0.22, 0.86, M)
            add_box(bms["carved_marble"], px, -(E_P + 0.05), 2.0, 0.27, 0.27, 0.14, M)
        # side rails of the arm
        for sx in (-1, 1):
            ym = -(E_P + C_P) / 2
            add_box(bms["marble"], sx * (A_P + 0.05), ym, 1.45, 0.16, E_P - C_P - 0.2, 0.62, M)
            for py in (-E_P + 0.2, ym, -C_P - 0.2):
                add_box(bms["marble"], sx * (A_P + 0.05), py, 1.52, 0.22, 0.22, 0.86, M)
        # rails across the re-entrant corner
        add_box(bms["marble"], -(C_P + A_P) / 2 - 0.0, -(C_P + 0.05), 1.45, C_P - A_P - 0.1, 0.16, 0.62, M)
        add_box(bms["marble"], -(C_P + 0.05), -(C_P + A_P) / 2, 1.45, 0.16, C_P - A_P - 0.1, 0.62, M)
        add_box(bms["marble"], -(C_P + 0.05), -(C_P + 0.05), 1.52, 0.22, 0.22, 0.86, M)

    # ---------- one low storey, cross plan ----------
    A_W, E_W, C_W = 2.55, 6.55, 4.35   # wall cross
    z0 = 1.08
    z_top = 4.55
    cross_prism(bms["red_wall"], A_W, E_W, C_W, z0, z_top)
    for i in range(4):
        M = rot4(i)
        # lattice windows on arm end face
        ye = -(E_W + 0.03)
        add_box(bms["window_paper"], 0, ye, z0 + 2.05, 3.6, 0.08, 2.05, M)
        for zz in (z0 + 1.0, z0 + 3.1):
            add_box(bms["red_wood"], 0, ye - 0.05, zz, 3.8, 0.1, 0.14, M)
        for mx in (-1.8, -0.9, 0.0, 0.9, 1.8):
            add_box(bms["red_wood"], mx, ye - 0.05, z0 + 2.05, 0.09, 0.1, 2.1, M)
        for zz in (z0 + 1.55, z0 + 2.1, z0 + 2.6):
            add_box(bms["red_wood"], 0, ye - 0.05, zz, 3.6, 0.09, 0.06, M)
        # lattice on arm flanks
        for sx in (-1, 1):
            xf = sx * (A_W + 0.03)
            yf = -(E_W + C_W) / 2
            add_box(bms["window_paper"], xf, yf, z0 + 2.05, 0.08, 1.5, 1.9, M)
            add_box(bms["red_wood"], xf + sx * 0.04, yf, z0 + 2.05, 0.08, 0.08, 1.9, M)
        # columns: 4 on arm end, flank columns -> 20 columns total around cross
        for (cx, cy) in [(-A_W - 0.12, -E_W - 0.12), (-0.85, -E_W - 0.14), (0.85, -E_W - 0.14), (A_W + 0.12, -E_W - 0.12),
                        (-(C_W + 0.12), -(C_W + 0.12))]:
            add_cyl(bms["red_wood"], cx, cy, z0 + (z_top - z0) / 2, 0.21, 0.19, z_top - z0, 10, M)
            add_cyl(bms["marble"], cx, cy, z0 + 0.13, 0.29, 0.25, 0.26, 10, M)

    # architrave + dougong band (cross)
    z_ch = z_top
    cross_prism(bms["caihua"], A_W + 0.35, E_W + 0.45, C_W + 0.35, z_ch, z_ch + 0.55)
    for i in range(4):
        M = rot4(i)
        for dx in (-2.0, -1.0, 0.0, 1.0, 2.0):
            add_box(bms["caihua"], dx, -(E_W + 0.62), z_ch + 0.62, 0.26, 0.55, 0.32, M)
            add_box(bms["gold"], dx, -(E_W + 0.86), z_ch + 0.66, 0.18, 0.16, 0.14, M)

    # ---------- lower tier: half-slope skirt around cross ----------
    z_e1 = z_ch + 0.72
    skirt_roof(bms["yellow_tile"], a_e=5.0, e_e=9.9, c_e=7.3, a_t=2.9, e_t=7.3, c_t=5.0,
               z_eave=z_e1, z_top=z_e1 + 1.55, upturn=0.6)
    # 围脊 at top of skirt
    top_ring = cross_outline(2.9, 7.3, 5.0)
    for i in range(len(top_ring)):
        p0 = top_ring[i]; p1 = top_ring[(i + 1) % len(top_ring)]
        add_beam(bms["yellow_ridge"], (p0[0], p0[1], z_e1 + 1.62), (p1[0], p1[1], z_e1 + 1.62), 0.22, 0.24)
    # corner ridges on skirt: from top ring corners to eave corners
    out_ring = cross_outline(5.0, 9.9, 7.3)
    for i in range(len(top_ring)):
        if is_arm_tip_corner(out_ring[i], 5.0, 9.9) or True:
            p0 = top_ring[i]; p1 = out_ring[i]
            z1 = z_e1 + (0.6 if is_arm_tip_corner(out_ring[i], 5.0, 9.9) else 0.0)
            add_beam(bms["yellow_ridge"], (p0[0], p0[1], z_e1 + 1.6), (p1[0], p1[1], z1 + 0.08), 0.16, 0.18)

    # ---------- middle tier: wall band + four 歇山 抱厦 ----------
    z_w2 = z_e1 + 1.55
    cross_prism(bms["caihua"], 2.75, 7.1, 4.8, z_w2 - 0.1, z_w2 + 0.55)
    cross_prism(bms["caihua"], 2.95, 7.3, 5.0, z_w2 + 0.45, z_w2 + 0.8)
    z_e2 = z_w2 + 0.8
    for i in range(4):
        M = rot4(i)
        xieshan(bms["yellow_tile"], bms["yellow_ridge"], bms["gable"], M,
                L_out=9.3, L_in=3.2, hw=4.55, hr=1.6, z_eave=z_e2, h=2.9,
                gable_base=0.4, upturn=0.55, end_out=True, end_in=False, ridge=True,
                beasts=True, bm_beast=bms["yellow_ridge"])
    # corner 歇山 pieces at the four diagonal corners (四角各出一条垂脊)
    for i in range(4):
        M = rot4(i) @ Matrix.Rotation(math.pi / 4, 4, 'Z')
        xieshan(bms["yellow_tile"], bms["yellow_ridge"], bms["gable"], M,
                L_out=8.2, L_in=2.4, hw=2.35, hr=1.0, z_eave=z_e2 + 0.05, h=2.05,
                gable_base=0.5, upturn=0.5, end_out=True, end_in=False, ridge=False,
                nx=6, ny=4)

    # ---------- upper tier: crossing 歇山, four gables, 十字脊 ----------
    z_e3 = z_e2 + 2.25
    add_box(bms["caihua"], 0, 0, z_e3 - 0.25, 6.2, 6.2, 0.5)
    for i in (0, 1):
        M = rot4(i)
        xieshan(bms["yellow_tile"], bms["yellow_ridge"], bms["gable"], M,
                L_out=4.9, L_in=4.9, hw=3.0, hr=1.2, z_eave=z_e3, h=3.9,
                gable_base=0.36, upturn=0.55, end_out=True, end_in=True, ridge=True,
                beasts=True, bm_beast=bms["yellow_ridge"])

    # ---------- finial: gourd seated on the cross ridge, not sunk into the valleys ----------
    zr = z_e3 + 3.9
    add_cyl(bms["gold"], 0, 0, zr + 0.22, 0.62, 0.78, 0.44, 12)
    add_cyl(bms["gold"], 0, 0, zr + 0.72, 0.78, 0.95, 0.56, 12)
    add_cyl(bms["gold"], 0, 0, zr + 1.32, 0.95, 0.55, 0.64, 12)
    add_cyl(bms["gold"], 0, 0, zr + 1.86, 0.50, 0.62, 0.44, 12)
    add_cyl(bms["gold"], 0, 0, zr + 2.28, 0.62, 0.22, 0.40, 12)
    add_cyl(bms["gold"], 0, 0, zr + 2.62, 0.18, 0.02, 0.32, 10)

    meshes = {}
    total = 0
    for k, bm in bms.items():
        if len(bm.verts) == 0:
            bm.free(); continue
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"V10_CornerTower_{k}_Mesh")
        bm.to_mesh(me)
        if mats[k]:
            me.materials.append(mats[k])
        me.update()
        meshes[k] = me
        total += len(me.polygons)
        bm.free()
    return meshes, total

def replace_towers(meshes):
    col = bpy.data.collections["V10_CornerTowers"]
    old = set()
    for o in list(col.objects):
        tag = o.name.split("_")[2]
        k = "_".join(o.name.split("_")[3:])
        old.add(o.data)
        if k in meshes:
            o.data = meshes[k]
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    # add missing keys
    have = {o.name for o in col.objects}
    corners = [("SW", -376.5, -476.5), ("SE", 376.5, -476.5), ("NW", -376.5, 476.5), ("NE", 376.5, 476.5)]
    for tag, kx, ky in corners:
        for k, me in meshes.items():
            nm = f"V10_CornerTower_{tag}_{k}"
            if nm not in have:
                obj = bpy.data.objects.new(nm, me)
                obj.location = (kx, ky, 11.0)
                col.objects.link(obj)
    for me in old:
        if me.users == 0:
            bpy.data.meshes.remove(me)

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
    tag = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "it1"
    meshes, total = build()
    print("[Tower2] polys per tower:", total, {k: len(m.polygons) for k, m in meshes.items()})
    replace_towers(meshes)
    cam07 = bpy.data.objects["Cam_07_CornerTower_Moat"]
    render_cam(cam07, f"{OUT}/{tag}_cam07.png")
    c_front = make_temp_cam("Tmp_Corner_Front", (-376.5, -526.0, 20.5), (-376.5, -476.5, 19.5), lens=35.0)
    c_obliq = make_temp_cam("Tmp_Corner_Oblique", (-418.0, -518.0, 25.0), (-376.5, -476.5, 19.0), lens=35.0)
    c_top   = make_temp_cam("Tmp_Corner_Top", (-376.5, -488.0, 66.0), (-376.5, -476.5, 18.0), lens=42.0)
    render_cam(c_front, f"{OUT}/{tag}_front.png")
    render_cam(c_obliq, f"{OUT}/{tag}_oblique.png")
    render_cam(c_top, f"{OUT}/{tag}_top.png")
    print("[Tower2] renders done", tag)
