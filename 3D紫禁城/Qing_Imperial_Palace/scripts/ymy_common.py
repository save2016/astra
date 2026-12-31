"""Shared library for Yuanmingyuan (圆明三园) high-fidelity modular reconstruction (Batch Y8:
One Building = One Object, Zero Internal Self-Overlaps, Signature Architectural Plan Builders)."""

import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parents[1]
REF_OSM = ROOT / "references" / "ymy_osm_registered.json"
MOD_DIR = ROOT / "modules" / "yuanmingyuan"
LOG_DIR = ROOT / "logs"

LAND_Z = 0.40      # Top surface of garden ground & islands (m)
WATER_Z = 0.00     # Top surface of lakes & canals (m)
LAKEBED_Z = -0.50  # Lakebed / ground slab bottom (m)


def load_osm():
    return json.loads(REF_OSM.read_text(encoding="utf-8"))


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def get_or_create_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        if parent is None:
            bpy.context.scene.collection.children.link(col)
        else:
            parent.children.link(col)
    return col


MAT_PALETTE = {
    "YMY_Grass":          (0.24, 0.35, 0.19, 1.0, 0.85, 0.0),
    "YMY_OuterGround":    (0.36, 0.34, 0.30, 1.0, 0.90, 0.0),
    "YMY_Water":          (0.10, 0.27, 0.37, 1.0, 0.18, 0.05),
    "YMY_Hill":           (0.20, 0.30, 0.16, 1.0, 0.88, 0.0),
    "YMY_StoneBank":      (0.56, 0.54, 0.50, 1.0, 0.78, 0.0),
    "YMY_Marble":         (0.84, 0.83, 0.79, 1.0, 0.55, 0.0),
    "YMY_BaroqueStone":   (0.78, 0.75, 0.69, 1.0, 0.58, 0.0),
    "YMY_RedWall":        (0.52, 0.13, 0.11, 1.0, 0.72, 0.0),
    "YMY_RedWood":        (0.46, 0.11, 0.09, 1.0, 0.55, 0.0),
    "YMY_GreyWall":       (0.50, 0.49, 0.47, 1.0, 0.78, 0.0),
    "YMY_WesternPlaster": (0.80, 0.76, 0.69, 1.0, 0.60, 0.0),
    "YMY_YellowTile":     (0.79, 0.58, 0.11, 1.0, 0.35, 0.05),
    "YMY_GreenTile":      (0.13, 0.39, 0.24, 1.0, 0.35, 0.05),
    "YMY_GreyTile":       (0.27, 0.29, 0.32, 1.0, 0.60, 0.0),
    "YMY_BlueTile":       (0.13, 0.31, 0.52, 1.0, 0.35, 0.05),
    "YMY_Gold":           (0.84, 0.66, 0.16, 1.0, 0.25, 0.85),
    "YMY_Bronze":         (0.32, 0.25, 0.17, 1.0, 0.38, 0.75),
    "YMY_Road":           (0.66, 0.63, 0.56, 1.0, 0.75, 0.0),
    "YMY_Window":         (0.86, 0.83, 0.74, 1.0, 0.50, 0.0),
}


def get_mat(name):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    r, g, b, a, rough, metal = MAT_PALETTE.get(name, (0.6, 0.6, 0.6, 1.0, 0.7, 0.0))
    mat.diffuse_color = (r, g, b, a)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (r, g, b, a)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
    return mat


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5


def signed_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return s * 0.5


def pt_in_poly_2d(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1):
            inside = not inside
    return inside


def clean_ring(pts, ccw=True, min_dist=0.05):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= min_dist:
            out.append((float(p[0]), float(p[1])))
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < min_dist:
        out.pop()
    if len(out) < 3:
        return []
    sa = signed_area_2d(out)
    if ccw and sa < 0:
        out.reverse()
    elif (not ccw) and sa > 0:
        out.reverse()
    return out


