"""Shared library for Yuanmingyuan (圆明三园) high-fidelity modular reconstruction."""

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
    """Remove duplicate consecutive vertices and orient ring CCW or CW."""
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
    """Create a watertight extruded prism mesh from an outer 2D ring and optional 2D hole rings."""
    outer = clean_ring(outer_pts, ccw=True)
    if len(outer) < 3:
        return None
    holes = []
    for h in (inner_rings or []):
        ch = clean_ring(h, ccw=False)
        if len(ch) >= 3:
            holes.append(ch)

    rings = [outer] + holes
    loops_vec = [[Vector((x, y, 0.0)) for x, y in r] for r in rings]
    tris = tessellate_polygon(loops_vec)

    # Flatten ring vertices to match tessellate_polygon indexing
    flat_xy = [pt for r in rings for pt in r]
    bm = bmesh.new()
    top_verts = [bm.verts.new((x, y, z_top)) for x, y in flat_xy]
    bot_verts = [bm.verts.new((x, y, z_bot)) for x, y in flat_xy]
    bm.verts.ensure_lookup_table()

    # Top faces (normal +Z) and bottom faces (normal -Z)
    for i0, i1, i2 in tris:
        try:
            # Ensure upward normal on top face
            v0, v1, v2 = top_verts[i0], top_verts[i1], top_verts[i2]
            cross_z = (v1.co.x - v0.co.x) * (v2.co.y - v0.co.y) - (v1.co.y - v0.co.y) * (v2.co.x - v0.co.x)
            if cross_z >= 0:
                bm.faces.new((v0, v1, v2))
                bm.faces.new((bot_verts[i0], bot_verts[i2], bot_verts[i1]))
            else:
                bm.faces.new((v0, v2, v1))
                bm.faces.new((bot_verts[i0], bot_verts[i1], bot_verts[i2]))
        except ValueError:
            pass

    # Side walls around every ring
    offset = 0
    for r in rings:
        n = len(r)
        for i in range(n):
            a = offset + i
            b = offset + ((i + 1) % n)
            try:
                bm.faces.new((bot_verts[a], bot_verts[b], top_verts[b], top_verts[a]))
            except ValueError:
                pass
        offset += n

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(get_mat(mat_name))
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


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
    """Add a box centered at (cx, cy) with bottom strictly at z0 and height sz."""
    mat = Matrix.Translation((cx, cy, z0 + sz * 0.5)) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)


def add_cylinder(bm, cx, cy, z0, radius, height, segs=12):
    """Add a vertical cylinder with bottom strictly at z0."""
    mat = Matrix.Translation((cx, cy, z0 + height * 0.5))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=height, matrix=mat)


def add_wall_strip(bm, p0, p1, z0, height, thick):
    """Add a rectangular wall segment from p0=(x0,y0) to p1=(x1,y1) with bottom at z0."""
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 0.05:
        return
    cx = 0.5 * (p0[0] + p1[0])
    cy = 0.5 * (p0[1] + p1[1])
    ang = math.atan2(dy, dx)
    add_box(bm, cx, cy, z0, length, thick, height, rot_z=ang)


def add_pitched_roof(bm, cx, cy, z_eave, sx, sy, roof_h, roof_type="xieshan", rot_z=0.0):
    """Add a clean Chinese pitched roof (wudian / xieshan / yingshan / cuanjian) with bottom at z_eave."""
    hx = sx * 0.5
    hy = sy * 0.5
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")

    def v(x, y, z):
        return bm.verts.new(tf @ Vector((x, y, z)))

    if roof_type == "cuanjian":
        b0 = v(-hx, -hy, z_eave)
        b1 = v( hx, -hy, z_eave)
        b2 = v( hx,  hy, z_eave)
        b3 = v(-hx,  hy, z_eave)
        top = v(0.0, 0.0, z_eave + roof_h)
        bm.faces.new((b0, b1, b2, b3))
        bm.faces.new((b0, b1, top))
        bm.faces.new((b1, b2, top))
        bm.faces.new((b2, b3, top))
        bm.faces.new((b3, b0, top))
        return

    # Ridge half-length along X
    if roof_type == "yingshan":
        rx = hx
    elif roof_type == "xieshan":
        rx = max(0.2, hx - hy * 0.45)
    else:  # wudian
        rx = max(0.2, hx - hy * 0.85)

    b0 = v(-hx, -hy, z_eave)
    b1 = v( hx, -hy, z_eave)
    b2 = v( hx,  hy, z_eave)
    b3 = v(-hx,  hy, z_eave)
    r0 = v(-rx, 0.0, z_eave + roof_h)
    r1 = v( rx, 0.0, z_eave + roof_h)
    bm.faces.new((b0, b3, b2, b1))  # soffit
    bm.faces.new((b0, b1, r1, r0))  # south slope
    bm.faces.new((b2, b3, r0, r1))  # north slope
    bm.faces.new((b1, b2, r1))      # east hip/gable
    bm.faces.new((b3, b0, r0))      # west hip/gable


