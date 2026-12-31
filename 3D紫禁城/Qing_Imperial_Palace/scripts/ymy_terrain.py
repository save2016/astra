"""Batch Y1: Build OSM-registered terrain, 29 water bodies + 17 islands, outer/partition walls, and grounded hills."""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAKEBED_Z,
    LAND_Z,
    MOD_DIR,
    WATER_Z,
    add_box,
    add_wall_strip,
    clean_ring,
    clear_scene,
    get_or_create_collection,
    load_osm,
    make_extruded_polygon_obj,
    make_mesh_from_bmesh,
    merge_part_bmeshes,
    poly_area_2d,
    pt_in_poly_2d,
    save_module,
)


def rings_bbox_overlap(r1, r2, pad=0.0):
    x1 = [p[0] for p in r1]; y1 = [p[1] for p in r1]
    x2 = [p[0] for p in r2]; y2 = [p[1] for p in r2]
    return not (max(x1) + pad < min(x2) or max(x2) + pad < min(x1) or max(y1) + pad < min(y2) or max(y2) + pad < min(y1))


def segs_intersect(a, b, c, d):
    def ccw(p1, p2, p3):
        return (p3[1] - p1[1]) * (p2[0] - p1[0]) > (p2[1] - p1[1]) * (p3[0] - p1[0])
    return (ccw(a, c, d) != ccw(b, c, d)) and (ccw(a, b, c) != ccw(a, b, d))


def rings_intersect_or_contain(r1, r2):
    if not rings_bbox_overlap(r1, r2):
        return False
    # Check vertex containment
    if pt_in_poly_2d(r1[0][0], r1[0][1], r2) or pt_in_poly_2d(r2[0][0], r2[0][1], r1):
        return True
    # Check edge intersections
    n1, n2 = len(r1), len(r2)
    for i in range(n1):
        a, b = r1[i], r1[(i + 1) % n1]
        for j in range(n2):
            if segs_intersect(a, b, r2[j], r2[(j + 1) % n2]):
                return True
    return False


def build_hill_mesh(bm, cx, cy, rx, ry, height, rot_z=0.0, segs_u=16, segs_v=5):
    """Build a smooth garden hill whose base ring sits strictly flat at LAND_Z (zero subterranean protrusion)."""
    cos_r = math.cos(rot_z)
    sin_r = math.sin(rot_z)
    rings = []
    for iv in range(segs_v):
        t = iv / segs_v  # 0 at base, approaches 1 near peak
        rad_scale = 1.0 - t
        # Smooth cosine bell profile
        z = LAND_Z + height * (0.5 * (1.0 - math.cos(math.pi * t)))
        ring = []
        for iu in range(segs_u):
            ang = 2.0 * math.pi * iu / segs_u
            # Gentle organic undulation in radius (keeps base strictly on LAND_Z)
            wobble = 1.0 + 0.08 * math.sin(3.0 * ang) + 0.05 * math.cos(2.0 * ang)
            lx = rx * rad_scale * wobble * math.cos(ang)
            ly = ry * rad_scale * wobble * math.sin(ang)
            wx = cx + lx * cos_r - ly * sin_r
            wy = cy + lx * sin_r + ly * cos_r
            ring.append(bm.verts.new((wx, wy, z)))
        rings.append(ring)

    apex = bm.verts.new((cx, cy, LAND_Z + height))
    # Side quads
    for iv in range(segs_v - 1):
        r0 = rings[iv]
        r1 = rings[iv + 1]
        for iu in range(segs_u):
            iu2 = (iu + 1) % segs_u
            bm.faces.new((r0[iu], r0[iu2], r1[iu2], r1[iu]))
    # Top cap triangles
    top_r = rings[-1]
    for iu in range(segs_u):
        iu2 = (iu + 1) % segs_u
        bm.faces.new((top_r[iu], top_r[iu2], apex))
    # Flat bottom cap at LAND_Z so mesh is watertight
    bm.faces.new(list(reversed(rings[0])))


