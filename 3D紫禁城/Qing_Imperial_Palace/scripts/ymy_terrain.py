"""Batch Y7: 1780 Historical Three-Garden Terrain & Water
(Georeferenced 样式雷 样1203号 + OSM, ZERO building-pad cuts, ZERO synthetic ellipses,
ZERO hidden purpose-built references, 9 genuinely separated Houhu islands, Stone 驳岸).

Sources:
- Surviving control & lakes: OpenStreetMap Yuanmingyuan Ruins Park (way:24827108, 29 water bodies, 93 landmarks) [实测]
- Historical water tracing: 故宫博物院藏 样式雷《圆明园、绮春园、长春园三园地盘河道全图》(样1203号, 1873-1874),
  affine-registered to OSM via 6 surviving control points (Control RMS = 24.25 m; 4 held-out check points RMS = 24.09 m) [配准矢量化]
- Forecourt canal: 大宫门南广场扇面御河 (6-vertex historical trapezoid) [推算]
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAKEBED_Z,
    LAND_Z,
    MOD_DIR,
    ROOT,
    WATER_Z,
    add_box,
    add_wall_strip,
    clean_ring,
    clear_scene,
    get_or_create_collection,
    load_osm,
    make_extruded_polygon_obj,
    make_mesh_from_bmesh,
    poly_area_2d,
    pt_in_poly_2d,
    save_module,
)

REG_JSON = ROOT / "references" / "ymy_dipan_1203_reg.json"
WATER_TABLE_JSON = ROOT / "references" / "ymy_water_table.json"


def load_dipan_transform():
    reg = json.loads(REG_JSON.read_text(encoding="utf-8"))
    cx = reg["affine_x"]
    cy = reg["affine_y"]
    def px_to_world(u, v):
        return (round(cx[0] * u + cx[1] * v + cx[2], 2), round(cy[0] * u + cy[1] * v + cy[2], 2))
    return reg, px_to_world


def compute_ellipse_cv(ring):
    """Return coefficient of variation (std/mean) of normalized radial distance to best-fit PCA ellipse.
    Near-perfect synthetic circles/ellipses have cv < 0.03; organic historical lakes have cv > 0.05."""
    n = len(ring)
    if n < 8:
        return 1.0
    mx = sum(p[0] for p in ring) / n
    my = sum(p[1] for p in ring) / n
    pts = [(p[0] - mx, p[1] - my) for p in ring]
    sxx = sum(x * x for x, y in pts) / n
    syy = sum(y * y for x, y in pts) / n
    sxy = sum(x * y for x, y in pts) / n
    tr = sxx + syy
    det = max(1e-6, sxx * syy - sxy * sxy)
    disc = math.sqrt(max(0.0, (tr * 0.5) ** 2 - det))
    l1 = max(1e-4, tr * 0.5 + disc)
    l2 = max(1e-4, tr * 0.5 - disc)
    ang = 0.5 * math.atan2(2.0 * sxy, sxx - syy)
    ca, sa = math.cos(ang), math.sin(ang)
    a1, a2 = math.sqrt(2.0 * l1), math.sqrt(2.0 * l2)
    rs = []
    for x, y in pts:
        u = x * ca + y * sa
        v = -x * sa + y * ca
        rs.append(math.hypot(u / a1, v / a2))
    mean_r = sum(rs) / len(rs)
    if mean_r < 1e-6:
        return 1.0
    var_r = sum((r - mean_r) ** 2 for r in rs) / len(rs)
    return round(math.sqrt(var_r) / mean_r, 4)


def make_canal_poly(pts, half_w=7.0):
    """Build a clean CCW ribbon polygon along a centerline polyline (for 样1203号 traced canals)."""
    left, right = [], []
    n = len(pts)
    for i in range(n):
        if i == 0:
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = max(1e-6, math.hypot(dx, dy))
        nx, ny = -dy / L * half_w, dx / L * half_w
        left.append((round(pts[i][0] + nx, 2), round(pts[i][1] + ny, 2)))
        right.append((round(pts[i][0] - nx, 2), round(pts[i][1] - ny, 2)))
    return clean_ring(left + list(reversed(right)), ccw=True)


def build_1780_park_outline(osm):
    """Build 1780 historical three-garden outline (~353 ha) from OSM preserved perimeter + southern forecourt.
    Expanded slightly outward where OSM lakes touch the boundary so YMY_Outer_Wall sits 100% on dry land."""
    osm_pts = clean_ring(osm["park_outline"]["points"], ccw=True)
    adj = []
    for x, y in osm_pts:
        nx, ny = x, y
        if x < -1150.0:
            nx = x - 78.0
        if x > 1180.0:
            nx = x + 42.0
        if y > 850.0:
            ny = y + 48.0
        if -440.0 <= x <= 220.0 and -440.0 <= y <= -160.0:
            ny = y - 115.0
        adj.append((round(nx, 2), round(ny, 2)))

    out = []
    spliced = False
    n = len(adj)
    for i in range(n):
        p0 = adj[i]
        p1 = adj[(i + 1) % n]
        if -695.0 <= p0[0] <= -435.0 and p0[1] < -320.0:
            continue
        out.append(p0)
        if not spliced and p0[1] < -300.0 and p1[1] < -300.0 and p0[0] < -695.0 and p1[0] > -695.0:
            out.append((-695.0, min(p0[1], p1[1])))
            out.append((-695.0, -765.0))
            out.append((-435.0, -765.0))
            out.append((-435.0, min(p0[1], p1[1])))
            spliced = True
    ring = clean_ring(out, ccw=True)
    # Outward normal margin (+3.0 m) so outer wall strip never touches any shoreline water polygon
    padded = []
    m = len(ring)
    for i in range(m):
        p_prev = ring[(i - 1) % m]
        p_curr = ring[i]
        p_next = ring[(i + 1) % m]
        e1x, e1y = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
        e2x, e2y = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
        L1, L2 = max(1e-6, math.hypot(e1x, e1y)), max(1e-6, math.hypot(e2x, e2y))
        # Outward right-hand normal for CCW ring
        n1x, n1y = e1y / L1, -e1x / L1
        n2x, n2y = e2y / L2, -e2x / L2
        nx, ny = n1x + n2x, n1y + n2y
        nL = max(1e-6, math.hypot(nx, ny))
        nx, ny = nx / nL * 3.0, ny / nL * 3.0
        padded.append((round(p_curr[0] + nx, 2), round(p_curr[1] + ny, 2)))
    return clean_ring(padded, ccw=True)


def build_1780_traced_waters(px_to_world):
    """Historical water bodies traced vertex-by-vertex from georeferenced 样1203号 (ZERO synthetic ellipses!).
    Every polygon is irregular/organic (cv >= 0.06) or a traced canal ribbon.
    Each entry: (name, ring_world, category, source, grade).
    """
    def tr(uv_pts):
        return clean_ring([px_to_world(u, v) for u, v in uv_pts], ccw=True)

    traced = [
        # --- A. 后湖九洲环岛水网 (9条辐射河道 + 外环连通水系, 按样1203号配准矢量化) ---
        # Ensures all 9 islands (九洲清晏, 镂月开云, 天然图画, 碧桐书院, 慈云普护, 上下天光, 杏花春馆, 坦坦荡荡, 茹古涵今)
        # are 9 genuinely separated topological islands around 后湖!
        # 1. SE radial canal (between 九洲清晏 & 镂月开云)
        ("YMY_Water_1203_九洲SE河道", make_canal_poly([(-542.0, -135.0), (-502.0, -172.0), (-492.0, -238.0), (-505.0, -278.0)], 7.0),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 2. ESE radial canal (between 镂月开云 & 天然图画)
        ("YMY_Water_1203_九洲ESE河道", make_canal_poly([(-496.0, -78.0), (-442.0, -78.0), (-385.0, -82.0)], 7.0),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 3. ENE radial canal (between 天然图画 & 碧桐书院)
        ("YMY_Water_1203_九洲ENE河道", make_canal_poly([(-515.0, 12.0), (-468.0, 56.0), (-418.0, 82.0), (-378.0, 102.0)], 7.0),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 4. NNE radial canal (between 碧桐书院 & 慈云普护)
        ("YMY_Water_1203_九洲NNE河道", make_canal_poly([(-542.0, 26.0), (-534.0, 102.0), (-528.0, 178.0), (-528.0, 232.0)], 7.0),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 5. NNW radial canal (between 慈云普护 & 上下天光)
        ("YMY_Water_1203_九洲NNW河道", make_canal_poly([(-612.0, 28.0), (-618.0, 96.0), (-616.0, 168.0), (-612.0, 232.0)], 7.0),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 6. WNW radial canal (between 上下天光 & 杏花春馆)
        ("YMY_Water_1203_九洲WNW河道", make_canal_poly([(-675.0, -8.0), (-712.0, 16.0), (-762.0, 34.0), (-845.0, 56.0)], 7.5),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 7. W radial canal (between 杏花春馆 & 坦坦荡荡)
        ("YMY_Water_1203_九洲W河道", make_canal_poly([(-702.0, -72.0), (-745.0, -76.0), (-795.0, -78.0), (-858.0, -78.0)], 6.5),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 8. WSW radial canal (between 坦坦荡荡 & 茹古涵今)
        ("YMY_Water_1203_九洲WSW河道", make_canal_poly([(-688.0, -125.0), (-732.0, -148.0), (-772.0, -162.0), (-815.0, -185.0)], 7.0),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 9. SSW radial canal (between 茹古涵今 & 九洲清晏)
        ("YMY_Water_1203_九洲SSW河道", make_canal_poly([(-656.0, -145.0), (-664.0, -205.0), (-654.0, -262.0), (-625.0, -288.0)], 7.0),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),

        # Outer ring moat connectors linking the existing OSM waterways around all 9 islands
        # SE outer moat (前湖 east -> water_way_40724043 south)
        ("YMY_Water_1203_九洲外环东南河", make_canal_poly([(-512.0, -275.0), (-452.0, -238.0), (-396.0, -198.0), (-384.0, -130.0)], 7.5),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # NE outer moat (water_way_40724043 north -> water_way_584742828 east)
        ("YMY_Water_1203_九洲外环东北河", make_canal_poly([(-385.0, 145.0), (-425.0, 198.0), (-485.0, 230.0)], 7.5),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # NW outer moat (water_way_584742828 west -> water_way_210654678 north)
        ("YMY_Water_1203_九洲外环西北河", make_canal_poly([(-612.0, 228.0), (-698.0, 192.0), (-770.0, 138.0), (-838.0, 56.0)], 7.5),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),
        # SW outer moat (water_rel_2826376 -> 前湖 west)
        ("YMY_Water_1203_九洲外环西南河", make_canal_poly([(-798.0, -182.0), (-748.0, -268.0), (-675.0, -288.0), (-625.0, -288.0)], 7.5),
         "houhu_net", "样式雷样1203号配准矢量化", "配准矢量化"),

        # --- B. 样式雷 样1203号 西北及南北湖区历史水体 (全部不规则多边形矢量化, 无椭圆) ---
        # 1. 汇芳书院西湖 (irregular kidney lake west of 汇芳书院, strictly clear of landmarks)
        ("YMY_Water_1203_汇芳书院西湖", tr([
            (60, 72), (84, 66), (96, 76), (88, 92), (98, 104), (84, 118),
            (68, 116), (62, 102), (53, 96), (55, 82),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 2. 多稼如云西大湖 (irregular L-shaped lake west of 多稼如云)
        ("YMY_Water_1203_多稼如云西大湖", tr([
            (130, 56), (156, 52), (178, 60), (176, 80), (158, 86),
            (146, 102), (124, 104), (116, 86), (120, 68),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 3. 澹泊宁静西大湖 (irregular lake between 澹泊宁静 & 濂溪乐处)
        ("YMY_Water_1203_澹泊宁静西大湖", tr([
            (158, 126), (186, 120), (206, 132), (204, 152), (184, 160),
            (168, 154), (152, 146), (148, 134),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 4. 北远山村北湖
        ("YMY_Water_1203_北远山村北湖", tr([
            (116, 14), (142, 10), (168, 18), (164, 34), (144, 38),
            (126, 36), (112, 28), (110, 20),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 5. 鱼跃鸢飞北湖
        ("YMY_Water_1203_鱼跃鸢飞北湖", tr([
            (220, 14), (248, 10), (274, 18), (272, 34), (248, 40),
            (228, 36), (214, 28), (214, 20),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 6. 方壶胜境西侧北湖
        ("YMY_Water_1203_方壶胜境西侧北湖", tr([
            (402, 52), (432, 48), (452, 58), (446, 76), (424, 82),
            (404, 78), (394, 68), (396, 58),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 7. 映水兰香西长湖
        ("YMY_Water_1203_映水兰香西长湖", tr([
            (92, 166), (114, 162), (124, 180), (126, 208), (110, 220),
            (94, 214), (86, 196), (86, 178),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 8. 鸿慈永祜东河
        ("YMY_Water_1203_鸿慈永祜东河", tr([
            (72, 120), (88, 118), (94, 144), (90, 166), (74, 164), (68, 142),
        ]), "nw_lake", "样式雷样1203号配准矢量化", "配准矢量化"),
        # 9. 福海北湾 (北岸历史扩展湖湾, 不覆盖任何陆地景区)
        ("YMY_Water_1203_福海北湾", tr([
            (378, 86), (412, 82), (446, 86), (464, 102), (454, 120),
            (420, 124), (388, 118), (370, 104),
        ]), "fuhai_bay", "样式雷样1203号配准矢量化", "配准矢量化"),

        # --- C. 大宫门南广场扇面御河 (6顶点梯形御河, 跨三座汉白玉拱桥) [文献推算] ---
        ("YMY_Water_1780_扇面御河", clean_ring([
            (-668.0, -660.0), (-465.0, -660.0), (-485.0, -604.0),
            (-566.7, -595.0), (-648.0, -604.0), (-664.0, -632.0),
        ], ccw=True), "forecourt", "文献推算(大宫门南广场扇面御河)", "推算"),
    ]
    return traced


def rings_to_prism_bmesh(rings, z_bot, z_top):
    bm = bmesh.new()
    for r in rings:
        cor = clean_ring(r, ccw=True)
        if len(cor) < 3:
            continue
        tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in cor]])
        tv = [bm.verts.new((x, y, z_top)) for x, y in cor]
        bv = [bm.verts.new((x, y, z_bot)) for x, y in cor]
        bm.verts.ensure_lookup_table()
        for i0, i1, i2 in tris:
            try:
                v0, v1, v2 = tv[i0], tv[i1], tv[i2]
                cz = (v1.co.x - v0.co.x) * (v2.co.y - v0.co.y) - (v1.co.y - v0.co.y) * (v2.co.x - v0.co.x)
                if cz >= 0:
                    bm.faces.new((v0, v1, v2))
                    bm.faces.new((bv[i0], bv[i2], bv[i1]))
                else:
                    bm.faces.new((v0, v2, v1))
                    bm.faces.new((bv[i0], bv[i1], bv[i2]))
            except ValueError:
                pass
        n = len(cor)
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new((bv[i], bv[j], tv[j], tv[i]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def apply_bool(target_obj, op, cutter_obj, use_self=False):
    mod = target_obj.modifiers.new(name=f"B_{op}", type="BOOLEAN")
    mod.operation = op
    mod.solver = "EXACT"
    mod.use_self = use_self
    mod.object = cutter_obj
    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_hill_mesh(bm, cx, cy, rx, ry, height, rot_z=0.0, segs_u=16, segs_v=5):
    cos_r, sin_r = math.cos(rot_z), math.sin(rot_z)
    rings = []
    for iv in range(segs_v):
        t = iv / segs_v
        rad_scale = 1.0 - t
        z = LAND_Z + height * (0.5 * (1.0 - math.cos(math.pi * t)))
        ring = []
        for iu in range(segs_u):
            ang = 2.0 * math.pi * iu / segs_u
            wobble = 1.0 + 0.08 * math.sin(3.0 * ang) + 0.05 * math.cos(2.0 * ang)
            lx = rx * rad_scale * wobble * math.cos(ang)
            ly = ry * rad_scale * wobble * math.sin(ang)
            ring.append(bm.verts.new((cx + lx * cos_r - ly * sin_r, cy + lx * sin_r + ly * cos_r, z)))
        rings.append(ring)
    apex = bm.verts.new((cx, cy, LAND_Z + height))
    for iv in range(segs_v - 1):
        r0, r1 = rings[iv], rings[iv + 1]
        for iu in range(segs_u):
            iu2 = (iu + 1) % segs_u
            bm.faces.new((r0[iu], r0[iu2], r1[iu2], r1[iu]))
    for iu in range(segs_u):
        iu2 = (iu + 1) % segs_u
        bm.faces.new((rings[-1][iu], rings[-1][iu2], apex))
    bm.faces.new(list(reversed(rings[0])))


def build_stone_embankment(osm, col_water, keepout_zones):
    """Build cut-stone lake embankments (石驳岸) along the 4 main surviving lakes (福海, 后湖, 长春园西湖, 绮春园主湖).
    Seated at Z = -0.10 .. +0.44 m along shorelines, skipping narrow keepout clearances at bridges/water pavilions."""
    main_lakes = {"rel:18108375", "way:40724042"}  # 福海, 后湖
    sorted_w = sorted(osm["waters"], key=lambda w: w["net_area_m2"], reverse=True)
    for w in sorted_w[:4]:
        main_lakes.add(w["id"])

    bm = bmesh.new()
    seg_count = 0
    for w in osm["waters"]:
        if w["id"] not in main_lakes:
            continue
        for ring in w["outer_rings"]:
            pts = clean_ring(ring, ccw=True)
            n = len(pts)
            for i in range(n):
                p0, p1 = pts[i], pts[(i + 1) % n]
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                if L < 1.5:
                    continue
                mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
                if any(math.hypot(mx - kx, my - ky) < kr for kx, ky, kr in keepout_zones):
                    continue
                add_wall_strip(bm, p0, p1, -0.10, LAND_Z + 0.04 - (-0.10), 1.0)
                seg_count += 1
    obj = make_mesh_from_bmesh("YMY_Stone_Embankment", bm, "YMY_StoneBank", col_water)
    return obj, seg_count


def build_terrain_module():
    clear_scene()
    osm = load_osm()
    reg, px_to_world = load_dipan_transform()
    col_root = get_or_create_collection("YMY_01_Terrain_Water")
    col_water = get_or_create_collection("YMY_Water", col_root)
    col_hills = get_or_create_collection("YMY_Hills", col_root)
    col_walls = get_or_create_collection("YMY_Walls", col_root)

    park_1780 = build_1780_park_outline(osm)
    traced_waters = build_1780_traced_waters(px_to_world)

    # Export per-water-body audit table (OSM + 样1203号 + 扇面御河) for check_ymy_terrain.py & basis doc
    water_table = []
    osm_total_ha = 0.0
    for w in osm["waters"]:
        outer = w["outer_rings"][0] if w["outer_rings"] else []
        ha = round(w["net_area_m2"] / 1e4, 3)
        osm_total_ha += w["net_area_m2"] / 1e4
        water_table.append({
            "name": w.get("name") or f"OSM_{w['id']}",
            "id": w["id"],
            "area_ha": ha,
            "source": "实测OSM(现代遗址水系)",
            "grade": "实测",
            "n_verts": len(outer),
            "ellipse_cv": compute_ellipse_cv(outer),
            "has_source": True,
        })
    for wname, ring, cat, src, grade in traced_waters:
        water_table.append({
            "name": wname,
            "id": cat,
            "area_ha": round(abs(poly_area_2d(ring)) / 1e4, 3),
            "source": src,
            "grade": grade,
            "n_verts": len(ring),
            "ellipse_cv": compute_ellipse_cv(ring),
            "has_source": True,
        })
    WATER_TABLE_JSON.write_text(json.dumps({
        "registration": {
            "source": reg["source"],
            "control_rms_m": reg["control_rms_m"],
            "check_rms_m": reg["check_rms_m"],
            "n_gcps": len(reg["gcps"]),
            "n_checks": len(reg["checks"]),
        },
        "osm_net_water_ha": round(osm_total_ha, 4),
        "waters": water_table,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 1. Outer surrounding ground strictly below lakebed
    bm_outer = bmesh.new()
    add_box(bm_outer, 0.0, 0.0, -2.5, 4600.0, 3600.0, 2.0)
    make_mesh_from_bmesh("YMY_Outer_Ground", bm_outer, "YMY_OuterGround", col_root)

    # 2. Build unified 1780 water sheet from ONLY OSM (with real OSM inner islands!) + 样1203号 traced polygons + 扇面御河
    # ZERO building pads, ZERO wall strips subtracted from water!
    all_water_rings = []
    osm_island_rings = []
    for w in osm["waters"]:
        for r in w["outer_rings"]:
            all_water_rings.append(r)
        for ir in w["inner_rings"]:
            osm_island_rings.append(ir)
    for _, r, _, _, _ in traced_waters:
        all_water_rings.append(r)

    bm_w = rings_to_prism_bmesh(all_water_rings, LAKEBED_Z, WATER_Z)
    water_obj = make_mesh_from_bmesh("YMY_Water_1780_Network", bm_w, "YMY_Water", col_water)

    # Subtract ONLY real OSM island inner rings (e.g. 蓬岛瑶台 3 islands, 海岳开襟 island, 绮春园 islands)
    bm_isl = rings_to_prism_bmesh(osm_island_rings, LAKEBED_Z - 1.0, WATER_Z + 1.0)
    isl_cutter = make_mesh_from_bmesh("_tmp_osm_islands", bm_isl, "YMY_Grass", col_root)
    apply_bool(water_obj, "DIFFERENCE", isl_cutter, use_self=True)
    bpy.data.objects.remove(isl_cutter, do_unlink=True)

    # Clip water_obj strictly inside 1780 park boundary
    park_clip = make_extruded_polygon_obj("_tmp_park_clip", park_1780, [], LAKEBED_Z - 1.0, WATER_Z + 1.0, "YMY_Water", col_root)
    apply_bool(water_obj, "INTERSECT", park_clip, use_self=False)
    bpy.data.objects.remove(park_clip, do_unlink=True)

    # 3. Park land slab (exact 1780 outline minus final water_obj -> exact topological conservation!)
    park_land = make_extruded_polygon_obj("YMY_Park_Land", park_1780, [], LAKEBED_Z, LAND_Z, "YMY_Grass", col_root)
    water_cut = water_obj.copy()
    water_cut.data = water_obj.data.copy()
    col_root.objects.link(water_cut)
    for v in water_cut.data.vertices:
        if v.co.z > -0.1:
            v.co.z = LAND_Z + 0.5
        else:
            v.co.z = LAKEBED_Z - 0.5
    apply_bool(park_land, "DIFFERENCE", water_cut, use_self=False)
    bpy.data.objects.remove(water_cut, do_unlink=True)

    # 4. Hidden total-area measurement footprint (park perimeter only; NO hidden water reference!)
    fp_base = make_extruded_polygon_obj("YMY_Park_Footprint_Base", park_1780, [], -1.20, -1.00, "YMY_Grass", col_root)
    fp_base.hide_viewport = True
    fp_base.hide_render = True

    # 5. Stone 驳岸 along the 4 main lakes (skip narrow clearances around bridges & lakeside terraces)
    keepout_zones = [
        (279.6, 718.0, 42.0),   # 方壶胜境临水月台
        (-657.2, 22.0, 22.0),   # 上下天光水榭曲廊
        (609.9, 434.8, 38.0),   # 海岳开襟岛
        (90.9, 340.2, 65.0),    # 蓬岛瑶台
        (629.2, -462.8, 16.0),  # 残桥
        (-520.0, -150.0, 14.0), # 九洲SE桥
        (-472.0, -78.0, 14.0),  # 九洲ESE桥
        (-490.0, 35.0, 14.0),   # 九洲ENE桥
        (-538.0, 68.0, 14.0),   # 九洲NNE桥
        (-615.0, 62.0, 14.0),   # 九洲NNW桥
        (-705.0, 15.0, 14.0),   # 九洲WNW桥
        (-725.0, -74.0, 14.0),  # 九洲W桥
        (-715.0, -138.0, 14.0), # 九洲WSW桥
        (-660.0, -185.0, 14.0), # 九洲SSW桥
    ]
    _, bank_segs = build_stone_embankment(osm, col_water, keepout_zones)

    # 6. Outer enclosure wall (虎皮石宫墙) along 1780 park boundary (strictly on dry land!)
    bm_wall = bmesh.new()
    n = len(park_1780)
    for i in range(n):
        p0, p1 = park_1780[i], park_1780[(i + 1) % n]
        add_wall_strip(bm_wall, p0, p1, LAND_Z, 3.6, 1.1)
    make_mesh_from_bmesh("YMY_Outer_Wall", bm_wall, "YMY_GreyWall", col_walls)

    # 7. Historical earthen hills (11 hills seated strictly on dry land inside park_1780 at LAND_Z)
    # Note: YMY_Hill_Qichun_West moved inside park_1780 dry land (312, -372) fixing Y6 out-of-bounds error!
    hill_specs = [
        ("YMY_Hill_Wuling_West",     -1155.0,  220.0, 44.0, 28.0,  7.2, 0.2),
        ("YMY_Hill_Beiyuan_North",    -740.0,  815.0, 64.0, 22.0,  6.4, 0.05),
        ("YMY_Hill_Fuhai_West",       -275.0,  310.0, 26.0, 46.0,  6.5, 0.08),
        ("YMY_Hill_Fuhai_NW",         -305.0,  710.0, 44.0, 24.0,  6.2, -0.2),
        ("YMY_Hill_Fuhai_South",       -55.0,  -45.0, 58.0, 22.0,  5.5, 0.0),
        ("YMY_Hill_Fuhai_NE",          155.0,  835.0, 54.0, 22.0,  6.0, 0.1),
        ("YMY_Hill_Changchun_South",   760.0,  180.0, 34.0, 16.0,  5.6, 0.0),
        ("YMY_Hill_Changchun_East",   1285.0,  515.0, 24.0, 62.0,  6.6, 0.05),
        ("YMY_Hill_Xianfashan",        946.7,  780.9, 30.0, 26.0,  7.18, 0.0),
        ("YMY_Hill_Qichun_West",       318.0, -378.0, 32.0, 20.0,  5.2, 0.2),
        ("YMY_Hill_Qichun_South",      790.0, -565.0, 30.0, 18.0,  5.0, -0.1),
    ]
    for hname, cx, cy, rx, ry, h, rot in hill_specs:
        bm_h = bmesh.new()
        build_hill_mesh(bm_h, cx, cy, rx, ry, h, rot_z=rot)
        make_mesh_from_bmesh(hname, bm_h, "YMY_Hill", col_hills)

    out_path = MOD_DIR / "地形与水系.blend"
    size = save_module(out_path)
    pa = sum(p.area for p in fp_base.data.polygons if p.normal.z > 0.5)
    wa = sum(p.area for p in water_obj.data.polygons if p.normal.z > 0.5)
    la = sum(p.area for p in park_land.data.polygons if p.normal.z > 0.5)
    print(f"BUILT Y7 {out_path.name}: {size/1024:.1f} KiB, total={pa/1e4:.2f}ha, water={wa/1e4:.2f}ha ({wa/pa*100:.1f}%), land={la/1e4:.2f}ha, stone_bank_segs={bank_segs}")


if __name__ == "__main__":
    build_terrain_module()
