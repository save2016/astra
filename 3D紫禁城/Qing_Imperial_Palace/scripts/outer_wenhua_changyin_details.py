from mathutils import Vector
"""Batch 24: Taihedian interior gable dougong/tie-beam brackets & ceremonial braziers, Wenhua precinct (Wenyuange black-glazed ridge trim, square pool marble balustrades, imperial stele & Wenhua screen wall), and Ningshougong Changyinge 3-tier grand theatre (under-stage trapdoors, upper windlass hoist frame, stage queti & Yueshilou viewing gallery balustrades)."""

from math import cos, pi, sin

from geometry import Mesh, material

COL_NAME = "C6_外朝文华畅音细部"
MARBLE = "WhiteMarble"
RED = "PalaceRedWall"
WOOD = "V10_DoorCrimson"
GOLD = "GoldGilding"
BRONZE = "Gate_Bronze"
TILE = "YellowGlazedTile"
RIDGE = "YellowGlazedRidge"
GREEN = "CaihuaPaint"
ASHLAR = "Gate_Ashlar"
BLACK_TILE = "WenyuanBlackGlaze"


def _ensure_materials():
    material(MARBLE, (0.78, 0.76, 0.72), 0.52)
    material(RED, (0.42, 0.085, 0.065), 0.62)
    material(WOOD, (0.30, 0.028, 0.018), 0.43)
    material(GOLD, (0.78, 0.56, 0.14), 0.25, 0.85)
    material(BRONZE, (0.72, 0.425, 0.116), 0.31, 0.79)
    material(TILE, (0.68, 0.46, 0.07), 0.34)
    material(RIDGE, (0.76, 0.54, 0.08), 0.28)
    material(GREEN, (0.08, 0.24, 0.22), 0.48)
    material(ASHLAR, (0.53, 0.49, 0.41), 0.63)
    material(BLACK_TILE, (0.06, 0.07, 0.08), 0.26)


def _oct(m, mat, cx, cy, z0, z1, r0, r1=None):
    if r1 is None:
        r1 = r0
    r_lo = [(cx + r0 * cos(k * pi / 4 + pi / 8), cy + r0 * sin(k * pi / 4 + pi / 8), z0) for k in range(8)]
    r_hi = [(cx + r1 * cos(k * pi / 4 + pi / 8), cy + r1 * sin(k * pi / 4 + pi / 8), z1) for k in range(8)]
    m.loft(mat, [r_lo, r_hi])


def _build_taihe_interior_brackets(col):
    """Taihedian (Y=-75, F=8.67): East & West gable tie-beam dougong brackets & flanking ceremonial lotus braziers."""
    m = Mesh()
    F = 8.67
    # 1. East & West gable bays interior tie-beam gilded dougong brackets (X=±25.05, Z=17.20..18.18, clear of lower eave Z>=18.318 & gable wall/columns)
    for sx in (-1, 1):
        gx = sx * 25.05
        for dy in (-12.57, -5.38, 5.38, 12.57):
            gy = -75.0 + dy
            m.box(GOLD, gx, gy, 17.20, 0.85, 1.05, 0.18)
            m.box(GREEN, gx, gy, 17.38, 0.98, 1.22, 0.34)
            m.box(GOLD, gx, gy, 17.72, 1.08, 1.36, 0.24)
            m.box(GREEN, gx, gy, 17.96, 1.16, 1.46, 0.22)

    # 2. Flanking interior ceremonial gilt-bronze braziers & lotus tables (太和殿东西礼器承座, clear of central throne & column axes)
    for sx in (-1, 1):
        for dy in (-4.40, 4.40):
            bx, by = sx * 13.80, -75.0 + dy
            m.box(WOOD, bx, by, F, 1.10, 1.10, 1.05)
            m.box(GOLD, bx, by, F + 1.05, 1.18, 1.18, 0.10)
            _oct(m, BRONZE, bx, by, F + 1.15, F + 2.05, 0.38, 0.48)
            _oct(m, GOLD, bx, by, F + 2.05, F + 2.55, 0.44, 0.10)

    m.finish("太和殿·两山梁架斗栱与礼器承座", col)


