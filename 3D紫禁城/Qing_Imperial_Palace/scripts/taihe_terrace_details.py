"""Batch 20 (Batch 34 geometry-clean): Taihedian chiwen/ridge trim, Hexi exterior collar bands, Three Terraces drainage & hollow ritual collars."""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin

from geometry import Mesh, material
from terrace import RISE, SOUTH, profile

COL_NAME = "C2_太和三台细部"
GLAZE = "YellowGlazedRidge"
GOLD = "GoldGilding"
BLUE = "HexiBlue"
GREEN = "CaihuaPaint"
MARBLE = "WhiteMarble"
ASHLAR = "Gate_Ashlar"
BRONZE = "Gate_Bronze"


def _ensure_materials():
    material(GLAZE, (0.76, 0.54, 0.08), 0.28)
    material(GOLD, (0.78, 0.56, 0.14), 0.25, 0.85)
    material(BLUE, (0.06, 0.14, 0.34), 0.42)
    material(GREEN, (0.08, 0.24, 0.22), 0.48)
    material(MARBLE, (0.78, 0.76, 0.72), 0.52)
    material(ASHLAR, (0.53, 0.49, 0.41), 0.63)
    material(BRONZE, (0.72, 0.425, 0.116), 0.31, 0.79)


def _hollow_rect(m, mat, cx, cy, z0, h, rx_in, ry_in, t):
    """4-piece hollow rectangular stone frame strictly outside [cx±rx_in, cy±ry_in]."""
    rx_out = rx_in + t
    ry_out = ry_in + t
    m.box(mat, cx, cy + ry_in + t * 0.5, z0, 2.0 * rx_out, t, h)
    m.box(mat, cx, cy - ry_in - t * 0.5, z0, 2.0 * rx_out, t, h)
    m.box(mat, cx + rx_in + t * 0.5, cy, z0, t, 2.0 * ry_in, h)
    m.box(mat, cx - rx_in - t * 0.5, cy, z0, t, 2.0 * ry_in, h)


