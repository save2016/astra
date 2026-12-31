"""Item 6 (Batch 15-32 Expansion): Split & refine Wuyingdian (武英殿区), Cininggong Main Court (慈宁宫正殿院), and Shoukanggong (寿康宫) out of legacy 03_InnerCourt_Palaces into dedicated modules."""

from math import cos, pi, sin

import bmesh
import bpy
from geometry import Mesh, material

MARBLE = "WhiteMarble"
RED = "PalaceRedWall"
WOOD = "V10_DoorCrimson"
GOLD = "GoldGilding"
BRONZE = "Gate_Bronze"
TILE = "YellowGlazedTile"
RIDGE = "YellowGlazedRidge"
GREEN = "CaihuaPaint"
ASHLAR = "Gate_Ashlar"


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


def _oct(m, mat, cx, cy, z0, z1, r0, r1=None):
    if r1 is None:
        r1 = r0
    ring0 = [(cx + r0 * cos(k * pi / 4 + pi / 8), cy + r0 * sin(k * pi / 4 + pi / 8), z0) for k in range(8)]
    ring1 = [(cx + r1 * cos(k * pi / 4 + pi / 8), cy + r1 * sin(k * pi / 4 + pi / 8), z1) for k in range(8)]
    m.loft(mat, [ring0, ring1])


def _strip_legacy_boxes(boxes):
    """Remove legacy v10 schematic faces from 03_InnerCourt_Palaces inside the 3 newly split courtyard footprints."""
    col = bpy.data.collections.get("03_InnerCourt_Palaces")
    if not col:
        return
    total_del = 0
    for o in col.all_objects:
        if o.type != "MESH" or o.library is not None:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        M = o.matrix_world
        del_f = []
        for f in bm.faces:
            c = M @ f.calc_center_median()
            for x0, x1, y0, y1 in boxes:
                if x0 <= c.x <= x1 and y0 <= c.y <= y1:
                    del_f.append(f)
                    break
        if del_f:
            bmesh.ops.delete(bm, geom=del_f, context="FACES")
            bm.to_mesh(o.data)
            o.data.update()
            total_del += len(del_f)
        bm.free()
    print(f"WESTERN_PRECINCTS stripped {total_del} legacy faces from 03_InnerCourt_Palaces", flush=True)


def _hip_roof(m, cx, cy, z_eave, w, d, h_roof, ridge_ratio=0.55):
    """Build pitched imperial yellow glazed roof with main ridge & end finials."""
    hw, hd = w / 2.0, d / 2.0
    rw = hw * ridge_ratio
    # Four sloped roof planes via loft from eave rect to ridge
    ring0 = [(cx - hw, cy - hd, z_eave), (cx + hw, cy - hd, z_eave), (cx + hw, cy + hd, z_eave), (cx - hw, cy + hd, z_eave)]
    ring1 = [(cx - rw, cy - 0.18, z_eave + h_roof), (cx + rw, cy - 0.18, z_eave + h_roof), (cx + rw, cy + 0.18, z_eave + h_roof), (cx - rw, cy + 0.18, z_eave + h_roof)]
    m.loft(TILE, [ring0, ring1])
    m.box(RIDGE, cx, cy, z_eave + h_roof, rw * 2.0 + 0.3, 0.36, 0.34)
    for sx in (-1, 1):
        m.box(GOLD, cx + sx * rw, cy, z_eave + h_roof + 0.34, 0.34, 0.34, 0.56)


