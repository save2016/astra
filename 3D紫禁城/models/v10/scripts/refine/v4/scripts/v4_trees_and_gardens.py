
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

def _make_mat(name, color, rough=0.86, metal=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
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
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.15
    return m

def _add_tapered_cyl(bm, p0, p1, r0, r1, segs, mat_idx):
    d = p1 - p0
    L = d.length
    if L < 1e-4:
        return
    mid = (p0 + p1) * 0.5
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=L)
    quat = Vector((0, 0, 1)).rotation_difference(d.normalized())
    mat = Matrix.Translation(mid) @ quat.to_matrix().to_4x4()
    for v in res["verts"]:
        v.co = mat @ v.co
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.material_index = mat_idx
        f.smooth = True

def _add_ico_puff(bm, center, sx, sy, sz, mat_idx, sub=1, rot_z=0.0, rough=0.14, rng=None):
    res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    m = Matrix.Translation(center) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1.0))
    for v in res["verts"]:
        n = 1.0 + (rng.uniform(-rough, rough) if (rng and rough > 0) else 0.0)
        v.co = m @ (v.co * n)
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.material_index = mat_idx
        f.smooth = False  # crisp faceted schematic look!

def _add_cone_tier(bm, center, r_bot, r_top, h, segs, mat_idx, rough=0.12, rng=None):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=h)
    for v in res["verts"]:
        n = 1.0 + (rng.uniform(-rough, rough) if (rng and rough > 0) else 0.0)
        v.co = Vector((center[0] + v.co.x * n, center[1] + v.co.y * n, center[2] + v.co.z))
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.material_index = mat_idx
        f.smooth = False