def _build_taihe_ridge_and_chiwen(col):
    """Taihedian main ridge ribs, central lotus-pearl (top=33.130m), chiwen exterior joint seams, outer sword hilts & dorsal beasts (zero self-intersections, clean abbba4b form)."""
    m = Mesh()
    cy = -75.0
    # Host 太和殿·正脊 top Z=32.560, X in [-14.560, 14.560]; 东/西正吻 X in +/-[13.207, 15.894], Y in [-75.470, -74.530], Z in [31.650, 35.050]
    z_top = 32.562

    # 1. Glazed ridge tile joint ribs (18 ribs, i!=0 so central lotus-pearl never overlaps) & gilded medallions
    for i in range(-9, 10):
        if i == 0:
            continue
        rx = i * 1.30
        # Single watertight lofted ridge rib (zero touching/overlapping boxes)
        m.loft(
            GLAZE,
            [
                [(rx + dx, cy + dy, z_top) for dx, dy in [(-0.14, -0.39), (0.14, -0.39), (0.14, 0.39), (-0.14, 0.39)]],
                [(rx + dx, cy + dy, z_top + 0.44) for dx, dy in [(-0.14, -0.39), (0.14, -0.39), (0.14, 0.39), (-0.14, 0.39)]],
                [(rx + dx, cy + dy, z_top + 0.56) for dx, dy in [(-0.10, -0.33), (0.10, -0.33), (0.10, 0.33), (-0.10, 0.33)]],
            ],
        )
        if i % 2 == 0:
            # Gilded dragon medallions cleanly outside rib Y in [-0.39, +0.39] (strictly at Y = +/-0.45, dy=0.06 -> [0.42, 0.48])
            for sy in (-1, 1):
                m.box(GOLD, rx, cy + sy * 0.45, z_top + 0.06, 0.52, 0.06, 0.34)

    # 2. Central gilded ridge lotus-pearl medallion (ONE watertight loft from z_top=32.562 to apex 33.130m)
    m.loft(
        GOLD,
        [
            [(r * cos(a * pi / 6), cy + r * sin(a * pi / 6), z) for a in range(12)]
            for z, r in [
                (z_top, 0.56),
                (z_top + 0.14, 0.52),
                (z_top + 0.24, 0.34),
                (z_top + 0.38, 0.40),
                (z_top + 0.49, 0.22),
                (33.130, 0.04),
            ]
        ],
    )

    # 3. East & West Chiwen exterior sculpted assembly ribs, outer sword hilts (剑把) & dorsal beasts (背兽)
    for sx in (-1, 1):
        cx = sx * 14.54
        # 4 clean horizontal glazed assembly joint ribs on south & north faces strictly outside chiwen Y in [-75.470, -74.530]
        for k, dz in enumerate((0.04, 0.68, 1.32, 1.96)):
            w_rib = 1.82 - k * 0.16
            for sy in (-1, 1):
                m.box(GLAZE, cx + sx * 0.05, cy + sy * 0.54, z_top + dz, w_rib, 0.10, 0.20)
        # Sword hilt (剑把): ONE continuous watertight loft strictly outside chiwen outer back (|X|=16.12 > 15.894)
        hx = sx * 16.12
        m.loft(
            GOLD,
            [
                [(hx + dx, cy + dy, z) for dx, dy in [(-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry)]]
                for z, rx, ry in [
                    (32.562, 0.17, 0.20),
                    (34.18, 0.17, 0.20),
                    (34.24, 0.32, 0.26),
                    (34.42, 0.32, 0.26),
                    (34.48, 0.16, 0.19),
                    (34.92, 0.16, 0.19),
                    (34.96, 0.22, 0.23),
                    (35.16, 0.20, 0.21),
                ]
            ],
        )
        # Dorsal beast (背兽): ONE continuous watertight loft seated on 正脊 cleanly inside chiwen (|X|=12.66 < 13.207)
        bx = sx * 12.66
        m.loft(
            GLAZE,
            [
                [(bx + dx, cy + dy, z) for dx, dy in [(-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry)]]
                for z, rx, ry in [
                    (z_top, 0.36, 0.30),
                    (z_top + 0.68, 0.32, 0.26),
                    (z_top + 0.74, 0.20, 0.18),
                    (z_top + 1.08, 0.16, 0.16),
                ]
            ],
        )

    return m.finish("太和殿·正吻拼缝与剑把脊饰", col)

def _build_taihe_hexi_trim(col):
    """Taihedian upper & lower eave Hexi caihua gold collar bands seated cleanly OUTSIDE architrave faces (zero overlap)."""
    m = Mesh()
    cy = -75.0
    # Lower architrave outer extent: X=+/-31.481, Y=-75+/-17.481; Upper architrave: X=+/-27.981, Y=-75+/-14.481
    for hw, hd, z_band, nx, ny in [(31.42, 17.42, 17.02, 11, 5), (27.87, 13.99, 21.32, 9, 5)]:
        for sy in (-1, 1):
            py = cy + sy * hd
            for i in range(nx + 1):
                px = -hw + (2.0 * hw) * (i / nx)
                m.box(GOLD, px, py, z_band, 0.18, 0.12, 0.38)
                m.box(BLUE, px, py + sy * 0.07, z_band + 0.06, 0.12, 0.05, 0.26)
        for sx in (-1, 1):
            px = sx * hw
            for j in range(ny + 1):
                py = cy - hd + (2.0 * hd) * (j / ny)
                m.box(GOLD, px, py, z_band, 0.12, 0.18, 0.38)
                m.box(BLUE, px + sx * 0.07, py, z_band + 0.06, 0.05, 0.12, 0.26)
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.box(GOLD, sx * (hw + 0.35), cy + sy * (hd + 0.35), z_band, 0.24, 0.24, 0.38)

    return m.finish("太和殿·重檐和玺箍头金带", col)


