from pathlib import Path
import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col

def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def create_mesh_obj(name, bm, col, mat=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, col)
    if mat is not None:
        if isinstance(mat, list):
            for m in mat:
                obj.data.materials.append(m)
        else:
            obj.data.materials.append(mat)
    return obj

def add_box(bm, cx, cy, cz, sx, sy, sz, mat_idx=0):
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.transform(bm, matrix=mat, verts=verts)
    for v in verts:
        for f in v.link_faces:
            f.material_index = mat_idx

def add_cylinder(bm, cx, cy, cz, r_bot, r_top, depth, segs=16, mat_idx=0):
    res = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r_bot, radius2=r_top, depth=depth
    )
    verts = res["verts"]
    mat = Matrix.Translation((cx, cy, cz))
    bmesh.ops.transform(bm, matrix=mat, verts=verts)
    for v in verts:
        for f in v.link_faces:
            f.material_index = mat_idx

# ---------------------------------------------------------------------------
# Materials (PBR Cycles)
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def new_mat(name):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf

    # 1. White Marble (汉白玉)
    m, nt, bsdf = new_mat("WhiteMarble")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise1 = nt.nodes.new("ShaderNodeTexNoise")
    noise1.inputs["Scale"].default_value = 0.65
    noise1.inputs["Detail"].default_value = 6.0
    noise1.inputs["Roughness"].default_value = 0.55
    nt.links.new(tex_coord.outputs["Object"], noise1.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.64, 0.61, 0.56, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.80, 0.77, 0.72, 1.0)
    nt.links.new(noise1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(noise1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.48
    mats["marble"] = m

    # 2. Carved Marble Ramp (御路石 - slightly warmer relief feel)
    m, nt, bsdf = new_mat("CarvedMarble")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Distortion"].default_value = 1.6
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.68, 0.65, 0.59, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.85, 0.82, 0.76, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.52
    mats["carved_marble"] = m

    # 3. Imperial Yellow Glazed Roof Tiles (黄琉璃瓦)
    m, nt, bsdf = new_mat("YellowGlazedTile")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 2.6
    brick.inputs["Mortar Size"].default_value = 0.04
    brick.inputs["Mortar Smooth"].default_value = 0.2
    brick.inputs["Color1"].default_value = (0.76, 0.44, 0.03, 1.0)
    brick.inputs["Color2"].default_value = (0.90, 0.56, 0.05, 1.0)
    brick.inputs["Mortar"].default_value = (0.36, 0.19, 0.015, 1.0)
    brick.inputs["Brick Width"].default_value = 0.32
    brick.inputs["Row Height"].default_value = 0.55
    nt.links.new(mapping.outputs["Vector"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = 0.15
    nt.links.new(brick.outputs["Color"], mix_col.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.03
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.20
    bsdf.inputs["Specular IOR Level"].default_value = 0.65
    bsdf.inputs["Coat Weight"].default_value = 0.85
    bsdf.inputs["Coat Roughness"].default_value = 0.10
    mats["yellow_tile"] = m

    # 4. Glazed Roof Ridge / Gold Ornament
    m, nt, bsdf = new_mat("YellowRidge")
    bsdf.inputs["Base Color"].default_value = (0.85, 0.52, 0.04, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Coat Weight"].default_value = 0.90
    bsdf.inputs["Coat Roughness"].default_value = 0.08
    mats["yellow_ridge"] = m

    # 5. Imperial Vermilion Wood (朱红漆柱与门窗)
    m, nt, bsdf = new_mat("VermilionWood")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.2
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.20, 0.016, 0.012, 1.0)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (0.32, 0.028, 0.018, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    bsdf.inputs["Coat Weight"].default_value = 0.35
    bsdf.inputs["Coat Roughness"].default_value = 0.25
    mats["red_wood"] = m

    # 6. Palace Red Plaster Wall (宫墙红灰)
    m, nt, bsdf = new_mat("PalaceWallRed")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.5
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.20, 0.024, 0.016, 1.0)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (0.30, 0.038, 0.024, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    mats["red_wall"] = m

    # 7. He-Xi Caihua Blue-Green Eave Beams (和玺彩画石青/石绿)
    m, nt, bsdf = new_mat("CaihuaBlue")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.5
    wave.inputs["Distortion"].default_value = 0.4
    nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.025, 0.08, 0.14, 1.0)   # Prussian blue
    e1 = ramp.color_ramp.elements.new(0.55)
    e1.color = (0.03, 0.14, 0.10, 1.0)                             # Malachite green
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = (0.55, 0.36, 0.06, 1.0)    # Gold trim
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["caihua"] = m

    # 8. Gilded Gold Trim / Plaque Border (鎏金)
    m, nt, bsdf = new_mat("GildedGold")
    bsdf.inputs["Base Color"].default_value = (0.85, 0.62, 0.14, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.24
    mats["gold"] = m

    # 9. Aged Imperial Bronze (古铜 - 铜鼎/铜鹤/铜龟)
    m, nt, bsdf = new_mat("AgedBronze")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.0
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.09, 0.075, 0.05, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.20, 0.16, 0.09, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.38
    mats["bronze"] = m

    # 10. Imperial Plaque Blue (匾额石青底)
    m, nt, bsdf = new_mat("PlaqueBlue")
    bsdf.inputs["Base Color"].default_value = (0.018, 0.045, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.30
    mats["plaque_blue"] = m

    # 11. Lattice Window Paper / Interior Shadow (窗纸/殿内幽暗)
    m, nt, bsdf = new_mat("WindowPaper")
    bsdf.inputs["Base Color"].default_value = (0.58, 0.52, 0.42, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    mats["window_paper"] = m

    # 12. Courtyard Stone Flagstones (广场石板)
    m, nt, bsdf = new_mat("CourtyardStone")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 0.75
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Color1"].default_value = (0.34, 0.32, 0.29, 1.0)
    brick.inputs["Color2"].default_value = (0.42, 0.39, 0.35, 1.0)
    brick.inputs["Mortar"].default_value = (0.19, 0.18, 0.16, 1.0)
    brick.inputs["Brick Width"].default_value = 1.1
    brick.inputs["Row Height"].default_value = 0.75
    nt.links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.08
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = 0.22
    nt.links.new(brick.outputs["Color"], mix_col.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.78
    mats["courtyard"] = m

    # 13. Royal Stone Walkway (中轴御道石板)
    m, nt, bsdf = new_mat("RoyalWalkway")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 0.55
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Color1"].default_value = (0.50, 0.47, 0.43, 1.0)
    brick.inputs["Color2"].default_value = (0.58, 0.55, 0.50, 1.0)
    brick.inputs["Mortar"].default_value = (0.26, 0.24, 0.22, 1.0)
    brick.inputs["Brick Width"].default_value = 1.4
    brick.inputs["Row Height"].default_value = 1.0
    nt.links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    mats["walkway"] = m

    return mats

# ---------------------------------------------------------------------------
# Courtyard & Enclosing Palace Walls
# ---------------------------------------------------------------------------
def build_courtyard(col, mats):
    bm = bmesh.new()
    # Main ground plane
    add_box(bm, 0.0, 10.0, -0.25, 260.0, 260.0, 0.5, 0)
    create_mesh_obj("CourtyardGround", bm, col, mats["courtyard"])

    # Central imperial axial walkway (丹陛大道)
    bm = bmesh.new()
    add_box(bm, 0.0, -68.0, 0.04, 10.5, 92.0, 0.08, 0)
    # Marble edge curbs along axial walkway
    add_box(bm, -5.45, -68.0, 0.08, 0.4, 92.0, 0.16, 1)
    add_box(bm, 5.45, -68.0, 0.08, 0.4, 92.0, 0.16, 1)
    create_mesh_obj("RoyalWalkway", bm, col, [mats["walkway"], mats["marble"]])

    # Flanking East/West Palace Corridors (东西庑 silhouettes at X = +-78m)
    bm_wall = bmesh.new()
    bm_roof = bmesh.new()
    for side in (-1, 1):
        wx = side * 78.0
        # Long red corridor wall
        add_box(bm_wall, wx, -15.0, 4.2, 7.0, 175.0, 8.4, 0)
        # Corridor columns facing courtyard
        for iy in range(-95, 70, 6):
            add_cylinder(bm_wall, wx - side * 4.0, iy, 3.8, 0.28, 0.26, 7.6, 10, 0)
        # Yellow pitched roof on corridor
        # Simple gabled roof prism
        verts_l = [
            bm_roof.verts.new((wx - 5.2, -103.0, 8.2)),
            bm_roof.verts.new((wx + 5.2, -103.0, 8.2)),
            bm_roof.verts.new((wx, -103.0, 11.4)),
            bm_roof.verts.new((wx - 5.2, 73.0, 8.2)),
            bm_roof.verts.new((wx + 5.2, 73.0, 8.2)),
            bm_roof.verts.new((wx, 73.0, 11.4)),
        ]
        bm_roof.faces.new((verts_l[0], verts_l[3], verts_l[5], verts_l[2]))
        bm_roof.faces.new((verts_l[1], verts_l[2], verts_l[5], verts_l[4]))
        bm_roof.faces.new((verts_l[0], verts_l[2], verts_l[1]))
        bm_roof.faces.new((verts_l[3], verts_l[4], verts_l[5]))

    # Distant northern enclosing wall / Zhonghedian silhouette far behind (Y = 72m)
    add_box(bm_wall, 0.0, 74.0, 4.5, 165.0, 4.0, 9.0, 0)
    create_mesh_obj("EnclosingCorridors", bm_wall, col, mats["red_wall"])
    create_mesh_obj("EnclosingRoofs", bm_roof, col, mats["yellow_tile"])

# ---------------------------------------------------------------------------
# Three-Tier White Marble Terrace (三层汉白玉须弥座台基)
# ---------------------------------------------------------------------------
def build_terrace(col, mats):
    bm_marble = bmesh.new()
    bm_carved = bmesh.new()

    tiers = [
        # (x_half, y_min, y_max, z_bot, z_top)
        (45.0, -23.0, 32.0, 0.0, 2.7),
        (40.0, -18.0, 29.0, 2.7, 5.3),
        (35.0, -13.0, 26.0, 5.3, 8.0),
    ]

    for ti, (xh, y0, y1, zb, zt) in enumerate(tiers):
        h = zt - zb
        cy = (y0 + y1) * 0.5
        sy = y1 - y0
        sx = xh * 2.0

        # Sumeru base molding (须弥座: bottom plinth, recessed waist, top projecting lip)
        add_box(bm_marble, 0.0, cy, zb + h * 0.14, sx + 0.5, sy + 0.5, h * 0.28)
        add_box(bm_marble, 0.0, cy, zb + h * 0.54, sx - 0.15, sy - 0.15, h * 0.52)
        add_box(bm_marble, 0.0, cy, zt - h * 0.10, sx + 0.45, sy + 0.45, h * 0.20)

        # Perimeter balustrades (望柱、栏板) and dragon spouts (螭首)
        post_spacing = 2.4
        bal_h = 1.15
        spout_z = zt - 0.16

        # Helper to place a balustrade segment along X at fixed Y
        def add_bal_x(x_start, x_end, y_pos, spout_dir_y):
            length = x_end - x_start
            n = max(1, int(round(length / post_spacing)))
            dx = length / n
            for i in range(n + 1):
                px = x_start + i * dx
                # Post (望柱)
                add_box(bm_marble, px, y_pos, zt + bal_h * 0.5, 0.28, 0.28, bal_h)
                # Carved finial head (望柱头)
                add_cylinder(bm_marble, px, y_pos, zt + bal_h + 0.18, 0.15, 0.08, 0.36, 8)
                # Projecting marble water spout (螭首) below each post
                if spout_dir_y != 0:
                    add_box(bm_marble, px, y_pos + spout_dir_y * 0.65, spout_z, 0.20, 0.95, 0.20)
                if i < n:
                    mx = px + dx * 0.5
                    # Lower plinth rail, panel, top handrail
                    add_box(bm_marble, mx, y_pos, zt + 0.14, dx - 0.24, 0.26, 0.28)
                    add_box(bm_marble, mx, y_pos, zt + 0.56, dx - 0.26, 0.14, 0.58)
                    add_box(bm_marble, mx, y_pos, zt + 0.94, dx - 0.22, 0.24, 0.18)

        # Helper to place a balustrade segment along Y at fixed X
        def add_bal_y(y_start, y_end, x_pos, spout_dir_x):
            length = y_end - y_start
            n = max(1, int(round(length / post_spacing)))
            dy = length / n
            for i in range(n + 1):
                py = y_start + i * dy
                add_box(bm_marble, x_pos, py, zt + bal_h * 0.5, 0.28, 0.28, bal_h)
                add_cylinder(bm_marble, x_pos, py, zt + bal_h + 0.18, 0.15, 0.08, 0.36, 8)
                if spout_dir_x != 0:
                    add_box(bm_marble, x_pos + spout_dir_x * 0.65, py, spout_z, 0.95, 0.20, 0.20)
                if i < n:
                    my = py + dy * 0.5
                    add_box(bm_marble, x_pos, my, zt + 0.14, 0.26, dy - 0.24, 0.28)
                    add_box(bm_marble, x_pos, my, zt + 0.56, 0.14, dy - 0.26, 0.58)
                    add_box(bm_marble, x_pos, my, zt + 0.94, 0.24, dy - 0.22, 0.18)

        # South balustrade with openings for central triple staircase (|X| < 7.2) and side staircases (18 < |X| < 22)
        y_edge = y0 + 0.25
        add_bal_x(-xh + 0.3, -22.2, y_edge, -1)
        add_bal_x(-17.8, -7.4, y_edge, -1)
        add_bal_x(7.4, 17.8, y_edge, -1)
        add_bal_x(22.2, xh - 0.3, y_edge, -1)

        # East and West balustrades
        add_bal_y(y0 + 0.3, y1 - 0.3, -xh + 0.25, -1)
        add_bal_y(y0 + 0.3, y1 - 0.3, xh - 0.25, 1)

        # North balustrade
        add_bal_x(-xh + 0.3, xh - 0.3, y1 - 0.25, 1)

    # -----------------------------------------------------------------------
    # Central Triple Royal Staircase + Dragon Ramp (三出陛与御路石)
    # -----------------------------------------------------------------------
    def add_stair_flight(x_center, width, y_bot, y_top, z_bot, z_top, steps=12):
        dy = (y_top - y_bot) / steps
        dz = (z_top - z_bot) / steps
        for s in range(steps):
            sy = y_bot + (s + 0.5) * dy
            sz_top = z_bot + (s + 1) * dz
            step_h = sz_top - z_bot
            add_box(bm_marble, x_center, sy, z_bot + step_h * 0.5, width, dy + 0.02, step_h)

    def add_sloped_curb(x_pos, y_bot, y_top, z_bot, z_top, width=0.55, rail_h=0.95):
        # Create a clean sloped marble balustrade curb
        v0 = bm_marble.verts.new((x_pos - width/2, y_bot, z_bot))
        v1 = bm_marble.verts.new((x_pos + width/2, y_bot, z_bot))
        v2 = bm_marble.verts.new((x_pos + width/2, y_top, z_bot))
        v3 = bm_marble.verts.new((x_pos - width/2, y_top, z_bot))
        v4 = bm_marble.verts.new((x_pos - width/2, y_bot, z_bot + rail_h))
        v5 = bm_marble.verts.new((x_pos + width/2, y_bot, z_bot + rail_h))
        v6 = bm_marble.verts.new((x_pos + width/2, y_top, z_top + rail_h))
        v7 = bm_marble.verts.new((x_pos - width/2, y_top, z_top + rail_h))
        bm_marble.faces.new((v0, v3, v2, v1))
        bm_marble.faces.new((v4, v5, v6, v7))
        bm_marble.faces.new((v0, v1, v5, v4))
        bm_marble.faces.new((v2, v3, v7, v6))
        bm_marble.faces.new((v0, v4, v7, v3))
        bm_marble.faces.new((v1, v2, v6, v5))
        # Bottom and top end-posts
        add_box(bm_marble, x_pos, y_bot - 0.1, z_bot + rail_h * 0.65, width + 0.08, 0.42, rail_h * 1.3)
        add_cylinder(bm_marble, x_pos, y_bot - 0.1, z_bot + rail_h * 1.3 + 0.18, 0.18, 0.09, 0.36, 8)

    def add_dragon_ramp(y_bot, y_top, z_bot, z_top, width=3.4):
        # Sloped carved marble slab (御路石)
        v0 = bm_carved.verts.new((-width/2, y_bot, z_bot))
        v1 = bm_carved.verts.new((width/2, y_bot, z_bot))
        v2 = bm_carved.verts.new((width/2, y_top, z_bot))
        v3 = bm_carved.verts.new((-width/2, y_top, z_bot))
        v4 = bm_carved.verts.new((-width/2, y_bot, z_bot + 0.18))
        v5 = bm_carved.verts.new((width/2, y_bot, z_bot + 0.18))
        v6 = bm_carved.verts.new((width/2, y_top, z_top + 0.05))
        v7 = bm_carved.verts.new((-width/2, y_top, z_top + 0.05))
        bm_carved.faces.new((v4, v5, v6, v7))
        bm_carved.faces.new((v0, v1, v5, v4))
        bm_carved.faces.new((v0, v4, v7, v3))
        bm_carved.faces.new((v1, v2, v6, v5))

    stair_runs = [
        (-28.8, -23.0, 0.0, 2.7),
        (-22.8, -18.0, 2.7, 5.3),
        (-17.8, -13.0, 5.3, 8.0),
    ]
    for yb, yt, zb, zt in stair_runs:
        # Central royal dragon ramp
        add_dragon_ramp(yb, yt, zb, zt, width=3.4)
        # Flanking central steps
        add_stair_flight(-4.6, 4.4, yb, yt, zb, zt, steps=12)
        add_stair_flight(4.6, 4.4, yb, yt, zb, zt, steps=12)
        # Sloped marble curbs separating ramp & stairs
        for cx in (-7.1, -2.0, 2.0, 7.1):
            add_sloped_curb(cx, yb, yt, zb, zt)
        # Side staircases at X = +-20.0
        for sx in (-20.0, 20.0):
            add_stair_flight(sx, 3.8, yb, yt, zb, zt, steps=12)
            add_sloped_curb(sx - 2.15, yb, yt, zb, zt, width=0.45, rail_h=0.85)
            add_sloped_curb(sx + 2.15, yb, yt, zb, zt, width=0.45, rail_h=0.85)

    create_mesh_obj("ThreeTierTerrace", bm_marble, col, mats["marble"])
    create_mesh_obj("DragonRamps", bm_carved, col, mats["carved_marble"])

# ---------------------------------------------------------------------------
# Ceremonial Bronze Furnishings (铜缸、铜鼎、铜鹤、铜龟、日晷、嘉量)
# ---------------------------------------------------------------------------
def build_ceremonial_props(col, mats):
    bm_bronze = bmesh.new()
    bm_gold = bmesh.new()
    bm_marble = bmesh.new()

    def add_bronze_vat(x, y, z, gilded=True):
        # Marble base
        add_cylinder(bm_marble, x, y, z + 0.25, 0.92, 0.85, 0.50, 14)
        # Bulbous bronze vat (太平缸)
        target = bm_gold if gilded else bm_bronze
        add_cylinder(target, x, y, z + 0.72, 0.65, 0.92, 0.48, 16)
        add_cylinder(target, x, y, z + 1.16, 0.92, 0.82, 0.42, 16)
        add_cylinder(target, x, y, z + 1.42, 0.86, 0.88, 0.12, 16)

    def add_bronze_burner(x, y, z):
        # Marble pedestal
        add_box(bm_marble, x, y, z + 0.35, 1.35, 1.35, 0.70)
        # Three legs + cauldron + lid (铜鼎香炉)
        for ang in (0, 2*math.pi/3, 4*math.pi/3):
            add_cylinder(bm_bronze, x + 0.32*math.cos(ang), y + 0.32*math.sin(ang), z + 1.05, 0.08, 0.10, 0.72, 8)
        add_cylinder(bm_bronze, x, y, z + 1.55, 0.45, 0.56, 0.58, 14)
        add_cylinder(bm_bronze, x, y, z + 2.02, 0.52, 0.14, 0.38, 14)
        add_cylinder(bm_bronze, x, y, z + 2.30, 0.10, 0.04, 0.22, 8)

    def add_crane_or_tortoise(x, y, z, is_crane=True):
        add_box(bm_marble, x, y, z + 0.45, 1.25, 1.25, 0.90)
        if is_crane:
            # Stylized bronze crane silhouette
            add_cylinder(bm_bronze, x - 0.12, y, z + 1.35, 0.04, 0.04, 0.9, 8)
            add_cylinder(bm_bronze, x + 0.12, y, z + 1.35, 0.04, 0.04, 0.9, 8)
            add_cylinder(bm_bronze, x, y, z + 1.95, 0.26, 0.32, 0.55, 12)
            add_cylinder(bm_bronze, x, y - 0.18, z + 2.55, 0.07, 0.05, 0.85, 8)
            add_box(bm_bronze, x, y - 0.32, z + 2.95, 0.10, 0.32, 0.08)
        else:
            # Stylized bronze tortoise silhouette
            add_cylinder(bm_bronze, x, y, z + 1.15, 0.55, 0.45, 0.42, 12)
            add_cylinder(bm_bronze, x, y - 0.52, z + 1.30, 0.14, 0.10, 0.32, 8)

    # Grand gilded bronze vats in the courtyard flanking the central stairs
    for sx in (-12.5, 12.5, -26.0, 26.0):
        add_bronze_vat(sx, -26.0, 0.0, gilded=True)
    # Bronze vats on top terrace
    for sx in (-29.5, 29.5):
        add_bronze_vat(sx, -9.5, 8.0, gilded=True)

    # Row of bronze incense burners along the top terrace front (Z = 8.0)
    for bx in (-24.0, -16.5, -10.5, 10.5, 16.5, 24.0):
        add_bronze_burner(bx, -11.0, 8.0)

    # Bronze crane & tortoise flanking central entrance on top terrace
    add_crane_or_tortoise(-6.5, -8.5, 8.0, is_crane=True)
    add_crane_or_tortoise(6.5, -8.5, 8.0, is_crane=True)
    add_crane_or_tortoise(-4.2, -9.5, 8.0, is_crane=False)
    add_crane_or_tortoise(4.2, -9.5, 8.0, is_crane=False)

    # East Sundial (日晷) at X = +13.5, Y = -7.2, Z = 8.0
    add_box(bm_marble, 13.5, -7.2, 8.55, 1.3, 1.3, 1.1)
    add_cylinder(bm_marble, 13.5, -7.2, 9.45, 0.18, 0.16, 0.8, 10)
    # Tilted marble sundial disc
    res = bmesh.ops.create_cone(bm_marble, cap_ends=True, cap_tris=False, segments=20, radius1=0.68, radius2=0.68, depth=0.12)
    bmesh.ops.transform(bm_marble, matrix=Matrix.Translation((13.5, -7.2, 9.95)) @ Matrix.Rotation(math.radians(50), 4, 'X'), verts=res["verts"])

    # West Grain Measure Pavilion (嘉量亭) at X = -13.5, Y = -7.2, Z = 8.0
    add_box(bm_marble, -13.5, -7.2, 8.55, 1.4, 1.4, 1.1)
    add_box(bm_marble, -13.5, -7.2, 9.7, 1.1, 1.1, 1.2)
    add_cylinder(bm_gold, -13.5, -7.2, 10.65, 0.92, 0.08, 0.72, 4)

    create_mesh_obj("CeremonialBronze", bm_bronze, col, mats["bronze"], smooth=True)
    create_mesh_obj("CeremonialGold", bm_gold, col, mats["gold"], smooth=True)
    create_mesh_obj("CeremonialPedestals", bm_marble, col, mats["marble"])

# ---------------------------------------------------------------------------
# Curved Chinese Imperial Hip Roof Builder (庑殿顶 with 举折 curve & 飞檐翘角)
# ---------------------------------------------------------------------------
def build_curved_hip_roof(name, col, mats, center_y, z_eave, width_x, depth_y, ridge_len, height, nx=48, ny=20, add_ribs=True):
    bm_roof = bmesh.new()
    bm_ridge = bmesh.new()

    half_x = width_x * 0.5
    half_y = depth_y * 0.5
    half_r = ridge_len * 0.5

    # Generate roof surface as 4 slopes meeting at the main ridge (y=center_y, |x|<=half_r)
    # Using parametric grid from eave (t=0) to ridge (t=1) with authentic concave curve (举折)
    # and gentle corner upturn (飞檐翘角) near corners!
    def roof_pt(u, t, side_y):
        # u in [-1, 1] along X; t in [0, 1] from eave to ridge
        # At t=0: x = u * half_x, y = center_y + side_y * half_y
        # At t=1: x = clamp(u * half_x, -half_r, half_r) -> smooth hip taper: x = u * lerp(half_x, half_r, t)
        x = u * (half_x * (1.0 - t) + half_r * t)
        y = center_y + side_y * (half_y * (1.0 - t))
        # Concave roof profile: z rises smoothly with t^1.55
        z_curve = height * (t ** 1.52)
        # Corner upturn near |u| -> 1 and t -> 0
        corner_factor = max(0.0, (abs(u) - 0.72) / 0.28) ** 2.0 * ((1.0 - t) ** 2.2)
        z_upturn = corner_factor * 1.15
        return Vector((x, y, z_eave + z_curve + z_upturn))

    def side_pt(v, t, side_x):
        # East / West hip slopes: v in [-1, 1] along Y; t in [0, 1] from outer eave to hip ridge
        y = center_y + v * (half_y * (1.0 - t))
        x = side_x * (half_x * (1.0 - t) + half_r * t)
        z_curve = height * (t ** 1.52)
        corner_factor = max(0.0, (abs(v) - 0.72) / 0.28) ** 2.0 * ((1.0 - t) ** 2.2)
        z_upturn = corner_factor * 1.15
        return Vector((x, y, z_eave + z_curve + z_upturn))

    # Build South (-1) and North (+1) slopes
    for side_y in (-1.0, 1.0):
        grid = []
        for j in range(ny + 1):
            t = j / ny
            row = []
            for i in range(nx + 1):
                u = -1.0 + 2.0 * (i / nx)
                p = roof_pt(u, t, side_y)
                row.append(bm_roof.verts.new(p))
            grid.append(row)
        for j in range(ny):
            for i in range(nx):
                v00, v10 = grid[j][i], grid[j][i + 1]
                v01, v11 = grid[j + 1][i], grid[j + 1][i + 1]
                if side_y < 0:
                    bm_roof.faces.new((v00, v10, v11, v01))
                else:
                    bm_roof.faces.new((v00, v01, v11, v10))

        # Add 3D cylindrical tile ribs along the South slope (facing camera!) for crisp specular ridges
        if add_ribs and side_y < 0:
            n_ribs = int(width_x * 1.45)
            for r in range(n_ribs + 1):
                u = -0.995 + 1.99 * (r / n_ribs)
                rib_segs = 8
                for s in range(rib_segs):
                    t0 = s / rib_segs
                    t1 = (s + 1) / rib_segs
                    p0 = roof_pt(u, t0, side_y) + Vector((0, 0, 0.08))
                    p1 = roof_pt(u, t1, side_y) + Vector((0, 0, 0.08))
                    mid = (p0 + p1) * 0.5
                    vec = p1 - p0
                    ln = vec.length
                    if ln < 0.01:
                        continue
                    rot = vec.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                    res = bmesh.ops.create_cone(bm_roof, cap_ends=True, segments=5, radius1=0.075, radius2=0.075, depth=ln)
                    bmesh.ops.transform(bm_roof, matrix=Matrix.Translation(mid) @ rot, verts=res["verts"])

    # Build West (-1) and East (+1) hip slopes
    ny_side = max(12, nx // 2)
    for side_x in (-1.0, 1.0):
        grid = []
        for j in range(ny + 1):
            t = j / ny
            row = []
            for i in range(ny_side + 1):
                v = -1.0 + 2.0 * (i / ny_side)
                p = side_pt(v, t, side_x)
                row.append(bm_roof.verts.new(p))
            grid.append(row)
        for j in range(ny):
            for i in range(ny_side):
                v00, v10 = grid[j][i], grid[j][i + 1]
                v01, v11 = grid[j + 1][i], grid[j + 1][i + 1]
                if side_x > 0:
                    bm_roof.faces.new((v00, v10, v11, v01))
                else:
                    bm_roof.faces.new((v00, v01, v11, v10))

    # Solidify/soffit underside block so roof isn't paper-thin from low angles
    add_box(bm_roof, 0.0, center_y, z_eave - 0.18, width_x - 0.5, depth_y - 0.5, 0.36)

    # Main Ridge (正脊)
    if ridge_len > 0.5:
        add_box(bm_ridge, 0.0, center_y, z_eave + height + 0.55, ridge_len + 0.6, 0.72, 1.15)
        # Monumental dragon finials (正吻/鸱吻) at both ends of main ridge
        for sx in (-1.0, 1.0):
            fx = sx * (half_r + 0.15)
            add_box(bm_ridge, fx, center_y, z_eave + height + 1.55, 0.85, 0.68, 1.95)
            add_box(bm_ridge, fx - sx * 0.25, center_y, z_eave + height + 2.35, 1.15, 0.55, 0.65)

    # 4 Hip Ridges (垂脊) + corner beasts (仙人走兽)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            segs = 14
            for s in range(segs):
                t0 = s / segs
                t1 = (s + 1) / segs
                p0 = roof_pt(sx, t0, sy) + Vector((0, 0, 0.22))
                p1 = roof_pt(sx, t1, sy) + Vector((0, 0, 0.22))
                mid = (p0 + p1) * 0.5
                vec = p1 - p0
                rot = vec.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                res = bmesh.ops.create_cube(bm_ridge, size=1.0)
                bmesh.ops.transform(
                    bm_ridge,
                    matrix=Matrix.Translation(mid) @ rot @ Matrix.Diagonal((0.46, 0.46, vec.length + 0.08, 1.0)),
                    verts=res["verts"]
                )
            # Row of ridge beasts near the upturned corner
            for b in range(7):
                tb = 0.03 + b * 0.032
                pb = roof_pt(sx, tb, sy) + Vector((0, 0, 0.58))
                bh = 0.42 if b == 0 else 0.30
                add_box(bm_ridge, pb.x, pb.y, pb.z, 0.24, 0.24, bh)

    create_mesh_obj(name + "_Tiles", bm_roof, col, mats["yellow_tile"], smooth=False)
    create_mesh_obj(name + "_Ridges", bm_ridge, col, mats["yellow_ridge"], smooth=False)

# ---------------------------------------------------------------------------
# Taihedian Main Hall (太和殿主体: 11 bays, double-eave hip roof)
# ---------------------------------------------------------------------------
def build_taihedian(col, mats):
    z0 = 8.0        # Top of 3rd terrace
    cy = 6.5        # Hall center Y
    hall_w = 60.0   # 11 bays wide
    hall_d = 32.0   # 5 bays deep

    bm_marble = bmesh.new()
    bm_red_wood = bmesh.new()
    bm_red_wall = bmesh.new()
    bm_caihua = bmesh.new()
    bm_gold = bmesh.new()
    bm_paper = bmesh.new()
    bm_plaque = bmesh.new()

    # Raised marble plinth under the hall
    add_box(bm_marble, 0.0, cy, z0 + 0.30, hall_w + 2.4, hall_d + 2.4, 0.60)
    z_floor = z0 + 0.60

    # 11 bays column X coordinates (central bay widest = 8.0m)
    col_xs = [-30.0, -25.4, -20.4, -15.2, -9.8, -4.0, 4.0, 9.8, 15.2, 20.4, 25.4, 30.0]
    y_front = cy - hall_d * 0.5
    y_back = cy + hall_d * 0.5
    col_h = 8.2

    # Outer colonnade (front & back rows + east & west sides)
    for x in col_xs:
        for y in (y_front, y_back):
            # Marble drum column base (柱础)
            add_cylinder(bm_marble, x, y, z_floor + 0.16, 0.72, 0.62, 0.32, 14)
            # Vermilion column (朱红圆柱)
            add_cylinder(bm_red_wood, x, y, z_floor + 0.32 + col_h * 0.5, 0.50, 0.46, col_h, 16)

    # Side columns along East & West
    for x in (col_xs[0], col_xs[-1]):
        for y in (y_front + 6.4, y_front + 12.8, y_front + 19.2, y_front + 25.6):
            add_cylinder(bm_marble, x, y, z_floor + 0.16, 0.72, 0.62, 0.32, 14)
            add_cylinder(bm_red_wood, x, y, z_floor + 0.32 + col_h * 0.5, 0.50, 0.46, col_h, 16)

    # Inner recessed hall enclosure wall + doors/windows (recessed 3.2m behind front colonnade for deep porch!)
    y_wall = y_front + 3.2
    # Side & back solid red palace walls
    add_box(bm_red_wall, 0.0, y_back - 0.8, z_floor + col_h * 0.5, hall_w - 1.5, 1.4, col_h)
    add_box(bm_red_wall, -hall_w * 0.5 + 0.8, cy + 1.2, z_floor + col_h * 0.5, 1.4, hall_d - 3.0, col_h)
    add_box(bm_red_wall, hall_w * 0.5 - 0.8, cy + 1.2, z_floor + col_h * 0.5, 1.4, hall_d - 3.0, col_h)

    # Front wall bays: lower red wainscot + golden-trimmed lattice doors/windows (隔扇门窗)
    for bi in range(len(col_xs) - 1):
        x0, x1 = col_xs[bi], col_xs[bi + 1]
        bx = (x0 + x1) * 0.5
        bw = (x1 - x0) - 0.35
        is_central = (bi >= 3 and bi <= 7)

        # Dark backing wall inside
        add_box(bm_red_wall, bx, y_wall + 0.35, z_floor + col_h * 0.5, bw + 0.3, 0.4, col_h)

        if is_central:
            # Grand lattice doors (隔扇门) with lower red panels & upper gold-lattice window paper
            add_box(bm_red_wood, bx, y_wall, z_floor + 1.4, bw, 0.28, 2.8)
            add_box(bm_paper, bx, y_wall + 0.05, z_floor + 4.8, bw - 0.3, 0.14, 3.8)
            # Vertical door stiles + horizontal rails (creating authentic grid)
            n_panels = 6 if bi == 5 else 4
            pw = bw / n_panels
            for p in range(n_panels + 1):
                px = x0 + 0.18 + p * pw
                add_box(bm_red_wood, px, y_wall - 0.08, z_floor + 3.4, 0.14, 0.22, 6.8)
            for hz in (2.8, 4.6, 6.5, 7.6):
                add_box(bm_red_wood, bx, y_wall - 0.08, z_floor + hz, bw, 0.22, 0.16)
            # Gold trim frames on central bay doors
            add_box(bm_gold, bx, y_wall - 0.14, z_floor + 2.8, bw - 0.2, 0.08, 0.08)
            add_box(bm_gold, bx, y_wall - 0.14, z_floor + 6.5, bw - 0.2, 0.08, 0.08)
        else:
            # Side bays: red masonry lower wall + upper lattice windows
            add_box(bm_red_wall, bx, y_wall, z_floor + 1.9, bw, 0.45, 3.8)
            add_box(bm_paper, bx, y_wall + 0.05, z_floor + 5.3, bw - 0.4, 0.14, 2.8)
            for p in range(5):
                px = x0 + 0.25 + p * ((bw - 0.1) / 4.0)
                add_box(bm_red_wood, px, y_wall - 0.08, z_floor + 5.3, 0.12, 0.20, 3.0)
            for hz in (3.85, 5.3, 6.75):
                add_box(bm_red_wood, bx, y_wall - 0.08, z_floor + hz, bw, 0.20, 0.16)

    # Lower Eave Painted Architrave & Bracket Sets (下檐额枋、和玺彩画、斗拱)
    z_beam1 = z_floor + col_h + 0.65
    add_box(bm_caihua, 0.0, y_front, z_beam1, hall_w + 1.2, 1.35, 1.35)
    add_box(bm_caihua, 0.0, y_back, z_beam1, hall_w + 1.2, 1.35, 1.35)
    add_box(bm_caihua, -hall_w * 0.5, cy, z_beam1, 1.35, hall_d + 1.2, 1.35)
    add_box(bm_caihua, hall_w * 0.5, cy, z_beam1, 1.35, hall_d + 1.2, 1.35)

    # Rhythmic Dou-Gong bracket sets (斗拱) along front & sides
    z_dg1 = z_beam1 + 1.05
    for bx_i in range(-30, 31):
        bx = bx_i * 1.0
        add_box(bm_caihua, bx, y_front - 0.45, z_dg1, 0.42, 1.45, 0.85)
        add_box(bm_gold, bx, y_front - 1.05, z_dg1 + 0.25, 0.36, 0.55, 0.32)
    for by_i in range(-15, 16):
        by = cy + by_i * 1.0
        add_box(bm_caihua, -hall_w * 0.5 - 0.45, by, z_dg1, 1.45, 0.42, 0.85)
        add_box(bm_caihua, hall_w * 0.5 + 0.45, by, z_dg1, 1.45, 0.42, 0.85)

    # Imperial Plaque (太和殿匾额) centered under lower eave
    add_box(bm_gold, 0.0, y_front - 0.85, z_beam1 - 0.45, 3.8, 0.24, 1.55)
    add_box(bm_plaque, 0.0, y_front - 0.96, z_beam1 - 0.45, 3.35, 0.10, 1.15)
    # Real 3D gold calligraphy text "太和殿" on the imperial plaque
    font_curve = bpy.data.curves.new(type="FONT", name="TaihedianPlaqueText")
    font_curve.body = "太和殿"
    font_curve.align_x = "CENTER"
    font_curve.align_y = "CENTER"
    font_curve.size = 0.88
    font_curve.extrude = 0.03
    try:
        font_curve.font = bpy.data.fonts.load(str(Path(__file__).resolve().parents[2] / "fonts" / "NotoSerifCJK-Bold.ttc"))
    except Exception:
        pass
    txt_obj = bpy.data.objects.new("TaihedianPlaqueText", font_curve)
    txt_obj.location = (0.0, y_front - 1.02, z_beam1 - 0.46)
    txt_obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    txt_obj.data.materials.append(mats["gold"])
    link_obj(txt_obj, col)

    # Lower Eave Roof Skirt (下檐屋面)
    z_eave1 = z_dg1 + 0.55
    build_curved_hip_roof(
        "Taihedian_LowerRoof", col, mats,
        center_y=cy, z_eave=z_eave1,
        width_x=hall_w + 8.6, depth_y=hall_d + 8.6,
        ridge_len=hall_w - 6.0, height=3.8,
        nx=48, ny=10, add_ribs=True
    )

    # Upper Clerestory Story (上檐墙体、和玺彩画、上层斗拱)
    z_upper_bot = z_eave1 + 2.3
    up_w = hall_w - 7.5
    up_d = hall_d - 6.5
    up_h = 1.15
    add_box(bm_red_wall, 0.0, cy, z_upper_bot + up_h * 0.45, up_w, up_d, up_h * 0.9)
    # Upper painted frieze + brackets
    z_dg2 = z_upper_bot + up_h + 0.25
    add_box(bm_caihua, 0.0, cy - up_d * 0.5, z_dg2 - 0.45, up_w + 0.8, 1.2, 1.1)
    for bx_i in range(-26, 27):
        bx = bx_i * 1.0
        add_box(bm_caihua, bx, cy - up_d * 0.5 - 0.45, z_dg2 + 0.25, 0.40, 1.35, 0.75)
        add_box(bm_gold, bx, cy - up_d * 0.5 - 0.98, z_dg2 + 0.48, 0.34, 0.48, 0.28)

    # Grand Upper Main Hip Roof (上檐重檐庑殿顶)
    z_eave2 = z_dg2 + 0.72
    build_curved_hip_roof(
        "Taihedian_UpperRoof", col, mats,
        center_y=cy, z_eave=z_eave2,
        width_x=up_w + 9.2, depth_y=up_d + 9.2,
        ridge_len=28.0, height=10.6,
        nx=56, ny=18, add_ribs=True
    )

    create_mesh_obj("Hall_MarblePlinth", bm_marble, col, mats["marble"])
    create_mesh_obj("Hall_VermilionWood", bm_red_wood, col, mats["red_wood"], smooth=True)
    create_mesh_obj("Hall_RedWalls", bm_red_wall, col, mats["red_wall"])
    create_mesh_obj("Hall_Caihua", bm_caihua, col, mats["caihua"])
    create_mesh_obj("Hall_GoldTrim", bm_gold, col, mats["gold"])
    create_mesh_obj("Hall_WindowPaper", bm_paper, col, mats["window_paper"])
    create_mesh_obj("Hall_PlaqueBlue", bm_plaque, col, mats["plaque_blue"])

# ---------------------------------------------------------------------------
# Sky, Lighting, Camera & Render Settings
# ---------------------------------------------------------------------------
def setup_world_and_render():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.threads_mode = "FIXED"
    scene.cycles.threads = 8

    # High quality yet fast CPU Cycles settings
    scene.cycles.samples = 8
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.cycles.transmission_bounces = 0
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 2
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False

    # Resolution & FPS
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    # Filmic / AgX color management
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -2.55

    # Nishita Physical Morning Sky (Qianlong 1780 early morning Beijing sunlight)
    world = bpy.data.worlds.new("BeijingMorningSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_disc = True
    sky.sun_size = math.radians(0.65)
    sky.sun_intensity = 1.0
    sky.sun_elevation = math.radians(17.5)    # Golden morning sun
    sky.sun_rotation = math.radians(-132.0)   # Coming from South-East, raking diagonally across South facade!
    sky.altitude = 50.0
    sky.air_density = 1.15
    sky.dust_density = 1.45                   # Subtle warm morning atmospheric glow
    sky.ozone_density = 1.1
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Enable Mist Pass for subtle atmospheric depth via Compositor (fast, zero volume cost)
    view_layer = scene.view_layers[0]
    view_layer.use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 28.0
    world.mist_settings.depth = 220.0
    world.mist_settings.falloff = "QUADRATIC"

    scene.use_nodes = True
    cnt = scene.node_tree
    cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    comp = cnt.nodes.new("CompositorNodeComposite")
    mix_mist = cnt.nodes.new("CompositorNodeMixRGB")
    mix_mist.blend_type = "MIX"
    # Warm pale morning mist color
    mix_mist.inputs[2].default_value = (0.76, 0.72, 0.66, 1.0)
    mul_mist = cnt.nodes.new("CompositorNodeMath")
    mul_mist.operation = "MULTIPLY"
    mul_mist.inputs[1].default_value = 0.22
    cnt.links.new(rl.outputs["Mist"], mul_mist.inputs[0])
    cnt.links.new(mul_mist.outputs["Value"], mix_mist.inputs["Fac"])
    cnt.links.new(rl.outputs["Image"], mix_mist.inputs[1])
    cnt.links.new(mix_mist.outputs["Image"], comp.inputs["Image"])

def setup_camera_animation(total_frames=672):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames

    col = get_or_create_collection("CameraRig")
    cam_data = bpy.data.cameras.new("MainCamera")
    cam_data.lens = 28.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    link_obj(cam_obj, col)
    scene.camera = cam_obj

    target = bpy.data.objects.new("CamTarget", None)
    target.empty_display_type = "PLAIN_AXES"
    link_obj(target, col)

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    # Keyframes: smooth cinematic crane-dolly from SW courtyard onto the central royal axis ascending toward Taihedian
    cam_keys = [
        (1,   (-32.0, -66.0, 3.0)),
        (220, (-18.0, -56.0, 5.0)),
        (450, (-5.0,  -46.0, 7.2)),
        (672, (0.0,   -38.5, 9.5)),
    ]
    tgt_keys = [
        (1,   (2.0,  2.0, 14.0)),
        (220, (0.8,  3.0, 15.2)),
        (450, (0.0,  4.0, 16.5)),
        (672, (0.0,  5.0, 17.6)),
    ]

    for f, pos in cam_keys:
        cam_obj.location = pos
        cam_obj.keyframe_insert(data_path="location", frame=f)

    for f, pos in tgt_keys:
        target.location = pos
        target.keyframe_insert(data_path="location", frame=f)

    # Smooth easing on all F-curves
    for obj in (cam_obj, target):
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"

def main():
    clear_scene()
    mats = build_materials()

    col_court = get_or_create_collection("Courtyard")
    col_terrace = get_or_create_collection("Terrace")
    col_hall = get_or_create_collection("Taihedian")
    col_props = get_or_create_collection("CeremonialProps")

    build_courtyard(col_court, mats)
    build_terrace(col_terrace, mats)
    build_taihedian(col_hall, mats)
    build_ceremonial_props(col_props, mats)

    setup_world_and_render()
    setup_camera_animation(total_frames=672)

    blend_path = "/workspace/Qing_Imperial_Palace/scene/taihedian_preview.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("SAVED_BLEND:", blend_path)

if __name__ == "__main__":
    main()