def _build_wenhua_precinct_details(col):
    """Wenhua precinct (X=255): Wenyuange black-glazed green-trim ridge, square pool marble balustrades, imperial stele & Wenhua screen wall."""
    m = Mesh()
    cx = 255.0

    # 1. Wenyuange (255, -165): black-glazed ridge with green-glazed trim & end finials seated on host ridge Z=16.1369
    wy = -165.0
    m.box(BLACK_TILE, cx, wy, 16.1370, 20.4, 0.54, 0.32)
    m.box(GREEN, cx, wy, 16.4570, 20.6, 0.60, 0.18)
    for sx in (-1, 1):
        m.box(GREEN, cx + sx * 9.9, wy, 16.6370, 0.54, 0.54, 0.44)
        m.box(GOLD, cx + sx * 9.9, wy, 17.0770, 0.26, 0.26, 0.26)

    # 2. Square fire-prevention pool (方池 at 255, -183): perimeter white-marble balustrade lotus posts
    py = -183.0
    for sx in (-1, 1):
        for k in range(-4, 5):
            # East & West rims (X = 255 ± 15.45)
            px = cx + sx * 15.45
            qy = py + k * 1.95
            m.box(MARBLE, px, qy, 0.088, 0.32, 0.32, 1.08)
            _oct(m, MARBLE, px, qy, 1.168, 1.38, 0.16, 0.05)
        m.box(MARBLE, cx + sx * 15.45, py, 0.22, 0.16, 15.8, 0.68)
        # North & South flanking rims (clear of central bridge X ∈ [251, 259])
        for sy in (-1, 1):
            for ox in (6.0, 8.8, 11.6):
                px = cx + sx * ox
                qy = py + sy * 8.1
                m.box(MARBLE, px, qy, 0.088, 0.32, 0.32, 1.08)
                _oct(m, MARBLE, px, qy, 1.168, 1.38, 0.16, 0.05)
            m.box(MARBLE, cx + sx * 8.8, py + sy * 8.1, 0.22, 5.4, 0.16, 0.68)

    # 3. Imperial Stele & Bixi tortoise pedestal inside East Stele Pavilion (文渊阁东·御制碑亭 at 281, -169)
    bx, by = 281.0, -174.85
    m.box(MARBLE, bx, by, 0.0, 2.20, 1.10, 0.68)
    _oct(m, BRONZE, bx, by, 0.68, 1.65, 0.52, 0.46)
    m.box(GOLD, bx, by, 1.65, 0.92, 0.46, 0.36)
    for sx in (-1, 1):
        m.box(MARBLE, bx + sx * 1.85, by, 0.0, 0.56, 0.56, 1.85)
        m.box(GOLD, bx + sx * 1.85, by, 1.85, 0.68, 0.68, 0.32)

    # 4. Wenhuadian terrace paired bronze water vats (文华殿月台太平缸 at 255±10.5, -234.5, Z=1.98)
    for sx in (-1, 1):
        vx, vy = cx + sx * 10.5, -234.5
        m.box(MARBLE, vx, vy, 1.98, 1.28, 1.28, 0.34)
        _oct(m, BRONZE, vx, vy, 2.32, 3.22, 0.48, 0.62)
        _oct(m, GOLD, vx, vy, 3.22, 3.34, 0.63, 0.56)

    # 5. Wenhuamen south glazed screen wall (文华门南影壁 at 255, -280.0)
    sy_w = -280.0
    m.box(MARBLE, cx, sy_w, 0.0, 11.4, 1.24, 0.68)
    m.box(RED, cx, sy_w, 0.68, 10.8, 0.88, 2.68)
    m.box(GREEN, cx, sy_w - 0.45, 1.18, 8.6, 0.08, 1.72)
    m.box(TILE, cx, sy_w, 3.36, 11.6, 1.28, 0.38)
    m.box(RIDGE, cx, sy_w, 3.74, 11.2, 0.36, 0.34)

    m.finish("文华殿区·文渊阁脊饰方池栏板与碑亭细部", col)