def make_extruded_polygon_obj(name, outer_pts, inner_rings, z_bot, z_top, mat_name, col):
    outer = clean_ring(outer_pts, ccw=True)
    if len(outer) < 3:
        return None
    holes = []
    for h in inner_rings or []:
        hr = clean_ring(h, ccw=False)
        if len(hr) >= 3:
            holes.append(hr)
    loops = [[Vector((x, y, 0.0)) for x, y in outer]]
    for hr in holes:
        loops.append([Vector((x, y, 0.0)) for x, y in hr])
    tris = tessellate_polygon(loops)
    all_pts = list(outer)
    ring_ranges = [(0, len(outer))]
    for hr in holes:
        s = len(all_pts)
        all_pts.extend(hr)
        ring_ranges.append((s, len(hr)))

    bm = bmesh.new()
    top_v = [bm.verts.new((x, y, z_top)) for x, y in all_pts]
    bot_v = [bm.verts.new((x, y, z_bot)) for x, y in all_pts]
    for i0, i1, i2 in tris:
        try:
            bm.faces.new((top_v[i0], top_v[i1], top_v[i2]))
            bm.faces.new((bot_v[i2], bot_v[i1], bot_v[i0]))
        except ValueError:
            pass
    for start, count in ring_ranges:
        for k in range(count):
            i = start + k
            j = start + (k + 1) % count
            try:
                bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return make_mesh_from_bmesh(name, bm, mat_name, col)


def make_mesh_from_bmesh(name, bm, mat_name, col):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if mat_name:
        mesh.materials.append(get_mat(mat_name))
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


def add_box(bm, cx, cy, z0, sx, sy, sz, rot_z=0.0):
    if sx <= 0.01 or sy <= 0.01 or sz <= 0.005:
        return
    tf = Matrix.Translation((cx, cy, z0 + sz * 0.5)) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=tf)


def add_cylinder(bm, cx, cy, z0, radius, height, segs=12):
    if radius <= 0.01 or height <= 0.005:
        return
    tf = Matrix.Translation((cx, cy, z0 + height * 0.5))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=height, matrix=tf)


def add_wall_strip(bm, p0, p1, z0, h, thick):
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.05:
        return
    ang = math.atan2(dy, dx)
    mx = 0.5 * (p0[0] + p1[0])
    my = 0.5 * (p0[1] + p1[1])
    add_box(bm, mx, my, z0, L, thick, h, rot_z=ang)


def add_pitched_roof(bm, cx, cy, z_eave, sx, sy, roof_h, roof_type="xieshan", rot_z=0.0):
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    hx, hy = sx * 0.5, sy * 0.5

    def v(x, y, z):
        p = tf @ Vector((x, y, z))
        return bm.verts.new(p)

    if roof_type == "cuanjian":
        b0 = v(-hx, -hy, z_eave); b1 = v(hx, -hy, z_eave)
        b2 = v(hx, hy, z_eave); b3 = v(-hx, hy, z_eave)
        top = v(0.0, 0.0, z_eave + roof_h)
        bm.faces.new((b0, b3, b2, b1))
        bm.faces.new((b0, b1, top)); bm.faces.new((b1, b2, top))
        bm.faces.new((b2, b3, top)); bm.faces.new((b3, b0, top))
        return

    if roof_type == "yingshan":
        rx = hx
    elif roof_type == "xieshan":
        rx = max(0.2, hx - hy * 0.45)
    else:
        rx = max(0.2, hx - hy * 0.85)

    b0 = v(-hx, -hy, z_eave); b1 = v(hx, -hy, z_eave)
    b2 = v(hx, hy, z_eave); b3 = v(-hx, hy, z_eave)
    r0 = v(-rx, 0.0, z_eave + roof_h); r1 = v(rx, 0.0, z_eave + roof_h)
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((b0, b1, r1, r0)); bm.faces.new((b2, b3, r0, r1))
    bm.faces.new((b1, b2, r1)); bm.faces.new((b3, b0, r0))


def add_truncated_hip_skirt(bm, cx, cy, z_eave, sx, sy, top_sx, top_sy, skirt_h, rot_z=0.0):
    """Build a truncated hip roof skirt for double-eave halls so the upper story sits cleanly on top with ZERO overlap."""
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    hx, hy = sx * 0.5, sy * 0.5
    tx, ty = min(hx - 0.1, top_sx * 0.5), min(hy - 0.1, top_sy * 0.5)

    def v(x, y, z):
        return bm.verts.new(tf @ Vector((x, y, z)))

    b0 = v(-hx, -hy, z_eave); b1 = v(hx, -hy, z_eave)
    b2 = v(hx, hy, z_eave);   b3 = v(-hx, hy, z_eave)
    t0 = v(-tx, -ty, z_eave + skirt_h); t1 = v(tx, -ty, z_eave + skirt_h)
    t2 = v(tx, ty, z_eave + skirt_h);   t3 = v(-tx, ty, z_eave + skirt_h)
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((t0, t1, t2, t3))
    bm.faces.new((b0, b1, t1, t0)); bm.faces.new((b1, b2, t2, t1))
    bm.faces.new((b2, b3, t3, t2)); bm.faces.new((b3, b0, t0, t3))