def build_chinese_hall(col, name, cx, cy, z0, length, depth, eave_h=4.6, roof_h=3.2,
                       platform_h=1.0, roof_type="xieshan", tile_mat="YMY_GreyTile",
                       wall_mat="YMY_RedWall", rot_z=0.0, front_terrace=None,
                       double_eave=False, bays=5):
    """Build a multi-material Chinese palace hall seated strictly at z0."""
    # Group parts by material into a single multi-material mesh for clean organization
    parts = {
        "YMY_Marble": bmesh.new(),
        wall_mat: bmesh.new(),
        "YMY_RedWood": bmesh.new(),
        tile_mat: bmesh.new(),
        "YMY_Gold": bmesh.new(),
    }
    # 1. Stepped platform (strictly seated at z0)
    plat_sx = length + 3.2
    plat_sy = depth + 3.2
    add_box(parts["YMY_Marble"], cx, cy, z0, plat_sx, plat_sy, platform_h, rot_z=rot_z)

    # Optional front terrace (月台) on local -Y side (south)
    if front_terrace:
        ft_w, ft_d = front_terrace
        tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
        fc = tf @ Vector((0.0, -(plat_sy * 0.5 + ft_d * 0.5 - 0.1), 0.0))
        add_box(parts["YMY_Marble"], fc.x, fc.y, z0, ft_w, ft_d, platform_h, rot_z=rot_z)
        # Front center stairs
        sc = tf @ Vector((0.0, -(plat_sy * 0.5 + ft_d + 1.2), 0.0))
        add_box(parts["YMY_Marble"], sc.x, sc.y, z0, min(ft_w * 0.35, 6.0), 2.6, platform_h * 0.55, rot_z=rot_z)
    else:
        tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
        sc = tf @ Vector((0.0, -(plat_sy * 0.5 + 0.9), 0.0))
        add_box(parts["YMY_Marble"], sc.x, sc.y, z0, min(length * 0.28, 4.5), 2.0, platform_h * 0.5, rot_z=rot_z)

    # 2. Core wall body & perimeter columns
    z_floor = z0 + platform_h
    add_box(parts[wall_mat], cx, cy, z_floor, length - 1.4, depth - 1.4, eave_h, rot_z=rot_z)

    # Colonnade columns around perimeter
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    n_x = max(3, bays + 1)
    for ix in range(n_x):
        lx = -length * 0.48 + (length * 0.96) * ix / (n_x - 1)
        for ly in (-depth * 0.48, depth * 0.48):
            p = tf @ Vector((lx, ly, 0.0))
            add_cylinder(parts["YMY_RedWood"], p.x, p.y, z_floor, 0.22, eave_h, segs=8)

    # Eave beam / dougong band
    add_box(parts["YMY_RedWood"], cx, cy, z_floor + eave_h - 0.45, length + 0.4, depth + 0.4, 0.45, rot_z=rot_z)

    # 3. Roof(s)
    z_roof = z_floor + eave_h
    if double_eave:
        add_pitched_roof(parts[tile_mat], cx, cy, z_roof, length + 2.8, depth + 2.8, roof_h * 0.42, roof_type="wudian", rot_z=rot_z)
        z_up = z_roof + roof_h * 0.38
        add_box(parts["YMY_RedWood"], cx, cy, z_up, length * 0.78, depth * 0.72, eave_h * 0.36, rot_z=rot_z)
        z_top_eave = z_up + eave_h * 0.36
        add_pitched_roof(parts[tile_mat], cx, cy, z_top_eave, length * 0.92 + 1.8, depth * 0.86 + 1.8, roof_h * 0.68, roof_type=roof_type, rot_z=rot_z)
        # Main ridge
        ridge_len = max(1.0, (length * 0.92 + 1.8) - (depth * 0.86 + 1.8) * (0.45 if roof_type == "xieshan" else 0.85))
        add_box(parts["YMY_Gold"], cx, cy, z_top_eave + roof_h * 0.68, ridge_len, 0.42, 0.45, rot_z=rot_z)
    else:
        add_pitched_roof(parts[tile_mat], cx, cy, z_roof, length + 2.4, depth + 2.4, roof_h, roof_type=roof_type, rot_z=rot_z)
        if roof_type == "cuanjian":
            add_cylinder(parts["YMY_Gold"], cx, cy, z_roof + roof_h, 0.35, 1.1, segs=8)
        else:
            factor = 0.0 if roof_type == "yingshan" else (0.45 if roof_type == "xieshan" else 0.85)
            ridge_len = max(0.8, (length + 2.4) - (depth + 2.4) * factor)
            add_box(parts["YMY_Gold"], cx, cy, z_roof + roof_h, ridge_len, 0.35, 0.38, rot_z=rot_z)

    return merge_part_bmeshes(name, parts, col)