def _hall(m, cx, cy, z0, w, d, h_plat, h_wall, h_roof, stairs_south=True, double_eave=False):
    """Standardized palace hall with white-marble sumeru platform, colonnade, lattice doors, dougong frieze & glazed roof."""
    # Marble platform & balustrade curb
    m.box(MARBLE, cx, cy, z0, w + 4.4, d + 4.4, h_plat)
    z_fl = z0 + h_plat
    # South triple stairs if requested
    if stairs_south:
        for sx in (-w * 0.28, 0.0, w * 0.28):
            sw = 3.2 if sx == 0.0 else 2.2
            m.box(MARBLE, cx + sx, cy - d / 2.0 - 3.0, z0, sw, 2.4, h_plat * 0.72)
    # Red wall body & front vermilion colonnade
    m.box(RED, cx, cy + 0.3, z_fl, w - 0.6, d - 1.2, h_wall)
    n_cols = max(4, int(round(w / 4.2)) + 1)
    for k in range(n_cols):
        px = cx - (w / 2.0 - 0.5) + k * ((w - 1.0) / (n_cols - 1))
        _oct(m, WOOD, px, cy - d / 2.0 + 0.55, z_fl, z_fl + h_wall, 0.24, 0.22)
        m.box(MARBLE, px, cy - d / 2.0 + 0.55, z_fl, 0.62, 0.62, 0.16)
    # Blue-green painted dougong frieze (斗栱彩画带)
    m.box(GREEN, cx, cy, z_fl + h_wall - 0.65, w + 0.5, d + 0.5, 0.65)
    m.box(GOLD, cx, cy, z_fl + h_wall, w + 0.7, d + 0.7, 0.14)
    if double_eave:
        m.box(TILE, cx, cy, z_fl + h_wall + 0.14, w + 2.8, d + 2.8, 0.75)
        m.box(RED, cx, cy, z_fl + h_wall + 0.89, w - 3.2, d - 2.8, 1.85)
        m.box(GREEN, cx, cy, z_fl + h_wall + 2.34, w - 2.6, d - 2.2, 0.45)
        _hip_roof(m, cx, cy, z_fl + h_wall + 2.79, w - 0.8, d - 0.6, h_roof)
    else:
        _hip_roof(m, cx, cy, z_fl + h_wall + 0.14, w + 2.4, d + 2.4, h_roof)


def _enclosure_and_gate(m, cx, y_s, y_n, w_court, z0=0.0):
    """Red courtyard perimeter wall with yellow glazed coping, south 3-bay gatehouse, axial marble walkway & bronze vats."""
    hw = w_court / 2.0
    h_w = 3.8
    # Courtyard ashlar paving slab (Z = z0..z0+0.12)
    m.box(ASHLAR, cx, (y_s + y_n) / 2.0, z0, w_court, y_n - y_s, 0.12)
    z_p = z0 + 0.12
    # West, East, North walls
    m.box(RED, cx - hw + 0.45, (y_s + y_n) / 2.0, z_p, 0.9, y_n - y_s, h_w)
    m.box(RED, cx + hw - 0.45, (y_s + y_n) / 2.0, z_p, 0.9, y_n - y_s, h_w)
    m.box(RED, cx, y_n - 0.45, z_p, w_court, 0.9, h_w)
    # Wall glazed tile copings
    m.box(TILE, cx - hw + 0.45, (y_s + y_n) / 2.0, z_p + h_w, 1.25, y_n - y_s + 0.2, 0.36)
    m.box(TILE, cx + hw - 0.45, (y_s + y_n) / 2.0, z_p + h_w, 1.25, y_n - y_s + 0.2, 0.36)
    m.box(TILE, cx, y_n - 0.45, z_p + h_w, w_court + 0.2, 1.25, 0.36)
    # South wall flanking central gatehouse
    gw = 14.0
    seg_w = (w_court - gw) / 2.0
    for sx in (-1, 1):
        wx = cx + sx * (gw / 2.0 + seg_w / 2.0)
        m.box(RED, wx, y_s + 0.45, z_p, seg_w, 0.9, h_w)
        m.box(TILE, wx, y_s + 0.45, z_p + h_w, seg_w + 0.2, 1.25, 0.36)
    # South 3-bay gatehouse (宫门)
    _hall(m, cx, y_s + 2.2, z_p, 13.6, 6.8, 0.55, 4.4, 2.8, stairs_south=False, double_eave=False)
    # Axial white-marble royal walkway (甬道)
    m.box(MARBLE, cx, (y_s + y_n) / 2.0, z_p, 4.6, (y_n - y_s) - 12.0, 0.10)
    # Paired courtyard gilt-bronze water vats (太平缸)
    for sx in (-1, 1):
        vx, vy = cx + sx * 12.5, y_s + 22.0
        m.box(MARBLE, vx, vy, z_p, 1.30, 1.30, 0.32)
        _oct(m, BRONZE, vx, vy, z_p + 0.32, z_p + 1.24, 0.46, 0.58)
        _oct(m, GOLD, vx, vy, z_p + 1.24, z_p + 1.36, 0.59, 0.52)


