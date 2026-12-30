"""Batch 17: Imperial City central axis refinement (Wumen-Duanmen forecourt & Shenwumen-Jingshan link)."""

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
    ]
    for name, color, rough in specs:
        if name not in bpy.data.materials:
            material(name, color, rough)
    return tuple(s[0] for s in specs)


def _build_gallery(col, name, cx, y0, y1, width, m_stone, m_red, m_wood, m_roof):
    """Build an Imperial Court side gallery (朝房庑廊) with base, walls, colonnade, and pitched roof."""
    m = Mesh()
    dy = y1 - y0
    cy = (y0 + y1) / 2.0
    # Stone plinth Z[0.0, 0.45]
    m.box(m_stone, cx, cy, 0.0, width + 1.2, dy + 1.2, 0.45)
    # Main red wall body Z[0.45, 4.35]
    m.box(m_red, cx, cy, 0.45, width - 1.6, dy - 0.8, 3.90)
    # Inner arcade veranda beam & eave Z[3.90, 4.45]
    in_sign = -1.0 if cx > 0 else 1.0
    m.box(m_wood, cx + in_sign * (width * 0.5 - 0.45), cy, 3.90, 0.55, dy - 0.6, 0.55)
    # Columns along inner veranda every 8m
    n_col = max(2, int(dy // 8.0))
    for i in range(n_col + 1):
        py = y0 + 0.8 + (dy - 1.6) * (i / n_col)
        m.box(m_wood, cx + in_sign * (width * 0.5 - 0.45), py, 0.45, 0.42, 0.42, 3.50)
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


def _build_side_gate(col, name, cx, cy, m_stone, m_red, m_wood, m_roof):
    """Build Quezuomen / Queyoumen (阙左门/阙右门) ceremonial side gate."""
    m = Mesh()
    w, d = 18.0, 9.0
    m.box(m_stone, cx, cy, 0.0, w + 1.6, d + 1.6, 0.60)
    # Two flanking piers + central pier pair leaving 3 portal openings
    for px, pw in [(-7.2, 3.6), (-2.4, 2.0), (2.4, 2.0), (7.2, 3.6)]:
        m.box(m_red, cx + px, cy, 0.60, pw, d - 0.6, 4.60)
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
    """Add Batch 17 Imperial City central axis plazas, Wumen-Duanmen galleries, and Shenwumen-Jingshan link."""
    old = bpy.data.collections.get(COL_NAME)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    m_plaza, m_walk, m_red, m_roof, m_grey_roof, m_stone, m_wood = _ensure_materials()

    # 1. Wumen - Duanmen ceremonial forecourt plaza paving (Y[-838.0, -555.5], Z[-0.12, -0.020])
    mp = Mesh()
    mp.box(m_plaza, 0.0, (-838.0 + -555.5) / 2.0, -0.120, 210.0, 838.0 - 555.5, 0.100)
    mp.finish("午门端门广场铺地", col)

    # 2. East & West Chaofang galleries (东西朝房庑廊), split at Y[-712, -696] for Taimiao / Shejitan side gates
    _build_gallery(col, "东朝房北段",  96.0, -696.0, -582.0, 11.0, m_stone, m_red, m_wood, m_roof)
    _build_gallery(col, "东朝房南段",  96.0, -826.0, -712.0, 11.0, m_stone, m_red, m_wood, m_roof)
    _build_gallery(col, "西朝房北段", -96.0, -696.0, -582.0, 11.0, m_stone, m_red, m_wood, m_roof)
    _build_gallery(col, "西朝房南段", -96.0, -826.0, -712.0, 11.0, m_stone, m_red, m_wood, m_roof)

    # 3. Quezuomen & Queyoumen (阙左门/阙右门) at north end of Wumen-Duanmen forecourt
    _build_side_gate(col, "阙左门",  72.0, -592.0, m_stone, m_red, m_wood, m_roof)
    _build_side_gate(col, "阙右门", -72.0, -592.0, m_stone, m_red, m_wood, m_roof)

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
