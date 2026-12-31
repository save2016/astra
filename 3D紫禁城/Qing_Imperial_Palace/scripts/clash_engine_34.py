"""
Independent 3D Clash (Interpenetration) Verification Engine for Qing Imperial Palace.
Written from scratch by Xiaohei (小黑) for independent review.
Units: meters (Blender METRIC scale_length=1.0).
"""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# 3 skewed unit directions for robust 3-ray parity inside-mesh test
PARITY_DIRS = [
    Vector((1.0, 0.131, 0.073)).normalized(),
    Vector((0.097, 1.0, 0.173)).normalized(),
    Vector((0.113, 0.059, 1.0)).normalized(),
]

# 26 exterior viewing directions (upper hemisphere + near-horizon, pointing OUTWARD from clash)
def _build_exterior_dirs():
    dirs = [Vector((0.0, 0.0, 1.0))]  # 1 zenith
    for k in range(8):
        az = math.radians(k * 45.0)
        el = math.radians(60.0)
        dirs.append(Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))).normalized())
    for k in range(8):
        az = math.radians(k * 45.0 + 22.5)
        el = math.radians(30.0)
        dirs.append(Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))).normalized())
    for k in range(9):
        az = math.radians(k * 40.0)
        el = math.radians(5.0)
        dirs.append(Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))).normalized())
    return dirs

EXTERIOR_DIRS = _build_exterior_dirs()  # 26 directions


class MeshData:
    __slots__ = ("name", "partition", "verts", "tris", "bvh", "aabb_min", "aabb_max", "dims", "min_dim")

    def __init__(self, name, partition, verts, tris, bvh, aabb_min, aabb_max):
        self.name = name
        self.partition = partition
        self.verts = verts
        self.tris = tris
        self.bvh = bvh
        self.aabb_min = aabb_min
        self.aabb_max = aabb_max
        dx = aabb_max.x - aabb_min.x
        dy = aabb_max.y - aabb_min.y
        dz = aabb_max.z - aabb_min.z
        self.dims = (dx, dy, dz)
        nonzero = [d for d in (dx, dy, dz) if d > 1e-4]
        self.min_dim = min(nonzero) if nonzero else max(dx, dy, dz)


def extract_mesh_data(obj, mw, partition):
    """Extract world-space evaluated triangles and BVH from an evaluated object + matrix_world."""
    try:
        me = obj.to_mesh()
    except RuntimeError:
        return None
    if me is None or len(me.vertices) == 0:
        if me is not None:
            obj.to_mesh_clear()
        return None
    me.calc_loop_triangles()
    if len(me.loop_triangles) == 0:
        obj.to_mesh_clear()
        return None
    verts = [mw @ v.co for v in me.vertices]
    tris = [(t.vertices[0], t.vertices[1], t.vertices[2]) for t in me.loop_triangles]
    obj.to_mesh_clear()

    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    aabb_min = Vector((min(xs), min(ys), min(zs)))
    aabb_max = Vector((max(xs), max(ys), max(zs)))
    bvh = BVHTree.FromPolygons(verts, tris, all_triangles=True)
    return MeshData(obj.name, partition, verts, tris, bvh, aabb_min, aabb_max)


def _point_in_aabb(p, bmin, bmax, eps=1e-4):
    return (
        bmin.x - eps <= p.x <= bmax.x + eps
        and bmin.y - eps <= p.y <= bmax.y + eps
        and bmin.z - eps <= p.z <= bmax.z + eps
    )


def _ray_parity_inside(bvh, point, max_steps=64):
    """Determine if point is strictly inside a closed mesh via 3-ray odd/even parity vote."""
    inside_votes = 0
    for d in PARITY_DIRS:
        hits = 0
        origin = point + d * 1e-5
        for _ in range(max_steps):
            loc, norm, idx, dist = bvh.ray_cast(origin, d)
            if loc is None:
                break
            hits += 1
            origin = loc + d * 1e-4
        if (hits % 2) == 1:
            inside_votes += 1
            if inside_votes >= 2:
                return True
    return False