def _build_mesh_from_bm(name, bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me

def create_vegetation_library():
    """Create shared multi-material schematic tree, shrub, and flower meshes."""
    mats = {
        "bark":       _make_mat("V4_Bark", (0.24, 0.18, 0.13), 0.94),
        "pine":       _make_mat("V4_PineDark", (0.08, 0.18, 0.09), 0.88),
        "cypress":    _make_mat("V4_CypressMid", (0.12, 0.23, 0.11), 0.88),
        "broad_a":    _make_mat("V4_BroadleafGreen", (0.17, 0.30, 0.11), 0.86),
        "broad_b":    _make_mat("V4_BroadleafOlive", (0.23, 0.32, 0.13), 0.86),
        "willow":     _make_mat("V4_WillowGreen", (0.21, 0.36, 0.13), 0.85),
        "shrub":      _make_mat("V4_ShrubGreen", (0.14, 0.26, 0.10), 0.88),
        "blossom":    _make_mat("V4_BlossomPink", (0.78, 0.42, 0.50), 0.80),
        "crimson":    _make_mat("V4_FlowerCrimson", (0.68, 0.18, 0.26), 0.80),
        "gold":       _make_mat("V4_FlowerGold", (0.86, 0.64, 0.16), 0.80),
        "lilac":      _make_mat("V4_FlowerLilac", (0.54, 0.42, 0.70), 0.82),
        "cream":      _make_mat("V4_FlowerCream", (0.88, 0.85, 0.76), 0.82),
        "soil":       _make_mat("V4_SoilBed", (0.34, 0.29, 0.23), 0.94),
    }
    lib = {}

    # 1. Ancient Chinese Pine (古松): curved trunk + spreading limbs + tiered flat-umbrella pine pads
    rng = random.Random(101)
    bm = bmesh.new()
    _add_tapered_cyl(bm, Vector((0, 0, -0.3)), Vector((0.25, 0.15, 3.6)), 0.42, 0.28, 7, 0)
    _add_tapered_cyl(bm, Vector((0.25, 0.15, 3.4)), Vector((-0.15, -0.1, 7.0)), 0.28, 0.16, 6, 0)
    branches = [
        (Vector((0.2, 0.1, 4.4)),  Vector((2.1, 0.9, 5.5)),   (2.3, 1.8, 0.75)),
        (Vector((0.1, 0.05, 5.2)), Vector((-2.0, 1.1, 6.2)),  (2.2, 1.7, 0.72)),
        (Vector((0.0, 0.0, 5.8)),  Vector((0.6, -2.1, 6.9)),  (2.1, 1.7, 0.70)),
        (Vector((-0.1, -0.1, 6.5)),Vector((-1.4, -1.4, 7.7)), (1.9, 1.6, 0.68)),
        (Vector((-0.1, -0.1, 6.9)),Vector((1.3, 1.2, 8.3)),   (1.8, 1.5, 0.65)),
    ]
    for p0, p1, pad in branches:
        _add_tapered_cyl(bm, p0, p1, 0.15, 0.07, 5, 0)
        _add_ico_puff(bm, p1 + Vector((0, 0, 0.35)), pad[0], pad[1], pad[2], 1, sub=1, rough=0.14, rng=rng)
    # Crown top umbrella
    _add_ico_puff(bm, Vector((-0.1, 0.0, 9.4)), 2.5, 2.2, 0.85, 1, sub=1, rough=0.12, rng=rng)
    _add_ico_puff(bm, Vector((0.4, -0.3, 8.8)), 1.9, 1.7, 0.70, 2, sub=1, rough=0.12, rng=rng)
    lib["pine"] = _build_mesh_from_bm("V4_Tree_AncientPine", bm, [mats["bark"], mats["pine"], mats["cypress"]])

    # 2. Tall Layered Cypress (古柏): straight trunk + 6 notched conical tiers
    rng = random.Random(102)
    bm = bmesh.new()
    _add_tapered_cyl(bm, Vector((0, 0, -0.3)), Vector((0, 0, 4.2)), 0.36, 0.18, 7, 0)
    tiers = [
        (3.4, 2.3, 1.1, 2.0),
        (4.8, 2.05, 0.95, 1.9),
        (6.1, 1.8, 0.82, 1.8),
        (7.3, 1.5, 0.65, 1.7),
        (8.4, 1.15, 0.42, 1.6),
        (9.5, 0.78, 0.06, 1.6),
    ]
    for i, (cz, rb, rt, hh) in enumerate(tiers):
        ox = rng.uniform(-0.12, 0.12); oy = rng.uniform(-0.12, 0.12)
        _add_cone_tier(bm, (ox, oy, cz), rb, rt, hh, 8, 1 if i % 2 == 0 else 2, rough=0.14, rng=rng)
    lib["cypress"] = _build_mesh_from_bm("V4_Tree_TallCypress", bm, [mats["bark"], mats["cypress"], mats["pine"]])

    # 3. Broadleaf Tree A (乔木): forked trunk + 9 clustered foliage puffs
    rng = random.Random(103)
    bm = bmesh.new()
    _add_tapered_cyl(bm, Vector((0, 0, -0.3)), Vector((0, 0, 3.8)), 0.38, 0.24, 7, 0)
    forks = [
        (Vector((0, 0, 3.5)), Vector((1.5, 0.8, 6.2))),
        (Vector((0, 0, 3.5)), Vector((-1.4, 1.0, 6.4))),
        (Vector((0, 0, 3.6)), Vector((0.1, -1.5, 6.0))),
    ]
    for p0, p1 in forks:
        _add_tapered_cyl(bm, p0, p1, 0.18, 0.09, 5, 0)
    puffs = [
        ((0.0, 0.0, 8.6), 2.3, 2.2, 1.8, 1),
        ((1.8, 0.9, 6.8), 1.9, 1.8, 1.5, 1),
        ((-1.7, 1.1, 7.1), 2.0, 1.8, 1.6, 2),
        ((0.3, -1.8, 6.6), 1.9, 1.8, 1.5, 1),
        ((-1.5, -1.3, 6.2), 1.7, 1.6, 1.4, 2),
        ((1.6, -1.1, 6.0), 1.6, 1.6, 1.3, 1),
        ((0.8, 1.8, 6.5), 1.7, 1.6, 1.4, 2),
        ((-0.5, 0.3, 9.6), 1.6, 1.5, 1.2, 1),
    ]
    for pos, sx, sy, sz, mi in puffs:
        _add_ico_puff(bm, Vector(pos), sx, sy, sz, mi, sub=1, rough=0.14, rng=rng)
    lib["broad_a"] = _build_mesh_from_bm("V4_Tree_BroadleafA", bm, [mats["bark"], mats["broad_a"], mats["broad_b"]])

    # 4. Spreading Scholar Tree B (国槐): wide asymmetrical crown
    rng = random.Random(104)
    bm = bmesh.new()
    _add_tapered_cyl(bm, Vector((0, 0, -0.3)), Vector((0.1, 0, 3.3)), 0.42, 0.26, 7, 0)
    for a in (0.4, 2.4, 4.5):
        _add_tapered_cyl(bm, Vector((0.1, 0, 3.1)), Vector((2.2*math.cos(a), 2.2*math.sin(a), 5.6)), 0.19, 0.09, 5, 0)
    for k in range(9):
        a = 2 * math.pi * k / 9.0 + rng.uniform(-0.2, 0.2)
        rad = rng.uniform(1.4, 2.7) if k < 7 else rng.uniform(0.0, 0.9)
        cz = rng.uniform(5.6, 7.2) if k < 7 else rng.uniform(7.8, 8.8)
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*math.sin(a), cz)),
                      rng.uniform(1.7, 2.3), rng.uniform(1.6, 2.2), rng.uniform(1.2, 1.6),
                      1 if k % 2 == 0 else 2, sub=1, rough=0.15, rng=rng)
    lib["broad_b"] = _build_mesh_from_bm("V4_Tree_BroadleafB", bm, [mats["bark"], mats["broad_b"], mats["broad_a"]])

    # 5. Weeping Willow (垂柳): leaning trunk + dome crown + drooping vertical fronds
    rng = random.Random(105)
    bm = bmesh.new()
    _add_tapered_cyl(bm, Vector((0, 0, -0.3)), Vector((0.55, 0.2, 4.4)), 0.36, 0.20, 7, 0)
    _add_ico_puff(bm, Vector((0.6, 0.2, 7.8)), 2.8, 2.7, 1.9, 1, sub=1, rough=0.12, rng=rng)
    _add_ico_puff(bm, Vector((0.4, 0.3, 8.9)), 2.1, 2.0, 1.3, 1, sub=1, rough=0.12, rng=rng)
    # 12 cascading weeping willow curtains hanging down around the perimeter
    for k in range(12):
        a = 2 * math.pi * k / 12.0 + rng.uniform(-0.12, 0.12)
        rad = rng.uniform(1.8, 2.8)
        px = 0.6 + rad * math.cos(a)
        py = 0.2 + rad * math.sin(a)
        top_z = rng.uniform(6.6, 7.5)
        bot_z = rng.uniform(1.8, 3.2)
        _add_tapered_cyl(bm, Vector((px, py, bot_z)), Vector((px * 0.85, py * 0.85, top_z)), 0.32, 0.62, 5, 1)
    lib["willow"] = _build_mesh_from_bm("V4_Tree_Willow", bm, [mats["bark"], mats["willow"]])

    # 6. Ornamental Blossom Tree (桃李/海棠花树): delicate branching + soft pink & cream blooms
    rng = random.Random(106)
    bm = bmesh.new()
    _add_tapered_cyl(bm, Vector((0, 0, -0.3)), Vector((0.1, 0, 2.8)), 0.26, 0.16, 6, 0)
    for a in (0.2, 2.3, 4.4):
        _add_tapered_cyl(bm, Vector((0.1, 0, 2.6)), Vector((1.5*math.cos(a), 1.5*math.sin(a), 4.6)), 0.12, 0.06, 5, 0)
    for k in range(7):
        a = 2 * math.pi * k / 6.0 if k < 6 else 0.0
        rad = rng.uniform(1.1, 1.9) if k < 6 else 0.2
        cz = rng.uniform(4.8, 5.9) if k < 6 else 6.6
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*math.sin(a), cz)),
                      rng.uniform(1.2, 1.6), rng.uniform(1.2, 1.5), rng.uniform(1.0, 1.3),
                      1 if k != 3 else 2, sub=1, rough=0.14, rng=rng)
    lib["blossom"] = _build_mesh_from_bm("V4_Tree_Blossom", bm, [mats["bark"], mats["blossom"], mats["cream"]])

    # 7. Young Sapling / Small Tree (低矮小树): 6.5m tall for vertical contrast
    rng = random.Random(107)
    bm = bmesh.new()
    _add_tapered_cyl(bm, Vector((0, 0, -0.3)), Vector((0, 0, 2.8)), 0.22, 0.12, 6, 0)
    for pos, r in [((0, 0, 5.2), 1.4), ((0.9, 0.5, 4.2), 1.1), ((-0.8, 0.6, 4.4), 1.1), ((0.1, -0.9, 4.1), 1.0)]:
        _add_ico_puff(bm, Vector(pos), r, r * 0.95, r * 0.9, 1, sub=1, rough=0.15, rng=rng)
    lib["sapling"] = _build_mesh_from_bm("V4_Tree_Sapling", bm, [mats["bark"], mats["broad_a"]])

    # 8. Shrub Cluster A (灌木丛 A)
    rng = random.Random(108)
    bm = bmesh.new()
    for pos, sx, sy, sz, mi in [
        ((0.0, 0.0, 0.9), 1.5, 1.4, 1.1, 0),
        ((1.3, 0.5, 0.7), 1.2, 1.1, 0.85, 1),
        ((-1.1, 0.7, 0.75), 1.3, 1.2, 0.9, 0),
        ((0.2, -1.1, 0.65), 1.1, 1.1, 0.8, 1),
    ]:
        _add_ico_puff(bm, Vector(pos), sx, sy, sz, mi, sub=1, rough=0.16, rng=rng)
    lib["shrub_a"] = _build_mesh_from_bm("V4_Shrub_A", bm, [mats["shrub"], mats["broad_b"]])

    # 9. Shrub Cluster B (低矮地被灌木丛 B)
    rng = random.Random(109)
    bm = bmesh.new()
    for k in range(5):
        a = 2 * math.pi * k / 5.0
        r = 1.4 if k > 0 else 0.0
        _add_ico_puff(bm, Vector((r*math.cos(a), r*math.sin(a), 0.55)), 1.3, 1.2, 0.68, k % 2, sub=1, rough=0.16, rng=rng)
    lib["shrub_b"] = _build_mesh_from_bm("V4_Shrub_B", bm, [mats["broad_b"], mats["shrub"]])

    # 10. Peony Flower Bed (牡丹花坛): dark-stone/soil oval bed + foliage + pink/crimson/cream blooms
    rng = random.Random(110)
    bm = bmesh.new()
    # Low soil bed mound
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=3.0, radius2=2.8, depth=0.35)
    for v in res["verts"]:
        v.co = Vector((v.co.x, v.co.y * 0.68, v.co.z + 0.15))
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.material_index = 0
    # Green foliage mounds
    for k in range(9):
        a = 2 * math.pi * k / 9.0
        rad = rng.uniform(0.4, 2.1)
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*0.65*math.sin(a), 0.45)), 0.85, 0.75, 0.42, 1, sub=1, rough=0.12, rng=rng)
    # 18 peony blooms (pink, crimson, cream)
    for k in range(18):
        a = rng.uniform(0, 2 * math.pi)
        rad = 2.3 * math.sqrt(rng.random())
        mi = rng.choices([2, 3, 4], weights=[5, 3, 2])[0]
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*0.65*math.sin(a), rng.uniform(0.68, 0.96))),
                      rng.uniform(0.32, 0.48), rng.uniform(0.32, 0.48), rng.uniform(0.24, 0.36), mi, sub=1, rough=0.1, rng=rng)
    lib["flower_peony"] = _build_mesh_from_bm("V4_FlowerBed_Peony", bm, [mats["soil"], mats["shrub"], mats["blossom"], mats["crimson"], mats["cream"]])

    # 11. Imperial Gold Flower Bed (金菊/迎春花坛)
    rng = random.Random(111)
    bm = bmesh.new()
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=2.9, radius2=2.7, depth=0.35)
    for v in res["verts"]:
        v.co = Vector((v.co.x, v.co.y * 0.65, v.co.z + 0.15))
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.material_index = 0
    for k in range(8):
        a = 2 * math.pi * k / 8.0
        rad = rng.uniform(0.3, 2.0)
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*0.62*math.sin(a), 0.45)), 0.85, 0.75, 0.40, 1, sub=1, rough=0.12, rng=rng)
    for k in range(18):
        a = rng.uniform(0, 2 * math.pi)
        rad = 2.2 * math.sqrt(rng.random())
        mi = rng.choices([2, 3, 4], weights=[6, 2, 2])[0]
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*0.62*math.sin(a), rng.uniform(0.66, 0.94))),
                      rng.uniform(0.32, 0.48), rng.uniform(0.32, 0.48), rng.uniform(0.24, 0.36), mi, sub=1, rough=0.1, rng=rng)
    lib["flower_gold"] = _build_mesh_from_bm("V4_FlowerBed_Gold", bm, [mats["soil"], mats["shrub"], mats["gold"], mats["cream"], mats["blossom"]])

    # 12. Natural Lilac / Mixed Flower Cluster (自然花丛)
    rng = random.Random(112)
    bm = bmesh.new()
    for k in range(6):
        a = 2 * math.pi * k / 6.0
        rad = rng.uniform(0.3, 1.5)
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*math.sin(a), 0.38)), 0.95, 0.85, 0.42, 0, sub=1, rough=0.14, rng=rng)
    for k in range(16):
        a = rng.uniform(0, 2 * math.pi)
        rad = 2.1 * math.sqrt(rng.random())
        mi = rng.choices([1, 2, 3, 4], weights=[4, 3, 2, 2])[0]
        _add_ico_puff(bm, Vector((rad*math.cos(a), rad*math.sin(a), rng.uniform(0.58, 0.88))),
                      rng.uniform(0.30, 0.46), rng.uniform(0.30, 0.46), rng.uniform(0.22, 0.34), mi, sub=1, rough=0.1, rng=rng)
    lib["flower_cluster"] = _build_mesh_from_bm("V4_FlowerCluster_Mixed", bm, [mats["shrub"], mats["lilac"], mats["blossom"], mats["gold"], mats["cream"]])

    return lib