def merge_part_bmeshes(name, parts_dict, col):
    """Merge {mat_name: bmesh} into a single multi-material Blender object."""
    bm_all = bmesh.new()
    mat_names = []
    for mname, sub_bm in parts_dict.items():
        if len(sub_bm.verts) == 0:
            sub_bm.free()
            continue
        bmesh.ops.recalc_face_normals(sub_bm, faces=sub_bm.faces)
        mat_idx = len(mat_names)
        mat_names.append(mname)
        vmap = {}
        for v in sub_bm.verts:
            vmap[v.index] = bm_all.verts.new(v.co)
        sub_bm.verts.ensure_lookup_table()
        for f in sub_bm.faces:
            try:
                nf = bm_all.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mat_idx
            except ValueError:
                pass
        sub_bm.free()

    mesh = bpy.data.meshes.new(name)
    bm_all.to_mesh(mesh)
    bm_all.free()
    for mname in mat_names:
        mesh.materials.append(get_mat(mname))
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


def new_parts():
    return {
        "YMY_Marble": bmesh.new(),
        "YMY_RedWall": bmesh.new(),
        "YMY_GreyWall": bmesh.new(),
        "YMY_RedWood": bmesh.new(),
        "YMY_YellowTile": bmesh.new(),
        "YMY_GreyTile": bmesh.new(),
        "YMY_GreenTile": bmesh.new(),
        "YMY_BlueTile": bmesh.new(),
        "YMY_Gold": bmesh.new(),
        "YMY_BaroqueStone": bmesh.new(),
        "YMY_WesternPlaster": bmesh.new(),
        "YMY_Road": bmesh.new(),
    }


