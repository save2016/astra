"""Batch 17 + Batch 19: Imperial City central axis plazas, Chaofang galleries with bay doors/windows, and Shenwumen-Jingshan link."""

import bpy
from geometry import Mesh, material

COL_NAME = "C1_皇城中轴衔接"


def _ensure_materials():
    specs = [
        ("Axis_Plaza_Stone", (0.46, 0.44, 0.40), 0.78),
        ("Axis_Royal_Walkway", (0.58, 0.56, 0.51), 0.68),
        ("Axis_Red_Wall", (0.42, 0.085, 0.065), 0.62),
        ("Axis_Yellow_Tile", (0.68, 0.46, 0.07), 0.34),
        ("Axis_Grey_Roof", (0.24, 0.25, 0.26), 0.58),
        ("Axis_Marble", (0.76, 0.74, 0.69), 0.52),
        ("Axis_Red_Wood", (0.34, 0.055, 0.042), 0.45),
        ("Axis_Window_Paper", (0.86, 0.82, 0.72), 0.75),
        ("Axis_Caihua", (0.09, 0.25, 0.22), 0.48),
        ("Axis_Bronze", (0.72, 0.44, 0.12), 0.30),
    ]
    for name, color, rough in specs:
        if name not in bpy.data.materials:
            material(name, color, rough)
    return tuple(s[0] for s in specs)


