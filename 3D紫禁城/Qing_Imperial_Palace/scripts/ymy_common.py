"""Shared library for Yuanmingyuan (圆明三园) high-fidelity modular reconstruction (Batch Y9:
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

    if roof_type == "juanpeng":
        # Authentic Qing garden roll-ridge roof (卷棚顶: 8 verts, 6 faces, no central ridge)
        ty = hy * 0.28
        b0 = v(-hx, -hy, z_eave); b1 = v(hx, -hy, z_eave)
        b2 = v(hx, hy, z_eave); b3 = v(-hx, hy, z_eave)
        t0 = v(-hx, -ty, z_eave + roof_h); t1 = v(hx, -ty, z_eave + roof_h)
        t2 = v(hx, ty, z_eave + roof_h); t3 = v(-hx, ty, z_eave + roof_h)
        bm.faces.new((b0, b3, b2, b1))
        bm.faces.new((t0, t1, t2, t3))
        bm.faces.new((b0, b1, t1, t0)); bm.faces.new((b1, b2, t2, t1))
        bm.faces.new((b2, b3, t3, t2)); bm.faces.new((b3, b0, t0, t3))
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
    """Build a truncated hip roof skirt for double-eave/true-xieshan halls so the upper part sits cleanly on top with ZERO overlap."""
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
        "YMY_Bronze": bmesh.new(),
        "YMY_BaroqueStone": bmesh.new(),
        "YMY_WesternPlaster": bmesh.new(),
        "YMY_Window": bmesh.new(),
        "YMY_Road": bmesh.new(),
    }


def _add_single_roof(parts, cx, cy, z_roof, sx, sy, roof_h, roof_type, tile_mat, rot_z, true_xieshan=False):
    GAP = 0.0004
    if true_xieshan and roof_type == "xieshan":
        skirt_h = roof_h * 0.44
        up_sx = max(1.6, sx * 0.74)
        up_sy = max(1.4, sy * 0.58)
        add_truncated_hip_skirt(parts[tile_mat], cx, cy, z_roof, sx, sy, up_sx + 0.16, up_sy + 0.16, skirt_h, rot_z=rot_z)
        z_up = z_roof + skirt_h + GAP
        up_h = roof_h - skirt_h - GAP
        add_pitched_roof(parts[tile_mat], cx, cy, z_up, up_sx, up_sy, up_h, roof_type="yingshan", rot_z=rot_z)
        add_box(parts["YMY_Gold"], cx, cy, z_up + up_h + GAP, max(0.8, up_sx - 0.1), 0.36, 0.40, rot_z=rot_z)
        return

    add_pitched_roof(parts[tile_mat], cx, cy, z_roof, sx, sy, roof_h, roof_type=roof_type, rot_z=rot_z)
    if roof_type == "cuanjian":
        add_cylinder(parts["YMY_Gold"], cx, cy, z_roof + roof_h + GAP, 0.35, 1.1, segs=8)
    elif roof_type == "juanpeng":
        pass  # Authentic 卷棚顶 has no central 正脊 ridge
    else:
        factor = 0.0 if roof_type == "yingshan" else (0.45 if roof_type == "xieshan" else 0.85)
        ridge_len = max(0.8, (sx + 0.2) - (sy + 0.2) * factor)
        add_box(parts["YMY_Gold"], cx, cy, z_roof + roof_h + GAP, ridge_len, 0.35, 0.38, rot_z=rot_z)


def col_r_from_zeli(eave_h):
    """Derive eave column radius by Qing 《工程做法则例》 rule (H/D ≈ 10–12, target 11.0),
    snapped to 0.02 m timber grades (0.16, 0.18, 0.20, 0.22, 0.24, 0.26, 0.28 m).
    Pure deterministic function of eave_h (no random/hash/seed/index rotation)."""
    r = round((eave_h / 22.0) / 0.02) * 0.02
    return round(max(0.16, min(0.30, r)), 2)


def add_hall_parts(parts, cx, cy, z0, length, depth, eave_h=4.4, roof_h=3.0,
                   platform_h=0.9, roof_type="xieshan", tile_mat="YMY_GreyTile",
                   wall_mat="YMY_RedWall", rot_z=0.0, double_eave=False, bays=5,
                   front_terrace=None, stairs=True, xumi=False, true_xieshan=False,
                   verandah=None, two_story=False, baosha=None, col_r=None,
                   dashi_doukou=None, dashi_cai=None):
    """Append a multi-material Chinese hall with 0.5 mm contact joints (0-1 mm support, ZERO overlap).
    Y12 adds documented Qing typological options: xumi (须弥座), true_xieshan (真歇山山花),
    juanpeng (卷棚顶), verandah (双层额枋+散水), two_story (二层平坐楼阁), baosha (出抱厦),
    stairs ('single'/'front_back'/'triple'), and col_r by 《工程做法则例》 grade."""
    if col_r is None:
        col_r = col_r_from_zeli(eave_h)
    GAP = 0.0004
    BEAM_H = 0.40
    # Y19/Y20 Stage A: 清式上出与台明下出统一法则
    # 依据：清工部《工部工程做法则例》（雍正十二年），转引自梁思成《清式营造则例》（1934）、
    # 马炳坚《中国古建筑木作营造技术》、刘大可《中国古建筑瓦石营法》（二手转引，原书页码未核）：
    #   - 大式带斗栱（指定 dashi_doukou / dashi_cai）：上出 = (21 + 出踩) × 斗口（三踩+3、五踩+6、七踩+9）
    #   - 无斗栱大式/小式（默认）：上出 = 檐柱高 × 3/10
    #   - 台明下出统一为 上出 × 4/5，回水 = 上出 × 1/5
    if dashi_doukou is not None:
        cai = 6 if dashi_cai is None else dashi_cai
        shangchu = (21.0 + cai) * dashi_doukou
    else:
        cai = None
        shangchu = 0.30 * eave_h
    xiachu = 0.80 * shangchu
    roof_sx = 2.0 * (0.48 * length + shangchu)
    roof_sy = 2.0 * (0.48 * depth + shangchu)
    outer_sx = 2.0 * (0.48 * length + xiachu)
    outer_sy = 2.0 * (0.48 * depth + xiachu)
    plat_sx = outer_sx - 0.50 if xumi else outer_sx
    plat_sy = outer_sy - 0.50 if xumi else outer_sy
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")

    if xumi:
        h1 = platform_h * 0.34
        h2 = platform_h * 0.30
        h3 = max(0.12, platform_h - h1 - h2 - 2.0 * GAP)
        add_box(parts["YMY_Marble"], cx, cy, z0, outer_sx, outer_sy, h1, rot_z=rot_z)
        add_box(parts["YMY_Marble"], cx, cy, z0 + h1 + GAP, plat_sx - 0.36, plat_sy - 0.36, h2, rot_z=rot_z)
        add_box(parts["YMY_Marble"], cx, cy, z0 + h1 + h2 + 2.0 * GAP, plat_sx, plat_sy, h3, rot_z=rot_z)
        plat_outer_x = outer_sx * 0.5
        plat_outer_y = outer_sy * 0.5
        z_floor = z0 + h1 + h2 + h3 + 3.0 * GAP
    else:
        add_box(parts["YMY_Marble"], cx, cy, z0, outer_sx, outer_sy, platform_h, rot_z=rot_z)
        plat_outer_x = outer_sx * 0.5
        plat_outer_y = outer_sy * 0.5
        z_floor = z0 + platform_h + GAP

    # Optional baosha (出抱厦 projecting porch wings)
    front_baosha_ext = 0.0
    back_baosha_ext = 0.0
    if baosha:
        bw_fb = min(max(3.6, length * 0.42), 7.2)
        bd_fb = min(max(2.4, depth * 0.30), 3.4)
        b_ph = platform_h * 0.85
        b_ch = eave_h * 0.72
        b_rh = roof_h * 0.44
        sides_list = []
        if baosha in ("front", "front_back", "four"):
            sides_list.append((0.0, -(plat_outer_y + bd_fb * 0.5 + 0.04), bw_fb, bd_fb, 0.0))
            front_baosha_ext = bd_fb + 0.04
        if baosha in ("front_back", "four"):
            sides_list.append((0.0, +(plat_outer_y + bd_fb * 0.5 + 0.04), bw_fb, bd_fb, 0.0))
            back_baosha_ext = bd_fb + 0.04
        if baosha == "four":
            bw_lr = min(max(3.6, depth * 0.42), 7.2)
            bd_lr = min(max(2.4, length * 0.30), 3.4)
            sides_list.append((+(plat_outer_x + bd_lr * 0.5 + 0.04), 0.0, bw_lr, bd_lr, math.pi * 0.5))
            sides_list.append((-(plat_outer_x + bd_lr * 0.5 + 0.04), 0.0, bw_lr, bd_lr, math.pi * 0.5))
        for bx, by, bw, bd, brot in sides_list:
            bc = tf @ Vector((bx, by, 0.0))
            add_box(parts["YMY_Marble"], bc.x, bc.y, z0, bw, bd, b_ph, rot_z=rot_z + brot)
            add_box(parts[wall_mat], bc.x, bc.y, z0 + b_ph + GAP, max(1.2, bw - 0.8), max(1.2, bd - 0.8), b_ch, rot_z=rot_z + brot)
            zb = z0 + b_ph + b_ch + 2.0 * GAP
            add_box(parts["YMY_RedWood"], bc.x, bc.y, zb, bw - 0.1, bd - 0.1, 0.26, rot_z=rot_z + brot)
            add_pitched_roof(parts[tile_mat], bc.x, bc.y, zb + 0.26 + GAP, bw + 0.3, bd + 0.04, b_rh, roof_type="juanpeng", rot_z=rot_z + brot)

    # Optional side stone apron (散水) for verandah halls (strictly on sides without baosha)
    if verandah and baosha != "four":
        ap_w = 0.65
        ap_h = min(0.22, platform_h * 0.28)
        for sx_sign in (-1.0, 1.0):
            ac = tf @ Vector((sx_sign * (plat_outer_x + ap_w * 0.5 + GAP), 0.0, 0.0))
            add_box(parts["YMY_Marble"], ac.x, ac.y, z0, ap_w, plat_sy - 0.4, ap_h, rot_z=rot_z)

    # Front terrace & stairs
    stair_mode = "single" if stairs is True else (stairs if stairs else None)
    front_edge_y = plat_outer_y + front_baosha_ext
    if front_terrace:
        ft_w, ft_d = front_terrace
        fc = tf @ Vector((0.0, -(front_edge_y + ft_d * 0.5 + GAP), 0.0))
        add_box(parts["YMY_Marble"], fc.x, fc.y, z0, ft_w, ft_d, platform_h, rot_z=rot_z)
        st_y_base = front_edge_y + ft_d + GAP
        st_d = 2.2
        st_w_max = min(ft_w * 0.35, 5.5)
    else:
        st_y_base = front_edge_y
        st_d = 1.8
        st_w_max = min(length * 0.28, 4.0)

    if stair_mode == "single":
        sc = tf @ Vector((0.0, -(st_y_base + st_d * 0.5 + GAP), 0.0))
        add_box(parts["YMY_Marble"], sc.x, sc.y, z0, st_w_max, st_d, platform_h * (0.55 if front_terrace else 0.5), rot_z=rot_z)
    elif stair_mode == "front_back":
        sc = tf @ Vector((0.0, -(st_y_base + st_d * 0.5 + GAP), 0.0))
        add_box(parts["YMY_Marble"], sc.x, sc.y, z0, st_w_max, st_d, platform_h * 0.52, rot_z=rot_z)
        bc = tf @ Vector((0.0, +(plat_outer_y + back_baosha_ext + st_d * 0.5 + GAP), 0.0))
        add_box(parts["YMY_Marble"], bc.x, bc.y, z0, max(2.2, st_w_max * 0.85), st_d, platform_h * 0.50, rot_z=rot_z)
    elif stair_mode == "triple":
        cw = min(st_w_max * 0.72, 3.2)
        sw = min(st_w_max * 0.48, 2.0)
        off = min((front_terrace[0] if front_terrace else length) * 0.32, cw * 0.5 + sw * 0.5 + 1.4)
        for ox, w, hf in ((0.0, cw, 0.58), (-off, sw, 0.50), (off, sw, 0.50)):
            sc = tf @ Vector((ox, -(st_y_base + st_d * 0.5 + GAP), 0.0))
            add_box(parts["YMY_Marble"], sc.x, sc.y, z0, w, st_d, platform_h * hf, rot_z=rot_z)

    col_h = eave_h
    core_w = max(1.0, min(length - 1.2, length * 0.96 - 2.0 * col_r - 0.002))
    core_d = max(1.0, min(depth - 1.2, depth * 0.96 - 2.0 * col_r - 0.002))
    add_box(parts[wall_mat], cx, cy, z_floor, core_w, core_d, col_h, rot_z=rot_z)

    n_x = max(3, bays + 1)
    for ix in range(n_x):
        lx = -length * 0.48 + (length * 0.96) * ix / (n_x - 1)
        for ly in (-depth * 0.48, depth * 0.48):
            p = tf @ Vector((lx, ly, 0.0))
            add_cylinder(parts["YMY_RedWood"], p.x, p.y, z_floor, col_r, col_h, segs=8)

    z_beam = z_floor + col_h + GAP
    if verandah:
        # Two-tier architrave + bracket-set cornice (额枋 + 斗栱平枋)
        bh1 = BEAM_H * 0.55
        bh2 = BEAM_H - bh1 - GAP
        add_box(parts["YMY_RedWood"], cx, cy, z_beam, length + 0.35, depth + 0.35, bh1, rot_z=rot_z)
        add_box(parts["YMY_RedWood"], cx, cy, z_beam + bh1 + GAP, length + 0.90, depth + 0.90, bh2, rot_z=rot_z)
        z_roof = z_beam + bh1 + bh2 + 2.0 * GAP
    else:
        add_box(parts["YMY_RedWood"], cx, cy, z_beam, length + 0.4, depth + 0.4, BEAM_H, rot_z=rot_z)
        z_roof = z_beam + BEAM_H + GAP

    if two_story:
        # Authentic two-story pavilion/tower (二层楼阁: 下层腰檐 + 平坐枋 + 四面平坐栏杆 + 二层殿身 + 顶檐)
        skirt_h = roof_h * 0.36
        up_sx, up_sy = length * 0.82, depth * 0.76
        add_truncated_hip_skirt(parts[tile_mat], cx, cy, z_roof, roof_sx, roof_sy, up_sx + 0.7, up_sy + 0.7, skirt_h, rot_z=rot_z)
        z_ping = z_roof + skirt_h + GAP
        ping_h = 0.30
        add_box(parts["YMY_RedWood"], cx, cy, z_ping, up_sx + 0.55, up_sy + 0.55, ping_h, rot_z=rot_z)
        z_up = z_ping + ping_h + GAP
        up_h = eave_h * 0.58
        add_box(parts[wall_mat], cx, cy, z_up, max(1.4, up_sx - 1.3), max(1.4, up_sy - 1.3), up_h, rot_z=rot_z)
        # 4 non-overlapping balustrade rails (平坐栏杆) around upper gallery perimeter
        rl_t = 0.16
        rl_h = 0.82
        hx_r = (up_sx + 0.55) * 0.5 - rl_t * 0.5
        hy_r = (up_sy + 0.55) * 0.5 - rl_t * 0.5
        for sy_s in (-1.0, 1.0):
            rc = tf @ Vector((0.0, sy_s * hy_r, 0.0))
            add_box(parts["YMY_Marble"], rc.x, rc.y, z_up, up_sx + 0.55, rl_t, rl_h, rot_z=rot_z)
        side_len = max(0.4, (up_sy + 0.55) - 2.0 * rl_t - 0.02)
        for sx_s in (-1.0, 1.0):
            rc = tf @ Vector((sx_s * hx_r, 0.0, 0.0))
            add_box(parts["YMY_Marble"], rc.x, rc.y, z_up, rl_t, side_len, rl_h, rot_z=rot_z)
        z_up_beam = z_up + up_h + GAP
        add_box(parts["YMY_RedWood"], cx, cy, z_up_beam, up_sx + 0.15, up_sy + 0.15, 0.34, rot_z=rot_z)
        z_top_eave = z_up_beam + 0.34 + GAP
        up_shangchu = (21.0 + cai) * dashi_doukou if dashi_doukou is not None else 0.30 * up_h
        _add_single_roof(parts, cx, cy, z_top_eave, up_sx + 2.0 * up_shangchu, up_sy + 2.0 * up_shangchu, roof_h * 0.68, roof_type, tile_mat, rot_z, true_xieshan=true_xieshan)
    elif double_eave:
        skirt_h = roof_h * 0.42
        up_sx, up_sy = length * 0.78, depth * 0.72
        add_truncated_hip_skirt(parts[tile_mat], cx, cy, z_roof, roof_sx, roof_sy, up_sx + 0.2, up_sy + 0.2, skirt_h, rot_z=rot_z)
        z_up = z_roof + skirt_h + GAP
        up_h = eave_h * 0.36
        add_box(parts["YMY_RedWood"], cx, cy, z_up, up_sx, up_sy, up_h, rot_z=rot_z)
        z_top_eave = z_up + up_h + GAP
        up_shangchu = (21.0 + cai) * dashi_doukou if dashi_doukou is not None else 0.30 * up_h
        _add_single_roof(parts, cx, cy, z_top_eave, up_sx + 2.0 * up_shangchu, up_sy + 2.0 * up_shangchu, roof_h * 0.68, roof_type, tile_mat, rot_z, true_xieshan=true_xieshan)
    else:
        _add_single_roof(parts, cx, cy, z_roof, roof_sx, roof_sy, roof_h, roof_type, tile_mat, rot_z, true_xieshan=true_xieshan)


def build_chinese_hall(col, name, cx, cy, z0, length, depth, eave_h=4.6, roof_h=3.2,
                       platform_h=1.0, roof_type="xieshan", tile_mat="YMY_GreyTile",
                       wall_mat="YMY_RedWall", rot_z=0.0, front_terrace=None,
                       double_eave=False, bays=5, stairs=True, xumi=False,
                       true_xieshan=False, verandah=None, two_story=False,
                       baosha=None, col_r=None, dashi_doukou=None, dashi_cai=None):
    """Build a standalone multi-material Chinese hall object with 0.5 mm contact joints and zero overlaps."""
    p = new_parts()
    add_hall_parts(p, cx, cy, z0, length, depth, eave_h=eave_h, roof_h=roof_h,
                   platform_h=platform_h, roof_type=roof_type, tile_mat=tile_mat,
                   wall_mat=wall_mat, rot_z=rot_z, double_eave=double_eave, bays=bays,
                   front_terrace=front_terrace, stairs=stairs, xumi=xumi,
                   true_xieshan=true_xieshan, verandah=verandah, two_story=two_story,
                   baosha=baosha, col_r=col_r, dashi_doukou=dashi_doukou,
                   dashi_cai=dashi_cai)
    return merge_part_bmeshes(name, p, col)


def add_pavilion_parts(parts, cx, cy, z0, radius=4.5, eave_h=3.6, roof_h=2.8,
                       platform_h=0.7, sides=6, tile_mat="YMY_GreyTile",
                       double_eave=False, rot_z=0.0, xumi=False, railing=False):
    """Append a polygonal garden pavilion with 0.5 mm contact joints and zero overlaps.
    Pavilion columns strictly keep segs=6 (Y11 gate)."""
    GAP = 0.0004
    BEAM_H = 0.35
    # Y19 Stage A: 亭阁同步执行清式无斗栱法则：上出 = 檐柱高 × 3/10，下出 = 上出 × 4/5，回水 = 上出 × 1/5
    col_ring_r = radius * 0.85
    shangchu_r = 0.30 * eave_h
    eave_r = col_ring_r + shangchu_r
    xiachu_r = 0.80 * shangchu_r
    plat_outer_r = col_ring_r + xiachu_r
    if xumi:
        h1 = platform_h * 0.45
        h2 = max(0.15, platform_h - h1 - GAP)
        add_cylinder(parts["YMY_Marble"], cx, cy, z0, plat_outer_r, h1, segs=sides)
        add_cylinder(parts["YMY_Marble"], cx, cy, z0 + h1 + GAP, plat_outer_r - 0.35, h2, segs=sides)
        z_floor = z0 + h1 + h2 + 2.0 * GAP
    else:
        add_cylinder(parts["YMY_Marble"], cx, cy, z0, plat_outer_r, platform_h, segs=sides)
        z_floor = z0 + platform_h + GAP

    col_h = eave_h
    col_ring_r = radius * 0.85
    for k in range(sides):
        ang = rot_z + 2.0 * math.pi * k / sides
        add_cylinder(parts["YMY_RedWood"], cx + math.cos(ang) * radius * 0.85,
                     cy + math.sin(ang) * radius * 0.85, z_floor, 0.18, col_h, segs=6)
    if railing:
        # Non-overlapping polygonal balustrade rails between columns (skip 1 front bay for entry)
        for k in range(1, sides):
            a0 = rot_z + 2.0 * math.pi * k / sides
            a1 = rot_z + 2.0 * math.pi * ((k + 1) % sides) / sides
            p0x, p0y = cx + math.cos(a0) * col_ring_r, cy + math.sin(a0) * col_ring_r
            p1x, p1y = cx + math.cos(a1) * col_ring_r, cy + math.sin(a1) * col_ring_r
            chord = math.hypot(p1x - p0x, p1y - p0y)
            rlen = chord - 0.50
            if rlen > 0.4:
                rang = math.atan2(p1y - p0y, p1x - p0x)
                add_box(parts["YMY_Marble"], 0.5 * (p0x + p1x), 0.5 * (p0y + p1y), z_floor, rlen, 0.14, 0.72, rot_z=rang)

    z_beam = z_floor + col_h + GAP
    add_cylinder(parts["YMY_RedWood"], cx, cy, z_beam, radius * 0.95, BEAM_H, segs=sides)
    z_roof = z_beam + BEAM_H + GAP

    def add_cone_roof(bm, r_bot, r_top, z_b, h):
        tf = Matrix.Translation((cx, cy, z_b + h * 0.5)) @ Matrix.Rotation(rot_z, 4, "Z")
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r_bot, radius2=r_top, depth=h, matrix=tf)

    if double_eave:
        skirt_h = roof_h * 0.42
        add_cone_roof(parts[tile_mat], eave_r, radius * 0.72, z_roof, skirt_h)
        z_up = z_roof + skirt_h + GAP
        up_h = eave_h * 0.34
        add_cylinder(parts["YMY_RedWood"], cx, cy, z_up, radius * 0.68, up_h, segs=sides)
        z_top = z_up + up_h + GAP
        add_cone_roof(parts[tile_mat], radius * 0.92 + 0.8, 0.05, z_top, roof_h * 0.68)
        add_cylinder(parts["YMY_Gold"], cx, cy, z_top + roof_h * 0.68 + GAP, 0.35, 0.85, segs=8)
    else:
        add_cone_roof(parts[tile_mat], eave_r, 0.05, z_roof, roof_h)
        add_cylinder(parts["YMY_Gold"], cx, cy, z_roof + roof_h + GAP, 0.35, 0.85, segs=8)


def build_pavilion_obj(col, name, cx, cy, z0, radius=4.5, eave_h=3.6, roof_h=2.8,
                       platform_h=0.7, sides=6, tile_mat="YMY_GreyTile",
                       double_eave=False, rot_z=0.0, xumi=False, railing=False):
    p = new_parts()
    add_pavilion_parts(p, cx, cy, z0, radius=radius, eave_h=eave_h, roof_h=roof_h,
                       platform_h=platform_h, sides=sides, tile_mat=tile_mat,
                       double_eave=double_eave, rot_z=rot_z, xumi=xumi, railing=railing)
    return merge_part_bmeshes(name, p, col)


def add_corridor_parts(parts, p0, p1, z0, width=2.4, h=3.0, tile_mat="YMY_GreyTile",
                       platform_h=0.45, roof_type="yingshan", wall_back=False, bench=False):
    """Append a covered garden veranda corridor with 0.5 mm contact joints and zero overlaps."""
    GAP = 0.0004
    BEAM_H = 0.30
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.0:
        return
    ang = math.atan2(dy, dx)
    mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    plat_w = width + (0.95 if wall_back else 0.5)
    add_box(parts["YMY_Marble"], mx, my, z0, L, plat_w, platform_h, rot_z=ang)
    z_floor = z0 + platform_h + GAP
    col_h = h
    n_bays = max(2, int(L / 3.5))
    ux, uy = -math.sin(ang), math.cos(ang)
    nx, ny = ux * (width * 0.42), uy * (width * 0.42)
    for k in range(n_bays + 1):
        t = 0.03 + 0.94 * (k / n_bays)
        px, py = p0[0] + dx * t, p0[1] + dy * t
        add_cylinder(parts["YMY_RedWood"], px + nx, py + ny, z_floor, 0.14, col_h, segs=6)
        add_cylinder(parts["YMY_RedWood"], px - nx, py - ny, z_floor, 0.14, col_h, segs=6)
    if wall_back:
        # Half-walled corridor (半壁游廊): rear wall cleanly outside +ny colonnade
        wo = width * 0.42 + 0.27
        add_box(parts["YMY_GreyWall"], mx + ux * wo, my + uy * wo, z_floor, L - 0.1, 0.18, h * 0.78, rot_z=ang)
    if bench:
        # Garden bench railing (美人靠/坐凳) cleanly inside -ny colonnade
        bo = -(width * 0.42 - 0.34)
        add_box(parts["YMY_RedWood"], mx + ux * bo, my + uy * bo, z_floor, max(0.8, L - 0.8), 0.30, 0.48, rot_z=ang)
    z_beam = z_floor + col_h + GAP
    add_box(parts["YMY_RedWood"], mx, my, z_beam, L, width + 0.1, BEAM_H, rot_z=ang)
    add_pitched_roof(parts[tile_mat], mx, my, z_beam + BEAM_H + GAP, L + 0.4, width + 1.0, 0.95, roof_type=roof_type, rot_z=ang)


def build_corridor_obj(col, name, p0, p1, z0, width=2.4, h=3.0, tile_mat="YMY_GreyTile",
                       platform_h=0.45, roof_type="yingshan", wall_back=False, bench=False):
    p = new_parts()
    add_corridor_parts(p, p0, p1, z0, width=width, h=h, tile_mat=tile_mat, platform_h=platform_h,
                       roof_type=roof_type, wall_back=wall_back, bench=bench)
    return merge_part_bmeshes(name, p, col)


def add_wall_loop_parts(parts, pts, z0, wall_h=3.0, thick=0.6, wall_mat="YMY_RedWall",
                        cap_mat="YMY_GreyTile", closed=True, gaps=None):
    """Append a polygonal wall with exact corner clearance (0.5 mm) and 0.5 mm cap contact."""
    GAP = 0.0004
    n = len(pts)
    m = n if closed else n - 1
    gaps = gaps or {}
    setback = thick * 0.5 + GAP
    cap_sb = 0.12 + GAP
    for i in range(m):
        p0, p1 = pts[i], pts[(i + 1) % n]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 2.0 * setback + 0.2:
            continue
        ux, uy = dx / L, dy / L
        a = (p0[0] + ux * setback, p0[1] + uy * setback)
        b = (p1[0] - ux * setback, p1[1] - uy * setback)
        g = gaps.get(i, 0.0)
        if g > 0.5 and g < L - 2.0 * setback - 1.0:
            mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            q0 = (mx - ux * g * 0.5, my - uy * g * 0.5)
            q1 = (mx + ux * g * 0.5, my + uy * g * 0.5)
            for s0, s1 in ((a, q0), (q1, b)):
                add_wall_strip(parts[wall_mat], s0, s1, z0, wall_h, thick)
                sl = math.hypot(s1[0] - s0[0], s1[1] - s0[1])
                if sl > 2.0 * cap_sb + 0.2:
                    c0 = (s0[0] + ux * cap_sb, s0[1] + uy * cap_sb)
                    c1 = (s1[0] - ux * cap_sb, s1[1] - uy * cap_sb)
                    add_wall_strip(parts[cap_mat], c0, c1, z0 + wall_h + GAP, 0.22, thick + 0.24)
        else:
            add_wall_strip(parts[wall_mat], a, b, z0, wall_h, thick)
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
    """Append a 4-pillar ceremonial archway (牌坊) where EVERY part rests on its support within 0.5 mm and ZERO overlaps:
    lower pillars -> continuous lintel beam -> upper pillars -> stepped main & side roofs."""
    GAP = 0.0004
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")
    xs = [-width * 0.48, -width * 0.16, width * 0.16, width * 0.48]
    r_pil = 0.24
    h_low = h * 0.62
    beam_h = 0.42
    # 1. Lower pillar shafts seated at z0
    for lx in xs:
        p = tf @ Vector((lx, 0.0, 0.0))
        add_cylinder(parts["YMY_RedWood"], p.x, p.y, z0, r_pil, h_low, segs=8)
    # 2. Continuous lintel beam resting directly on all 4 lower pillar tops
    z_beam = z0 + h_low + GAP
    add_box(parts["YMY_RedWood"], cx, cy, z_beam, width * 0.96 + 2.0 * r_pil, 0.44, beam_h, rot_z=rot_z)
    # 3. Upper pillar shafts resting directly on top of lintel beam (inner taller for 主楼, outer for 次楼)
    z_up = z_beam + beam_h + GAP
    h_up_inner = max(0.5, (z0 + h) - z_up)
    h_up_outer = max(0.4, (z0 + h * 0.85) - z_up)
    for idx, lx in enumerate(xs):
        p = tf @ Vector((lx, 0.0, 0.0))
        uh = h_up_inner if idx in (1, 2) else h_up_outer
        add_cylinder(parts["YMY_RedWood"], p.x, p.y, z_up, r_pil, uh, segs=8)
    # 4. Main center roof resting directly on inner pillars
    z_main_roof = z_up + h_up_inner + GAP
    add_pitched_roof(parts[tile_mat], cx, cy, z_main_roof, width * 0.36, 1.8, 1.4, roof_type="xieshan", rot_z=rot_z)
    # 5. Side roofs (次楼檐顶) resting directly on outer pillars and clearing inner pillars cleanly
    z_side_roof = z_up + h_up_outer + GAP
    s_in = width * 0.16 + r_pil + 0.06
    s_out = width * 0.48 + r_pil + 0.35
    s_mid = 0.5 * (s_in + s_out)
    s_w = s_out - s_in
    for sgn in (-1.0, 1.0):
        p = tf @ Vector((sgn * s_mid, 0.0, 0.0))
        add_pitched_roof(parts[tile_mat], p.x, p.y, z_side_roof, s_w, 1.5, 1.0, roof_type="xieshan", rot_z=rot_z)


def build_paifang_obj(col, name, cx, cy, z0, width=10.0, h=6.5, rot_z=0.0, tile_mat="YMY_YellowTile"):
    p = new_parts()
    add_paifang_parts(p, cx, cy, z0, width=width, h=h, rot_z=rot_z, tile_mat=tile_mat)
    return merge_part_bmeshes(name, p, col)


def _add_curved_arch_strip(bm, p0, p1, half_w, z_bot_fn, z_top_fn, segs=12, y_offset=0.0):
    """Build ONE connected manifold arched prism from p0 to p1 along the bridge centerline."""
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    rings = []
    for k in range(segs + 1):
        t = k / float(segs)
        bx = p0[0] + dx * t + nx * y_offset
        by = p0[1] + dy * t + ny * y_offset
        zb = z_bot_fn(t)
        zt = z_top_fn(t)
        v0 = bm.verts.new((bx - nx * half_w, by - ny * half_w, zb))
        v1 = bm.verts.new((bx + nx * half_w, by + ny * half_w, zb))
        v2 = bm.verts.new((bx + nx * half_w, by + ny * half_w, zt))
        v3 = bm.verts.new((bx - nx * half_w, by - ny * half_w, zt))
        rings.append((v0, v1, v2, v3))
    # End caps
    bm.faces.new((rings[0][0], rings[0][3], rings[0][2], rings[0][1]))
    bm.faces.new((rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]))
    for k in range(segs):
        r0, r1 = rings[k], rings[k + 1]
        bm.faces.new((r0[0], r0[1], r1[1], r1[0]))  # bottom
        bm.faces.new((r0[1], r0[2], r1[2], r1[1]))  # right
        bm.faces.new((r0[2], r0[3], r1[3], r1[2]))  # top
        bm.faces.new((r0[3], r0[0], r1[0], r1[3]))  # left


def build_arch_bridge(col, name, p0, p1, width=4.5, arch_h=1.8, z0=LAND_Z):
    """Build a continuous stone arched garden bridge with 0.5 mm pier-to-deck contact, ZERO voids, ZERO overlaps."""
    GAP = 0.0004
    parts = {"YMY_Marble": bmesh.new()}
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1.0:
        return None
    ang = math.atan2(dy, dx)
    ux, uy = dx / length, dy / length
    segs = 12

    def z_arch(t):
        return z0 + arch_h * (1.0 - (2.0 * t - 1.0) ** 2)

    # 1. Single continuous arched deck mesh (rests on both water piers & meets abutments)
    _add_curved_arch_strip(
        parts["YMY_Marble"], p0, p1, width * 0.5,
        lambda t: z_arch(t) - 0.35,
        lambda t: z_arch(t) + 0.10,
        segs=segs, y_offset=0.0,
    )
    # 2. Two continuous arched parapets seated 0.5 mm directly above the deck top
    for side in (-1.0, 1.0):
        _add_curved_arch_strip(
            parts["YMY_Marble"], p0, p1, 0.14,
            lambda t: z_arch(t) + 0.10 + GAP,
            lambda t: z_arch(t) + 0.92 + GAP,
            segs=segs, y_offset=side * (width * 0.44),
        )
    # 3. Land-side abutment blocks with stone foundation footings down to LAKEBED_Z (seated flush outside deck ends)
    abut_d = 1.6
    for sgn, pt in ((-1.0, p0), (1.0, p1)):
        ax = pt[0] + sgn * ux * (abut_d * 0.5 + GAP)
        ay = pt[1] + sgn * uy * (abut_d * 0.5 + GAP)
        add_box(parts["YMY_Marble"], ax, ay, LAKEBED_Z, abut_d, width + 0.4, (z0 + 0.55) - LAKEBED_Z, rot_z=ang)
    def z_chord(t):
        t = max(0.0, min(1.0, t))
        u = t * segs
        k = min(segs - 1, int(math.floor(u)))
        f = u - k
        return z_arch(k / float(segs)) * (1.0 - f) + z_arch((k + 1) / float(segs)) * f

    # 4. Water-span piers from LAKEBED_Z directly up to exact chord intrados - GAP (0.5 mm contact, ZERO overlap!)
    pier_len = 0.8
    half_dt = (pier_len * 0.5) / length
    for t_pier in (0.28, 0.72):
        px = p0[0] + dx * t_pier
        py = p0[1] + dy * t_pier
        samples = [t_pier - half_dt, t_pier, t_pier + half_dt]
        for k in range(1, segs):
            tk = k / float(segs)
            if t_pier - half_dt < tk < t_pier + half_dt:
                samples.append(tk)
        z_bot_deck = min(z_chord(ts) for ts in samples) - 0.35
        pier_h = max(0.15, (z_bot_deck - GAP) - LAKEBED_Z)
        add_box(parts["YMY_Marble"], px, py, LAKEBED_Z, pier_len, width - 0.2, pier_h, rot_z=ang)
    return merge_part_bmeshes(name, parts, col)




def add_terrace_balustrade_parts(parts, cx, cy, z0, length, depth, eave_h, platform_h,
                                 ft_w, ft_d, rot_z=0.0, baosha=None,
                                 rail_h=0.88, rail_t=0.30, south_segments=True,
                                 side_pedestals=None, dashi_doukou=None, dashi_cai=None):
    """Add Qing marble terrace balustrades (汉白玉月台石栏板) & optional bronze-vessel/lion pedestals
    seated exactly GAP=0.4mm above the hall's front_terrace top (zero overlap, zero micro-parts)."""
    GAP = 0.0004
    if dashi_doukou is not None:
        cai = 6 if dashi_cai is None else dashi_cai
        shangchu = (21.0 + cai) * dashi_doukou
    else:
        shangchu = 0.30 * eave_h
    xiachu = 0.80 * shangchu
    plat_outer_y = 0.48 * depth + xiachu
    front_baosha_ext = (min(max(2.4, depth * 0.30), 3.4) + 0.04) if baosha in ("front", "front_back", "four") else 0.0
    front_edge_y = plat_outer_y + front_baosha_ext
    ft_cy = -(front_edge_y + ft_d * 0.5 + GAP)
    z_top = z0 + platform_h + GAP
    tf = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, "Z")

    # East & West marble balustrade panels along terrace flanks
    ew_len = max(0.8, ft_d - 2.0 * rail_t - 0.16)
    for sx_s in (-1.0, 1.0):
        p = tf @ Vector((sx_s * (ft_w * 0.5 - rail_t * 0.5 - 0.06), ft_cy, 0.0))
        add_box(parts["YMY_Marble"], p.x, p.y, z_top, rail_t, ew_len, rail_h, rot_z=rot_z)

    # South marble balustrade panels leaving clear opening for central/triple stairs
    if south_segments:
        st_w_max = min(ft_w * 0.35, 5.5)
        cw = min(st_w_max * 0.72, 3.2)
        sw = min(st_w_max * 0.48, 2.0)
        off = min(ft_w * 0.32, cw * 0.5 + sw * 0.5 + 1.4)
        outer_stair_edge = off + sw * 0.5 + 0.25
        seg_len = (ft_w * 0.5 - rail_t - 0.12) - outer_stair_edge
        sy = ft_cy - ft_d * 0.5 + rail_t * 0.5 + 0.06
        if seg_len >= 0.70:
            for sx_s in (-1.0, 1.0):
                px = sx_s * (outer_stair_edge + seg_len * 0.5)
                p = tf @ Vector((px, sy, 0.0))
                add_box(parts["YMY_Marble"], p.x, p.y, z_top, seg_len, rail_t, rail_h, rot_z=rot_z)
        elif ft_w * 0.5 - st_w_max * 0.5 - 0.65 >= 0.75:
            s_len = (ft_w * 0.5 - rail_t - 0.12) - (st_w_max * 0.5 + 0.25)
            for sx_s in (-1.0, 1.0):
                px = sx_s * (st_w_max * 0.5 + 0.25 + s_len * 0.5)
                p = tf @ Vector((px, sy, 0.0))
                add_box(parts["YMY_Marble"], p.x, p.y, z_top, s_len, rail_t, rail_h, rot_z=rot_z)

    # Optional flanking bronze crane/censer/lion marble xumi pedestals on the terrace
    if side_pedestals:
        pw, pd, ph, x_off = side_pedestals
        for sx_s in (-1.0, 1.0):
            p = tf @ Vector((sx_s * x_off, ft_cy, 0.0))
            add_box(parts["YMY_Marble"], p.x, p.y, z_top, pw, pd, ph * 0.45, rot_z=rot_z)
            add_box(parts["YMY_Bronze"], p.x, p.y, z_top + ph * 0.45 + GAP, pw * 0.68, pd * 0.68, ph * 0.55, rot_z=rot_z)

def save_module(filepath):
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(filepath), compress=True)
    return filepath.stat().st_size