def add_hall_parts(parts, cx, cy, z0, length, depth, eave_h=4.4, roof_h=3.0,
                   platform_h=0.9, roof_type="xieshan", tile_mat="YMY_GreyTile",
                   wall_mat="YMY_RedWall", rot_z=0.0, double_eave=False, bays=5,
                   front_terrace=None, stairs=True):
    """Append a multi-material Chinese hall with ZERO internal self-overlaps (clean 5-20 mm joints)."""
    GAP = 0.01
    BEAM_H = 0.40
    plat_sx = length + 2.6
    plat_sy = depth + 2.6
    add_box(parts["YMY_Marble"], cx, cy, z0, plat_sx, plat_sy, platform_h, rot_z=rot_z)
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")

    if front_terrace:
        ft_w, ft_d = front_terrace
        fc = tf @ Vector((0.0, -(plat_sy * 0.5 + ft_d * 0.5 + 0.02), 0.0))
        add_box(parts["YMY_Marble"], fc.x, fc.y, z0, ft_w, ft_d, platform_h, rot_z=rot_z)
        if stairs:
            st_d = 2.2
            sc = tf @ Vector((0.0, -(plat_sy * 0.5 + ft_d + st_d * 0.5 + 0.04), 0.0))
            add_box(parts["YMY_Marble"], sc.x, sc.y, z0, min(ft_w * 0.35, 5.5), st_d, platform_h * 0.55, rot_z=rot_z)
    elif stairs:
        st_d = 1.8
        sc = tf @ Vector((0.0, -(plat_sy * 0.5 + st_d * 0.5 + 0.02), 0.0))
        add_box(parts["YMY_Marble"], sc.x, sc.y, z0, min(length * 0.28, 4.0), st_d, platform_h * 0.5, rot_z=rot_z)

    z_floor = z0 + platform_h + GAP
    col_h = max(0.5, eave_h - BEAM_H - 2 * GAP)
    # Core wall inset cleanly inside colonnade (columns at +/-0.48*depth, radius 0.20 -> inner face at 0.48*depth-0.20)
    core_w = max(0.8, length - 1.6)
    core_d = max(0.8, depth - 1.6)
    add_box(parts[wall_mat], cx, cy, z_floor, core_w, core_d, col_h, rot_z=rot_z)

    n_x = max(3, bays + 1)
    for ix in range(n_x):
        lx = -length * 0.48 + (length * 0.96) * ix / (n_x - 1)
        for ly in (-depth * 0.48, depth * 0.48):
            p = tf @ Vector((lx, ly, 0.0))
            add_cylinder(parts["YMY_RedWood"], p.x, p.y, z_floor, 0.19, col_h, segs=8)

    z_beam = z_floor + col_h + GAP
    add_box(parts["YMY_RedWood"], cx, cy, z_beam, length + 0.4, depth + 0.4, BEAM_H, rot_z=rot_z)

    z_roof = z_beam + BEAM_H + GAP
    if double_eave:
        skirt_h = roof_h * 0.40
        up_sx, up_sy = length * 0.78, depth * 0.72
        add_truncated_hip_skirt(parts[tile_mat], cx, cy, z_roof, length + 2.4, depth + 2.4, up_sx + 0.2, up_sy + 0.2, skirt_h, rot_z=rot_z)
        z_up = z_roof + skirt_h + GAP
        up_h = eave_h * 0.36
        add_box(parts["YMY_RedWood"], cx, cy, z_up, up_sx, up_sy, up_h, rot_z=rot_z)
        z_top_eave = z_up + up_h + GAP
        add_pitched_roof(parts[tile_mat], cx, cy, z_top_eave, length * 0.90 + 1.6, depth * 0.84 + 1.6, roof_h * 0.65, roof_type=roof_type, rot_z=rot_z)
        ridge_len = max(0.8, (length * 0.90 + 1.6) - (depth * 0.84 + 1.6) * (0.45 if roof_type == "xieshan" else 0.85))
        add_box(parts["YMY_Gold"], cx, cy, z_top_eave + roof_h * 0.65 + GAP, ridge_len, 0.38, 0.42, rot_z=rot_z)
    else:
        add_pitched_roof(parts[tile_mat], cx, cy, z_roof, length + 2.2, depth + 2.2, roof_h, roof_type=roof_type, rot_z=rot_z)
        if roof_type != "cuanjian":
            factor = 0.0 if roof_type == "yingshan" else (0.45 if roof_type == "xieshan" else 0.85)
            ridge_len = max(0.6, (length + 2.2) - (depth + 2.2) * factor)
            add_box(parts["YMY_Gold"], cx, cy, z_roof + roof_h + GAP, ridge_len, 0.32, 0.34, rot_z=rot_z)


def build_chinese_hall(col, name, cx, cy, z0, length, depth, eave_h=4.6, roof_h=3.2,
                       platform_h=1.0, roof_type="xieshan", tile_mat="YMY_GreyTile",
                       wall_mat="YMY_RedWall", rot_z=0.0, front_terrace=None,
                       double_eave=False, bays=5, stairs=True):
    """Build a standalone multi-material Chinese hall object with zero internal overlaps."""
    p = new_parts()
    add_hall_parts(p, cx, cy, z0, length, depth, eave_h=eave_h, roof_h=roof_h,
                   platform_h=platform_h, roof_type=roof_type, tile_mat=tile_mat,
                   wall_mat=wall_mat, rot_z=rot_z, double_eave=double_eave, bays=bays,
                   front_terrace=front_terrace, stairs=stairs)
    return merge_part_bmeshes(name, p, col)