def _point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

def _extract_bark_positions(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    visited = set()
    trunks = []
    for v in bm.verts:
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
        trunks.append((0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), min(zs), max(zs) - min(zs)))
    bm.free()
    return trunks

def _extract_willow_centers(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    visited = set()
    pts_out = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]; visited.add(v.index); pts = []
        while stack:
            cur = stack.pop(); pts.append(cur.co.copy())
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o.index not in visited:
                    visited.add(o.index); stack.append(o)
        xs = [p.x for p in pts]; ys = [p.y for p in pts]
        pts_out.append((0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))))
    bm.free()
    return pts_out

def _build_terrain_bvh(terrain_objs):
    bm = bmesh.new()
    for o in terrain_objs:
        me = o.data
        mw = o.matrix_world
        vmap = [bm.verts.new(mw @ v.co) for v in me.vertices]
        for p in me.polygons:
            try:
                bm.faces.new([vmap[i] for i in p.vertices])
            except ValueError:
                pass
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh

def _terrain_z(bvh, x, y, default_z=0.0):
    hit = bvh.ray_cast(Vector((x, y, 500.0)), Vector((0.0, 0.0, -1.0)), 600.0)
    if hit[0] is not None:
        return hit[0].z
    return default_z

def _place_instance(col, name, mesh, x, y, z, sx, sy, sz, rot_z, tilt_x=0.0, tilt_y=0.0):
    ob = bpy.data.objects.new(name, mesh)
    ob.location = (x, y, z)
    ob.rotation_euler = (tilt_x, tilt_y, rot_z)
    ob.scale = (sx, sy, sz)
    col.objects.link(ob)
    return ob