def _build_gallery(col, name, cx, y0, y1, width, m_stone, m_red, m_wood, m_roof, m_paper, m_caihua):
    """Build an Imperial Court side gallery (朝房庑廊) with plinth, bay doors/windows, columns, brackets, steps & roof."""
    m = Mesh()
    dy = y1 - y0
    cy = (y0 + y1) / 2.0
    # Stone plinth Z[0.0, 0.45]
    m.box(m_stone, cx, cy, 0.0, width + 1.2, dy + 1.2, 0.45)
    # Main red wall body Z[0.45, 4.35]
    m.box(m_red, cx, cy, 0.45, width - 1.6, dy - 0.8, 3.90)
    # Inner arcade veranda beam, caihua frieze & eave Z[3.65, 4.45]
    in_sign = -1.0 if cx > 0 else 1.0
    x_col = cx + in_sign * (width * 0.5 - 0.45)
    x_wall = cx + in_sign * (width * 0.5 - 0.80)
    m.box(m_wood, x_col, cy, 3.90, 0.55, dy - 0.6, 0.55)
    m.box(m_caihua, x_col, cy, 3.60, 0.42, dy - 0.8, 0.32)

    # Columns along inner veranda every ~8m + stone column bases (柱础石) + brackets (雀替) + bay doors/windows (格扇门/槛窗)
    n_col = max(2, int(dy // 8.0))
    bay_len = (dy - 1.6) / n_col
    for i in range(n_col + 1):
        py = y0 + 0.8 + bay_len * i
        # Column base stone (柱础石)
        m.box(m_stone, x_col, py, 0.45, 0.62, 0.62, 0.14)
        # Veranda column
        m.box(m_wood, x_col, py, 0.59, 0.42, 0.42, 3.36)
        # Decorative timber brackets (雀替) flanking each column top
        if i < n_col:
            m.box(m_caihua, x_col, py + 0.45, 3.32, 0.24, 0.50, 0.32)
        if i > 0:
            m.box(m_caihua, x_col, py - 0.45, 3.32, 0.24, 0.50, 0.32)

    # Bay-by-bay inner facade joinery (格扇门与槛窗) + 3-step entrance stone stairs (三步踏跺)
    for i in range(n_col):
        by = y0 + 0.8 + bay_len * (i + 0.5)
        span = bay_len - 0.80
        is_door = (i in (1, n_col // 2, n_col - 2))
        if is_door:
            # Four-leaf lattice door (四扇格扇门) with crimson mullions & paper upper panels
            m.box(m_wood, x_wall + in_sign * 0.06, by, 0.48, 0.14, span * 0.72, 2.98)
            m.box(m_paper, x_wall + in_sign * 0.10, by, 1.55, 0.08, span * 0.64, 1.75)
            for k in (-1.5, -0.5, 0.5, 1.5):
                m.box(m_wood, x_wall + in_sign * 0.13, by + k * (span * 0.16), 0.50, 0.06, 0.08, 2.94)
            # 3-step stone entrance stairs tucked within plinth overhang (keeping exact outer X bbox)
            for s in range(3):
                sx = cx + in_sign * (width * 0.5 + 0.12 + s * 0.16)
                m.box(m_stone, sx, by, 0.0, 0.22, span * 0.58, 0.45 - s * 0.13)
        else:
            # Clerestory lattice window (三扇槛窗) above brick sill wall
            m.box(m_stone, x_wall + in_sign * 0.05, by, 1.38, 0.18, span * 0.78, 0.12)
            m.box(m_wood, x_wall + in_sign * 0.06, by, 1.50, 0.14, span * 0.74, 1.92)
            m.box(m_paper, x_wall + in_sign * 0.10, by, 1.62, 0.08, span * 0.66, 1.68)
            for k in (-1.0, 0.0, 1.0):
                m.box(m_wood, x_wall + in_sign * 0.13, by + k * (span * 0.22), 1.52, 0.06, 0.07, 1.88)
            # Horizontal window muntin bar
            m.box(m_wood, x_wall + in_sign * 0.13, by, 2.42, 0.06, span * 0.68, 0.07)

    # Pitched hip-and-gable roof via stepped prism/loft Z[4.35, 6.85]
    half_w = width * 0.5 + 1.1
    m.loft(
        m_roof,
        [
            [
                (cx - half_w, y0 - 0.8, 4.35),
                (cx + half_w, y0 - 0.8, 4.35),
                (cx + 0.35, y0 + 0.8, 6.85),
                (cx - 0.35, y0 + 0.8, 6.85),
            ],
            [
                (cx - half_w, y1 + 0.8, 4.35),
                (cx + half_w, y1 + 0.8, 4.35),
                (cx + 0.35, y1 - 0.8, 6.85),
                (cx - 0.35, y1 - 0.8, 6.85),
            ],
        ],
    )
    # Ridge beam
    m.box(m_roof, cx, cy, 6.80, 0.65, dy - 1.4, 0.42)
    return m.finish(name, col)


def _build_side_gate(col, name, cx, cy, m_stone, m_red, m_wood, m_roof, m_bronze):
    """Build Quezuomen / Queyoumen (阙左门/阙右门) ceremonial side gate with crimson door leaves & bronze studs."""
    m = Mesh()
    w, d = 18.0, 9.0
    m.box(m_stone, cx, cy, 0.0, w + 1.6, d + 1.6, 0.60)
    # Two flanking piers + central pier pair leaving 3 portal openings
    for px, pw in [(-7.2, 3.6), (-2.4, 2.0), (2.4, 2.0), (7.2, 3.6)]:
        m.box(m_red, cx + px, cy, 0.60, pw, d - 0.6, 4.60)
    # Crimson door leaves & stone thresholds inside the 3 portals
    for px, pw in [(-4.8, 2.6), (0.0, 2.6), (4.8, 2.6)]:
        m.box(m_stone, cx + px, cy, 0.60, pw, 0.55, 0.22)
        m.box(m_wood, cx + px, cy, 0.82, pw - 0.14, 0.22, 3.35)
        # Bronze door stud rows (门钉饰条)
        for rz in (1.45, 2.15, 2.85, 3.55):
            m.box(m_bronze, cx + px, cy, rz, pw - 0.36, 0.28, 0.07)
    # Lintel above portals
    m.box(m_red, cx, cy, 4.20, w, d - 0.4, 1.20)
    m.box(m_wood, cx, cy, 5.10, w + 0.6, d + 0.4, 0.55)
    # Roof Z[5.40, 8.80]
    hw, hd = w * 0.5 + 1.4, d * 0.5 + 1.3
    m.loft(
        m_roof,
        [
            [
                (cx - hw, cy - hd, 5.40),
                (cx + hw, cy - hd, 5.40),
                (cx + hw - 2.6, cy - 0.4, 8.80),
                (cx - hw + 2.6, cy - 0.4, 8.80),
            ],
            [
                (cx - hw, cy + hd, 5.40),
                (cx + hw, cy + hd, 5.40),
                (cx + hw - 2.6, cy + 0.4, 8.80),
                (cx - hw + 2.6, cy + 0.4, 8.80),
            ],
        ],
    )
    m.box(m_roof, cx, cy, 8.75, w - 3.0, 0.70, 0.48)
    return m.finish(name, col)


def apply_city(scene):
    """Add Batch 17+19 Imperial City central axis plazas, detailed Wumen-Duanmen galleries, and Shenwumen-Jingshan link."""
    old = bpy.data.collections.get(COL_NAME)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    m_plaza, m_walk, m_red, m_roof, m_grey_roof, m_stone, m_wood, m_paper, m_caihua, m_bronze = _ensure_materials()

    # 1. Wumen - Duanmen ceremonial forecourt plaza paving (Y[-838.0, -555.5], Z[-0.12, -0.020])
    mp = Mesh()
    mp.box(m_plaza, 0.0, (-838.0 + -555.5) / 2.0, -0.120, 210.0, 838.0 - 555.5, 0.100)
    mp.finish("午门端门广场铺地", col)

    # 2. East & West Chaofang galleries (东西朝房庑廊), split at Y[-712, -696] for Taimiao / Shejitan side gates
    _build_gallery(col, "东朝房北段",  96.0, -696.0, -582.0, 11.0, m_stone, m_red, m_wood, m_roof, m_paper, m_caihua)
    _build_gallery(col, "东朝房南段",  96.0, -826.0, -712.0, 11.0, m_stone, m_red, m_wood, m_roof, m_paper, m_caihua)
    _build_gallery(col, "西朝房北段", -96.0, -696.0, -582.0, 11.0, m_stone, m_red, m_wood, m_roof, m_paper, m_caihua)
    _build_gallery(col, "西朝房南段", -96.0, -826.0, -712.0, 11.0, m_stone, m_red, m_wood, m_roof, m_paper, m_caihua)

    # 3. Quezuomen & Queyoumen (阙左门/阙右门) at north end of Wumen-Duanmen forecourt
    _build_side_gate(col, "阙左门",  72.0, -592.0, m_stone, m_red, m_wood, m_roof, m_bronze)
    _build_side_gate(col, "阙右门", -72.0, -592.0, m_stone, m_red, m_wood, m_roof, m_bronze)

    # 4. Shenwumen - Jingshan north plaza paving (Y[555.5, 597.3], Z[-0.12, -0.020])
    np_mesh = Mesh()
    np_mesh.box(m_plaza, 0.0, (555.5 + 597.3) / 2.0, -0.120, 190.0, 597.3 - 555.5, 0.100)
    np_mesh.finish("神武门北广场铺地", col)

    # 5. Shenwumen - Jingshan royal walkway link (Y[555.5, 600.0], Z[-0.05, 0.060]) closing the 44.5m gap
    nw = Mesh()
    nw.box(m_walk, 0.0, (555.5 + 600.0) / 2.0, -0.050, 14.0, 600.0 - 555.5, 0.110)
    # Stone curb borders
    nw.box(m_stone, -7.25, (555.5 + 600.0) / 2.0, -0.050, 0.50, 600.0 - 555.5, 0.130)
    nw.box(m_stone,  7.25, (555.5 + 600.0) / 2.0, -0.050, 0.50, 600.0 - 555.5, 0.130)
    nw.finish("神武门景山衔接御路", col)

    # 6. East & West boundary stelae bases (下马碑座) on Shenwumen north plaza
    for sname, sx in [("神武门东下马碑座", 62.0), ("神武门西下马碑座", -62.0)]:
        sm = Mesh()
        sm.box(m_stone, sx, 576.0, 0.0, 2.2, 1.2, 0.85)
        sm.box(m_stone, sx, 576.0, 0.85, 1.1, 0.42, 2.40)
        sm.finish(sname, col)