def add_pavilion_parts(parts, cx, cy, z0, radius=4.5, eave_h=3.6, roof_h=2.8,
                       platform_h=0.7, sides=6, tile_mat="YMY_GreyTile",
                       double_eave=False, rot_z=0.0):
    """Append a polygonal garden pavilion with ZERO internal self-overlaps."""
    GAP = 0.01
    BEAM_H = 0.32
    add_cylinder(parts["YMY_Marble"], cx, cy, z0, radius + 1.1, platform_h, segs=sides)
    z_floor = z0 + platform_h + GAP
    col_h = max(0.5, eave_h - BEAM_H - 2 * GAP)
    for k in range(sides):
        ang = rot_z + 2.0 * math.pi * k / sides
        add_cylinder(parts["YMY_RedWood"], cx + math.cos(ang) * radius * 0.85,
                     cy + math.sin(ang) * radius * 0.85, z_floor, 0.17, col_h, segs=8)
    z_beam = z_floor + col_h + GAP
    add_cylinder(parts["YMY_RedWood"], cx, cy, z_beam, radius + 0.2, BEAM_H, segs=sides)
    z_roof = z_beam + BEAM_H + GAP

    def add_cone_roof(bm, r_bot, r_top, z_b, h):
        tf = Matrix.Translation((cx, cy, z_b + h * 0.5)) @ Matrix.Rotation(rot_z, 4, "Z")
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r_bot, radius2=r_top, depth=h, matrix=tf)

    if double_eave:
        skirt_h = roof_h * 0.42
        add_cone_roof(parts[tile_mat], radius + 1.3, radius * 0.72, z_roof, skirt_h)
        z_up = z_roof + skirt_h + GAP
        up_h = eave_h * 0.34
        add_cylinder(parts["YMY_RedWood"], cx, cy, z_up, radius * 0.68, up_h, segs=sides)
        z_top = z_up + up_h + GAP
        add_cone_roof(parts[tile_mat], radius * 0.92 + 0.8, 0.05, z_top, roof_h * 0.68)
        add_cylinder(parts["YMY_Gold"], cx, cy, z_top + roof_h * 0.68 + GAP, 0.26, 0.85, segs=8)
    else:
        add_cone_roof(parts[tile_mat], radius + 1.2, 0.05, z_roof, roof_h)
        add_cylinder(parts["YMY_Gold"], cx, cy, z_roof + roof_h + GAP, 0.24, 0.75, segs=8)


def build_pavilion_obj(col, name, cx, cy, z0, radius=4.5, eave_h=3.6, roof_h=2.8,
                       platform_h=0.7, sides=6, tile_mat="YMY_GreyTile",
                       double_eave=False, rot_z=0.0):
    p = new_parts()
    add_pavilion_parts(p, cx, cy, z0, radius=radius, eave_h=eave_h, roof_h=roof_h,
                       platform_h=platform_h, sides=sides, tile_mat=tile_mat,
                       double_eave=double_eave, rot_z=rot_z)
    return merge_part_bmeshes(name, p, col)


def add_corridor_parts(parts, p0, p1, z0, width=2.4, h=3.0, tile_mat="YMY_GreyTile", platform_h=0.45):
    """Append a covered garden veranda corridor with ZERO internal self-overlaps."""
    GAP = 0.01
    BEAM_H = 0.28
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.0:
        return
    ang = math.atan2(dy, dx)
    mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    add_box(parts["YMY_Marble"], mx, my, z0, L, width + 0.5, platform_h, rot_z=ang)
    z_floor = z0 + platform_h + GAP
    col_h = max(0.5, h - BEAM_H - 2 * GAP)
    n_bays = max(2, int(L / 3.5))
    nx, ny = -math.sin(ang) * (width * 0.42), math.cos(ang) * (width * 0.42)
    for k in range(n_bays + 1):
        t = 0.03 + 0.94 * (k / n_bays)
        px, py = p0[0] + dx * t, p0[1] + dy * t
        add_cylinder(parts["YMY_RedWood"], px + nx, py + ny, z_floor, 0.13, col_h, segs=6)
        add_cylinder(parts["YMY_RedWood"], px - nx, py - ny, z_floor, 0.13, col_h, segs=6)
    z_beam = z_floor + col_h + GAP
    add_box(parts["YMY_RedWood"], mx, my, z_beam, L, width + 0.1, BEAM_H, rot_z=ang)
    add_pitched_roof(parts[tile_mat], mx, my, z_beam + BEAM_H + GAP, L + 0.4, width + 1.0, 0.95, roof_type="yingshan", rot_z=ang)


def build_corridor_obj(col, name, p0, p1, z0, width=2.4, h=3.0, tile_mat="YMY_GreyTile", platform_h=0.45):
    p = new_parts()
    add_corridor_parts(p, p0, p1, z0, width=width, h=h, tile_mat=tile_mat, platform_h=platform_h)
    return merge_part_bmeshes(name, p, col)


