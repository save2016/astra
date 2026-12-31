"""Independent read-only Blender audit script for Yuanmingyuan Y0-Y5 model (commit 1412218).
Author: 大黄 (independent review; does NOT import or reuse repo check*.py).
Never saves .blend files.
"""

import csv
import json
import math
import os
from collections import Counter, defaultdict
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/workspace/review-dahuang")
BASE = REPO / "3D紫禁城" / "Qing_Imperial_Palace"
BLEND_ENTRY = BASE / "blender" / "圆明三园_结构校核.blend"
OSM_JSON = BASE / "references" / "ymy_osm_registered.json"
OUT_DIR = REPO / "3D紫禁城" / "评审结果"


def world_verts_and_polys(obj):
    mw = obj.matrix_world
    me = obj.data
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    return verts, polys


def world_triangulated(obj):
    """Return (world_verts, tri_indices, tri_normals_z) for a mesh object."""
    mw = obj.matrix_world
    me = obj.data
    me.calc_loop_triangles()
    verts = [mw @ v.co for v in me.vertices]
    tris = []
    nzs = []
    for lt in me.loop_triangles:
        i0, i1, i2 = lt.vertices
        v0, v1, v2 = verts[i0], verts[i1], verts[i2]
        n = (v1 - v0).cross(v2 - v0)
        length = n.length
        nz = (n.z / length) if length > 1e-12 else 0.0
        tris.append((i0, i1, i2))
        nzs.append(nz)
    return verts, tris, nzs


def world_top_area(obj):
    """Compute upward-facing surface area in true world coordinates."""
    mw = obj.matrix_world
    me = obj.data
    me.calc_loop_triangles()
    verts = [mw @ v.co for v in me.vertices]
    total = 0.0
    for lt in me.loop_triangles:
        v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
        c = (v1 - v0).cross(v2 - v0)
        area2 = c.length
        if area2 > 1e-12 and (c.z / area2) > 0.5:
            total += 0.5 * area2
    return total