def _build_changyinge_yueshilou_details(col):
    """Ningshougong Grand Theatre (E=344): Changyinge (Y=292) stage trapdoors, upper windlass hoist frame & queti; Yueshilou (Y=325) viewing gallery balustrade & courtyard braziers."""
    E = 344.0

    # 1. Changyinge 3-tier stage: under-stage trapdoor frames (地井盖板), upper windlass hoist (天井绞盘架) & side queti
    # Strictly clear of check_ningshou sightlines (E+[-3,0,3], Y=292..303, Z=1.84/7.91/13.29)
    m_st = Mesh()
    # Three-well rebated brass trapdoor frames seated cleanly around the 3 real 1.24x1.24m Shoutai openings (Z=1.3801) + removable wooden covers (Z=1.422)
    for ox in (-2.4, 0.0, 2.4):
        wx = E + ox
        # 4-sided hollow brass frame strictly outside the 1.24x1.24 opening (+/-0.62..0.78)
        m_st.box(BRONZE, wx, 290.2 + 0.70, 1.3801, 1.56, 0.16, 0.04)
        m_st.box(BRONZE, wx, 290.2 - 0.70, 1.3801, 1.56, 0.16, 0.04)
        m_st.box(BRONZE, wx + 0.70, 290.2, 1.3801, 0.16, 1.24, 0.04)
        m_st.box(BRONZE, wx - 0.70, 290.2, 1.3801, 0.16, 1.24, 0.04)
        # Removable wooden trapdoor cover seated on top of the brass rebate (Z=1.422..1.452) with bronze pull-ring
        m_st.box(WOOD, wx, 290.2, 1.422, 1.34, 1.34, 0.03)
        m_st.box(BRONZE, wx, 290.2, 1.452, 0.16, 0.16, 0.015)

    # Upper ceiling hoist windlass frame above Futai (天井升降绞盘架, Z=15.60..17.15, well above Futai sightline 13.29)
    for sx in (-1, 1):
        m_st.box(WOOD, E + sx * 4.4, 291.0, 15.60, 0.36, 5.20, 0.42)
        _oct(m_st, BRONZE, E + sx * 4.4, 291.0, 16.02, 16.62, 0.34, 0.34)
    for ky in (289.2, 291.0, 292.8):
        m_st.box(WOOD, E, ky, 16.18, 9.20, 0.28, 0.28)
        m_st.box(GOLD, E, ky, 16.46, 0.52, 0.52, 0.38)

    # Side column queti & carved painted spandrel brackets on all 3 tiers (X = E ± 5.8, outside X = E ± 3)
    for z_tier in (5.20, 10.90, 15.10):
        for sx in (-1, 1):
            for ky in (289.0, 295.0):
                m_st.box(GREEN, E + sx * 5.85, ky, z_tier, 0.48, 1.15, 0.44)
                m_st.box(GOLD, E + sx * 5.85, ky, z_tier + 0.44, 0.56, 1.24, 0.14)

    m_st.finish("畅音阁·三层戏台暗井绞盘与雀替细部", col)

    # 2. Yueshilou (E=344, Y=325): 2nd-story viewing balcony balustrade, gilded eaves frieze & courtyard bronze braziers
    m_yl = Mesh()
    by = 314.95
    m_yl.box(WOOD, E, by, 5.42, 17.6, 0.24, 0.18)
    m_yl.box(GOLD, E, by, 6.42, 17.6, 0.22, 0.14)
    for k in range(-6, 7):
        px = E + k * 1.42
        m_yl.box(WOOD, px, by, 5.60, 0.16, 0.16, 0.82)
        m_yl.box(GOLD, px, by - 0.08, 6.56, 0.18, 0.18, 0.18)
    # Courtyard paired gilt-bronze braziers (阅是楼庭院鎏金铜炉 at E±7.4, Y=313.5, Z=0.12)
    for sx in (-1, 1):
        px, py = E + sx * 7.4, 313.5
        m_yl.box(MARBLE, px, py, 0.12, 1.56, 1.56, 0.42)
        _oct(m_yl, BRONZE, px, py, 0.54, 1.62, 0.44, 0.56)
        _oct(m_yl, GOLD, px, py, 1.62, 2.22, 0.52, 0.08)

    m_yl.finish("阅是楼·二层看戏廊栏杆与庭院铜炉细部", col)

    # 3. Items 3 & 6 (Batch 34): Full-height connected 3 well shafts (Z=-2.20..1.375 m) through 宁寿·院地 & 畅音·寿台 + excavated underground chamber (zero ground overlap)
    import bpy
    # Excavate subterranean chamber pit (X=344±4.85, Y=290.2±2.45) via exact 4-plane bmesh bisect + face delete (safe for open sheets)
    import bmesh
    x0, x1, y0, y1 = E - 4.86, E + 4.86, 290.2 - 2.46, 290.2 + 2.46
    for gname in ("OuterDefenses_outer_ground", "宫城地坪与金水河岸"):
        gobj = bpy.data.objects.get(gname)
        if gobj is None or gobj.library is not None or gobj.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(gobj.data)
        invM = gobj.matrix_world.inverted()
        M = gobj.matrix_world
        for pt_w, no_w in [((x0, 290.2, 0), (1, 0, 0)), ((x1, 290.2, 0), (-1, 0, 0)), ((E, y0, 0), (0, 1, 0)), ((E, y1, 0), (0, -1, 0))]:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            p_loc = invM @ Vector(pt_w)
            n_loc = (invM.to_3x3() @ Vector(no_w)).normalized()
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_loc, plane_no=n_loc, clear_inner=False, clear_outer=False)
        bm.faces.ensure_lookup_table()
        del_f = [f for f in bm.faces if (x0 - 0.01) <= (M @ f.calc_center_median()).x <= (x1 + 0.01) and (y0 - 0.01) <= (M @ f.calc_center_median()).y <= (y1 + 0.01)]
        if del_f:
            bmesh.ops.delete(bm, geom=del_f, context="FACES")
            bm.to_mesh(gobj.data)
            gobj.data.update()
        bm.free()

    m_well = Mesh()
    z_floor = -2.20
    z_ceil = -0.02  # strictly below 宁寿·院地 Z=0.00
    z_stage = 1.378  # flush beneath Shoutai top Z=1.380
    # Subterranean masonry chamber floor & outer perimeter walls (X=E±4.8, Y=290.2±2.4, Z=-2.38..-0.02)
    m_well.box(ASHLAR, E, 290.2, z_floor - 0.18, 9.6, 4.8, 0.18)
    for sy in (-2.3, 2.3):
        m_well.box(ASHLAR, E, 290.2 + sy, z_floor, 9.6, 0.24, z_ceil - z_floor)
    for sx in (-4.7, 4.7):
        m_well.box(ASHLAR, E + sx, 290.2, z_floor, 0.24, 4.6, z_ceil - z_floor)
    # Three full-height masonry shafts (outer +/-0.615 strictly clear of 1.24x1.24 slab cut +/-0.62, inner clear bore 1.06x1.06 m!)
    for ox in (-2.4, 0.0, 2.4):
        wx = E + ox
        for dx in (-0.57, 0.57):
            m_well.box(ASHLAR, wx + dx, 290.2, z_floor, 0.08, 1.22, z_stage - z_floor)
        for dy in (-0.57, 0.57):
            m_well.box(ASHLAR, wx, 290.2 + dy, z_floor, 1.06, 0.08, z_stage - z_floor)
        # Twin vertical timber hoist guide rails (木导轨) rising full height from pit floor to stage deck
        for dx in (-0.49, 0.49):
            m_well.box(WOOD, wx + dx, 290.2, z_floor, 0.07, 0.10, z_stage - z_floor)
        # Horizontal capstan winch drum (绞盘滚筒) & bronze bearings + spoke bars at Z=-1.65 m
        m_well.box(WOOD, wx, 291.35, -1.65, 1.15, 0.28, 0.28)
        for dx in (-0.62, 0.62):
            m_well.box(BRONZE, wx + dx, 291.35, -1.85, 0.14, 0.36, 0.56)
        m_well.box(WOOD, wx, 291.35, -1.51, 0.12, 1.10, 0.10)
        # Lift platform (升降木台) suspended inside shaft at Z=-1.10 m (0.90x0.90 m, clear of rails)
        m_well.box(WOOD, wx, 290.2, -1.10, 0.88, 0.88, 0.10)
    m_well.finish("畅音阁·寿台下三口实井道与绞盘机关", col)


def apply(master, group):
    _ensure_materials()
    _build_taihe_interior_brackets(group(master, "C6a_太和殿内景细部"))
    _build_wenhua_precinct_details(group(master, "C6b_文华殿区细部"))
    _build_changyinge_yueshilou_details(group(master, COL_NAME))