def _point_in_tri_3d(p, v0, v1, v2, tol=1e-6):
    u = v1 - v0
    v = v2 - v0
    w = p - v0
    uu = u.dot(u)
    uv = u.dot(v)
    vv = v.dot(v)
    wu = w.dot(u)
    wv = w.dot(v)
    denom = uv * uv - uu * vv
    if abs(denom) < 1e-14:
        return False
    s = (uv * wv - vv * wu) / denom
    if s < -tol or s > 1.0 + tol:
        return False
    t = (uv * wu - uu * wv) / denom
    if t < -tol or (s + t) > 1.0 + tol:
        return False
    return True


def _piercing_segment_depth(q, p_end, n_unit, dst_bvh):
    """
    Given an edge piercing dst at q and heading toward p_end, trace inside dst_bvh
    to find the actual interior chord (stopping at exit face) and verify midpoint is inside dst.
    Returns true interior penetration depth (meters), or 0.0 if segment lies in empty air.
    """
    vec = p_end - q
    L = vec.length
    if L < 1e-5:
        return 0.0
    u = vec / L
    loc, norm, idx, dist = dst_bvh.ray_cast(q + u * 2e-4, u, L)
    if loc is not None:
        q_end = loc
        exited = True
    else:
        q_end = p_end
        exited = False
    mid = (q + q_end) * 0.5
    if not _ray_parity_inside(dst_bvh, mid):
        return 0.0
    # True SDF penetration depth inside dst: sample 0.25, 0.5, 0.75 along interior chord
    best_d = 0.0
    for frac in (0.5, 0.25, 0.75):
        pt = q + (q_end - q) * frac
        nloc, _, _, d_pt = dst_bvh.find_nearest(pt)
        if nloc is not None and d_pt > best_d:
            if frac == 0.5 or _ray_parity_inside(dst_bvh, pt):
                best_d = d_pt
    return best_d


def _tri_pair_crossing(verts_a, tri_a, bvh_a, verts_b, tri_b, bvh_b, eps=1e-4):
    """
    Find strict triangle-triangle piercing points and true interior penetration depth
    (never counting empty air outside a closed solid).
    Returns (crossed_bool, max_interior_depth, intersection_points_list).
    """
    a0, a1, a2 = verts_a[tri_a[0]], verts_a[tri_a[1]], verts_a[tri_a[2]]
    b0, b1, b2 = verts_b[tri_b[0]], verts_b[tri_b[1]], verts_b[tri_b[2]]
    pts = []
    max_d = 0.0
    crossed = False

    # Edges of A piercing triangle B
    nb = (b1 - b0).cross(b2 - b0)
    nb_len = nb.length
    if nb_len > 1e-10:
        nb_u = nb / nb_len
        da = [(a0 - b0).dot(nb_u), (a1 - b0).dot(nb_u), (a2 - b0).dot(nb_u)]
        a_pts = (a0, a1, a2)
        for i, j in ((0, 1), (1, 2), (2, 0)):
            di, dj = da[i], da[j]
            if (di > eps and dj < -eps) or (di < -eps and dj > eps):
                t = di / (di - dj)
                q = a_pts[i] + (a_pts[j] - a_pts[i]) * t
                if _point_in_tri_3d(q, b0, b1, b2):
                    crossed = True
                    pts.append(q)
                    # Check both sides (handles flipped normals gracefully; parity check filters empty air)
                    for p_end in (a_pts[i], a_pts[j]):
                        d = _piercing_segment_depth(q, p_end, nb_u, bvh_b)
                        if d > max_d:
                            max_d = d

    # Edges of B piercing triangle A
    na = (a1 - a0).cross(a2 - a0)
    na_len = na.length
    if na_len > 1e-10:
        na_u = na / na_len
        db = [(b0 - a0).dot(na_u), (b1 - a0).dot(na_u), (b2 - a0).dot(na_u)]
        b_pts = (b0, b1, b2)
        for i, j in ((0, 1), (1, 2), (2, 0)):
            di, dj = db[i], db[j]
            if (di > eps and dj < -eps) or (di < -eps and dj > eps):
                t = di / (di - dj)
                q = b_pts[i] + (b_pts[j] - b_pts[i]) * t
                if _point_in_tri_3d(q, a0, a1, a2):
                    crossed = True
                    pts.append(q)
                    for p_end in (b_pts[i], b_pts[j]):
                        d = _piercing_segment_depth(q, p_end, na_u, bvh_a)
                        if d > max_d:
                            max_d = d

    return crossed, max_d, pts