def merge_part_bmeshes(name, parts_dict, col):
    """Merge {mat_name: bmesh} into a single multi-material Blender object."""
    bm_all = bmesh.new()
    mat_names = []
    for m_idx, (mname, sub_bm) in enumerate(parts_dict.items()):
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


def build_courtyard_enclosure(col, name, cx, cy, z0, sx, sy, wall_h=3.2, thick=0.65,
                              rot_z=0.0, wall_mat="YMY_RedWall", cap_mat="YMY_GreyTile",
                              gate_south=8.0, gate_north=0.0):
    """Build a 4-sided courtyard wall strictly seated at z0, with optional south/north gate gaps."""
    parts = {wall_mat: bmesh.new(), cap_mat: bmesh.new()}
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")

    def seg(x0, y0, x1, y1):
        p0 = tf @ Vector((x0, y0, 0.0))
        p1 = tf @ Vector((x1, y1, 0.0))
        add_wall_strip(parts[wall_mat], (p0.x, p0.y), (p1.x, p1.y), z0, wall_h, thick)
        add_wall_strip(parts[cap_mat], (p0.x, p0.y), (p1.x, p1.y), z0 + wall_h, 0.25, thick + 0.3)

    hx, hy = sx * 0.5, sy * 0.5
    # East & West walls
    seg(hx, -hy, hx, hy)
    seg(-hx, -hy, -hx, hy)
    # South wall
    if gate_south > 0.5 and gate_south < sx - 2.0:
        seg(-hx, -hy, -gate_south * 0.5, -hy)
        seg(gate_south * 0.5, -hy, hx, -hy)
    else:
        seg(-hx, -hy, hx, -hy)
    # North wall
    if gate_north > 0.5 and gate_north < sx - 2.0:
        seg(-hx, hy, -gate_north * 0.5, hy)
        seg(gate_north * 0.5, hy, hx, hy)
    else:
        seg(-hx, hy, hx, hy)

    return merge_part_bmeshes(name, parts, col)


def build_arch_bridge(col, name, p0, p1, width=4.5, arch_h=1.8, z0=LAND_Z):
    """Build a stone arched garden bridge connecting p0 to p1, seated at both ends at z0."""
    parts = {"YMY_Marble": bmesh.new()}
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1.0:
        return None
    ang = math.atan2(dy, dx)
    segs = 8
    for i in range(segs):
        t0 = i / segs
        t1 = (i + 1) / segs
        tm = 0.5 * (t0 + t1)
        # Parabolic arch profile rising arch_h at midpoint, seated at z0 at both ends
        z_arch = z0 + arch_h * (1.0 - (2.0 * tm - 1.0) ** 2)
        cx = p0[0] + dx * tm
        cy = p0[1] + dy * tm
        seg_len = length / segs + 0.15
        # Deck
        add_box(parts["YMY_Marble"], cx, cy, z_arch - 0.35, seg_len, width, 0.45, rot_z=ang)
        # Parapets
        nx = -math.sin(ang) * (width * 0.45)
        ny = math.cos(ang) * (width * 0.45)
        add_box(parts["YMY_Marble"], cx + nx, cy + ny, z_arch + 0.10, seg_len, 0.30, 0.85, rot_z=ang)
        add_box(parts["YMY_Marble"], cx - nx, cy - ny, z_arch + 0.10, seg_len, 0.30, 0.85, rot_z=ang)
    # Land-side abutment ends sit flat at LAND_Z (+0.40 m) — zero underground burial into YMY_Park_Land!
    for pt in (p0, p1):
        add_box(parts["YMY_Marble"], pt[0], pt[1], z0, 2.0, width + 0.6, 0.55, rot_z=ang)
    # Water-span piers sit on LAKEBED_Z (-0.50 m) strictly under the water span (t=0.28, 0.72)
    for t_pier in (0.28, 0.72):
        px = p0[0] + dx * t_pier
        py = p0[1] + dy * t_pier
        z_arch = z0 + arch_h * (1.0 - (2.0 * t_pier - 1.0) ** 2)
        add_box(parts["YMY_Marble"], px, py, LAKEBED_Z, 1.4, width + 0.2, (z_arch - 0.35) - LAKEBED_Z + 0.05, rot_z=ang)
    return merge_part_bmeshes(name, parts, col)