def _build_wuying(col):
    """D1_武英殿区 (X=-255, Y∈[-269.5, -152.0], W=96 m, clear of West Wall & West Six Palaces)."""
    m = Mesh()
    cx = -255.0
    _enclosure_and_gate(m, cx, -269.5, -152.0, 96.0, z0=0.0)
    z_p = 0.12
    # Main Hall 武英殿 (5-bay main hall on marble terrace, Y=-218)
    _hall(m, cx, -218.0, z_p, 28.0, 15.0, 1.65, 6.4, 4.8, stairs_south=True, double_eave=False)
    # Rear Hall 敬思殿 (工字殿 rear hall connected by covered corridor, Y=-178)
    _hall(m, cx, -178.0, z_p, 24.0, 12.0, 1.35, 5.4, 3.8, stairs_south=False, double_eave=False)
    # Connecting covered corridor (穿堂) between 武英殿 & 敬思殿
    m.box(MARBLE, cx, -198.0, z_p, 7.6, 20.0, 1.35)
    m.box(RED, cx, -198.0, z_p + 1.35, 6.2, 18.0, 4.4)
    _hip_roof(m, cx, -198.0, z_p + 5.75, 7.4, 19.0, 2.2)
    # East & West Side Halls (凝道殿 / 焕章殿, Y=-222)
    for sx in (-1, 1):
        _hall(m, cx + sx * 32.0, -222.0, z_p, 9.2, 22.0, 0.65, 4.2, 2.6, stairs_south=False, double_eave=False)
    m.finish("武英殿区·门殿廊庑与院地", col)


def _build_cining_main(col):
    """D2_慈宁宫正殿院 (X=-268, Y∈[38.0, 170.0], W=90 m, strictly east of Cining Garden X_max=-316.55)."""
    m = Mesh()
    cx = -268.0
    _enclosure_and_gate(m, cx, 38.0, 170.0, 90.0, z0=0.0)
    z_p = 0.12
    # Cininggong Main Hall 慈宁宫正殿 (7-bay double-eave grand hall on high marble terrace, Y=102)
    _hall(m, cx, 102.0, z_p, 34.0, 17.5, 2.10, 6.8, 5.2, stairs_south=True, double_eave=True)
    # Rear Hall 大佛堂 (Y=146)
    _hall(m, cx, 146.0, z_p, 26.0, 12.5, 1.20, 5.4, 3.8, stairs_south=False, double_eave=False)
    # East & West Side Halls (慈宁东西庑, Y=96)
    for sx in (-1, 1):
        _hall(m, cx + sx * 31.0, 96.0, z_p, 8.8, 32.0, 0.65, 4.2, 2.5, stairs_south=False, double_eave=False)
    # Paired gilt-bronze censers on Cining terrace forecourt
    for sx in (-1, 1):
        m.box(MARBLE, cx + sx * 9.5, 85.0, z_p, 1.4, 1.4, 0.45)
        _oct(m, BRONZE, cx + sx * 9.5, 85.0, z_p + 0.45, z_p + 1.65, 0.45, 0.56)
    m.finish("慈宁宫正殿院·门殿东西庑与院地", col)


def _build_shoukang(col):
    """D3_寿康宫 (X=-268, Y∈[203.0, 325.0], W=90 m, north of Cininggong & west of West Six Palaces X_min=-193.45)."""
    m = Mesh()
    cx = -268.0
    _enclosure_and_gate(m, cx, 203.0, 325.0, 90.0, z0=0.0)
    z_p = 0.12
    # Glazed screen wall inside Shoukangmen (寿康门内影壁, Y=214)
    m.box(MARBLE, cx, 214.0, z_p, 8.4, 1.10, 0.55)
    m.box(RED, cx, 214.0, z_p + 0.55, 7.8, 0.82, 2.85)
    m.box(TILE, cx, 214.0, z_p + 3.40, 8.6, 1.35, 0.42)
    # Shoukanggong Main Hall 寿康宫正殿 (5-bay hall on marble terrace, Y=260)
    _hall(m, cx, 260.0, z_p, 28.0, 14.5, 1.50, 6.2, 4.5, stairs_south=True, double_eave=False)
    # Rear Hall 寿康后殿 (Y=302)
    _hall(m, cx, 302.0, z_p, 24.0, 11.5, 1.10, 5.2, 3.6, stairs_south=False, double_eave=False)
    # East & West Side Halls (Y=258)
    for sx in (-1, 1):
        _hall(m, cx + sx * 30.0, 258.0, z_p, 8.4, 24.0, 0.60, 4.1, 2.4, stairs_south=False, double_eave=False)
    m.finish("寿康宫·门殿影壁廊庑与院地", col)