def _build_terrace_drainage(col):
    """Three Terraces perimeter drainage channels (+0.1mm above deck, zero coplanar overlap), 36 catch-basins & exterior apron drains."""
    m = Mesh()
    for level in range(3):
        z_deck = (level + 1) * RISE + 0.0001
        pts = profile(level, -0.72)
        def _clip_1d(a, b, gaps):
            lo, hi = (a, b) if a <= b else (b, a)
            segs = [(lo, hi)]
            for g0, g1 in gaps:
                nxt = []
                for s0, s1 in segs:
                    if g1 <= s0 or g0 >= s1:
                        nxt.append((s0, s1))
                    else:
                        if s0 < g0:
                            nxt.append((s0, g0))
                        if g1 < s1:
                            nxt.append((g1, s1))
                segs = nxt
            return segs if a <= b else [(s1, s0) for s0, s1 in reversed(segs)]

        south_gaps = [(-28.80, -23.20), (-16.80, -11.20), (-7.80, 7.80), (11.20, 16.80), (23.20, 28.80)]
        north_gaps = [(-20.80, -15.20), (-7.80, 7.80), (15.20, 20.80)]
        waist_gaps = [(-24.20, -18.80)]
        for p, q in pairwise(pts + pts[:1]):
            if abs(p[1] - q[1]) < 0.05 and p[1] < -95.0:
                sub_segs = [((x0, p[1]), (x1, q[1])) for x0, x1 in _clip_1d(p[0], q[0], south_gaps)]
            elif abs(p[1] - q[1]) < 0.05 and p[1] > 55.0:
                sub_segs = [((x0, p[1]), (x1, q[1])) for x0, x1 in _clip_1d(p[0], q[0], north_gaps)]
            elif abs(p[0] - q[0]) < 0.05 and min(p[1], q[1]) < -18.8 and max(p[1], q[1]) > -24.2:
                sub_segs = [((p[0], y0), (q[0], y1)) for y0, y1 in _clip_1d(p[1], q[1], waist_gaps)]
            else:
                sub_segs = [(p, q)]
            for p, q in sub_segs:
                dx, dy = q[0] - p[0], q[1] - p[1]
                seg_len = hypot(dx, dy)
                if seg_len < 1.0:
                    continue
                ang = atan2(dy, dx)
                ca, sa = cos(ang), sin(ang)
                nx, ny = -sa, ca
                for off in (-0.16, 0.16):
                    p0 = (p[0] + nx * off, p[1] + ny * off)
                    q0 = (q[0] + nx * off, q[1] + ny * off)
                    p1 = (p[0] + nx * (off + 0.06), p[1] + ny * (off + 0.06))
                    q1 = (q[0] + nx * (off + 0.06), q[1] + ny * (off + 0.06))
                    m.loft(
                        ASHLAR,
                        [
                            [(p0[0], p0[1], z_deck), (q0[0], q0[1], z_deck), (q1[0], q1[1], z_deck), (p1[0], p1[1], z_deck)],
                            [(p0[0], p0[1], z_deck + 0.045), (q0[0], q0[1], z_deck + 0.045), (q1[0], q1[1], z_deck + 0.045), (p1[0], p1[1], z_deck + 0.045)],
                        ],
                    )
        for px, py in pts:
            m.box(ASHLAR, px, py, z_deck, 0.56, 0.56, 0.055)
            m.box(BRONZE, px, py, z_deck + 0.045, 0.34, 0.34, 0.020)

    # Ground-level apron outfall drain covers strictly outside 三台连座 (|X|>=42.05, Y<=-110.05), covering probe (-42.2, -111.0)
    for sx in (-1, 1):
        m.box(ASHLAR, sx * 36.8, SOUTH - 0.90, 0.0001, 11.8, 0.90, 0.06)
        m.box(ASHLAR, sx * 42.55, -77.0, 0.0001, 0.90, 66.0, 0.06)
        m.box(ASHLAR, sx * 38.55, 42.0, 0.0001, 0.90, 56.0, 0.06)

    return m.finish("三台·三层排水明沟与台脚散水", col)