def add_wall_loop_parts(parts, pts, z0, wall_h=3.0, thick=0.6, wall_mat="YMY_RedWall",
                        cap_mat="YMY_GreyTile", closed=True, gaps=None):
    """Append a polygonal wall with corner setbacks so adjacent segments NEVER self-overlap."""
    GAP = 0.01
    n = len(pts)
    m = n if closed else n - 1
    gaps = gaps or {}
    setback = thick * 0.55
    for i in range(m):
        p0, p1 = pts[i], pts[(i + 1) % n]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 2.0 * setback + 0.2:
            continue
        ux, uy = dx / L, dy / L
        # Inset endpoints from corners to prevent corner overlaps
        a = (p0[0] + ux * setback, p0[1] + uy * setback)
        b = (p1[0] - ux * setback, p1[1] - uy * setback)
        g = gaps.get(i, 0.0)
        if g > 0.5 and g < L - 2.0 * setback - 1.0:
            mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            q0 = (mx - ux * g * 0.5, my - uy * g * 0.5)
            q1 = (mx + ux * g * 0.5, my + uy * g * 0.5)
            cap_sb = 0.16
            for s0, s1 in ((a, q0), (q1, b)):
                add_wall_strip(parts[wall_mat], s0, s1, z0, wall_h, thick)
                sl = math.hypot(s1[0] - s0[0], s1[1] - s0[1])
                if sl > 2.0 * cap_sb + 0.2:
                    c0 = (s0[0] + ux * cap_sb, s0[1] + uy * cap_sb)
                    c1 = (s1[0] - ux * cap_sb, s1[1] - uy * cap_sb)
                    add_wall_strip(parts[cap_mat], c0, c1, z0 + wall_h + GAP, 0.22, thick + 0.24)
        else:
            add_wall_strip(parts[wall_mat], a, b, z0, wall_h, thick)
            cap_sb = 0.16
            sl = math.hypot(b[0] - a[0], b[1] - a[1])
            if sl > 2.0 * cap_sb + 0.2:
                c0 = (a[0] + ux * cap_sb, a[1] + uy * cap_sb)
                c1 = (b[0] - ux * cap_sb, b[1] - uy * cap_sb)
                add_wall_strip(parts[cap_mat], c0, c1, z0 + wall_h + GAP, 0.22, thick + 0.24)


def build_wall_obj(col, name, pts, z0, wall_h=3.0, thick=0.6, wall_mat="YMY_RedWall",
                   cap_mat="YMY_GreyTile", closed=True, gaps=None):
    p = new_parts()
    add_wall_loop_parts(p, pts, z0, wall_h=wall_h, thick=thick, wall_mat=wall_mat,
                        cap_mat=cap_mat, closed=closed, gaps=gaps)
    return merge_part_bmeshes(name, p, col)


def build_courtyard_enclosure(col, name, cx, cy, z0, sx, sy, wall_h=3.2, thick=0.65,
                              rot_z=0.0, wall_mat="YMY_RedWall", cap_mat="YMY_GreyTile",
                              gate_south=8.0, gate_north=0.0):
    """Build a 4-sided courtyard wall strictly seated at z0 with ZERO corner self-overlaps."""
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    hx, hy = sx * 0.5, sy * 0.5
    corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    world_pts = [(float((tf @ Vector((x, y, 0.0))).x), float((tf @ Vector((x, y, 0.0))).y)) for x, y in corners]
    gaps = {}
    if gate_south > 0.5:
        gaps[0] = gate_south
    if gate_north > 0.5:
        gaps[2] = gate_north
    return build_wall_obj(col, name, world_pts, z0, wall_h=wall_h, thick=thick,
                          wall_mat=wall_mat, cap_mat=cap_mat, closed=True, gaps=gaps)