def upgrade_trees_and_fill_gardens(scene_key, water_polys, seed_base=500):
    """
    1) Replace existing merged cypress/willow/bark trees with varied-height detailed linked meshes.
    2) Fill empty lawns & hillsides with organic clusters of varied trees, shrubs, and garden flowers.
    3) Add lakeshore weeping willow & flower clusters along reshaped lake banks.
    """
    rng = random.Random(seed_base)
    lib = create_vegetation_library()

    col = bpy.data.collections.get("V4_Vegetation")
    if col is None:
        col = bpy.data.collections.new("V4_Vegetation")
        bpy.context.scene.collection.children.link(col)

    # Precompute water poly bounding boxes for fast checks
    w_bboxes = []
    for poly in water_polys:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        w_bboxes.append((min(xs), max(xs), min(ys), max(ys), poly))

    # Build terrain BVH first so islands (z > 0.55) are recognized as land, not water!
    terrain_objs = [
        o for o in bpy.data.objects
        if o.type == "MESH" and o.data
        and any(o.name.lower().endswith(s) for s in ("_lawn", "_hill", "_grass"))
    ]
    bvh = _build_terrain_bvh(terrain_objs) if terrain_objs else None

    def is_in_water(x, y, pad=0.0):
        if bvh is not None:
            tz_chk = _terrain_z(bvh, x, y, 0.0)
            if tz_chk > 0.55:
                return False
        for x0, x1, y0, y1, poly in w_bboxes:
            if x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad:
                if pad <= 0.0:
                    if _point_in_poly(x, y, poly):
                        return True
                else:
                    if _point_in_poly(x, y, poly):
                        return True
                    # Check distance to polygon vertices
                    for px, py in poly[::2]:
                        if (x - px) ** 2 + (y - py) ** 2 < pad * pad:
                            return True
        return False



    # 1. Extract & replace all existing trees
    willow_centers = []
    old_tree_objs = []
    bark_objs = []
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.data:
            continue
        nl = o.name.lower()
        if nl.endswith("_willow"):
            willow_centers.extend(_extract_willow_centers(o))
            old_tree_objs.append(o)
        elif nl.endswith("_cypress"):
            old_tree_objs.append(o)
        elif nl.endswith("_bark"):
            bark_objs.append(o)
            old_tree_objs.append(o)

    replaced = 0
    existing_pts = []
    for bobj in bark_objs:
        trunks = _extract_bark_positions(bobj)
        for idx, (tx, ty, tz, th) in enumerate(trunks):
            # Skip any stray tree that ended up underwater!
            if is_in_water(tx, ty, pad=1.5):
                continue
            # Check if willow
            is_willow = any((tx - wx) ** 2 + (ty - wy) ** 2 < 9.0 for (wx, wy) in willow_centers)
            if is_willow:
                mesh = lib["willow"]
                zs = rng.uniform(0.82, 1.38)
                xys = zs * rng.uniform(0.90, 1.15)
            else:
                if scene_key == "forbidden_city_with_gardens":
                    mesh = rng.choices([lib["pine"], lib["cypress"], lib["broad_a"], lib["blossom"]], weights=[4, 4, 2, 1])[0]
                    zs = rng.uniform(0.75, 1.55)
                else:
                    mesh = rng.choices(
                        [lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]],
                        weights=[26, 26, 20, 14, 9, 5]
                    )[0]
                    zs = rng.uniform(0.68, 1.92)
                xys = zs * rng.uniform(0.78, 1.22)
            gz = _terrain_z(bvh, tx, ty, tz) if bvh else tz
            # Keep base z close to original if on palace courtyard (where terrain_objs might not cover stone)
            if bvh and abs(gz - tz) > 4.0 and tz > 0.2:
                gz = tz
            _place_instance(
                col, f"V4_T_{replaced}", mesh, tx, ty, gz,
                xys, xys, zs, rng.uniform(0, 2 * math.pi),
                rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)
            )
            existing_pts.append((tx, ty, gz))
            replaced += 1

    # Remove old uniform tree objects
    for o in old_tree_objs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)

    # 2. Build 2D exclusion grid to fill conspicuously empty lawns/hills & add garden flowers
    added_trees = 0
    added_shrubs = 0
    added_flowers = 0

    if scene_key == "forbidden_city_with_gardens":
        # Only add refined small flower beds & shrubs right next to existing garden trees in ImperialGarden / InnerGardens
        for idx, (tx, ty, tz) in enumerate(existing_pts):
            if idx % 2 == 0:
                ang = rng.uniform(0, 2 * math.pi)
                fx, fy = tx + 3.8 * math.cos(ang), ty + 3.8 * math.sin(ang)
                if not is_in_water(fx, fy, pad=2.0):
                    fm = rng.choice([lib["flower_peony"], lib["flower_gold"], lib["flower_cluster"]])
                    s = rng.uniform(0.55, 0.85)
                    _place_instance(col, f"V4_FL_{added_flowers}", fm, fx, fy, tz, s, s, s, rng.uniform(0, 6.28))
                    added_flowers += 1
            if idx % 3 == 0:
                ang = rng.uniform(0, 2 * math.pi)
                sx, sy = tx + 2.8 * math.cos(ang), ty + 2.8 * math.sin(ang)
                if not is_in_water(sx, sy, pad=2.0):
                    sm = rng.choice([lib["shrub_a"], lib["shrub_b"]])
                    s = rng.uniform(0.6, 1.0)
                    _place_instance(col, f"V4_SH_{added_shrubs}", sm, sx, sy, tz, s, s, s, rng.uniform(0, 6.28))
                    added_shrubs += 1
        return replaced, added_trees, added_shrubs, added_flowers

    # For all other 9 scenes: compute valid lawn/hill bounds and obstacle grid
    # Determine valid garden bounds from lawn & hill objects
    if scene_key == "jingshan_huangcheng_beijing":
        # Limit filling strictly to Jingshan hill/park & Huangcheng lakeshores (avoid stone courtyards & hutongs!)
        valid_objs = [o for o in terrain_objs if any(k in o.name.lower() for k in ("jingshan", "huangcheng"))]
    else:
        valid_objs = terrain_objs

    if not valid_objs:
        return replaced, added_trees, added_shrubs, added_flowers

    min_x, max_x = 1e9, -1e9
    min_y, max_y = 1e9, -1e9
    for o in valid_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if p.x < min_x: min_x = p.x
            if p.x > max_x: max_x = p.x
            if p.y < min_y: min_y = p.y
            if p.y > max_y: max_y = p.y

    # Shrink outer margin by 18m to stay cleanly inside garden perimeter walls
    min_x += 18.0; max_x -= 18.0; min_y += 18.0; max_y -= 18.0
    if max_x <= min_x or max_y <= min_y:
        return replaced, added_trees, added_shrubs, added_flowers

    cell = 6.0
    nx = int((max_x - min_x) / cell) + 1
    ny = int((max_y - min_y) / cell) + 1
    blocked = bytearray(nx * ny)

    def mark_disk(cx, cy, rad):
        r_c = int(math.ceil(rad / cell))
        ix0 = max(0, int((cx - min_x) / cell) - r_c)
        ix1 = min(nx - 1, int((cx - min_x) / cell) + r_c)
        iy0 = max(0, int((cy - min_y) / cell) - r_c)
        iy1 = min(ny - 1, int((cy - min_y) / cell) + r_c)
        for iy in range(iy0, iy1 + 1):
            row = iy * nx
            for ix in range(ix0, ix1 + 1):
                blocked[row + ix] = 1

    # Mark obstacles: buildings, walls, paths, streets, bridges, marble, labels, rockeries, stupas
    for o in bpy.data.objects:
        if o.type == "FONT" or o.name.startswith("Label_"):
            p = o.matrix_world.translation
            mark_disk(p.x, p.y, 16.0)
            continue
        if o.type != "MESH" or not o.data:
            continue
        nl = o.name.lower()
        if any(k in nl for k in ("lawn", "hill", "grass", "outer_ground", "v4_t_", "v4_sh_", "v4_fl_", "water")):
            continue
        # Mark bounding footprint of vertices (sampled)
        rad = 11.0 if any(k in nl for k in ("wall", "wood", "tile", "marble", "pink", "grey_stone", "stupa", "hutong")) else 7.0
        mw = o.matrix_world
        verts = o.data.vertices
        step = max(1, len(verts) // 6000) if len(verts) > 6000 else 1
        for i in range(0, len(verts), step):
            p = mw @ verts[i].co
            if min_x - rad <= p.x <= max_x + rad and min_y - rad <= p.y <= max_y + rad:
                mark_disk(p.x, p.y, rad)

    def is_free(x, y, water_pad=5.0):
        if x < min_x or x > max_x or y < min_y or y > max_y:
            return False
        ix = int((x - min_x) / cell)
        iy = int((y - min_y) / cell)
        if blocked[iy * nx + ix]:
            return False
        if is_in_water(x, y, pad=water_pad):
            return False
        return True

    # Target fill budgets tuned per scene size so empty lawns & hills feel rich & natural without clutter
    area_km2 = ((max_x - min_x) * (max_y - min_y)) / 1e6
    if scene_key == "jingshan_huangcheng_beijing":
        n_groves = 45; n_flower_groups = 24; n_shore_willows = 60
    elif scene_key in ("nanyuan", "chengde_bishushanzhuang"):
        n_groves = 150; n_flower_groups = 60; n_shore_willows = 85
    elif scene_key in ("yuanmingyuan", "qingyiyuan", "jingyiyuan_xiangshan", "jingmingyuan_yuquanshan"):
        n_groves = 135; n_flower_groups = 75; n_shore_willows = 80
    else:
        n_groves = 75; n_flower_groups = 48; n_shore_willows = 65

    # A) Lakeshore weeping willows & shoreline shrubs along newly reshaped organic lake edges
    shore_candidates = []
    for poly in water_polys:
        if len(poly) < 32:
            continue
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        for i in range(0, len(poly), 2):
            px, py = poly[i]
            dx, dy = px - cx, py - cy
            d = math.hypot(dx, dy)
            if d < 1.0:
                continue
            # Step 8-14m inland from water edge
            off = rng.uniform(7.5, 14.5)
            sx, sy = px + dx / d * off, py + dy / d * off
            if is_free(sx, sy, water_pad=4.5):
                shore_candidates.append((sx, sy))
    rng.shuffle(shore_candidates)
    placed_shore = []
    for (sx, sy) in shore_candidates:
        if len(placed_shore) >= n_shore_willows:
            break
        if any((sx - ox) ** 2 + (sy - oy) ** 2 < 24.0 ** 2 for (ox, oy) in placed_shore):
            continue
        gz = _terrain_z(bvh, sx, sy, 0.0) if bvh else 0.0
        if gz > 8.0:
            continue
        for k in range(rng.randint(1, 2)):
            jx = sx + rng.uniform(-5.5, 5.5) if k > 0 else sx
            jy = sy + rng.uniform(-5.5, 5.5) if k > 0 else sy
            if not is_free(jx, jy, water_pad=4.5):
                continue
            jz = _terrain_z(bvh, jx, jy, gz) if bvh else gz
            zs = rng.uniform(0.85, 1.48)
            xys = zs * rng.uniform(0.9, 1.15)
            _place_instance(col, f"V4_T_SW_{added_trees}", lib["willow"], jx, jy, jz, xys, xys, zs, rng.uniform(0, 6.28))
            added_trees += 1
        shx, shy = sx + rng.uniform(-6.0, 6.0), sy + rng.uniform(-6.0, 6.0)
        if is_free(shx, shy, water_pad=4.0):
            shz = _terrain_z(bvh, shx, shy, gz) if bvh else gz
            s = rng.uniform(0.85, 1.45)
            _place_instance(col, f"V4_SH_SW_{added_shrubs}", rng.choice([lib["shrub_a"], lib["shrub_b"]]), shx, shy, shz, s, s, s, rng.uniform(0, 6.28))
            added_shrubs += 1
        if rng.random() < 0.35:
            flx, fly = sx + rng.uniform(-8.0, 8.0), sy + rng.uniform(-8.0, 8.0)
            if is_free(flx, fly, water_pad=4.5):
                flz = _terrain_z(bvh, flx, fly, gz) if bvh else gz
                s = rng.uniform(0.95, 1.55)
                _place_instance(col, f"V4_FL_SW_{added_flowers}", lib["flower_cluster"], flx, fly, flz, s, s, s, rng.uniform(0, 6.28))
                added_flowers += 1
        placed_shore.append((sx, sy))

    # B) Natural groves (organic tree + shrub clusters) filling empty lawns & hills
    grove_centers = []
    attempts = 0
    max_attempts = n_groves * 40
    min_grove_sep = max(38.0, min(95.0, math.sqrt((max_x - min_x) * (max_y - min_y) / max(n_groves * 2.2, 1.0))))

    while len(grove_centers) < n_groves and attempts < max_attempts:
        attempts += 1
        gx = rng.uniform(min_x, max_x)
        gy = rng.uniform(min_y, max_y)
        if not is_free(gx, gy, water_pad=8.0):
            continue
        if any((gx - ox) ** 2 + (gy - oy) ** 2 < min_grove_sep ** 2 for (ox, oy, _) in grove_centers):
            continue
        gz = _terrain_z(bvh, gx, gy, -999.0) if bvh else 0.0
        if gz < -10.0:
            continue
        grove_centers.append((gx, gy, gz))

        is_hill = gz > 3.5
        n_trees = rng.randint(5, 9) if not is_hill else rng.randint(6, 11)
        grove_rad = rng.uniform(18.0, 38.0)
        for k in range(n_trees):
            a = rng.uniform(0, 2 * math.pi)
            r = grove_rad * math.sqrt(rng.random())
            tx, ty = gx + r * math.cos(a), gy + r * math.sin(a)
            if not is_free(tx, ty, water_pad=6.0):
                continue
            tz = _terrain_z(bvh, tx, ty, gz) if bvh else gz
            if tz < -10.0:
                continue
            if is_hill:
                mesh = rng.choices([lib["pine"], lib["cypress"], lib["broad_a"], lib["sapling"]], weights=[40, 35, 15, 10])[0]
                zs = rng.uniform(0.75, 2.05)
            else:
                mesh = rng.choices(
                    [lib["pine"], lib["cypress"], lib["broad_a"], lib["broad_b"], lib["sapling"], lib["blossom"]],
                    weights=[22, 20, 24, 18, 10, 6]
                )[0]
                zs = rng.uniform(0.72, 1.95)
            xys = zs * rng.uniform(0.80, 1.22)
            _place_instance(
                col, f"V4_T_G_{added_trees}", mesh, tx, ty, tz,
                xys, xys, zs, rng.uniform(0, 6.28),
                rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)
            )
            added_trees += 1

        for k in range(rng.randint(4, 8)):
            a = rng.uniform(0, 2 * math.pi)
            r = grove_rad * rng.uniform(0.35, 1.15)
            sx, sy = gx + r * math.cos(a), gy + r * math.sin(a)
            if not is_free(sx, sy, water_pad=5.0):
                continue
            sz = _terrain_z(bvh, sx, sy, gz) if bvh else gz
            if sz < -10.0:
                continue
            s = rng.uniform(0.9, 1.8)
            _place_instance(col, f"V4_SH_G_{added_shrubs}", rng.choice([lib["shrub_a"], lib["shrub_b"]]), sx, sy, sz, s, s, s * rng.uniform(0.8, 1.2), rng.uniform(0, 6.28))
            added_shrubs += 1

    # C) Garden flower beds & colorful blooming clusters on sunny flat garden lawns
    flower_centers = []
    f_attempts = 0
    while len(flower_centers) < n_flower_groups and f_attempts < n_flower_groups * 45:
        f_attempts += 1
        fx = rng.uniform(min_x, max_x)
        fy = rng.uniform(min_y, max_y)
        if not is_free(fx, fy, water_pad=7.0):
            continue
        if any((fx - ox) ** 2 + (fy - oy) ** 2 < 28.0 ** 2 for (ox, oy) in flower_centers):
            continue
        fz = _terrain_z(bvh, fx, fy, -999.0) if bvh else 0.0
        if fz < -5.0 or fz > 4.0:
            continue
        flower_centers.append((fx, fy))

        n_patches = rng.randint(2, 4)
        for k in range(n_patches):
            px = fx + rng.uniform(-11.0, 11.0) if k > 0 else fx
            py = fy + rng.uniform(-11.0, 11.0) if k > 0 else fy
            if not is_free(px, py, water_pad=6.0):
                continue
            pz = _terrain_z(bvh, px, py, fz) if bvh else fz
            if pz < -5.0 or pz > 4.5:
                continue
            fm = rng.choices([lib["flower_peony"], lib["flower_gold"], lib["flower_cluster"]], weights=[4, 3, 4])[0]
            s = rng.uniform(1.15, 2.05)
            _place_instance(col, f"V4_FL_G_{added_flowers}", fm, px, py, pz, s, s, s * rng.uniform(0.85, 1.15), rng.uniform(0, 6.28))
            added_flowers += 1
        if rng.random() < 0.40:
            bx, by = fx + rng.uniform(-7.0, 7.0), fy + rng.uniform(-7.0, 7.0)
            if is_free(bx, by, water_pad=6.0):
                bz = _terrain_z(bvh, bx, by, fz) if bvh else fz
                zs = rng.uniform(0.85, 1.35)
                _place_instance(col, f"V4_T_BL_{added_trees}", lib["blossom"], bx, by, bz, zs, zs, zs, rng.uniform(0, 6.28))
                added_trees += 1

    return replaced, added_trees, added_shrubs, added_flowers