def save_module(filepath):
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(filepath), compress=True)
    return filepath.stat().st_size


# =========================================================================
# Y7 Composable Architectural Part Builders (for individualized 40-views plans)
# =========================================================================
def new_parts():
    return {
        "YMY_Marble": bmesh.new(),
        "YMY_RedWall": bmesh.new(),
        "YMY_GreyWall": bmesh.new(),
        "YMY_RedWood": bmesh.new(),
        "YMY_YellowTile": bmesh.new(),
        "YMY_GreyTile": bmesh.new(),
        "YMY_GreenTile": bmesh.new(),
        "YMY_Gold": bmesh.new(),
        "YMY_BaroqueStone": bmesh.new(),
    }


def add_hall_parts(parts, cx, cy, z0, length, depth, eave_h=4.4, roof_h=3.0,
                   platform_h=0.9, roof_type="xieshan", tile_mat="YMY_GreyTile",
                   wall_mat="YMY_RedWall", rot_z=0.0, double_eave=False, bays=5,
                   front_terrace=None, stairs=True):
    """Append a multi-material Chinese hall directly into an existing parts dict."""
    plat_sx = length + 2.6
    plat_sy = depth + 2.6
    add_box(parts["YMY_Marble"], cx, cy, z0, plat_sx, plat_sy, platform_h, rot_z=rot_z)
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    if front_terrace:
        ft_w, ft_d = front_terrace
        fc = tf @ Vector((0.0, -(plat_sy * 0.5 + ft_d * 0.5 - 0.1), 0.0))
        add_box(parts["YMY_Marble"], fc.x, fc.y, z0, ft_w, ft_d, platform_h, rot_z=rot_z)
        if stairs:
            sc = tf @ Vector((0.0, -(plat_sy * 0.5 + ft_d + 1.0), 0.0))
            add_box(parts["YMY_Marble"], sc.x, sc.y, z0, min(ft_w * 0.35, 5.5), 2.2, platform_h * 0.55, rot_z=rot_z)
    elif stairs:
        sc = tf @ Vector((0.0, -(plat_sy * 0.5 + 0.8), 0.0))
        add_box(parts["YMY_Marble"], sc.x, sc.y, z0, min(length * 0.28, 4.0), 1.8, platform_h * 0.5, rot_z=rot_z)

    z_floor = z0 + platform_h
    add_box(parts[wall_mat], cx, cy, z_floor, max(1.0, length - 1.2), max(1.0, depth - 1.2), eave_h, rot_z=rot_z)
    n_x = max(3, bays + 1)
    for ix in range(n_x):
        lx = -length * 0.48 + (length * 0.96) * ix / (n_x - 1)
        for ly in (-depth * 0.48, depth * 0.48):
            p = tf @ Vector((lx, ly, 0.0))
            add_cylinder(parts["YMY_RedWood"], p.x, p.y, z_floor, 0.20, eave_h, segs=8)
    add_box(parts["YMY_RedWood"], cx, cy, z_floor + eave_h - 0.4, length + 0.4, depth + 0.4, 0.4, rot_z=rot_z)

    z_roof = z_floor + eave_h
    if double_eave:
        add_pitched_roof(parts[tile_mat], cx, cy, z_roof, length + 2.4, depth + 2.4, roof_h * 0.42, roof_type="wudian", rot_z=rot_z)
        z_up = z_roof + roof_h * 0.38
        add_box(parts["YMY_RedWood"], cx, cy, z_up, length * 0.78, depth * 0.72, eave_h * 0.36, rot_z=rot_z)
        z_top_eave = z_up + eave_h * 0.36
        add_pitched_roof(parts[tile_mat], cx, cy, z_top_eave, length * 0.92 + 1.6, depth * 0.86 + 1.6, roof_h * 0.68, roof_type=roof_type, rot_z=rot_z)
    else:
        add_pitched_roof(parts[tile_mat], cx, cy, z_roof, length + 2.2, depth + 2.2, roof_h, roof_type=roof_type, rot_z=rot_z)