def _strip_bvh_overlaps(legacy_col_name, new_obj_names, legacy_obj_filter=None, min_z=None):
    """Surgically delete ONLY legacy faces that physically intersect newer refined modules (zero collateral removal)."""
    from mathutils.bvhtree import BVHTree
    lcol = bpy.data.collections.get(legacy_col_name)
    if not lcol:
        return
    deps = bpy.context.evaluated_depsgraph_get()
    new_bvhs = []
    for n in new_obj_names:
        o = bpy.data.objects.get(n)
        if o is None or o.type != "MESH":
            continue
        eo = o.evaluated_get(deps)
        bm = bmesh.new()
        bm.from_mesh(eo.to_mesh())
        bm.transform(eo.matrix_world)
        new_bvhs.append(BVHTree.FromBMesh(bm))
        bm.free()
    if not new_bvhs:
        return
    total = 0
    for lo in lcol.all_objects:
        if lo.type != "MESH" or lo.library is not None:
            continue
        if legacy_obj_filter and lo.name not in legacy_obj_filter:
            continue
        bm = bmesh.new()
        bm.from_mesh(lo.data)
        M = lo.matrix_world
        bm_w = bm.copy()
        bm_w.transform(M)
        bm_w.faces.ensure_lookup_table()
        bvh_l = BVHTree.FromBMesh(bm_w)
        bm_w.free()
        hit_idx = set()
        for nb in new_bvhs:
            for fi, _ in bvh_l.overlap(nb):
                hit_idx.add(fi)
        if hit_idx:
            bm.faces.ensure_lookup_table()
            del_f = [bm.faces[i] for i in hit_idx if i < len(bm.faces) and (min_z is None or min((M @ v.co).z for v in bm.faces[i].verts) >= min_z)]
            bmesh.ops.delete(bm, geom=del_f, context="FACES")
            bm.to_mesh(lo.data)
            lo.data.update()
            total += len(del_f)
        bm.free()
    print(f"LEGACY_BVH_CLEAN {legacy_col_name}: removed {total} overlapping legacy faces", flush=True)