def world_bbox(obj):
    mw = obj.matrix_world
    pts = [mw @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def is_identity_matrix(m, eps=1e-5):
    for r in range(4):
        for c in range(4):
            target = 1.0 if r == c else 0.0
            if abs(m[r][c] - target) > eps:
                return False
    return True


def build_world_bvh(obj):
    verts, polys = world_verts_and_polys(obj)
    if not verts or not polys:
        return None
    return BVHTree.FromPolygons(verts, polys)


def build_combined_world_bvh(objs):
    """Combine multiple objects into one world-space BVH and keep poly->obj_name map."""
    all_verts = []
    all_polys = []
    poly_owners = []
    offset = 0
    for o in objs:
        verts, polys = world_verts_and_polys(o)
        if not verts or not polys:
            continue
        all_verts.extend(verts)
        for p in polys:
            all_polys.append(tuple(idx + offset for idx in p))
            poly_owners.append(o.name)
        offset += len(verts)
    if not all_verts:
        return None, []
    return BVHTree.FromPolygons(all_verts, all_polys), poly_owners


def point_in_tri_2d(px, py, x0, y0, x1, y1, x2, y2):
    d1 = (px - x1) * (y0 - y1) - (x0 - x1) * (py - y1)
    d2 = (px - x2) * (y1 - y2) - (x1 - x2) * (py - y2)
    d3 = (px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def sample_footprint_grid(obj, step=0.5):
    """Return list of (x, y) grid cell centers covered by object's actual XY mesh projection.
    Uses upward-facing triangles (nz > 0.5) so hollow courtyard walls only sample the walls, not the interior!
    Falls back to all triangles with non-zero XY area if no upward faces exist.
    """
    verts, tris, nzs = world_triangulated(obj)
    xy_tris = []
    for (i0, i1, i2), nz in zip(tris, nzs):
        if nz > 0.5:
            v0, v1, v2 = verts[i0], verts[i1], verts[i2]
            xy_tris.append((v0.x, v0.y, v1.x, v1.y, v2.x, v2.y))
    if not xy_tris:
        for (i0, i1, i2) in tris:
            v0, v1, v2 = verts[i0], verts[i1], verts[i2]
            area2 = abs((v1.x - v0.x) * (v2.y - v0.y) - (v2.x - v0.x) * (v1.y - v0.y))
            if area2 > 1e-4:
                xy_tris.append((v0.x, v0.y, v1.x, v1.y, v2.x, v2.y))

    cells = set()
    inv = 1.0 / step
    for x0, y0, x1, y1, x2, y2 in xy_tris:
        minx = min(x0, x1, x2)
        maxx = max(x0, x1, x2)
        miny = min(y0, y1, y2)
        maxy = max(y0, y1, y2)
        ix0 = math.floor(minx * inv)
        ix1 = math.floor(maxx * inv)
        iy0 = math.floor(miny * inv)
        iy1 = math.floor(maxy * inv)
        for ix in range(ix0, ix1 + 1):
            px = (ix + 0.5) * step
            for iy in range(iy0, iy1 + 1):
                py = (iy + 0.5) * step
                if point_in_tri_2d(px, py, x0, y0, x1, y1, x2, y2):
                    cells.add((ix, iy))
    return [((ix + 0.5) * step, (iy + 0.5) * step) for (ix, iy) in cells], step * step


def detect_wall_gate_side(obj):
    """For a courtyard wall object, detect which side (S/N/E/W) has a gate gap."""
    x0, x1, y0, y1, z0, z1 = world_bbox(obj)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    dx, dy = x1 - x0, y1 - y0
    if dx < 5.0 or dy < 5.0:
        return ""
    bvh = build_world_bvh(obj)
    if not bvh:
        return ""
    z_mid = 0.5 * (z0 + z1)
    # Cast rays from center toward S, N, E, W at z_mid
    sides = []
    dirs = [
        ("S", Vector((0, -1, 0)), dy * 0.6),
        ("N", Vector((0, 1, 0)), dy * 0.6),
        ("E", Vector((1, 0, 0)), dx * 0.6),
        ("W", Vector((-1, 0, 0)), dx * 0.6),
    ]
    origin = Vector((cx, cy, z_mid))
    for label, d, maxd in dirs:
        loc, norm, idx, dist = bvh.ray_cast(origin, d, maxd)
        if loc is None:
            sides.append(label)
    return "+".join(sides) if sides else "CLOSED"


def main():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_ENTRY), load_ui=False, use_scripts=False)
    osm = json.loads(OSM_JSON.read_text(encoding="utf-8"))

    all_objs = list(bpy.data.objects)
    mesh_objs = [o for o in all_objs if o.type == "MESH"]
    libs = [lib.filepath for lib in bpy.data.libraries]

    print(f"=== GENERAL INVENTORY ===", flush=True)
    print(f"Total objects: {len(all_objs)}, Mesh objects: {len(mesh_objs)}, Libraries: {len(libs)}")
    for lp in libs:
        print(f"  LIB: {lp}")

    non_identity = [o.name for o in mesh_objs if not is_identity_matrix(o.matrix_world)]
    print(f"Non-identity matrix_world count: {len(non_identity)}")
    if non_identity:
        print("  Sample non-identity:", non_identity[:15])

    # Classify objects
    water_objs = [o for o in mesh_objs if o.name.startswith("YMY_Water_")]
    island_objs = [o for o in mesh_objs if o.name.startswith("YMY_Island_")]
    hill_objs = [o for o in mesh_objs if o.name.startswith("YMY_Hill_")]
    park_objs = [o for o in mesh_objs if o.name.startswith(("YMY_Park_", "YMY_Outer_Ground"))]
    bldg_objs = [
        o for o in mesh_objs
        if not o.name.startswith(("YMY_Water_", "YMY_Island_", "YMY_Hill_", "YMY_Park_", "YMY_Outer_Ground"))
    ]

    print(f"Counts: water={len(water_objs)}, island={len(island_objs)}, hill={len(hill_objs)}, park={len(park_objs)}, bldg/wall={len(bldg_objs)}")
    print("Park/ground objects:", [(o.name, round(world_top_area(o), 1), [round(v, 2) for v in world_bbox(o)]) for o in park_objs])

    # Save full object inventory CSV
    inv_rows = []
    for o in sorted(mesh_objs, key=lambda x: x.name):
        x0, x1, y0, y1, z0, z1 = world_bbox(o)
        area = world_top_area(o)
        lib_name = o.library.name if o.library else "LOCAL"
        inv_rows.append([
            o.name, lib_name, len(o.data.vertices), len(o.data.polygons),
            round(0.5*(x0+x1), 2), round(0.5*(y0+y1), 2),
            round(x1-x0, 2), round(y1-y0, 2), round(z1-z0, 2),
            round(z0, 3), round(z1, 3), round(area, 2),
            "Y" if is_identity_matrix(o.matrix_world) else "N",
            o.data.name,
        ])
    with (OUT_DIR / "独立复核_大黄_圆明园_对象清单.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["对象名", "来源库", "顶点数", "面数", "中心X", "中心Y", "东西宽dX", "南北深dY", "高dZ", "最低Z", "最高Z", "世界顶面积m2", "单位矩阵", "Mesh数据名"])
        w.writerows(inv_rows)

    # ============================================================
    # CHECK 1: OUTLINE & WATER AREA
    # ============================================================
    print("\n=== CHECK 1: OUTLINE & WATER AREA ===")
    base_obj = bpy.data.objects.get("YMY_Park_Footprint_Base")
    land_obj = bpy.data.objects.get("YMY_Park_Land")
    base_area = world_top_area(base_obj) if base_obj else 0.0
    land_area = world_top_area(land_obj) if land_obj else 0.0
    isl_area = sum(world_top_area(o) for o in island_objs)
    water_areas = [(o.name, world_top_area(o), world_bbox(o)) for o in water_objs]
    total_water = sum(a for _, a, _ in water_areas)
    osm_outline = osm["park_outline"]["area_m2"]
    osm_water = osm["total_water_area_m2"]

    print(f"YMY_Park_Footprint_Base world top area: {base_area:.2f} m2 ({base_area/1e4:.4f} ha) | OSM json: {osm_outline:.2f} m2 ({osm_outline/1e4:.4f} ha) | diff={base_area-osm_outline:.2f} m2 ({(base_area-osm_outline)/osm_outline*100:.4f}%)")
    print(f"Total Water (29 objs) world top area:   {total_water:.2f} m2 ({total_water/1e4:.4f} ha) | OSM json: {osm_water:.2f} m2 ({osm_water/1e4:.4f} ha) | diff={total_water-osm_water:.2f} m2 ({(total_water-osm_water)/osm_water*100:.4f}%)")
    print(f"YMY_Park_Land area: {land_area:.2f} m2, Islands ({len(island_objs)}) area: {isl_area:.2f} m2, Land+Islands={land_area+isl_area:.2f} m2, Land+Islands+Water={land_area+isl_area+total_water:.2f} m2")
    print(f"vs 1780 Heyday (~350 ha = 3,500,000 m2): diff = {(base_area/1e4 - 350.0):.2f} ha ({(base_area/1e4 - 350.0)/350.0*100:.2f}%)")
    print(f"Water vs 1780 Heyday (~140 ha = 1,400,000 m2): diff = {(total_water/1e4 - 140.0):.2f} ha ({(total_water/1e4 - 140.0)/140.0*100:.2f}%)")

    # ============================================================
    # CHECK 2 & CHECK 6: WATER OVERLAP + GROUND SUPPORT / FLOATING / SUNK-THROUGH
    # ============================================================
    print("\n=== CHECK 2 & 6: WATER OVERLAP & GROUND SUPPORT ===")
    water_bvh, water_owners = build_combined_world_bvh(water_objs)
    land_isl_objs = ([land_obj] if land_obj else []) + island_objs
    land_bvh, land_owners = build_combined_world_bvh(land_isl_objs)
    hill_bvh, hill_owners = build_combined_world_bvh(hill_objs)
    all_bldg_bvh, bldg_owners = build_combined_world_bvh(bldg_objs)

    water_overlap_rows = []
    support_rows = []

    print("Starting Check 2 loop...", flush=True)
    for idx_o, o in enumerate(sorted(bldg_objs, key=lambda x: x.name)):
        if idx_o % 40 == 0: print(f"  progress {idx_o}/{len(bldg_objs)}: {o.name}", flush=True)
        x0, x1, y0, y1, z0, z1 = world_bbox(o)
        # Choose grid step: 0.5m for normal buildings, 1.0m for huge walls (>500m)
        span = max(x1 - x0, y1 - y0)
        step = 2.0 if span > 400 else (1.0 if span > 100 else 0.5)
        pts, cell_area = sample_footprint_grid(o, step=step)
        if not pts:
            continue
        n_total = len(pts)
        n_water = 0
        n_land = 0
        n_hill = 0
        n_outside = 0
        n_both_water_land = 0
        water_names_hit = Counter()
        support_zs = []
        water_zs = []

        for px, py in pts:
            # Raycast from Z=+50 straight down
            org = Vector((px, py, 50.0))
            down = Vector((0.0, 0.0, -1.0))
            w_loc, _, w_idx, _ = water_bvh.ray_cast(org, down, 100.0) if water_bvh else (None, None, None, None)
            l_loc, _, l_idx, _ = land_bvh.ray_cast(org, down, 100.0) if land_bvh else (None, None, None, None)
            h_loc, _, h_idx, _ = hill_bvh.ray_cast(org, down, 100.0) if hill_bvh else (None, None, None, None)

            has_w = w_loc is not None
            has_l = l_loc is not None
            has_h = h_loc is not None

            if has_w and has_l:
                n_both_water_land += 1
            if has_w and not has_l:
                n_water += 1
                water_names_hit[water_owners[w_idx]] += 1
                water_zs.append(w_loc.z)
            elif has_l:
                n_land += 1
                top_sup = l_loc.z
                if has_h and h_loc.z > top_sup:
                    top_sup = h_loc.z
                    n_hill += 1
                support_zs.append(top_sup)
            elif has_h:
                n_hill += 1
                support_zs.append(h_loc.z)
            else:
                n_outside += 1

        fp_area = n_total * cell_area
        w_area = n_water * cell_area
        l_area = n_land * cell_area
        out_area = n_outside * cell_area
        w_pct = (n_water / n_total) * 100.0

        if n_water > 0:
            top_w = ", ".join(f"{k}({v*cell_area:.1f}m2)" for k, v in water_names_hit.most_common(3))
            water_overlap_rows.append([
                o.name, round(0.5*(x0+x1), 1), round(0.5*(y0+y1), 1),
                round(z0, 3), round(fp_area, 1), round(w_area, 1),
                round(w_pct, 1), round(l_area, 1), top_w
            ])

        # Determine ground support / floating / sunk-through
        min_sup = min(support_zs) if support_zs else None
        max_sup = max(support_zs) if support_zs else None
        status = []
        if n_water > 0 and z0 > 0.05:
            status.append(f"水上悬空(底Z={z0:.2f}>水Z=0.00,涉水{w_area:.1f}m2/{w_pct:.1f}%)")
        elif n_water > 0 and z0 <= 0.05:
            status.append(f"水中落座(底Z={z0:.2f},涉水{w_area:.1f}m2/{w_pct:.1f}%)")
        if n_outside > 0:
            status.append(f"出园外廓({out_area:.1f}m2)")
        if min_sup is not None:
            if z0 > max_sup + 0.05:
                status.append(f"高于地面(底Z={z0:.2f},下表面最高Z={max_sup:.2f},差+{z0-max_sup:.2f}m)")
            if z0 < min_sup - 0.05:
                status.append(f"穿入陆地(底Z={z0:.2f},陆地Z={min_sup:.2f},深{min_sup-z0:.2f}m)")
        if status:
            support_rows.append([
                o.name, round(0.5*(x0+x1), 1), round(0.5*(y0+y1), 1),
                round(z0, 3), round(z1, 3),
                "" if min_sup is None else round(min_sup, 3),
                "" if max_sup is None else round(max_sup, 3),
                round(w_area, 1), round(w_pct, 1), round(out_area, 1),
                "; ".join(status)
            ])

    water_overlap_rows.sort(key=lambda r: -r[5])
    with (OUT_DIR / "独立复核_大黄_圆明园_涉水与越界.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["对象名", "中心X", "中心Y", "底标高Z", "投影面积m2", "压水面积m2", "压水占比%", "压陆面积m2", "涉及水体"])
        w.writerows(water_overlap_rows)

    with (OUT_DIR / "独立复核_大黄_圆明园_悬空与穿底.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["对象名", "中心X", "中心Y", "底标高Z", "顶标高Z", "下方陆地最低Z", "下方陆地最高Z", "压水面积m2", "压水占比%", "出园面积m2", "异常判定"])
        w.writerows(support_rows)

    print(f"Objects overlapping water: {len(water_overlap_rows)} / {len(bldg_objs)}")
    total_w_ov = sum(r[5] for r in water_overlap_rows)
    print(f"Total building/wall footprint overlapping water: {total_w_ov:.1f} m2")
    for r in water_overlap_rows[:25]:
        print(f"  WATER_OV: {r[0]} | z0={r[3]} | water={r[5]}m2 ({r[6]}%) / fp={r[4]}m2 | {r[8]}")

    print(f"\nObjects with support anomalies (floating over water / sunk into land / outside park / above ground): {len(support_rows)}")
    for r in support_rows[:25]:
        print(f"  ANOMALY: {r[0]} | z0={r[3]} | {r[10]}")

    # Independent World-Space 3D BVH clash check (buildings + hills)
    clash_targets = bldg_objs + hill_objs
    wbvhs = {o.name: build_world_bvh(o) for o in clash_targets}
    wbboxes = {o.name: world_bbox(o) for o in clash_targets}
    world_clashes = []
    for i in range(len(clash_targets)):
        oi = clash_targets[i]
        bi = wbboxes[oi.name]
        for j in range(i + 1, len(clash_targets)):
            oj = clash_targets[j]
            bj = wbboxes[oj.name]
            if not (bi[0] + 0.01 < bj[1] and bj[0] + 0.01 < bi[1] and
                    bi[2] + 0.01 < bj[3] and bj[2] + 0.01 < bi[3] and
                    bi[4] + 0.01 < bj[5] and bj[4] + 0.01 < bi[5]):
                continue
            hits = wbvhs[oi.name].overlap(wbvhs[oj.name])
            if hits:
                ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                world_clashes.append((oi.name, oj.name, len(hits), round(ox, 3), round(oy, 3), round(oz, 3)))
    print(f"\nIndependent WORLD-SPACE 3D BVH clashes (eps=0.01m, {len(clash_targets)} bldg+hill objs): {len(world_clashes)}")
    for c in world_clashes[:20]:
        print(f"  3D_CLASH: {c}")

    # ============================================================
    # CHECK 3: FORTY SCENES TEMPLATE DETECTION
    # ============================================================
    print("\n=== CHECK 3: TEMPLATE & REPEATED GEOMETRY DETECTION ===")
    topo_groups = defaultdict(list)
    exact_dim_groups = defaultdict(list)
    scene_objs = defaultdict(list)

    for o in bldg_objs:
        x0, x1, y0, y1, z0, z1 = world_bbox(o)
        nv, nf = len(o.data.vertices), len(o.data.polygons)
        dx, dy, dz = round(x1-x0, 2), round(y1-y0, 2), round(z1-z0, 2)
        topo_groups[(nv, nf)].append((o.name, dx, dy, dz))
        exact_dim_groups[(nv, nf, dx, dy, dz)].append(o.name)
        parts = o.name.split("_")
        scene_key = parts[1] if len(parts) >= 2 else o.name
        scene_objs[scene_key].append((o.name, nv, nf, dx, dy, dz, round(0.5*(x0+x1), 1), round(0.5*(y0+y1), 1)))

    print("Top repeated (verts, faces) topologies:")
    for (nv, nf), items in sorted(topo_groups.items(), key=lambda kv: -len(kv[1]))[:15]:
        if len(items) >= 2:
            print(f"  topo ({nv}v, {nf}f): {len(items)} objects | e.g. {[x[0] for x in items[:6]]}")

    print("\nExact identical (verts, faces, dX, dY, dZ) groups (count >= 2):")
    for key, names in sorted(exact_dim_groups.items(), key=lambda kv: -len(kv[1]))[:20]:
        if len(names) >= 2:
            print(f"  exact {key}: {len(names)} objs -> {names[:8]}")

    tpl_rows = []
    for sk, items in sorted(scene_objs.items()):
        gate_info = []
        for it in items:
            if "院墙" in it[0] or "围墙" in it[0]:
                g = detect_wall_gate_side(bpy.data.objects[it[0]])
                gate_info.append(f"{it[0]}:{g}")
        tpl_rows.append([
            sk, len(items),
            "; ".join(f"{it[0]}({it[1]}v/{it[2]}f,{it[3]}x{it[4]}x{it[5]}m)" for it in items),
            "; ".join(gate_info)
        ])
    with (OUT_DIR / "独立复核_大黄_圆明园_四十景模板检测.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["景区/分组", "对象数", "构件详情(顶点数/面数,dXxdYxdZ)", "院墙开门方向"])
        w.writerows(tpl_rows)

    # ============================================================
    # CHECK 4: ORIENTATION, LAYOUT & SCALE
    # ============================================================
    print("\n=== CHECK 4: ORIENTATION & LAYOUT ===")
    zdgm = bpy.data.objects.get("YMY_正大光明殿")
    ref_x, ref_y = (0.0, 0.0)
    if zdgm:
        x0, x1, y0, y1, _, _ = world_bbox(zdgm)
        ref_x, ref_y = 0.5*(x0+x1), 0.5*(y0+y1)
        print(f"Reference 正大光明殿 center: ({ref_x:.2f}, {ref_y:.2f})")

    key_objs = [
        "YMY_大宫门", "YMY_正大光明殿", "YMY_圆明园殿", "YMY_奉三无私殿", "YMY_九洲清晏殿",
        "YMY_勤政亲贤_正殿", "YMY_镂月开云_主殿", "YMY_天然图画_主殿", "YMY_碧桐书院_主殿",
        "YMY_慈云普护_主殿", "YMY_上下天光_主殿", "YMY_杏花春馆_主殿", "YMY_坦坦荡荡_主殿",
        "YMY_茹古涵今_主殿", "YMY_长春仙馆_主殿", "YMY_万方安和_卍字殿", "YMY_淡泊宁静_田字房",
        "YMY_蓬岛瑶台_中岛主殿", "YMY_方壶胜境_中阁", "YMY_涵虚朗鉴_主殿", "YMY_山高水长_主楼",
        "YMY_含经堂_正殿", "YMY_海岳开襟_主阁", "YMY_西洋楼_谐奇趣", "YMY_西洋楼_海晏堂",
        "YMY_西洋楼_远瀛观", "YMY_西洋楼_大水法", "YMY_西洋楼_观水法",
        "YMY_绮春园_宫门", "YMY_迎晖殿", "YMY_正觉寺_三圣殿", "YMY_正觉寺_最上楼",
    ]
    layout_rows = []
    for k in key_objs:
        o = bpy.data.objects.get(k)
        if not o:
            print(f"  MISSING key obj: {k}")
            continue
        x0, x1, y0, y1, z0, z1 = world_bbox(o)
        cx, cy = 0.5*(x0+x1), 0.5*(y0+y1)
        dx_ref, dy_ref = cx - ref_x, cy - ref_y
        dist = math.hypot(dx_ref, dy_ref)
        # Azimuth from North clockwise
        az = (math.degrees(math.atan2(dx_ref, dy_ref)) + 360.0) % 360.0
        layout_rows.append([
            k, round(cx, 1), round(cy, 1), round(dx_ref, 1), round(dy_ref, 1),
            round(dist, 1), round(az, 1),
            round(x1-x0, 2), round(y1-y0, 2), round(z1-z0, 2)
        ])
    with (OUT_DIR / "独立复核_大黄_圆明园_方位与尺度.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["对象名", "世界X", "世界Y", "相对正大光明dX(东+)", "相对正大光明dY(北+)", "距正大光明m", "方位角(北0顺时针)", "宽dX", "深dY", "高dZ"])
        w.writerows(layout_rows)

    # Check gate directions of all courtyard walls
    gate_counter = Counter()
    for o in bldg_objs:
        if "院墙" in o.name or "围墙" in o.name:
            g = detect_wall_gate_side(o)
            gate_counter[g] += 1
    print("Courtyard wall gate openings summary:", dict(gate_counter))

    # ============================================================
    # CHECK 5: 远瀛观 (1783) & 西洋楼
    # ============================================================
    print("\n=== CHECK 5: 远瀛观 & 西洋楼 OBJECTS ===")
    for o in sorted(bldg_objs, key=lambda x: x.name):
        if any(kw in o.name for kw in ("远瀛观", "大水法", "观水法", "西洋楼")):
            x0, x1, y0, y1, z0, z1 = world_bbox(o)
            print(f"  {o.name}: center=({0.5*(x0+x1):.1f}, {0.5*(y0+y1):.1f}), size=({x1-x0:.2f}x{y1-y0:.2f}x{z1-z0:.2f}), z=[{z0:.2f},{z1:.2f}], {len(o.data.vertices)}v/{len(o.data.polygons)}f")

    print("\nAUDIT COMPLETE.")


if __name__ == "__main__":
    main()