def _vertex_inside_depth(src: MeshData, dst: MeshData, hit_tri_indices, max_other=2000):
    """
    Find max signed penetration depth of src vertices strictly inside dst.
    Checks ALL vertices of intersecting triangles + up to max_other vertices inside dst AABB.
    """
    cand_indices = set()
    for ti in hit_tri_indices:
        t = src.tris[ti]
        cand_indices.add(t[0])
        cand_indices.add(t[1])
        cand_indices.add(t[2])

    other = []
    for vi, v in enumerate(src.verts):
        if vi not in cand_indices and _point_in_aabb(v, dst.aabb_min, dst.aabb_max):
            other.append(vi)

    ordered = list(cand_indices)
    if len(other) > max_other:
        step = max(1, len(other) // max_other)
        ordered.extend(other[::step][:max_other])
    else:
        ordered.extend(other)

    max_depth = 0.0
    for vi in ordered:
        v = src.verts[vi]
        if not _point_in_aabb(v, dst.aabb_min, dst.aabb_max):
            continue
        loc, norm, idx, dist = dst.bvh.find_nearest(v)
        if loc is None or dist <= max_depth:
            continue
        if _ray_parity_inside(dst.bvh, v):
            max_depth = dist
    return max_depth


def _select_sample_points(pts, max_samples=10):
    if not pts:
        return []
    if len(pts) <= max_samples:
        return pts
    step = max(1, len(pts) // (max_samples * 4))
    pool = pts[::step]
    selected = [pool[0]]
    while len(selected) < max_samples and len(selected) < len(pool):
        best_p = None
        best_d = -1.0
        for p in pool:
            md = min((p - s).length_squared for s in selected)
            if md > best_d:
                best_d = md
                best_p = p
        if best_p is None or best_d < 1e-6:
            break
        selected.append(best_p)
    return selected


def check_exterior_visibility(scene, depsgraph, sample_pts, name_a, name_b, ray_dist=2000.0, hit_tol=0.08):
    if not sample_pts:
        return False, 0, 0
    visible_dirs = set()
    total_hits = 0
    for p in sample_pts:
        for di, d in enumerate(EXTERIOR_DIRS):
            origin = p + d * ray_dist
            hit, loc, norm, idx, hit_obj, mat = scene.ray_cast(depsgraph, origin, -d, distance=ray_dist + 1.0)
            if hit and hit_obj is not None:
                if hit_obj.name in (name_a, name_b) and (loc - p).length <= hit_tol:
                    visible_dirs.add(di)
                    total_hits += 1
    return (len(visible_dirs) > 0), len(visible_dirs), total_hits


def measure_pair(mesh_a: MeshData, mesh_b: MeshData, scene, depsgraph, do_visibility=True):
    """Measure clash metrics between two world-space MeshData objects."""
    pairs = mesh_a.bvh.overlap(mesh_b.bvh)
    raw_bvh = len(pairs)
    min_size = min(mesh_a.min_dim, mesh_b.min_dim)

    if raw_bvh == 0:
        return {
            "raw_bvh_pairs": 0,
            "faces_a": 0,
            "faces_b": 0,
            "faces_total": 0,
            "strict_cross_pairs": 0,
            "crossing_depth_m": 0.0,
            "inside_depth_m": 0.0,
            "max_depth_m": 0.0,
            "min_part_size_m": round(min_size, 4),
            "depth_ratio": 0.0,
            "visible": False,
            "visible_dirs": 0,
            "visible_hits": 0,
            "category": "无穿插(0)",
        }

    hit_a = {p[0] for p in pairs}
    hit_b = {p[1] for p in pairs}
    faces_a = len(hit_a)
    faces_b = len(hit_b)

    max_pair_check = 600
    if raw_bvh > max_pair_check:
        step = max(1, raw_bvh // max_pair_check)
        sampled_pairs = pairs[::step][:max_pair_check]
    else:
        sampled_pairs = pairs

    crossing_depth = 0.0
    strict_cross_count = 0
    isect_pts = []
    for ta, tb in sampled_pairs:
        crossed, cd, pts = _tri_pair_crossing(
            mesh_a.verts, mesh_a.tris[ta], mesh_a.bvh,
            mesh_b.verts, mesh_b.tris[tb], mesh_b.bvh
        )
        if crossed:
            strict_cross_count += 1
        if cd > crossing_depth:
            crossing_depth = cd
        if pts:
            isect_pts.extend(pts)

    d_ab = _vertex_inside_depth(mesh_a, mesh_b, hit_a)
    d_ba = _vertex_inside_depth(mesh_b, mesh_a, hit_b)
    inside_depth = max(d_ab, d_ba)

    max_depth = max(crossing_depth, inside_depth)
    depth_ratio = (max_depth / min_size) if min_size > 1e-6 else 0.0

    if not isect_pts:
        for ta, _ in sampled_pairs[:30]:
            t = mesh_a.tris[ta]
            c = (mesh_a.verts[t[0]] + mesh_a.verts[t[1]] + mesh_a.verts[t[2]]) / 3.0
            isect_pts.append(c)

    sample_pts = _select_sample_points(isect_pts, max_samples=10)
    if do_visibility:
        visible, vis_dirs, vis_hits = check_exterior_visibility(
            scene, depsgraph, sample_pts, mesh_a.name, mesh_b.name
        )
    else:
        visible, vis_dirs, vis_hits = False, 0, 0

    # Transparent independent classification:
    # 1. 无穿插(0): raw_bvh == 0
    # 2. 共面/贴合(<=2mm): max_depth <= 0.002 m (2 mm)
    # 3. 真实穿插(需核查): depth_ratio > 0.15 OR max_depth > 0.20 m OR (visible and max_depth > 0.05 m)
    # 4. 外部可见浅穿插(待确认): visible and 0.01 m < max_depth <= 0.05 m (and depth_ratio <= 0.15)
    # 5. 可接受嵌接: max_depth > 0.002 m, <= 0.20 m, depth_ratio <= 0.15, and (not visible or max_depth <= 0.01 m)
    if max_depth <= 0.002:
        category = "共面/贴合(<=2mm)"
    elif depth_ratio > 0.15 or max_depth > 0.20 or (visible and max_depth > 0.05):
        category = "真实穿插(需核查)"
    elif visible and max_depth > 0.01:
        category = "外部可见浅穿插(待确认)"
    else:
        category = "可接受嵌接"

    return {
        "raw_bvh_pairs": raw_bvh,
        "faces_a": faces_a,
        "faces_b": faces_b,
        "faces_total": faces_a + faces_b,
        "strict_cross_pairs": strict_cross_count,
        "crossing_depth_m": round(crossing_depth, 4),
        "inside_depth_m": round(inside_depth, 4),
        "max_depth_m": round(max_depth, 4),
        "min_part_size_m": round(min_size, 4),
        "depth_ratio": round(depth_ratio, 4),
        "visible": visible,
        "visible_dirs": vis_dirs,
        "visible_hits": vis_hits,
        "category": category,
    }