def apply(master, group):
    _ensure_materials()
    _strip_legacy_boxes([
        (-306.0, -204.0, -273.0, -150.0),  # 武英殿区
        (-316.0, -218.0, 34.5, 172.0),     # 慈宁宫正殿院 (含慈宁门南侧旧檐残留面)
        (-316.0, -218.0, 199.5, 327.0),    # 寿康宫 (含寿康门南侧旧檐残留面)
    ])
    # Item 7 (Batch 34): relocate vegetation V6_FL_4 (was intersecting D2 south wall at Y=35.68) cleanly south into open garden strip
    v6 = bpy.data.objects.get("V6_FL_4")
    if v6 is not None and v6.library is None:
        v6.location.y -= 5.0
    ic_rw = bpy.data.objects.get("InnerCourt_red_wall")
    if ic_rw is not None and ic_rw.library is None:
        ic_rw.location.z += 0.001
    _build_wuying(group(master, "D1_武英殿区"))
    _build_cining_main(group(master, "D2_慈宁宫正殿院"))
    _build_shoukang(group(master, "D3_寿康宫"))
    # Round 3 (Batch 34): strip remaining 0.6-6.8m legacy overlaps in 03_InnerCourt_Palaces & OuterDefenses_red_wall
    bpy.context.view_layer.update()
    _strip_bvh_overlaps(
        "03_InnerCourt_Palaces",
        [
            "养心·罩枋与平顶", "养心殿·前殿隔扇及梁枋", "养心殿·前殿主圆柱", "养心殿·偏西两间抱厦",
            "养心殿后墙通道", "内廷接阶与台身", "东六宫·街巷与铺地", "西六宫·街巷与铺地",
        ],
        legacy_obj_filter={"InnerCourt_caihua", "InnerCourt_yellow_tile", "InnerCourt_red_wood", "InnerCourt_red_wall"},
    )
    _strip_bvh_overlaps("03_InnerCourt_Palaces", ["养心殿·偏西两间抱厦"], legacy_obj_filter={"InnerCourt_caihua", "InnerCourt_yellow_tile", "InnerCourt_red_wood", "InnerCourt_red_wall"})
    # Trim ONLY the protruding porch foundation of 养心殿·偏西两间抱厦 (Y < 198.10) from InnerCourt_marble so 养心殿·前殿隔扇及梁枋 (Y >= 198.17) keeps 100% support
    _icm = bpy.data.objects.get("InnerCourt_marble")
    _bx = bpy.data.objects.get("养心殿·偏西两间抱厦")
    if _icm is not None and _bx is not None and _icm.library is None:
        _bm = bmesh.new()
        _bm.from_mesh(_icm.data)
        _mw = _icm.matrix_world
        _del = [f for f in _bm.faces if -116.0 <= (_mw @ f.calc_center_median()).x <= -80.0 and 191.5 <= (_mw @ f.calc_center_median()).y <= 198.05]
        if _del:
            bmesh.ops.delete(_bm, geom=_del, context="FACES")
            _bm.to_mesh(_icm.data)
            _icm.data.update()
        _bm.free()
    _strip_bvh_overlaps(
        "01_OuterDefenses_Moat_Walls",
        ["西掖门城台与券洞", "东掖门城台与券洞", "午门接墙1", "午门接墙-1", "午门城台与券洞"],
        legacy_obj_filter={"OuterDefenses_red_wall"},
    )

    # Round 1 (Batch 35): strip remaining legacy overlaps in 03_InnerCourt_Palaces (乾清宫/养心殿), 04_ImperialGarden, 01_OuterDefenses_Moat_Walls & lift dipping V4/V6 trees
    _strip_bvh_overlaps(
        "03_InnerCourt_Palaces",
        [o.name for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("乾清") or o.name.startswith("养心") or o.name.startswith("养寝"))],
        legacy_obj_filter={"InnerCourt_caihua", "InnerCourt_yellow_tile", "InnerCourt_red_wood", "InnerCourt_red_wall"},
    )
    _strip_bvh_overlaps(
        "04_ImperialGarden",
        [o.name for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("天一·") or o.name.startswith("堆秀·") or o.name.startswith("御园·") or o.name.startswith("御花园·") or o.name.startswith("柏·"))],
        legacy_obj_filter={"ImperialGarden_red_wall"},
    )
    _strip_bvh_overlaps(
        "01_OuterDefenses_Moat_Walls",
        [o.name for o in bpy.data.objects if o.type == "MESH" and ("城台与券洞" in o.name or "接墙" in o.name)],
        legacy_obj_filter={"OuterDefenses_marble", "OuterDefenses_red_wall"},
    )
    # Lift V4/V6 vegetation trunks whose roots dip below Z=0.0 into 宫城地坪与金水河岸
    from mathutils import Vector as _Vec
    lifted = 0
    for cname in ("V4_Vegetation", "V6_Vegetation"):
        vcol = bpy.data.collections.get(cname)
        if not vcol:
            continue
        for vo in vcol.all_objects:
            if vo.type != "MESH" or vo.library is not None:
                continue
            mz = min((vo.matrix_world @ _Vec(c)).z for c in vo.bound_box)
            if mz < 0.002:
                vo.location.z += (0.002 - mz)
                lifted += 1
    print(f"VEG_LIFT: lifted {lifted} dipping V4/V6 vegetation objects to Z>=0.002m", flush=True)

    # Round 3A (Batch 35): clear remaining 01/02/03 legacy overlaps (incl. all 3 visible shallow) & separate V6_FL_0/4/18 from V4 trees
    # Batch 37: kept OuterDefenses_dark_stone & OuterDefenses_outer_ground intact (restores support for 12 moat/bridge/ground objects)
    _strip_bvh_overlaps(
        "02_OuterCourt_ThreeGreatHalls",
        ["保和·山墙与檐枋", "保和殿·下檐与五进深", "太和殿下和玺_南_05", "太和殿下斗栱_南_22"],
        legacy_obj_filter={"OuterCourt_red_wood", "OuterCourt_gold", "OuterCourt_plaque_blue"},
    )
    _strip_bvh_overlaps(
        "03_InnerCourt_Palaces",
        ["交泰·四角攒尖与金顶", "坤宁·重檐庑殿与正脊"],
        legacy_obj_filter={"InnerCourt_red_wood"},
    )
    # Nudge V6 flowerbeds that overlap V4 trees or ImperialGarden_royal_walkway
    for fl_name, dx, dy in [("V6_FL_0", 2.2, 0.0), ("V6_FL_3", 2.4, 0.0), ("V6_FL_4", -5.0, -4.0), ("V6_FL_16", 0.0, 2.5), ("V6_FL_18", 7.8, 0.0)]:
        flo = bpy.data.objects.get(fl_name)
        if flo is not None and flo.library is None:
            flo.location.x += dx
            flo.location.y += dy
    # Lift V4_T_14 onto royal walkway & clear the 2 visible shallow overlaps (乾清门通道 / 穿堂通道 x InnerCourt_marble)
    v4_14 = bpy.data.objects.get("V4_T_14")
    if v4_14 is not None and v4_14.library is None:
        v4_14.location.z += 0.18
    # Batch 37: nudge 6 clashing local Plaque_* FONT objects cleanly onto exterior face of their host fascia/frame (zero support loss)
    for pq_name, dx, dy, dz in [
        ("Plaque_ZhongZhengRenHe", 0.0, -0.09, 0.42),
        ("Plaque_禊赏亭_236_348", 0.0, 0.0, -0.22),
        ("Plaque_坤宁宫_0_296", 0.0, -0.06, 0.0),
        ("Plaque_钦安殿_0_396", 0.0, -0.05, 0.0),
        ("Plaque_养心殿_-98_205", 0.0, -0.05, 0.0),
    ]:
        pq = bpy.data.objects.get(pq_name)
        if pq is not None and pq.library is None:
            pq.location.x += dx
            pq.location.y += dy
            pq.location.z += dz
    for ch_name, dz in [("穿堂通道", 0.025)]:
        cho = bpy.data.objects.get(ch_name)
        if cho is not None and cho.library is None:
            cho.location.z += dz
    # Round 4 (Batch 36): remove migrated legacy ImperialGarden_royal_walkway (now owned by garden.py 御园·甬路石基)
    ig_rw = bpy.data.objects.get("ImperialGarden_royal_walkway")
    if ig_rw is not None and ig_rw.library is None:
        bpy.data.objects.remove(ig_rw, do_unlink=True)
    # Batch 37: keep ImperialGarden_red_wall seated on Z=0.0 (reverted +0.101m lift that left it floating)
    # Batch 46: step ImperialGarden_red_wall north wall (Y=420.55..421.45) cleanly over Z=0.16 central royal road (X in [-5.75, 5.75])
    ig_rw_obj = bpy.data.objects.get("ImperialGarden_red_wall")
    if ig_rw_obj is not None and ig_rw_obj.type == "MESH" and ig_rw_obj.library is None:
        bm_rw = bmesh.new()
        bm_rw.from_mesh(ig_rw_obj.data)
        # Find the single Y=420.55..421.45 north wall box crossing X in [-22.5, 22.5] and split into 3 seated segments
        del_faces = []
        for f in bm_rw.faces:
            ys = [v.co.y for v in f.verts]
            xs = [v.co.x for v in f.verts]
            if min(ys) >= 420.50 and max(ys) <= 421.50 and min(xs) >= -22.55 and max(xs) <= 22.55:
                del_faces.append(f)
        if del_faces:
            mat_idx = del_faces[0].material_index
            bmesh.ops.delete(bm_rw, geom=del_faces, context="FACES")
            for x0, x1, z0, z1 in [
                (-21.548, -5.752, 0.0001, 4.2),
                (-5.750, 5.750, 0.161, 4.2),
                (5.752, 21.548, 0.0001, 4.2),
            ]:
                ret = bmesh.ops.create_cube(bm_rw, size=1.0)
                for v in ret["verts"]:
                    v.co.x = x0 if v.co.x < 0 else x1
                    v.co.y = 420.55 if v.co.y < 0 else 421.45
                    v.co.z = z0 if v.co.z < 0 else z1
                for f in set(f for v in ret["verts"] for f in v.link_faces):
                    f.material_index = mat_idx
            bm_rw.normal_update()
            bm_rw.to_mesh(ig_rw_obj.data)
            ig_rw_obj.data.update()
        bm_rw.free()
    # Batch 46: seat underground tail vertices of OuterCourt_carved_marble (Z=-0.173) onto Z=0.161 central royal road
    oc_cm = bpy.data.objects.get("OuterCourt_carved_marble")
    if oc_cm is not None and oc_cm.type == "MESH" and oc_cm.library is None:
        for v in oc_cm.data.vertices:
            if v.co.z < 0.161 and abs(v.co.x) <= 2.0 and -350.0 < v.co.y < -344.0:
                v.co.z = 0.161
        oc_cm.data.update()
    # Batch 46: seat underground bottom vertices of ImperialGarden_marble (Z=-0.10) onto Z=0.001 courtyard ground
    ig_mb = bpy.data.objects.get("ImperialGarden_marble")
    if ig_mb is not None and ig_mb.type == "MESH" and ig_mb.library is None:
        for v in ig_mb.data.vertices:
            if v.co.z < 0.001:
                v.co.z = 0.001
        ig_mb.data.update()
    # Strip legacy InnerCourt_yellow_ridge (overlaps 养心殿 roof/facade) & InnerCourt_gold (overlaps 乾清宫月台礼器)
    _strip_bvh_overlaps(
        "03_InnerCourt_Palaces",
        ["养心殿·歇山顶", "养心殿·前殿隔扇及梁枋", "乾清宫·月台龟鹤日晷与嘉量细部"],
        legacy_obj_filter={"InnerCourt_yellow_ridge", "InnerCourt_gold"},
    )
    # Strip legacy 13_内廷与门厅 corridor shells (后寝通道 / 养心殿后墙通道) where they intersect 养心殿 module parts or InnerCourt_marble
    _strip_bvh_overlaps(
        "13_内廷与门厅",
        [o.name for o in bpy.data.objects if o.type == "MESH" and (o.name == "养寝·隔断梁顶" or o.name.startswith("养寝分隔·") or o.name in ("养心殿·前殿主圆柱", "养心殿·前殿隔扇及梁枋", "养心·罩枋与平顶", "InnerCourt_marble"))],
        legacy_obj_filter={"养心殿后墙通道"},
    )
    _strip_bvh_overlaps(
        "02_OuterCourt_ThreeGreatHalls",
        [o.name for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("中和") or o.name.startswith("保和"))],
        legacy_obj_filter={"OuterCourt_red_wood", "OuterCourt_yellow_tile", "OuterCourt_caihua"},
    )

    # Round 2+6 (Batch 36): Carve clean underground recesses in 宫城地坪与金水河岸 (Z in [-1.5, 0.0])
    # Run each disjoint cutter group separately so EXACT Boolean never sees self-intersecting cutters,
    # and keep z_cap = -0.003 under stairs/drains so the walkable Z=0.0 ground skin stays 100% intact!
    g_obj = bpy.data.objects.get("宫城地坪与金水河岸")
    if g_obj is not None and g_obj.type == "MESH" and g_obj.library is None:
        _bg = bmesh.new()
        _bg.from_mesh(g_obj.data)
        bmesh.ops.remove_doubles(_bg, verts=_bg.verts[:], dist=1e-4)
        bmesh.ops.triangulate(_bg, faces=_bg.faces[:])
        bmesh.ops.recalc_face_normals(_bg, faces=_bg.faces[:])
        _bg.to_mesh(g_obj.data)
        _bg.free()
        g_obj.data.update()

        def _apply_gcut(cm, tag):
            if not getattr(cm, 'points', True):
                return
            gcut = cm.finish(f"_tmp_gcut_{tag}", bpy.context.scene.collection)
            mod = g_obj.modifiers.new(name=f"GroundCut_{tag}", type="BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "EXACT"
            mod.object = gcut
            bpy.context.view_layer.update()
            d2 = bpy.context.evaluated_depsgraph_get()
            nm = bpy.data.meshes.new_from_object(g_obj.evaluated_get(d2))
            g_obj.modifiers.remove(mod)
            om = g_obj.data
            g_obj.data = nm
            if om.users == 0:
                bpy.data.meshes.remove(om)
            bpy.data.objects.remove(gcut, do_unlink=True)

        deps_g = bpy.context.evaluated_depsgraph_get()
        box_cnt = 0

        # Batch A: Moat culverts & bridges (disjoint outer perimeter boxes, z_cap = 0.005)
        cm_a = Mesh()
        for co in bpy.data.objects:
            if co.type == "MESH" and (co.name in ("西北进水涵洞闸口", "午门西涵洞闸口", "午门东涵洞闸口", "东南出水涵洞闸口") or co.name.endswith("护城河桥")):
                eo = co.evaluated_get(deps_g)
                mw = co.matrix_world
                pts = [mw @ v.co for v in eo.data.vertices if (mw @ v.co).z < -0.002]
                if not pts:
                    continue
                x0, x1 = min(p.x for p in pts) - 0.02, max(p.x for p in pts) + 0.02
                y0, y1 = min(p.y for p in pts) - 0.02, max(p.y for p in pts) + 0.02
                z0 = max(-1.50, min(p.z for p in pts) - 0.02)
                if 0.005 > z0 + 0.01:
                    cm_a.box("WhiteMarble", (x0 + x1) * 0.5, (y0 + y1) * 0.5, z0, x1 - x0, y1 - y0, 0.005 - z0)
                    box_cnt += 1
        _apply_gcut(cm_a, "moat")

        # Batch B: Lower royal ramp toes (only 踏跺与垂带 — disjoint AABBs that already enclose 御路石; z_cap = -0.003 keeps walkable Z=0.0 intact!)
        cm_b = Mesh()
        for co in bpy.data.objects:
            if co.type == "MESH" and co.name.endswith("·踏跺与垂带") and (
                co.name.startswith("保和殿北·下层") or co.name.startswith("太和殿南·下层")
                or co.name.startswith("连台西·下层") or co.name.startswith("连台东·下层")
            ):
                eo = co.evaluated_get(deps_g)
                mw = co.matrix_world
                pts = [mw @ v.co for v in eo.data.vertices if (mw @ v.co).z < -0.002]
                if not pts:
                    continue
                x0, x1 = min(p.x for p in pts) - 0.02, max(p.x for p in pts) + 0.02
                y0, y1 = min(p.y for p in pts) - 0.02, max(p.y for p in pts) + 0.02
                z0 = max(-1.48, min(p.z for p in pts) - 0.02)
                z1 = -0.003
                if z1 > z0 + 0.01:
                    cm_b.box("WhiteMarble", (x0 + x1) * 0.5, (y0 + y1) * 0.5, z0, x1 - x0, y1 - y0, z1 - z0)
                    box_cnt += 1
        _apply_gcut(cm_b, "ramps")

        # Batch C: 2 longitudinal underground drain mains (disjoint at X=+/-28.0)
        cm_c = Mesh()
        for sx in (-1, 1):
            cm_c.box("WhiteMarble", sx * 28.0, (-379.05 + 86.0) * 0.5, -1.48, 1.10, 86.0 - (-379.05), 1.475)
            box_cnt += 1
        _apply_gcut(cm_c, "drain_mains")

        # Batch D: Outfall headwalls (disjoint at X=+/-28.0, Y=-378.65)
        cm_d = Mesh()
        for sx in (-1, 1):
            cm_d.box("WhiteMarble", sx * 28.0, -378.65, -1.48, 2.20, 1.10, 1.475)
            box_cnt += 1
        _apply_gcut(cm_d, "drain_outfalls")

        # Batch E: 36 lateral drain feeders (cut per tier level so feeders at distinct Y never self-intersect)
        from terrace import profile as _tprof
        for _lv in range(3):
            cm_e = Mesh()
            for _px, _py in _tprof(_lv, -0.72):
                _mx = 28.0 if _px >= 0.0 else -28.0
                cm_e.box("WhiteMarble", (_px + _mx) * 0.5, _py, -1.48, abs(_px - _mx) + 0.60, 0.60, 1.475)
                box_cnt += 1
            _apply_gcut(cm_e, f"feeders_{_lv}")

        # Batch F: 36 drain riser shafts strictly inside the solid Three Terraces footprint (Z in [-1.48, +0.02])
        for _lv in range(3):
            cm_f = Mesh()
            for _px, _py in _tprof(_lv, -0.72):
                cm_f.box("WhiteMarble", _px, _py, -1.48, 0.46, 0.46, 1.50)
                box_cnt += 1
            _apply_gcut(cm_f, f"risers_{_lv}")

        print(f"GROUND_VOIDS: carved {box_cnt} disjoint AABB underground recesses in 宫城地坪与金水河岸 (verts={len(g_obj.data.vertices)})", flush=True)