def add_paifang_parts(parts, cx, cy, z0, width=10.0, h=6.5, rot_z=0.0, tile_mat="YMY_YellowTile"):
    """Append a 4-pillar ceremonial archway (牌坊) with ZERO internal self-overlaps."""
    GAP = 0.01
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    xs = [-width * 0.48, -width * 0.16, width * 0.16, width * 0.48]
    r_pil = 0.24
    for lx in xs:
        p = tf @ Vector((lx, 0.0, 0.0))
        add_cylinder(parts["YMY_RedWood"], p.x, p.y, z0, r_pil, h, segs=8)
    # Lintel beams strictly BETWEEN pillars (never penetrating pillars!)
    for i in range(3):
        span = (xs[i + 1] - xs[i]) - 2.0 * (r_pil + 0.02)
        mid_x = 0.5 * (xs[i] + xs[i + 1])
        pm = tf @ Vector((mid_x, 0.0, 0.0))
        beam_z = z0 + (h * 0.72 if i == 1 else h * 0.62)
        add_box(parts["YMY_RedWood"], pm.x, pm.y, beam_z, span, 0.44, 0.42, rot_z=rot_z)
    # Roofs seated strictly above pillars
    add_pitched_roof(parts[tile_mat], cx, cy, z0 + h + GAP, width * 0.34, 1.8, 1.4, roof_type="xieshan", rot_z=rot_z)
    for sx_off in (-width * 0.32, width * 0.32):
        p = tf @ Vector((sx_off, 0.0, 0.0))
        add_pitched_roof(parts[tile_mat], p.x, p.y, z0 + h + GAP, width * 0.26, 1.5, 1.0, roof_type="xieshan", rot_z=rot_z)


def build_paifang_obj(col, name, cx, cy, z0, width=10.0, h=6.5, rot_z=0.0, tile_mat="YMY_YellowTile"):
    p = new_parts()
    add_paifang_parts(p, cx, cy, z0, width=width, h=h, rot_z=rot_z, tile_mat=tile_mat)
    return merge_part_bmeshes(name, p, col)


def build_arch_bridge(col, name, p0, p1, width=4.5, arch_h=1.8, z0=LAND_Z):
    """Build a stone arched garden bridge with ZERO internal self-overlaps, seated on dry banks at both ends."""
    GAP = 0.02
    parts = {"YMY_Marble": bmesh.new()}
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1.0:
        return None
    ang = math.atan2(dy, dx)
    ux, uy = dx / length, dy / length
    segs = 8
    seg_step = length / segs
    seg_len = max(0.2, seg_step - GAP)
    nx = -math.sin(ang) * (width * 0.44)
    ny = math.cos(ang) * (width * 0.44)
    for i in range(segs):
        tm = (i + 0.5) / segs
        z_arch = z0 + arch_h * (1.0 - (2.0 * tm - 1.0) ** 2)
        cx = p0[0] + dx * tm
        cy = p0[1] + dy * tm
        # Deck
        add_box(parts["YMY_Marble"], cx, cy, z_arch - 0.35, seg_len, width, 0.45, rot_z=ang)
        # Parapets strictly above deck top (z_arch + 0.10 + GAP)
        add_box(parts["YMY_Marble"], cx + nx, cy + ny, z_arch + 0.11, seg_len, 0.28, 0.82, rot_z=ang)
        add_box(parts["YMY_Marble"], cx - nx, cy - ny, z_arch + 0.11, seg_len, 0.28, 0.82, rot_z=ang)
    # Land-side abutment blocks positioned cleanly outside the deck ends (no overlap with deck!)
    abut_d = 1.6
    for sgn, pt in ((-1.0, p0), (1.0, p1)):
        ax = pt[0] + sgn * ux * (abut_d * 0.5 + GAP)
        ay = pt[1] + sgn * uy * (abut_d * 0.5 + GAP)
        add_box(parts["YMY_Marble"], ax, ay, z0, abut_d, width + 0.4, 0.55, rot_z=ang)
    # Water-span piers from LAKEBED_Z up to strictly below deck bottom (z_arch - 0.35 - GAP)
    for t_pier in (0.28, 0.72):
        px = p0[0] + dx * t_pier
        py = p0[1] + dy * t_pier
        z_arch = z0 + arch_h * (1.0 - (2.0 * t_pier - 1.0) ** 2)
        pier_h = max(0.15, (z_arch - 0.58) - LAKEBED_Z)
        add_box(parts["YMY_Marble"], px, py, LAKEBED_Z, 0.8, width - 0.2, pier_h, rot_z=ang)
    return merge_part_bmeshes(name, parts, col)


def save_module(filepath):
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(filepath), compress=True)
    return filepath.stat().st_size