def add_pavilion_parts(parts, cx, cy, z0, radius=4.5, eave_h=3.6, roof_h=2.8,
                       platform_h=0.7, sides=8, tile_mat="YMY_GreenTile", double_eave=False):
    """Append an octagonal/hexagonal/square Chinese pavilion (亭) into parts."""
    add_cylinder(parts["YMY_Marble"], cx, cy, z0, radius + 1.0, platform_h, segs=sides)
    z_fl = z0 + platform_h
    for i in range(sides):
        ang = 2.0 * math.pi * i / sides
        add_cylinder(parts["YMY_RedWood"], cx + math.cos(ang) * radius * 0.85, cy + math.sin(ang) * radius * 0.85, z_fl, 0.18, eave_h, segs=6)
    add_cylinder(parts["YMY_RedWood"], cx, cy, z_fl + eave_h - 0.35, radius * 0.95, 0.35, segs=sides)
    # Conical/pyramidal roof
    bm_r = parts[tile_mat]
    z_r = z_fl + eave_h
    r_eave = radius + 1.2
    ring = [bm_r.verts.new((cx + math.cos(2 * math.pi * i / sides) * r_eave, cy + math.sin(2 * math.pi * i / sides) * r_eave, z_r)) for i in range(sides)]
    apex = bm_r.verts.new((cx, cy, z_r + roof_h))
    for i in range(sides):
        bm_r.faces.new((ring[i], ring[(i + 1) % sides], apex))
    bm_r.faces.new(list(reversed(ring)))
    add_cylinder(parts["YMY_Gold"], cx, cy, z_r + roof_h - 0.1, 0.35, 0.85, segs=8)
    if double_eave:
        z_r2 = z_r + roof_h * 0.45
        ring2 = [bm_r.verts.new((cx + math.cos(2 * math.pi * i / sides) * r_eave * 0.72, cy + math.sin(2 * math.pi * i / sides) * r_eave * 0.72, z_r2)) for i in range(sides)]
        apex2 = bm_r.verts.new((cx, cy, z_r2 + roof_h * 0.75))
        for i in range(sides):
            bm_r.faces.new((ring2[i], ring2[(i + 1) % sides], apex2))
        bm_r.faces.new(list(reversed(ring2)))


def add_corridor_parts(parts, p0, p1, z0=LAND_Z, width=2.8, h=3.2, tile_mat="YMY_GreyTile"):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.8:
        return
    ang = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    add_box(parts["YMY_Marble"], cx, cy, z0, L, width, 0.45, rot_z=ang)
    add_box(parts["YMY_RedWood"], cx, cy, z0 + 0.45, L - 0.3, width - 0.7, h - 0.45, rot_z=ang)
    add_pitched_roof(parts[tile_mat], cx, cy, z0 + h, L + 0.5, width + 0.9, 1.15, "yingshan", rot_z=ang)


def add_paifang_parts(parts, cx, cy, z0=LAND_Z, width=14.0, h=7.5, rot_z=0.0, tile_mat="YMY_YellowTile"):
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    for lx in (-width * 0.45, -width * 0.16, width * 0.16, width * 0.45):
        p = tf @ Vector((lx, 0.0, 0.0))
        add_box(parts["YMY_Marble"], p.x, p.y, z0, 0.9, 0.9, 1.2, rot_z=rot_z)
        add_box(parts["YMY_RedWood"], p.x, p.y, z0 + 1.2, 0.55, 0.55, h - 1.2, rot_z=rot_z)
    add_box(parts["YMY_RedWood"], cx, cy, z0 + h - 1.4, width, 0.75, 1.1, rot_z=rot_z)
    add_pitched_roof(parts[tile_mat], cx, cy, z0 + h, width + 1.6, 2.2, 1.4, "wudian", rot_z=rot_z)


def add_wall_loop_parts(parts, pts, z0=LAND_Z, wall_h=2.8, thick=0.6, wall_mat="YMY_GreyWall", cap_mat="YMY_GreyTile", closed=True):
    n = len(pts)
    limit = n if closed else n - 1
    for i in range(limit):
        p0, p1 = pts[i], pts[(i + 1) % n]
        if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 0.5:
            continue
        add_wall_strip(parts[wall_mat], p0, p1, z0, wall_h, thick)
        add_wall_strip(parts[cap_mat], p0, p1, z0 + wall_h, 0.22, thick + 0.25)