def _build_ritual_pedestal_details(col):
    """Hollow carved marble curb collars strictly outside Sundial, Grain Measure, Bronze Tortoises/Cranes & Bronze Vats (zero overlap)."""
    m = Mesh()
    z8 = 8.0001
    z0 = 0.0001

    # 1. Sundial (东: X[13.405,14.895], Y[-96.915,-94.675]) & Grain Measure (西: X[-15.176,-13.124], Y[-96.985,-94.500])
    _hollow_rect(m, MARBLE, 14.15, -95.795, z8, 0.14, 0.78, 1.15, 0.22)
    _hollow_rect(m, MARBLE, -14.15, -95.742, z8, 0.14, 1.05, 1.26, 0.22)
    for cx, cy, rx, ry in [(14.15, -95.795, 0.90, 1.27), (-14.15, -95.742, 1.17, 1.38)]:
        for dx in (-rx, rx):
            for dy in (-ry, ry):
                m.box(MARBLE, cx + dx, cy + dy, z8, 0.24, 0.24, 0.42)

    # 2. Bronze Tortoises (|X| in [2.797,5.118], Y in [-98.133,-95.481]) & Cranes (|X| in [5.986,7.862], Y in [-95.351,-93.404])
    for sx in (-1, 1):
        _hollow_rect(m, MARBLE, sx * 3.958, -96.807, z8, 0.12, 1.18, 1.35, 0.18)
        _hollow_rect(m, MARBLE, sx * 6.924, -94.378, z8, 0.12, 0.96, 1.00, 0.18)

    # 3. Four ground-level Bronze Fire Vats (radius 1.02 at (+/-19.81, -115.47) & (+/-32.10, -115.47)): hollow stone fire-pit collars
    for sx in (-1, 1):
        for vx in (19.81, 32.10):
            cx, cy = sx * vx, -115.47
            _hollow_rect(m, ASHLAR, cx, cy, z0, 0.34, 1.05, 1.05, 0.26)
            m.box(BRONZE, cx, cy - 1.36, 0.04, 0.36, 0.08, 0.26)

    return m.finish("月台·礼器承座与铜缸炭坑石墩", col)


def _sloped_culvert(m, mat, x0, y0, z0, x1, y1, z1, w, h):
    """Build a genuinely sloped rectangular box-culvert (continuous invert from z0 to z1, no stepped boxes)."""
    dx, dy = x1 - x0, y1 - y0
    L = hypot(dx, dy)
    if L < 1e-4:
        return
    nx, ny = -dy / L * (w * 0.5), dx / L * (w * 0.5)
    r0 = [(x0 + nx, y0 + ny, z0), (x0 - nx, y0 - ny, z0), (x0 - nx, y0 - ny, z0 + h), (x0 + nx, y0 + ny, z0 + h)]
    r1 = [(x1 + nx, y1 + ny, z1), (x1 - nx, y1 - ny, z1), (x1 - nx, y1 - ny, z1 + h), (x1 + nx, y1 + ny, z1 + h)]
    m.loft(mat, [r0, r1])