def build_terrain_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_01_Terrain_Water")
    col_water = get_or_create_collection("YMY_Water", col_root)
    col_islands = get_or_create_collection("YMY_Islands", col_root)
    col_hills = get_or_create_collection("YMY_Hills", col_root)
    col_walls = get_or_create_collection("YMY_Walls", col_root)

    park_pts = clean_ring(osm["park_outline"]["points"], ccw=True)
    waters = osm["waters"]

    # 1. Outer surrounding ground plane strictly below lakebed so nothing clips
    bm_outer = bmesh.new()
    add_box(bm_outer, 0.0, 0.0, -2.5, 4200.0, 3200.0, 2.0)  # Z[-2.5 .. -0.5]
    make_mesh_from_bmesh("YMY_Outer_Ground", bm_outer, "YMY_OuterGround", col_root)

    # 2. Build all 29 OSM water bodies (exact outer + inner island holes) at Z[LAKEBED_Z .. WATER_Z]
    #    and select non-overlapping water outer rings strictly inside park_pts to cut recessed basins in YMY_Park_Land
    safe_holes = []
    extra_cutters = []
    island_idx = 0
    for idx, w in enumerate(waters):
        wid = w["id"].replace(":", "_")
        wname = w["name"]
        obj_name = f"YMY_Water_{idx:02d}_{wname}" if not wname.startswith("water_") else f"YMY_Water_{idx:02d}_{wid}"
        # Build each outer ring with its inner rings
        for r_i, oring in enumerate(w["outer_rings"]):
            cor = clean_ring(oring, ccw=True)
            if len(cor) < 3:
                continue
            inners = w["inner_rings"] if r_i == 0 else []
            suffix = "" if r_i == 0 else f"_p{r_i}"
            make_extruded_polygon_obj(obj_name + suffix, cor, inners, LAKEBED_Z, WATER_Z, "YMY_Water", col_water)

            # Build raised island slabs for every inner ring (Z[LAKEBED_Z .. LAND_Z])
            for h_i, iring in enumerate(inners):
                cir = clean_ring(iring, ccw=True)
                if len(cir) >= 3:
                    island_idx += 1
                    make_extruded_polygon_obj(
                        f"YMY_Island_{island_idx:02d}_{wname}_{h_i+1}",
                        cir, [], LAKEBED_Z, LAND_Z, "YMY_Grass", col_islands,
                    )

            # Test if this water outer ring is strictly inside park_pts and disjoint from previous holes
            all_in = all(pt_in_poly_2d(p[0], p[1], park_pts) for p in cor)
            if all_in and not any(rings_intersect_or_contain(cor, h) for h in safe_holes):
                safe_holes.append(cor)
            else:
                extra_cutters.append(cor)

    # 3. Park land slab (exact 102-pt OSM outline, with ALL 29 recessed water basins punched out!)
    #    Top surface strictly at LAND_Z (+0.40 m), bottom at LAKEBED_Z (-0.50 m)
    park_land = make_extruded_polygon_obj("YMY_Park_Land", park_pts, safe_holes, LAKEBED_Z, LAND_Z, "YMY_Grass", col_root)
    for c_idx, cor in enumerate(extra_cutters):
        cutter = make_extruded_polygon_obj(f"_tmp_cutter_{c_idx}", cor, [], LAKEBED_Z - 0.5, LAND_Z + 0.5, "YMY_Water", col_root)
        if cutter is None:
            continue
        mod = park_land.modifiers.new(name=f"Cut_{c_idx}", type="BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cutter
        bpy.context.view_layer.objects.active = park_land
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)

    # Also build exact park outline reference slab underneath (Z[-0.55..-0.50]) so total park footprint is directly measurable
    make_extruded_polygon_obj("YMY_Park_Footprint_Base", park_pts, [], -0.55, LAKEBED_Z, "YMY_StoneBank", col_root)

    # 4. Three-garden outer perimeter palace wall following exact 102-vertex OSM park outline
    #    Leave openings for major palace gates: 大宫门 (~(-566,-560)), 绮春园宫门 (~(520,-750)), 长春园东门 (~(1250,790))
    gate_openings = [
        (-566.0, -580.0, 28.0),  # 大宫门南口
        (560.0, -860.0, 28.0),   # 绮春园宫门南口
        (1250.0, 792.0, 24.0),   # 长春园东门
    ]
    wall_parts = {"YMY_RedWall": bmesh.new(), "YMY_GreyTile": bmesh.new()}
    n_p = len(park_pts)
    for i in range(n_p):
        p0 = park_pts[i]
        p1 = park_pts[(i + 1) % n_p]
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        if any(math.hypot(mx - gx, my - gy) < gr for gx, gy, gr in gate_openings):
            continue
        add_wall_strip(wall_parts["YMY_RedWall"], p0, p1, LAND_Z, 3.8, 1.0)
        add_wall_strip(wall_parts["YMY_GreyTile"], p0, p1, LAND_Z + 3.8, 0.28, 1.3)
    merge_part_bmeshes("YMY_Outer_Wall", wall_parts, col_walls)

    # 5. Internal partition walls separating 圆明园 / 长春园 / 绮春园 (with gate & canal openings)
    part_walls = {"YMY_RedWall": bmesh.new(), "YMY_GreyTile": bmesh.new()}
    # 圆明园 - 长春园 dividing wall (east of 福海, X ≈ 385, split around water channels)
    for y0, y1 in [(135.0, 290.0), (350.0, 480.0), (620.0, 700.0), (775.0, 910.0)]:
        add_wall_strip(part_walls["YMY_RedWall"], (385.0, y0), (385.0, y1), LAND_Z, 3.4, 0.85)
        add_wall_strip(part_walls["YMY_GreyTile"], (385.0, y0), (385.0, y1), LAND_Z + 3.4, 0.25, 1.1)
    # 圆明园/长春园 - 绮春园 dividing wall (Y ≈ 115, split around water channels)
    for x0, x1 in [(-280.0, -140.0), (160.0, 310.0), (430.0, 560.0), (720.0, 880.0)]:
        add_wall_strip(part_walls["YMY_RedWall"], (x0, 115.0), (x1, 115.0), LAND_Z, 3.4, 0.85)
        add_wall_strip(part_walls["YMY_GreyTile"], (x0, 115.0), (x1, 115.0), LAND_Z + 3.4, 0.25, 1.1)
    merge_part_bmeshes("YMY_Partition_Walls", part_walls, col_walls)

    # 6. Grounded garden hills (堆山) — every hill strictly seated at LAND_Z (+0.40 m), placed on land away from lakes & core buildings
    #    Format: (name, cx, cy, rx, ry, height, rot_z)
    hill_specs = [
        ("YMY_Hill_Shoushan",         -566.0, -298.0, 38.0, 14.0,  3.8, 0.0),    # 寿山（正大光明与九洲清晏间屏山）
        ("YMY_Hill_Houhu_North",      -610.0,  160.0, 68.0, 26.0,  5.8, 0.1),    # 后湖北岸土山
        ("YMY_Hill_Xifeng_Xiuse",     -815.0,  220.0, 55.0, 32.0,  7.2, -0.2),   # 西峰秀色土山
        ("YMY_Hill_Wuling_West",     -1020.0,  180.0, 60.0, 38.0,  7.5, 0.3),    # 西北园山
        ("YMY_Hill_Beiyuan_North",    -760.0,  790.0, 80.0, 32.0,  6.5, 0.05),   # 北远山村北屏山
        ("YMY_Hill_Fuhai_West",       -245.0,  360.0, 38.0, 75.0,  6.8, 0.08),   # 福海西岸土山
        ("YMY_Hill_Fuhai_NW",         -295.0,  680.0, 55.0, 35.0,  6.2, -0.25),  # 廓然大公北土山
        ("YMY_Hill_Fuhai_South",       -55.0,  -45.0, 75.0, 28.0,  5.5, 0.0),    # 福海南岸土山
        ("YMY_Hill_Fuhai_NE",          160.0,  820.0, 65.0, 26.0,  6.0, 0.1),    # 福海北岸方壶胜境西土山
        ("YMY_Hill_Changchun_South",   730.0,  120.0, 65.0, 28.0,  5.8, 0.0),    # 长春园南屏山
        ("YMY_Hill_Changchun_East",   1135.0,  460.0, 35.0, 85.0,  6.8, 0.05),   # 长春园东岸土山
        ("YMY_Hill_Xianfashan",        946.7,  780.9, 32.0, 28.0,  7.5, 0.0),    # 西洋楼线法山（OSM实测点位）
        ("YMY_Hill_Qichun_West",       240.0, -490.0, 55.0, 32.0,  5.4, 0.2),    # 绮春园西土山
        ("YMY_Hill_Qichun_South",      760.0, -680.0, 62.0, 28.0,  5.0, -0.1),   # 绮春园南土山
    ]
    for hname, cx, cy, rx, ry, h, rot in hill_specs:
        bm_h = bmesh.new()
        build_hill_mesh(bm_h, cx, cy, rx, ry, h, rot_z=rot)
        make_mesh_from_bmesh(hname, bm_h, "YMY_Hill", col_hills)

    out_path = MOD_DIR / "地形与水系.blend"
    size = save_module(out_path)
    print(f"BUILT {out_path.name}: {size/1024:.1f} KiB, waters={len(waters)}, holes_cut={len(safe_holes)}+{len(extra_cutters)}, islands={island_idx}, hills={len(hill_specs)}")


if __name__ == "__main__":
    build_terrain_module()