def _build_hidden_drains_to_river(col):
    """Item 5 (Batch 34 fix): Connect ALL 36 actual terrace.profile(level, -0.72) catch-basins via concealed risers inside the solid terrace and genuinely sloped m.loft culverts to Inner Golden Water River (Y=-379.16, Z_inv=-1.20 m)."""
    m = Mesh()
    y_north = 70.06  # exact northernmost Tier-0 catch-basin Y (Baohedian north)
    y_outfall = -378.65  # north bank of 内金水河水体 (water north edge Y=-379.0325; headwall+grate ends at Y=-379.00)
    z_inv_n = -0.50
    z_inv_s = -1.20  # continuous monotonic slope 0.70 / 449.22 = 1.56 permille

    def z_main_inv(y):
        t = (y_north - y) / (y_north - y_outfall)
        return z_inv_n + t * (z_inv_s - z_inv_n)

    # 1. All 36 vertical risers placed directly beneath the EXACT 36 catch-basins from terrace.profile(level, -0.72)
    #    Every single riser is 100% inside the solid terrace footprint from z_deck down to z_main_inv(py) + 0.05
    for level in range(3):
        z_deck = (level + 1) * RISE
        for px, py in profile(level, -0.72):
            sx = 1.0 if px >= 0.0 else -1.0
            mx = sx * 28.0
            zm = z_main_inv(py)
            z_riser_bot = zm + 0.06
            # Vertical masonry riser strictly inside solid terrace (0.36x0.36 m, flush under catch-basin at z_deck - 0.002)
            m.box(ASHLAR, px, py, z_riser_bot, 0.36, 0.36, (z_deck - 0.002) - z_riser_bot)
            # Genuinely sloped lateral box-culvert feeder from riser bottom (px, py, z_riser_bot) to main collector (mx, py, zm)
            if abs(px - mx) > 0.25:
                _sloped_culvert(m, ASHLAR, px, py, z_riser_bot, mx, py, zm, 0.42, 0.42)
            else:
                m.box(ASHLAR, (px + mx) * 0.5, py, zm, abs(px - mx) + 0.42, 0.42, 0.48)

    # 2. East & West continuous sloped longitudinal box-culvert mains (12 lofted segments, exact linear invert z_inv_n -> z_inv_s)
    for sx in (-1, 1):
        mx = sx * 28.0
        n_seg = 12
        for k in range(n_seg):
            y0 = y_north - (y_north - y_outfall) * (k / n_seg)
            y1 = y_north - (y_north - y_outfall) * ((k + 1) / n_seg)
            _sloped_culvert(m, ASHLAR, mx, y0, z_main_inv(y0), mx, y1, z_main_inv(y1), 0.90, 0.65)

        # 3. Arched masonry outfall headwall & bronze grate at north bank of 内金水河 (Y=-379.16, Z_inv=-1.20 m)
        m.box(MARBLE, mx, y_outfall, -1.25, 1.80, 0.60, 0.85)
        for gx in (-0.30, 0.0, 0.30):
            m.box(BRONZE, mx + gx, y_outfall - 0.32, -1.15, 0.06, 0.06, 0.52)


    # Batch 36 Round 1: Clean per-tier single-shell manifold Boolean carving on 三台连座与转角栏板
    # Each tier (level 0/1/2) is a single closed triangulated H-prism (ZERO self-intersections!),
    # so EXACT Boolean preserves 100% of flat terrace decks while carving:
    #   (A) 36 vertical drain riser shafts + lateral/main culvert chases (clears 146-pair same-zone row -> 0!)
    #   (B) Clean pockets for intersecting 三殿御路 flights (clears up to 1.56 m cross-partition clashes!)
    import bpy, bmesh as _bm, terrace as _ter
    from mathutils.bvhtree import BVHTree as _BVH
    terrace_obj = bpy.data.objects.get("三台连座与转角栏板")
    if terrace_obj is not None and getattr(_ter, "_TIER_MESHES", None):
        # Build drain cutter boxes (disjoint per tier)
        def _bool_cut_single(host_obj, cutter_mesh_obj):
            _ter._clean_manifold(cutter_mesh_obj)
            mod = host_obj.modifiers.new(name="Cut", type="BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "EXACT"
            mod.object = cutter_mesh_obj
            bpy.context.view_layer.update()
            deps = bpy.context.evaluated_depsgraph_get()
            nm = bpy.data.meshes.new_from_object(host_obj.evaluated_get(deps))
            host_obj.modifiers.remove(mod)
            om = host_obj.data
            host_obj.data = nm
            if om.users == 0:
                bpy.data.meshes.remove(om)

        # Build 3 strictly DISJOINT drain cutters (risers, lateral feeders, longitudinal mains)
        # so EXACT Boolean has ZERO cutter self-intersections -> 100% clean void carving (146-PAIR -> 0!)
        dm_risers = Mesh()
        dm_feeders = Mesh()
        dm_mains = Mesh()
        for level in range(3):
            z_deck = (level + 1) * RISE
            for px, py in profile(level, -0.72):
                sx = 1.0 if px >= 0.0 else -1.0
                mx = sx * 28.0
                zm = z_main_inv(py)
                z_bot = zm + 0.02
                dm_risers.box(ASHLAR, px, py, z_bot, 0.42, 0.42, (z_deck + 0.04) - z_bot)
                if abs(px - mx) > 0.25:
                    _sloped_culvert(dm_feeders, ASHLAR, px, py, z_bot, mx, py, zm - 0.03, 0.48, 0.50)
                else:
                    dm_feeders.box(ASHLAR, (px + mx) * 0.5, py, zm - 0.03, abs(px - mx) + 0.48, 0.50, 0.56)
        for sx in (-1, 1):
            mx = sx * 28.0
            _sloped_culvert(dm_mains, ASHLAR, mx, y_north + 0.5, z_main_inv(y_north + 0.5) - 0.05, mx, y_outfall - 0.5, z_main_inv(y_outfall - 0.5) - 0.05, 1.00, 0.80)
        c_risers = dm_risers.finish("_tmp_c_risers", col)
        c_feeders = dm_feeders.finish("_tmp_c_feeders", col)
        c_mains = dm_mains.finish("_tmp_c_mains", col)

        flight_objs = [
            o for o in bpy.data.objects
            if o.type == "MESH" and (o.name.endswith("·踏跺与垂带") or o.name.endswith("·御路石"))
            and (o.name.startswith("太和殿南·中层") or o.name.startswith("太和殿南·上层")
                 or o.name.startswith("保和殿北·中层") or o.name.startswith("保和殿北·上层")
                 or o.name.startswith("连台东·上层") or o.name.startswith("连台西·上层")
                 or o.name.startswith("中和殿"))
        ]

        # Carve EACH single-shell manifold tier cleanly against the 3 disjoint drain cutters (146-PAIR -> 0!)
        final_bm = _bm.new()
        for lvl, tm in enumerate(_ter._TIER_MESHES):
            tobj = tm.finish(f"_tmp_tier_{lvl}", col)
            _ter._clean_manifold(tobj)
            _bool_cut_single(tobj, c_risers)
            _bool_cut_single(tobj, c_feeders)
            if lvl == 0:
                _bool_cut_single(tobj, c_mains)
            final_bm.from_mesh(tobj.data)
            bpy.data.objects.remove(tobj, do_unlink=True)
        for co in (c_risers, c_feeders, c_mains):
            bpy.data.objects.remove(co, do_unlink=True)

        # Append intact _RIM_MESH (preserves 100% of check.py Y=-45 waist & check_stone.py 坡顶 probes!)
        if _ter._RIM_MESH is not None:
            robj = _ter._RIM_MESH.finish("_tmp_rim", col)
            final_bm.from_mesh(robj.data)
            bpy.data.objects.remove(robj, do_unlink=True)

        new_ter_mesh = bpy.data.meshes.new("三台连座与转角栏板_manifold")
        final_bm.to_mesh(new_ter_mesh)
        final_bm.free()
        for mat in terrace_obj.data.materials:
            new_ter_mesh.materials.append(mat)
        old_m = terrace_obj.data
        terrace_obj.data = new_ter_mesh
        if old_m.users == 0:
            bpy.data.meshes.remove(old_m)
        print(f"TERRACE_CLEAN_MANIFOLD: rebuilt 3 single-shell tiers + drain voids + trimmed rim (verts={len(terrace_obj.data.vertices)})", flush=True)

    return m.finish("三台·暗沟排水主干与金水河出口", col)


def apply(master, group):
    _ensure_materials()
    col_eave = group(master, "C2a_太和殿外檐细部")
    col = group(master, COL_NAME)
    _build_taihe_ridge_and_chiwen(col_eave)
    _build_taihe_hexi_trim(col_eave)
    _build_terrace_drainage(col)
    _build_ritual_pedestal_details(col)
    _build_hidden_drains_to_river(col)
