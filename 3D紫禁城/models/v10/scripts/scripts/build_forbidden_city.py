from pathlib import Path
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

# ===========================================================================
# Qing Imperial Palace (Forbidden City / 紫禁城) Full Procedural 3D Builder
# Dimensions: ~961 m North-South (Y: -480.5 to +480.5)
#             ~753 m East-West   (X: -376.5 to +376.5)
# Coordinate convention: +X = East, -X = West, +Y = North, -Y = South, +Z = Up
# ===========================================================================

FONT_PATH = str(Path(__file__).resolve().parents[2] / "fonts" / "NotoSerifCJK-Bold.ttc")
_CACHED_FONT = None

def get_cjk_font():
    global _CACHED_FONT
    if _CACHED_FONT is None and os.path.exists(FONT_PATH):
        try:
            _CACHED_FONT = bpy.data.fonts.load(FONT_PATH)
        except Exception:
            _CACHED_FONT = None
    return _CACHED_FONT

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global _CACHED_FONT
    _CACHED_FONT = None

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
    if len(bm.verts) == 0:
        bm.free()
        return None
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    if smooth and len(mesh.polygons) > 0:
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

# ---------------------------------------------------------------------------
# Low-level bmesh primitives with optional Z-rotation around a pivot
# ---------------------------------------------------------------------------
def _xform(bm, verts, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=verts)

def add_box(bm, cx, cy, cz, sx, sy, sz, rot_z=0.0):
    res = bmesh.ops.create_cube(bm, size=1.0)
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1.0))
    _xform(bm, res["verts"], mat)
    return res["verts"]

def add_cylinder(bm, cx, cy, cz, r_bot, r_top, depth, segs=14, rot_z=0.0):
    res = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r_bot, radius2=r_top, depth=depth
    )
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rot_z, 4, 'Z')
    _xform(bm, res["verts"], mat)
    return res["verts"]

def add_battered_box(bm, cx, cy, z_bot, w_bot, d_bot, w_top, d_top, h, rot_z=0.0):
    """Trapezoidal battered masonry block (used for city walls and gate bases)."""
    hb_w, hb_d = w_bot * 0.5, d_bot * 0.5
    ht_w, ht_d = w_top * 0.5, d_top * 0.5
    pts = [
        (-hb_w, -hb_d, 0.0), (hb_w, -hb_d, 0.0), (hb_w, hb_d, 0.0), (-hb_w, hb_d, 0.0),
        (-ht_w, -ht_d, h),   (ht_w, -ht_d, h),   (ht_w, ht_d, h),   (-ht_w, ht_d, h),
    ]
    mat = Matrix.Translation((cx, cy, z_bot)) @ Matrix.Rotation(rot_z, 4, 'Z')
    vs = [bm.verts.new(mat @ Vector(p)) for p in pts]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    return vs

def add_plaque_text(name, text, loc, rot_euler, size, col, mat_gold):
    fc = bpy.data.curves.new(type="FONT", name=name)
    fc.body = text
    fc.align_x = "CENTER"
    fc.align_y = "CENTER"
    fc.size = size
    fc.extrude = 0.025
    font = get_cjk_font()
    if font is not None:
        fc.font = font
    obj = bpy.data.objects.new(name, fc)
    obj.location = loc
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat_gold)
    link_obj(obj, col)
    return obj

class BMeshBag:
    """Holds one bmesh per material key and flushes them into clean mesh objects."""
    def __init__(self, prefix, col, mats, smooth_keys=None):
        self.prefix = prefix
        self.col = col
        self.mats = mats
        self.smooth_keys = set(smooth_keys or ("red_wood", "bronze", "gold", "throne_gold", "bark", "cypress"))
        self.bms = {}

    def get(self, key):
        if key not in self.bms:
            self.bms[key] = bmesh.new()
        return self.bms[key]

    def flush(self):
        objs = []
        for k, bm in self.bms.items():
            if len(bm.verts) > 0:
                o = create_mesh_obj(f"{self.prefix}_{k}", bm, self.col, self.mats[k], smooth=(k in self.smooth_keys))
                if o:
                    objs.append(o)
            else:
                bm.free()
        self.bms.clear()
        return objs

# ---------------------------------------------------------------------------
# Materials (Matching Taihedian preview style + full palace palette)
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
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.65
    n1.inputs["Detail"].default_value = 5.0
    n1.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.66, 0.63, 0.58, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.82, 0.79, 0.74, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    mats["marble"] = m

    # 2. Carved Marble Ramp (御路石)
    m, nt, bsdf = new_mat("CarvedMarble")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.2
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.58, 0.55, 0.49, 1.0)
    ramp.color_ramp.elements[1].color = (0.78, 0.75, 0.68, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    mats["carved_marble"] = m

    # 3. Imperial Yellow Glazed Roof Tiles (黄琉璃瓦)
    m, nt, bsdf = new_mat("YellowGlazedTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 2.6
    wave.inputs["Distortion"].default_value = 0.15
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (0.55, 0.34, 0.03, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (0.86, 0.59, 0.06, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.55
    bsdf.inputs["Coat Roughness"].default_value = 0.12
    mats["yellow_tile"] = m

    # 4. Yellow Roof Ridge (正脊/垂脊/正吻)
    m, nt, bsdf = new_mat("YellowRidge")
    bsdf.inputs["Base Color"].default_value = (0.84, 0.58, 0.06, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.20
    bsdf.inputs["Coat Weight"].default_value = 0.5
    mats["yellow_ridge"] = m

    # 5. Green Glazed Roof Tiles (绿琉璃瓦 - 文华殿/南三所/园林亭)
    m, nt, bsdf = new_mat("GreenGlazedTile")
    bsdf.inputs["Base Color"].default_value = (0.09, 0.32, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.55
    mats["green_tile"] = m

    # 6. Imperial Vermilion Wood (朱红漆柱与门窗)
    m, nt, bsdf = new_mat("VermilionWood")
    bsdf.inputs["Base Color"].default_value = (0.42, 0.055, 0.035, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.24
    bsdf.inputs["Coat Weight"].default_value = 0.35
    mats["red_wood"] = m

    # 7. Palace Red Plaster Wall (宫墙红灰)
    m, nt, bsdf = new_mat("PalaceRedWall")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.35
    n1.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.34, 0.065, 0.048, 1.0)
    ramp.color_ramp.elements[1].color = (0.45, 0.09, 0.065, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    mats["red_wall"] = m

    # 8. He-Xi Caihua Blue-Green Eaves (和玺彩画)
    m, nt, bsdf = new_mat("CaihuaBlueGreen")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 1.6
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.04, 0.16, 0.24, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.07, 0.27, 0.19, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["caihua"] = m

    # 9. Gilded Gold (鎏金)
    m, nt, bsdf = new_mat("GildedGold")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.66, 0.16, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.90
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["gold"] = m

    # 10. Throne Carved Gold Lacquer (雕龙金漆)
    m, nt, bsdf = new_mat("ThroneGold")
    bsdf.inputs["Base Color"].default_value = (0.88, 0.64, 0.12, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.25
    mats["throne_gold"] = m

    # 11. Aged Imperial Bronze (古铜)
    m, nt, bsdf = new_mat("AgedBronze")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.12, 0.08, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.82
    bsdf.inputs["Roughness"].default_value = 0.36
    mats["bronze"] = m

    # 12. Plaque Blue (匾额石青底)
    m, nt, bsdf = new_mat("PlaqueBlue")
    bsdf.inputs["Base Color"].default_value = (0.03, 0.08, 0.18, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.28
    mats["plaque_blue"] = m

    # 13. Window Paper (窗纸)
    m, nt, bsdf = new_mat("WindowPaper")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.72, 0.63, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.82
    mats["window_paper"] = m

    # 14. Courtyard Stone Flagstones (广场石板)
    m, nt, bsdf = new_mat("CourtyardStone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 0.55
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Color1"].default_value = (0.36, 0.35, 0.33, 1.0)
    brick.inputs["Color2"].default_value = (0.44, 0.42, 0.39, 1.0)
    brick.inputs["Mortar"].default_value = (0.22, 0.21, 0.20, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.76
    mats["courtyard_stone"] = m

    # 15. Royal Stone Walkway (中轴御道石板)
    m, nt, bsdf = new_mat("RoyalWalkway")
    bsdf.inputs["Base Color"].default_value = (0.56, 0.54, 0.50, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.64
    mats["royal_walkway"] = m

    # 16. Dark City Stone / Outer Ground (城砖/青石)
    m, nt, bsdf = new_mat("DarkStone")
    bsdf.inputs["Base Color"].default_value = (0.27, 0.27, 0.26, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.82
    mats["dark_stone"] = m

    # 17. Outer Ground (城外黄土青砖地)
    m, nt, bsdf = new_mat("OuterGround")
    bsdf.inputs["Base Color"].default_value = (0.34, 0.33, 0.29, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    mats["outer_ground"] = m

    # 18. Moat & River Water (护城河/内金水河)
    m, nt, bsdf = new_mat("ImperialWater")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.8
    n1.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.04, 0.13, 0.16, 1.0)
    ramp.color_ramp.elements[1].color = (0.07, 0.19, 0.22, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.10
    bsdf.inputs["Coat Weight"].default_value = 0.8
    mats["water"] = m

    # 19. Ancient Cypress Foliage (古柏松叶)
    m, nt, bsdf = new_mat("CypressFoliage")
    bsdf.inputs["Base Color"].default_value = (0.065, 0.14, 0.055, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.82
    mats["cypress"] = m

    # 20. Cypress Bark (树干)
    m, nt, bsdf = new_mat("CypressBark")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.11, 0.07, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    mats["bark"] = m

    # 21. Taihu Rockery (堆秀山假山)
    m, nt, bsdf = new_mat("TaihuRockery")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.7
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.24, 0.23, 0.20, 1.0)
    ramp.color_ramp.elements[1].color = (0.44, 0.42, 0.37, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    mats["rockery"] = m

    # 22. Jinzhuan Polished Interior Floor (金砖地面)
    m, nt, bsdf = new_mat("JinzhuanFloor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 1.4
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Color1"].default_value = (0.11, 0.10, 0.09, 1.0)
    brick.inputs["Color2"].default_value = (0.14, 0.13, 0.11, 1.0)
    brick.inputs["Mortar"].default_value = (0.06, 0.055, 0.05, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.4
    mats["jinzhuan"] = m

    # 23. Dark Nanmu Wood (楠木/紫檀)
    m, nt, bsdf = new_mat("DarkNanmu")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.08, 0.04, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.34
    mats["dark_wood"] = m

    # 24. Imperial Yellow Silk (明黄锦缎 - 宝座靠垫/暖阁黄帘)
    m, nt, bsdf = new_mat("ImperialSilk")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.62, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    mats["silk_yellow"] = m

    # 25. Dark Interior Shadow (门洞/窗内暗部)
    m, nt, bsdf = new_mat("DarkShadow")
    bsdf.inputs["Base Color"].default_value = (0.03, 0.025, 0.02, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    mats["dark_shadow"] = m

    return mats

# ===========================================================================
# Reusable Parametric Architectural Components
# ===========================================================================
def add_curved_roof(
    bm_roof, bm_ridge, cx, cy, z_eave, width_x, depth_y, ridge_len, height,
    nx=12, ny=6, add_ribs=False, rot_z=0.0, corner_upturn=0.75, finial=False,
    add_beasts=False, bm_gold=None
):
    """Builds a concave Chinese hip roof (庑殿顶) or pyramidal roof (攒尖顶 when ridge_len<=0.1)."""
    half_x = width_x * 0.5
    half_y = depth_y * 0.5
    half_r = max(0.0, ridge_len * 0.5)
    xform = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, 'Z')

    def local_roof_pt(u, t, side_y):
        x = u * (half_x * (1.0 - t) + half_r * t)
        y = side_y * (half_y * (1.0 - t))
        z_curve = height * (t ** 1.50)
        cf = max(0.0, (abs(u) - 0.72) / 0.28) ** 2.0 * ((1.0 - t) ** 2.2)
        return Vector((x, y, z_eave + z_curve + cf * corner_upturn))

    def local_side_pt(v, t, side_x):
        y = v * (half_y * (1.0 - t))
        x = side_x * (half_x * (1.0 - t) + half_r * t)
        z_curve = height * (t ** 1.50)
        cf = max(0.0, (abs(v) - 0.72) / 0.28) ** 2.0 * ((1.0 - t) ** 2.2)
        return Vector((x, y, z_eave + z_curve + cf * corner_upturn))

    # South & North slopes
    for side_y in (-1.0, 1.0):
        grid = []
        for j in range(ny + 1):
            t = j / ny
            row = []
            for i in range(nx + 1):
                u = -1.0 + 2.0 * (i / nx)
                row.append(bm_roof.verts.new(xform @ local_roof_pt(u, t, side_y)))
            grid.append(row)
        for j in range(ny):
            for i in range(nx):
                v00, v10 = grid[j][i], grid[j][i + 1]
                v01, v11 = grid[j + 1][i], grid[j + 1][i + 1]
                if side_y < 0:
                    bm_roof.faces.new((v00, v10, v11, v01))
                else:
                    bm_roof.faces.new((v00, v01, v11, v10))

        if add_ribs and side_y < 0:
            n_ribs = int(width_x * 1.15)
            for r in range(n_ribs + 1):
                u = -0.995 + 1.99 * (r / n_ribs)
                segs = 6
                for s in range(segs):
                    p0 = xform @ (local_roof_pt(u, s / segs, side_y) + Vector((0, 0, 0.08)))
                    p1 = xform @ (local_roof_pt(u, (s + 1) / segs, side_y) + Vector((0, 0, 0.08)))
                    mid = (p0 + p1) * 0.5
                    vec = p1 - p0
                    if vec.length < 0.02:
                        continue
                    rot = vec.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                    res = bmesh.ops.create_cone(bm_roof, cap_ends=True, segments=5, radius1=0.07, radius2=0.07, depth=vec.length)
                    _xform(bm_roof, res["verts"], Matrix.Translation(mid) @ rot)

    # West & East hip slopes
    ny_side = max(6, nx // 2)
    for side_x in (-1.0, 1.0):
        grid = []
        for j in range(ny + 1):
            t = j / ny
            row = []
            for i in range(ny_side + 1):
                v = -1.0 + 2.0 * (i / ny_side)
                row.append(bm_roof.verts.new(xform @ local_side_pt(v, t, side_x)))
            grid.append(row)
        for j in range(ny):
            for i in range(ny_side):
                v00, v10 = grid[j][i], grid[j][i + 1]
                v01, v11 = grid[j + 1][i], grid[j + 1][i + 1]
                if side_x > 0:
                    bm_roof.faces.new((v00, v10, v11, v01))
                else:
                    bm_roof.faces.new((v00, v01, v11, v10))

    # Underside soffit block
    add_box(bm_roof, cx, cy, z_eave - 0.16, max(0.5, width_x - 0.5), max(0.5, depth_y - 0.5), 0.32, rot_z=rot_z)

    # Main ridge (正脊) + Chiwen finials (正吻)
    if ridge_len > 0.4:
        r_h = min(1.1, max(0.45, height * 0.12))
        r_w = min(0.68, max(0.28, height * 0.08))
        res = bmesh.ops.create_cube(bm_ridge, size=1.0)
        _xform(bm_ridge, res["verts"], xform @ Matrix.Translation((0.0, 0.0, z_eave + height + r_h * 0.45)) @ Matrix.Diagonal((ridge_len + 0.4, r_w, r_h, 1.0)))
        for sx in (-1.0, 1.0):
            fx = sx * (half_r + 0.12)
            res = bmesh.ops.create_cube(bm_ridge, size=1.0)
            _xform(bm_ridge, res["verts"], xform @ Matrix.Translation((fx, 0.0, z_eave + height + r_h * 1.15)) @ Matrix.Diagonal((r_w * 1.15, r_w * 0.95, r_h * 1.55, 1.0)))
    elif finial:
        # Gilded pyramidal roof finial (鎏金宝顶)
        target = bm_gold if bm_gold is not None else bm_ridge
        add_cylinder(target, cx, cy, z_eave + height + 0.45, 0.75, 0.32, 0.9, 12)
        add_cylinder(target, cx, cy, z_eave + height + 1.35, 0.42, 0.05, 1.1, 12)

    # 4 Hip ridges (垂脊)
    segs = 8 if nx >= 16 else 5
    rw = min(0.42, max(0.20, height * 0.055))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for s in range(segs):
                p0 = xform @ (local_roof_pt(sx, s / segs, sy) + Vector((0, 0, rw * 0.45)))
                p1 = xform @ (local_roof_pt(sx, (s + 1) / segs, sy) + Vector((0, 0, rw * 0.45)))
                mid = (p0 + p1) * 0.5
                vec = p1 - p0
                if vec.length < 0.02:
                    continue
                rot = vec.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                res = bmesh.ops.create_cube(bm_ridge, size=1.0)
                _xform(bm_ridge, res["verts"], Matrix.Translation(mid) @ rot @ Matrix.Diagonal((rw, rw, vec.length + 0.06, 1.0)))
            if add_beasts:
                for b in range(6):
                    tb = 0.03 + b * 0.035
                    pb = xform @ (local_roof_pt(sx, tb, sy) + Vector((0, 0, 0.50)))
                    add_box(bm_ridge, pb.x, pb.y, pb.z, 0.22, 0.22, 0.38 if b == 0 else 0.26, rot_z=rot_z)

def add_round_conical_roof(bm_roof, bm_gold, cx, cy, z_eave, radius, height, segs=20, finial=True):
    """Curved conical pavilion roof (圆攒尖顶 - used for Wanchun & Qianqiu Pavilions)."""
    rings = 7
    grid = []
    for j in range(rings + 1):
        t = j / rings
        r = radius * (1.0 - t)
        z = z_eave + height * (t ** 1.48)
        row = []
        for i in range(segs):
            ang = 2.0 * math.pi * (i / segs)
            row.append(bm_roof.verts.new((cx + r * math.cos(ang), cy + r * math.sin(ang), z)))
        grid.append(row)
    for j in range(rings):
        for i in range(segs):
            i2 = (i + 1) % segs
            bm_roof.faces.new((grid[j][i], grid[j][i2], grid[j + 1][i2], grid[j + 1][i]))
    add_cylinder(bm_roof, cx, cy, z_eave - 0.14, radius * 0.96, radius * 0.96, 0.28, segs)
    if finial:
        add_cylinder(bm_gold, cx, cy, z_eave + height + 0.4, 0.55, 0.22, 0.8, 12)
        add_cylinder(bm_gold, cx, cy, z_eave + height + 1.15, 0.26, 0.04, 0.8, 12)

def add_marble_terrace(
    bag, cx, cy, z_bot, w, d, tiers=1, tier_h=1.8, step_in=2.4,
    stairs_south=True, stairs_north=False, stairs_east=False, stairs_west=False,
    triple_south=False, dragon_ramp_south=False, dragon_ramp_north=False,
    detail="medium", rot_z=0.0
):
    """Builds a 1-to-3 tier white marble Sumeru terrace with balustrades and stairs."""
    bm_m = bag.get("marble")
    bm_cm = bag.get("carved_marble")
    xform = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, 'Z')

    def box_local(bm, lx, ly, lz, sx, sy, sz):
        res = bmesh.ops.create_cube(bm, size=1.0)
        _xform(bm, res["verts"], xform @ Matrix.Translation((lx, ly, lz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)))

    total_h = tiers * tier_h
    for ti in range(tiers):
        tw = w - ti * 2.0 * step_in
        td = d - ti * 2.0 * step_in
        zb = z_bot + ti * tier_h
        zt = zb + tier_h
        # Core + Sumeru waist moldings
        box_local(bm_m, 0, 0, zb + tier_h * 0.5, tw, td, tier_h)
        box_local(bm_m, 0, 0, zb + 0.16, tw + 0.35, td + 0.35, 0.32)
        box_local(bm_m, 0, 0, zt - 0.14, tw + 0.30, td + 0.30, 0.28)

        # Perimeter balustrade (汉白玉栏板与望柱)
        rh = 0.95
        post_sp = 2.6 if detail == "high" else 4.2
        # South & North rails
        for sy in (-1.0, 1.0):
            ly = sy * (td * 0.5 - 0.22)
            # Leave gap for stairs
            gap_half = 0.0
            if sy < 0 and stairs_south:
                gap_half = 11.5 if triple_south else 4.2
            elif sy > 0 and stairs_north:
                gap_half = 11.5 if dragon_ramp_north else 4.2
            if gap_half > 0.1:
                seg_w = max(0.5, tw * 0.5 - gap_half)
                for sx in (-1.0, 1.0):
                    box_local(bm_m, sx * (gap_half + seg_w * 0.5), ly, zt + rh * 0.5, seg_w, 0.24, rh)
            else:
                box_local(bm_m, 0, ly, zt + rh * 0.5, tw - 0.4, 0.24, rh)
            # Posts
            n_posts = max(4, int(tw / post_sp))
            for pi in range(n_posts + 1):
                px = -tw * 0.5 + 0.25 + pi * ((tw - 0.5) / n_posts)
                if abs(px) < gap_half - 0.15:
                    continue
                box_local(bm_m, px, ly, zt + rh * 0.5 + 0.14, 0.26, 0.26, rh + 0.30)

        # West & East rails
        for sx in (-1.0, 1.0):
            lx = sx * (tw * 0.5 - 0.22)
            box_local(bm_m, lx, 0, zt + rh * 0.5, 0.24, td - 0.4, rh)
            n_posts = max(3, int(td / post_sp))
            for pi in range(1, n_posts):
                py = -td * 0.5 + 0.25 + pi * ((td - 0.5) / n_posts)
                box_local(bm_m, lx, py, zt + rh * 0.5 + 0.14, 0.26, 0.26, rh + 0.30)

    def build_stair_run(lx, y_start, y_dir, sw, h_tot, ramp=False):
        run = max(3.5, h_tot * 1.45)
        n_steps = max(6, int(h_tot * 3.0))
        if ramp:
            # Solid stepped marble base under the ramp so there is no hollow gap
            for s in range(n_steps):
                frac = (s + 1) / n_steps
                sy_pos = y_start + y_dir * (run * (1.0 - frac + 0.5 / n_steps))
                sh = max(0.15, h_tot * frac - 0.25)
                box_local(bm_m, lx, sy_pos, z_bot + sh * 0.5, sw - 0.1, run / n_steps + 0.06, sh)
            # Sloped carved dragon ramp (御路石) with correct downward slope away from terrace
            ang = -math.atan2(h_tot, run) * y_dir
            diag = math.hypot(run, h_tot)
            res = bmesh.ops.create_cube(bm_cm, size=1.0)
            _xform(bm_cm, res["verts"],
                xform @ Matrix.Translation((lx, y_start + y_dir * run * 0.5, z_bot + h_tot * 0.5))
                @ Matrix.Rotation(ang, 4, 'X')
                @ Matrix.Diagonal((sw, diag, 0.42, 1.0)))
        else:
            for s in range(n_steps):
                frac = (s + 1) / n_steps
                sy_pos = y_start + y_dir * (run * (1.0 - frac + 0.5 / n_steps))
                sh = h_tot * frac
                box_local(bm_m, lx, sy_pos, z_bot + sh * 0.5, sw, run / n_steps + 0.08, sh)
        # Side cheeks
        for side in (-1.0, 1.0):
            box_local(bm_m, lx + side * (sw * 0.5 + 0.22), y_start + y_dir * run * 0.5, z_bot + h_tot * 0.45, 0.42, run, h_tot * 0.9)

    y_top_edge = (d - (tiers - 1) * 2.0 * step_in) * 0.5
    if stairs_south:
        if triple_south:
            build_stair_run(0.0, -y_top_edge, -1.0, 3.6, total_h, ramp=dragon_ramp_south)
            build_stair_run(-5.2, -y_top_edge, -1.0, 5.2, total_h, ramp=False)
            build_stair_run(5.2, -y_top_edge, -1.0, 5.2, total_h, ramp=False)
        else:
            build_stair_run(0.0, -y_top_edge, -1.0, 6.2, total_h, ramp=dragon_ramp_south)
    if stairs_north:
        if dragon_ramp_north:
            build_stair_run(0.0, y_top_edge, 1.0, 4.2, total_h, ramp=True)
            build_stair_run(-5.5, y_top_edge, 1.0, 5.0, total_h, ramp=False)
            build_stair_run(5.5, y_top_edge, 1.0, 5.0, total_h, ramp=False)
        else:
            build_stair_run(0.0, y_top_edge, 1.0, 6.2, total_h, ramp=False)
    return z_bot + total_h

def add_palace_hall(
    bag, cx, cy, z0, w, d, col_h, bays_x=5, double_eave=False, pyramidal=False,
    rot_z=0.0, roof_key="yellow_tile", plaque_text=None, plaque_col=None,
    detail="medium", hollow_interior=False, add_ribs=False
):
    """Parametric Chinese imperial hall (single/double eave hip or pyramidal roof)."""
    bm_m = bag.get("marble")
    bm_rw = bag.get("red_wood")
    bm_wall = bag.get("red_wall")
    bm_ch = bag.get("caihua")
    bm_g = bag.get("gold")
    bm_p = bag.get("window_paper")
    bm_pb = bag.get("plaque_blue")
    bm_roof = bag.get(roof_key)
    bm_ridge = bag.get("yellow_ridge") if roof_key == "yellow_tile" else bag.get(roof_key)

    xform = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, 'Z')

    def lbox(bm, lx, ly, lz, sx, sy, sz):
        res = bmesh.ops.create_cube(bm, size=1.0)
        _xform(bm, res["verts"], xform @ Matrix.Translation((lx, ly, lz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)))

    def lcyl(bm, lx, ly, lz, r1, r2, h, segs=10):
        res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
        _xform(bm, res["verts"], xform @ Matrix.Translation((lx, ly, lz)))

    # Marble plinth
    plinth_h = 0.55 if detail == "high" else 0.40
    lbox(bm_m, 0, 0, z0 + plinth_h * 0.5, w + 1.6, d + 1.6, plinth_h)
    zf = z0 + plinth_h

    # Front & Back colonnade
    col_r = max(0.24, min(0.48, col_h * 0.056))
    segs = 14 if detail == "high" else 8
    y_f = -d * 0.5
    y_b = d * 0.5
    col_xs = [-w * 0.5 + i * (w / bays_x) for i in range(bays_x + 1)]
    for lx in col_xs:
        for ly in (y_f, y_b):
            lcyl(bm_m, lx, ly, zf + 0.14, col_r * 1.4, col_r * 1.2, 0.28, segs)
            lcyl(bm_rw, lx, ly, zf + 0.28 + col_h * 0.5, col_r, col_r * 0.92, col_h, segs)

    # Side columns
    bays_y = max(2, int(round(d / (w / bays_x))))
    for lx in (-w * 0.5, w * 0.5):
        for j in range(1, bays_y):
            ly = y_f + j * (d / bays_y)
            lcyl(bm_rw, lx, ly, zf + 0.28 + col_h * 0.5, col_r, col_r * 0.92, col_h, segs)

    # Enclosure walls
    porch = min(2.8, d * 0.12)
    y_wall = y_f + porch
    wall_t = 0.9
    if hollow_interior:
        # Hollow interior: real back, left, right walls + Jinzhuan floor + framed front wall with open central portal
        lbox(bm_wall, 0, y_b - 0.55, zf + col_h * 0.5, w - 0.8, wall_t, col_h)
        lbox(bm_wall, -w * 0.5 + 0.55, porch * 0.4, zf + col_h * 0.5, wall_t, d - porch - 0.6, col_h)
        lbox(bm_wall, w * 0.5 - 0.55, porch * 0.4, zf + col_h * 0.5, wall_t, d - porch - 0.6, col_h)
        # Jinzhuan interior floor
        bm_jf = bag.get("jinzhuan")
        lbox(bm_jf, 0, porch * 0.35, zf + 0.06, w - 1.6, d - porch - 1.2, 0.12)
        # Front wall bays: side bays have lattice windows; central bay has open doorway framed by red doors
        mid_bay = bays_x // 2
        for bi in range(bays_x):
            bx = (col_xs[bi] + col_xs[bi + 1]) * 0.5
            bw = (col_xs[bi + 1] - col_xs[bi]) - 0.25
            if bi == mid_bay:
                # Open central doorway with upper transom & folded side door leaves
                lbox(bm_rw, bx, y_wall, zf + col_h - 0.9, bw, 0.28, 1.8)
                lbox(bm_rw, col_xs[bi] + 0.45, y_wall + 0.55, zf + (col_h - 1.8) * 0.5, 0.16, 1.1, col_h - 1.8)
                lbox(bm_rw, col_xs[bi + 1] - 0.45, y_wall + 0.55, zf + (col_h - 1.8) * 0.5, 0.16, 1.1, col_h - 1.8)
            else:
                lbox(bm_wall, bx, y_wall, zf + col_h * 0.22, bw, 0.38, col_h * 0.44)
                lbox(bm_p, bx, y_wall + 0.04, zf + col_h * 0.64, bw - 0.3, 0.12, col_h * 0.38)
                lbox(bm_rw, bx, y_wall - 0.06, zf + col_h * 0.44, bw, 0.20, 0.18)
                lbox(bm_rw, bx, y_wall - 0.06, zf + col_h * 0.84, bw, 0.20, 0.18)
                for p in range(4):
                    px = col_xs[bi] + 0.2 + p * ((bw - 0.1) / 3.0)
                    lbox(bm_rw, px, y_wall - 0.06, zf + col_h * 0.64, 0.12, 0.20, col_h * 0.40)
    else:
        # Solid exterior hall body (fast, clean, zero light leaks)
        lbox(bm_wall, 0, porch * 0.45, zf + col_h * 0.5, w - 1.2, d - porch - 0.8, col_h)
        # Front lattice windows & red doors
        for bi in range(bays_x):
            bx = (col_xs[bi] + col_xs[bi + 1]) * 0.5
            bw = (col_xs[bi + 1] - col_xs[bi]) - 0.28
            is_mid = abs(bi - (bays_x - 1) * 0.5) <= max(0.6, bays_x * 0.22)
            if is_mid:
                lbox(bm_rw, bx, y_wall - 0.12, zf + col_h * 0.20, bw, 0.22, col_h * 0.40)
                lbox(bm_p, bx, y_wall - 0.08, zf + col_h * 0.62, bw - 0.25, 0.14, col_h * 0.42)
                lbox(bm_rw, bx, y_wall - 0.18, zf + col_h * 0.40, bw, 0.16, 0.16)
                lbox(bm_rw, bx, y_wall - 0.18, zf + col_h * 0.83, bw, 0.16, 0.16)
            else:
                lbox(bm_p, bx, y_wall - 0.08, zf + col_h * 0.66, bw - 0.35, 0.14, col_h * 0.34)
                lbox(bm_rw, bx, y_wall - 0.18, zf + col_h * 0.49, bw, 0.16, 0.14)
                lbox(bm_rw, bx, y_wall - 0.18, zf + col_h * 0.83, bw, 0.16, 0.14)

    # Lower Eave Caihua Architrave & Dougong
    z_beam1 = zf + col_h + 0.55
    beam_h = min(1.25, col_h * 0.16)
    lbox(bm_ch, 0, y_f, z_beam1, w + 1.0, 1.15, beam_h)
    lbox(bm_ch, 0, y_b, z_beam1, w + 1.0, 1.15, beam_h)
    lbox(bm_ch, -w * 0.5, 0, z_beam1, 1.15, d + 1.0, beam_h)
    lbox(bm_ch, w * 0.5, 0, z_beam1, 1.15, d + 1.0, beam_h)

    if detail in ("high", "medium"):
        dg_step = 1.15 if detail == "high" else 2.2
        n_dg = max(4, int(w / dg_step))
        z_dg = z_beam1 + beam_h * 0.75
        for i in range(n_dg + 1):
            lx = -w * 0.5 + i * (w / n_dg)
            lbox(bm_ch, lx, y_f - 0.42, z_dg, 0.38, 1.25, 0.72)
            if detail == "high":
                lbox(bm_g, lx, y_f - 0.92, z_dg + 0.18, 0.32, 0.42, 0.26)
        z_eave1 = z_dg + 0.45
    else:
        z_eave1 = z_beam1 + beam_h * 0.65

    # Imperial Plaque (匾额)
    if plaque_text and plaque_col is not None:
        pw = max(2.4, min(3.8, w * 0.085))
        ph = pw * 0.40
        lbox(bm_g, 0, y_f - 0.78, z_beam1 - 0.32, pw, 0.22, ph)
        lbox(bm_pb, 0, y_f - 0.88, z_beam1 - 0.32, pw - 0.36, 0.10, ph - 0.32)
        p_world = xform @ Vector((0, y_f - 0.95, z_beam1 - 0.33))
        add_plaque_text(
            f"Plaque_{plaque_text}_{int(cx)}_{int(cy)}", plaque_text,
            p_world, (math.radians(90.0), 0.0, rot_z),
            size=ph * 0.62, col=plaque_col, mat_gold=bag.mats["gold"]
        )

    # Roof(s)
    eave_out = min(4.2, max(1.8, col_h * 0.48))
    nx = 32 if detail == "high" else (14 if detail == "medium" else 8)
    ny = 12 if detail == "high" else (6 if detail == "medium" else 4)

    if double_eave:
        # Lower skirt roof
        lower_h = min(3.6, max(1.8, d * 0.115))
        add_curved_roof(
            bm_roof, bm_ridge, cx, cy, z_eave1,
            w + eave_out * 2.0, d + eave_out * 2.0,
            max(0.0, w - d * 0.35), lower_h,
            nx=nx, ny=max(5, ny // 2), add_ribs=add_ribs, rot_z=rot_z,
            corner_upturn=0.85 if detail == "high" else 0.55,
            add_beasts=(detail == "high")
        )
        # Upper clerestory
        z_up = z_eave1 + lower_h * 0.62
        up_w = max(4.0, w - min(7.0, w * 0.14))
        up_d = max(4.0, d - min(6.0, d * 0.20))
        up_h = max(1.0, col_h * 0.16)
        lbox(bm_wall, 0, 0, z_up + up_h * 0.45, up_w, up_d, up_h * 0.9)
        z_dg2 = z_up + up_h + 0.25
        lbox(bm_ch, 0, -up_d * 0.5, z_dg2 - 0.3, up_w + 0.8, 1.0, 0.95)
        lbox(bm_ch, 0, up_d * 0.5, z_dg2 - 0.3, up_w + 0.8, 1.0, 0.95)
        z_eave2 = z_dg2 + 0.48
        upper_h = min(10.5, max(4.2, up_d * 0.38))
        r_len = 0.0 if pyramidal else max(2.0, up_w - up_d * 0.92)
        add_curved_roof(
            bm_roof, bm_ridge, cx, cy, z_eave2,
            up_w + eave_out * 2.1, up_d + eave_out * 2.1,
            r_len, upper_h,
            nx=nx, ny=ny, add_ribs=add_ribs, rot_z=rot_z,
            corner_upturn=1.05 if detail == "high" else 0.65,
            finial=pyramidal, add_beasts=(detail == "high"), bm_gold=bm_g
        )
        return z_eave2 + upper_h
    else:
        roof_h = min(8.0, max(2.4, d * 0.34))
        r_len = 0.0 if pyramidal else max(1.2, w - d * 0.88)
        add_curved_roof(
            bm_roof, bm_ridge, cx, cy, z_eave1,
            w + eave_out * 1.9, d + eave_out * 1.9,
            r_len, roof_h,
            nx=nx, ny=ny, add_ribs=add_ribs, rot_z=rot_z,
            corner_upturn=0.75 if detail == "high" else 0.45,
            finial=pyramidal, add_beasts=(detail == "high"), bm_gold=bm_g
        )
        return z_eave1 + roof_h

def add_gate_tower(bag, cx, cy, base_w, base_d, base_h, arches=3, rot_z=0.0, plaque_text=None, plaque_col=None):
    """Monumental battered city gate base with arched portals + double-eave gate tower."""
    bm_wall = bag.get("red_wall")
    bm_m = bag.get("marble")
    bm_sh = bag.get("dark_shadow")
    bm_ds = bag.get("dark_stone")
    xform = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rot_z, 4, 'Z')

    # Battered red masonry platform
    add_battered_box(bm_wall, cx, cy, 0.0, base_w, base_d, base_w - 2.6, base_d - 2.6, base_h, rot_z=rot_z)
    # Stone plinth & marble top trim
    add_box(bm_m, cx, cy, 0.45, base_w + 0.5, base_d + 0.5, 0.90, rot_z=rot_z)
    add_box(bm_m, cx, cy, base_h + 0.25, base_w - 2.2, base_d - 2.2, 0.50, rot_z=rot_z)
    # Top crenellated parapet
    top_w, top_d = base_w - 2.6, base_d - 2.6
    for sy in (-1.0, 1.0):
        res = bmesh.ops.create_cube(bm_wall, size=1.0)
        _xform(bm_wall, res["verts"], xform @ Matrix.Translation((0, sy * (top_d * 0.5 - 0.35), base_h + 0.95)) @ Matrix.Diagonal((top_w, 0.7, 1.3, 1.0)))
    # Dark arched portal recesses on both front & back
    arch_sp = min(9.5, base_w / (arches + 1.5))
    for ai in range(arches):
        ax = (ai - (arches - 1) * 0.5) * arch_sp
        aw = 4.6 if ai == arches // 2 else 3.6
        ah = 6.2 if ai == arches // 2 else 5.2
        res = bmesh.ops.create_cube(bm_sh, size=1.0)
        _xform(bm_sh, res["verts"], xform @ Matrix.Translation((ax, 0.0, ah * 0.5)) @ Matrix.Diagonal((aw, base_d + 0.3, ah, 1.0)))
        # Marble arch lintel
        res = bmesh.ops.create_cube(bm_m, size=1.0)
        _xform(bm_m, res["verts"], xform @ Matrix.Translation((ax, -base_d * 0.5 - 0.08, ah + 0.25)) @ Matrix.Diagonal((aw + 0.8, 0.4, 0.5, 1.0)))
    # Dark stone paving on top deck
    add_box(bm_ds, cx, cy, base_h + 0.05, top_w - 1.0, top_d - 1.0, 0.12, rot_z=rot_z)

    # Double-eave Gate Tower on top
    tw = max(18.0, top_w * 0.68)
    td = max(11.0, top_d * 0.56)
    add_palace_hall(
        bag, cx, cy, base_h + 0.12, tw, td, col_h=5.8, bays_x=5 if tw < 34 else 7,
        double_eave=True, rot_z=rot_z, plaque_text=plaque_text, plaque_col=plaque_col, detail="medium"
    )

def add_courtyard_compound(bag, cx, cy, w, d, roof_key="yellow_tile"):
    """Authentic Qing palace compound: walled enclosure, gate, front hall, rear hall, E/W side halls."""
    bm_wall = bag.get("red_wall")
    bm_roof = bag.get(roof_key)
    bm_rw = bag.get("royal_walkway")

    wall_h = 4.4
    wall_t = 0.85
    # Perimeter walls (with front gate gap)
    gate_w = 8.0
    side_w = (w - gate_w) * 0.5
    add_box(bm_wall, cx - (gate_w * 0.5 + side_w * 0.5), cy - d * 0.5, wall_h * 0.5, side_w, wall_t, wall_h)
    add_box(bm_wall, cx + (gate_w * 0.5 + side_w * 0.5), cy - d * 0.5, wall_h * 0.5, side_w, wall_t, wall_h)
    add_box(bm_wall, cx, cy + d * 0.5, wall_h * 0.5, w, wall_t, wall_h)
    add_box(bm_wall, cx - w * 0.5, cy, wall_h * 0.5, wall_t, d, wall_h)
    add_box(bm_wall, cx + w * 0.5, cy, wall_h * 0.5, wall_t, d, wall_h)
    # Yellow/green tile wall coping
    add_box(bm_roof, cx, cy + d * 0.5, wall_h + 0.25, w + 0.4, 1.35, 0.50)
    add_box(bm_roof, cx - w * 0.5, cy, wall_h + 0.25, 1.35, d + 0.4, 0.50)
    add_box(bm_roof, cx + w * 0.5, cy, wall_h + 0.25, 1.35, d + 0.4, 0.50)
    # Axial walkway
    add_box(bm_rw, cx, cy, 0.08, 3.6, d - 2.0, 0.16)

    # South compound gate (宫门)
    add_palace_hall(bag, cx, cy - d * 0.5, 0.0, 9.5, 5.2, col_h=3.6, bays_x=3, roof_key=roof_key, detail="low")
    # Main front hall (正殿)
    mh_w = min(24.0, w * 0.46)
    mh_d = min(11.5, d * 0.20)
    z_t = add_marble_terrace(bag, cx, cy - d * 0.06, 0.0, mh_w + 4.5, mh_d + 4.5, tiers=1, tier_h=1.1, detail="low")
    add_palace_hall(bag, cx, cy - d * 0.06, z_t, mh_w, mh_d, col_h=4.6, bays_x=5, roof_key=roof_key, detail="low")
    # Rear hall (后殿)
    rh_w = mh_w * 0.92
    rh_d = mh_d * 0.85
    add_palace_hall(bag, cx, cy + d * 0.30, 0.5, rh_w, rh_d, col_h=4.0, bays_x=5, roof_key=roof_key, detail="low")
    # East & West side halls (东西配殿)
    sh_w = min(13.0, d * 0.24)
    sh_d = 6.2
    for sx in (-1.0, 1.0):
        add_palace_hall(
            bag, cx + sx * (w * 0.5 - 5.2), cy - d * 0.22, 0.35,
            sh_w, sh_d, col_h=3.5, bays_x=3,
            rot_z=math.radians(90.0 * sx), roof_key=roof_key, detail="low"
        )

def add_cypress_tree(bag, cx, cy, z0, height=11.0, seed=0):
    """Procedural multi-tiered ancient Beijing cypress (古柏)."""
    rng = random.Random(seed)
    bm_b = bag.get("bark")
    bm_c = bag.get("cypress")
    trunk_h = height * 0.42
    r_tr = max(0.28, height * 0.036)
    add_cylinder(bm_b, cx, cy, z0 + trunk_h * 0.5, r_tr * 1.25, r_tr * 0.85, trunk_h, 7)
    # Layered irregular foliage clusters
    n_tiers = 4
    for ti in range(n_tiers):
        frac = ti / (n_tiers - 1)
        cz = z0 + height * (0.38 + frac * 0.52)
        rad = height * (0.28 - frac * 0.14) * rng.uniform(0.85, 1.18)
        n_lobs = 3 if ti < 3 else 1
        for li in range(n_lobs):
            ang = rng.uniform(0, 2 * math.pi)
            off = rad * 0.42 if n_lobs > 1 else 0.0
            res = bmesh.ops.create_icosphere(bm_c, subdivisions=1, radius=rad * rng.uniform(0.8, 1.08))
            _xform(bm_c, res["verts"],
                Matrix.Translation((cx + off * math.cos(ang), cy + off * math.sin(ang), cz + rng.uniform(-0.4, 0.4)))
                @ Matrix.Diagonal((1.0, 1.0, rng.uniform(0.65, 0.90), 1.0)))

# ===========================================================================
# ZONE 1: Ground, Moat (护城河), Walls (宫墙), 4 Gates & 4 Corner Towers (四角楼)
# ===========================================================================
def build_outer_defenses(col, mats):
    bag = BMeshBag("OuterDefenses", col, mats)
    bm_og = bag.get("outer_ground")
    bm_cs = bag.get("courtyard_stone")
    bm_rw = bag.get("royal_walkway")
    bm_w = bag.get("water")
    bm_ds = bag.get("dark_stone")
    bm_wall = bag.get("red_wall")
    bm_yt = bag.get("yellow_tile")
    bm_yr = bag.get("yellow_ridge")
    bm_m = bag.get("marble")
    bm_g = bag.get("gold")

    # Outer horizon ground (5200m x 5200m) reaching far beyond aerial horizon
    add_box(bm_og, 0, 0, -2.5, 5200, 5200, 2.0)
    # Outer bank outside moat (|X| > 450, |Y| > 554)
    add_box(bm_og, 0, -1577, -0.55, 5200, 2046, 1.0)
    add_box(bm_og, 0,  1577, -0.55, 5200, 2046, 1.0)
    add_box(bm_og, -1525, 0, -0.55, 2150, 1108, 1.0)
    add_box(bm_og,  1525, 0, -0.55, 2150, 1108, 1.0)
    # Inner bank between palace wall and moat
    add_box(bm_ds, 0, 0, -0.45, 796, 1004, 0.90)
    # Main Forbidden City stone courtyard floor (753m x 961m)
    add_box(bm_cs, 0, 0, -0.10, 753, 961, 0.20)
    # Grand Central Axial Royal Walkway (中轴御道) running full length
    add_box(bm_rw, 0, 0, 0.05, 10.5, 956, 0.10)
    add_box(bm_m, -5.5, 0, 0.08, 0.5, 956, 0.16)
    add_box(bm_m,  5.5, 0, 0.08, 0.5, 956, 0.16)

    # Moat Water Surface (Z = -0.85)
    add_box(bm_w, 0, -528, -0.85, 900, 52, 0.2)
    add_box(bm_w, 0,  528, -0.85, 900, 52, 0.2)
    add_box(bm_w, -424, 0, -0.85, 52, 1004, 0.2)
    add_box(bm_w,  424, 0, -0.85, 52, 1004, 0.2)

    # 4 Moat Entrance Bridges (leading to Meridian, Shenwu, Donghua, Xihua Gates)
    for (bx, by, bw, bd) in [
        (0, -530, 22, 56), (0, 528, 22, 56), (424, -220, 56, 18), (-424, -220, 56, 18)
    ]:
        add_box(bm_m, bx, by, -0.15, bw, bd, 0.7)
        if bd > bw:
            add_box(bm_m, bx - bw * 0.5 + 0.3, by, 0.65, 0.6, bd, 0.9)
            add_box(bm_m, bx + bw * 0.5 - 0.3, by, 0.65, 0.6, bd, 0.9)
        else:
            add_box(bm_m, bx, by - bd * 0.5 + 0.3, 0.65, bw, 0.6, 0.9)
            add_box(bm_m, bx, by + bd * 0.5 - 0.3, 0.65, bw, 0.6, 0.9)

    # Palace Perimeter Walls (961m N-S x 753m E-W, 10m tall battered vermilion wall)
    WH = 10.0
    def wall_seg(cx, cy, length, along_x=True):
        if along_x:
            add_battered_box(bm_wall, cx, cy, 0.0, length, 8.4, length, 6.4, WH)
            add_box(bm_yt, cx, cy, WH + 0.35, length + 0.2, 7.0, 0.7)
            add_box(bm_wall, cx, cy - 2.9, WH + 0.9, length, 0.7, 1.1)
            add_box(bm_wall, cx, cy + 2.9, WH + 0.9, length, 0.7, 1.1)
        else:
            add_battered_box(bm_wall, cx, cy, 0.0, 8.4, length, 6.4, length, WH)
            add_box(bm_yt, cx, cy, WH + 0.35, 7.0, length + 0.2, 0.7)
            add_box(bm_wall, cx - 2.9, cy, WH + 0.9, 0.7, length, 1.1)
            add_box(bm_wall, cx + 2.9, cy, WH + 0.9, 0.7, length, 1.1)

    # South wall (split at Meridian Gate X in [-62, +62])
    wall_seg(-219, -476.5, 315, along_x=True)
    wall_seg( 219, -476.5, 315, along_x=True)
    # North wall (split at Shenwu Gate X in [-24, +24])
    wall_seg(-200,  476.5, 353, along_x=True)
    wall_seg( 200,  476.5, 353, along_x=True)
    # East wall (split at Donghua Gate Y in [-242, -198])
    wall_seg( 376.5, -359, 234, along_x=False)
    wall_seg( 376.5,  139, 675, along_x=False)
    # West wall (split at Xihua Gate Y in [-242, -198])
    wall_seg(-376.5, -359, 234, along_x=False)
    wall_seg(-376.5,  139, 675, along_x=False)

    # --- MERIDIAN GATE (午门 - iconic U-shaped Five-Phoenix Tower 五凤楼) ---
    # Central massive platform
    add_gate_tower(bag, 0, -474, base_w=64, base_d=24, base_h=12.0, arches=3, plaque_text="午门", plaque_col=col)
    # East & West projecting wings (雁翅楼) extending South to Y = -516
    for sx in (-1.0, 1.0):
        wx = sx * 46.0
        # Connecting L-arm
        add_battered_box(bm_wall, sx * 39.0, -474, 0.0, 20.0, 22.0, 18.0, 20.0, 11.2)
        # Projecting south wing platform
        add_battered_box(bm_wall, wx, -496, 0.0, 14.0, 44.0, 12.0, 42.0, 11.2)
        # Long gallery hall along wing
        add_palace_hall(bag, wx, -496, 11.3, 30.0, 8.2, col_h=4.4, bays_x=7, rot_z=math.radians(90.0 * sx), detail="medium")
        # 2 Square pyramidal corner pavilions per wing (4 total -> 五凤楼!)
        for py in (-474, -514):
            add_palace_hall(bag, wx, py, 11.3, 10.5, 10.5, col_h=5.2, bays_x=3, double_eave=True, pyramidal=True, detail="medium")

    # --- SHENWU GATE (神武门 - North), DONGHUA GATE (东华门 - East), XIHUA GATE (西华门 - West) ---
    add_gate_tower(bag, 0, 476, base_w=46, base_d=22, base_h=11.0, arches=3, rot_z=math.radians(180.0), plaque_text="神武门", plaque_col=col)
    add_gate_tower(bag, 376, -220, base_w=42, base_d=20, base_h=10.5, arches=3, rot_z=math.radians(90.0), plaque_text="东华门", plaque_col=col)
    add_gate_tower(bag, -376, -220, base_w=42, base_d=20, base_h=10.5, arches=3, rot_z=math.radians(-90.0), plaque_text="西华门", plaque_col=col)

    # --- FOUR CORNER TOWERS (四角楼 - iconic cross-ridge multi-eave pavilions) ---
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            kx, ky = sx * 376.5, sy * 476.5
            # Projecting corner bastion
            add_battered_box(bm_wall, kx, ky, 0.0, 20.0, 20.0, 17.5, 17.5, 10.5)
            add_box(bm_m, kx, ky, 10.75, 18.0, 18.0, 0.5)
            # Lower cross-shaped body & 1st eave
            z1 = 11.0
            add_box(bm_wall, kx, ky, z1 + 2.2, 11.5, 7.5, 4.4)
            add_box(bm_wall, kx, ky, z1 + 2.2, 7.5, 11.5, 4.4)
            add_curved_roof(bm_yt, bm_yr, kx, ky, z1 + 4.3, 15.5, 10.5, 5.0, 2.2, nx=10, ny=5, corner_upturn=0.7)
            add_curved_roof(bm_yt, bm_yr, kx, ky, z1 + 4.3, 15.5, 10.5, 5.0, 2.2, nx=10, ny=5, rot_z=math.radians(90.0), corner_upturn=0.7)
            # Middle cross-shaped tier & 2nd eave
            z2 = z1 + 5.8
            add_box(bm_wall, kx, ky, z2 + 1.5, 8.8, 5.6, 3.0)
            add_box(bm_wall, kx, ky, z2 + 1.5, 5.6, 8.8, 3.0)
            add_curved_roof(bm_yt, bm_yr, kx, ky, z2 + 3.0, 12.2, 8.2, 3.8, 2.1, nx=10, ny=5, corner_upturn=0.75)
            add_curved_roof(bm_yt, bm_yr, kx, ky, z2 + 3.0, 12.2, 8.2, 3.8, 2.1, nx=10, ny=5, rot_z=math.radians(90.0), corner_upturn=0.75)
            # Top pyramidal crown with gilded finial
            z3 = z2 + 4.5
            add_box(bm_wall, kx, ky, z3 + 1.0, 5.2, 5.2, 2.0)
            add_curved_roof(bm_yt, bm_yr, kx, ky, z3 + 2.0, 8.4, 8.4, 0.0, 3.6, nx=10, ny=6, corner_upturn=0.85, finial=True, bm_gold=bm_g)

    bag.flush()

# ===========================================================================
# ZONE 2: Outer Court (内金水河与五桥、太和门、广场、三大殿与三层须弥座台基、礼仪陈设)
# ===========================================================================
def build_outer_court(col, mats):
    bag = BMeshBag("OuterCourt", col, mats)
    bm_m = bag.get("marble")
    bm_w = bag.get("water")
    bm_wall = bag.get("red_wall")
    bm_yt = bag.get("yellow_tile")
    bm_br = bag.get("bronze")
    bm_g = bag.get("gold")

    # --- INNER GOLDEN WATER RIVER (内金水河 - graceful curved jade-belt canal) ---
    # Curve: y(x) = -396 + 18 * cos(x / 115 * pi/2) across x in [-135, +135]
    n_seg = 28
    river_w = 11.5
    pts_c = []
    for i in range(n_seg + 1):
        rx = -138.0 + 276.0 * (i / n_seg)
        ry = -402.0 + 18.0 * math.cos((rx / 138.0) * math.pi * 0.5)
        pts_c.append(Vector((rx, ry, 0.0)))
    for i in range(n_seg):
        p0, p1 = pts_c[i], pts_c[i + 1]
        mid = (p0 + p1) * 0.5
        vec = p1 - p0
        ang = math.atan2(vec.y, vec.x)
        ln = vec.length + 0.6
        # Water strip sitting cleanly above courtyard stone (Z=0.0) inside marble banks
        add_box(bm_w, mid.x, mid.y, 0.06, ln, river_w, 0.14, rot_z=ang)
        # Marble embankment walls & low railings on both banks
        for sy in (-1.0, 1.0):
            perp = Vector((-math.sin(ang), math.cos(ang), 0.0)) * (sy * (river_w * 0.5 + 0.45))
            add_box(bm_m, mid.x + perp.x, mid.y + perp.y, 0.10, ln, 0.9, 1.1, rot_z=ang)

    # --- FIVE WHITE MARBLE BRIDGES (五座内金水桥) ---
    bridge_xs = [-36.0, -18.0, 0.0, 18.0, 36.0]
    for bi, bx in enumerate(bridge_xs):
        by = -402.0 + 18.0 * math.cos((bx / 138.0) * math.pi * 0.5)
        bw = 7.4 if bi == 2 else 5.2
        bl = 17.5
        # Arched bridge deck (5 segments forming gentle arch)
        for s in range(5):
            u = -1.0 + 2.0 * ((s + 0.5) / 5.0)
            sy_off = u * (bl * 0.5)
            z_arch = 1.15 * (1.0 - u * u) + 0.25
            add_box(bm_m, bx, by + sy_off, z_arch, bw, bl / 5.0 + 0.2, 0.45)
            # Bridge marble balustrades
            for sx in (-1.0, 1.0):
                add_box(bm_m, bx + sx * (bw * 0.5 - 0.25), by + sy_off, z_arch + 0.68, 0.32, bl / 5.0 + 0.1, 0.92)
                add_box(bm_m, bx + sx * (bw * 0.5 - 0.25), by + sy_off, z_arch + 1.22, 0.36, 0.36, 0.30)

    # --- GATE OF SUPREME HARMONY (太和门) at (0, -332) ---
    z_thm = add_marble_terrace(
        bag, 0, -332, 0.0, 56.0, 26.0, tiers=1, tier_h=2.8,
        stairs_south=True, stairs_north=True, triple_south=True, dragon_ramp_south=True, detail="medium"
    )
    add_palace_hall(
        bag, 0, -332, z_thm, 44.0, 18.0, col_h=6.4, bays_x=9,
        double_eave=True, plaque_text="太和门", plaque_col=col, detail="medium"
    )
    # Bronze lions flanking Taihe Gate
    for sx in (-1.0, 1.0):
        add_box(bm_m, sx * 12.0, -352, 0.8, 2.2, 2.8, 1.6)
        add_box(bm_br, sx * 12.0, -352, 2.5, 1.5, 2.2, 1.9)

    # Flanking gates (昭德门 East, 贞度门 West) + connecting corridors enclosing the Grand Courtyard
    for sx, gname in ((-1.0, "贞度门"), (1.0, "昭德门")):
        add_palace_hall(bag, sx * 68, -332, 1.0, 18.0, 11.0, col_h=5.2, bays_x=5, plaque_text=gname, plaque_col=col, detail="low")
        # Connecting colonnade between Taihe Gate & flanking gate
        add_box(bm_wall, sx * 44, -332, 2.8, 28.0, 6.5, 5.6)
        add_curved_roof(bm_yt, bag.get("yellow_ridge"), sx * 44, -332, 5.7, 30.0, 8.8, 22.0, 2.6, nx=8, ny=4)
        # Outer gate (协和门 East, 熙和门 West)
        add_palace_hall(bag, sx * 145, -332, 0.8, 20.0, 12.0, col_h=5.2, bays_x=5, detail="low")
        add_box(bm_wall, sx * 107, -332, 2.6, 56.0, 6.0, 5.2)
        add_curved_roof(bm_yt, bag.get("yellow_ridge"), sx * 107, -332, 5.3, 58.0, 8.2, 50.0, 2.4, nx=10, ny=4)

    # Grand Courtyard East & West Corridors (东西庑房) + Tiren Ge (体仁阁) & Hongyi Ge (弘义阁)
    for sx, gname in ((-1.0, "弘义阁"), (1.0, "体仁阁")):
        gx = sx * 112.0
        # Two-story double-eave flanking pavilion halls
        z_g = add_marble_terrace(bag, gx, -210, 0.0, 48.0, 20.0, tiers=1, tier_h=1.6, detail="low", rot_z=math.radians(90.0 * sx))
        add_palace_hall(bag, gx, -210, z_g, 40.0, 14.0, col_h=6.0, bays_x=9, double_eave=True, rot_z=math.radians(90.0 * sx), detail="medium")
        # Long corridor wings north & south of Tiren/Hongyi Ge
        for cy_cor, clen in ((-282, 92), (-105, 160)):
            add_box(bm_wall, gx, cy_cor, 2.6, 7.5, clen, 5.2)
            add_curved_roof(bm_yt, bag.get("yellow_ridge"), gx, cy_cor, 5.3, clen + 2.0, 10.2, clen - 6.0, 2.6, nx=10, ny=4, rot_z=math.radians(90.0))
        # Northern enclosing wings connecting to Qianqing Gate Plaza
        add_box(bm_wall, sx * 76, 84, 2.6, 74.0, 7.0, 5.2)
        add_curved_roof(bm_yt, bag.get("yellow_ridge"), sx * 76, 84, 5.3, 76.0, 9.6, 68.0, 2.5, nx=10, ny=4)

    # --- THREE-TIER 工-SHAPED MARBLE TERRACE (三大殿三层汉白玉须弥座台基, Z = 0 to 8.0m) ---
    # 1. South platform under Taihedian (Y = -75, center_y = -75)
    z_top = add_marble_terrace(
        bag, 0, -75, 0.0, 84.0, 62.0, tiers=3, tier_h=8.0 / 3.0, step_in=2.8,
        stairs_south=True, stairs_north=False, triple_south=True, dragon_ramp_south=True, detail="high"
    )
    # 2. Central waist under Zhonghedian (Y = -15)
    add_marble_terrace(
        bag, 0, -15, 0.0, 44.0, 62.0, tiers=3, tier_h=8.0 / 3.0, step_in=2.6,
        stairs_south=False, stairs_north=False, detail="medium"
    )
    # 3. North platform under Baohedian (Y = +40) with giant north imperial dragon ramp (云龙大石雕)
    add_marble_terrace(
        bag, 0, 40, 0.0, 76.0, 54.0, tiers=3, tier_h=8.0 / 3.0, step_in=2.8,
        stairs_south=False, stairs_north=True, dragon_ramp_north=True, detail="high"
    )
    # Smooth seamless top deck bridging all three platforms at Z = 8.0
    add_box(bm_m, 0, -18, 7.88, 34.0, 128.0, 0.24)

    # --- THREE GREAT HALLS (三大殿) ---
    # 1. TAIHEDIAN (太和殿 - 11 bays, double-eave hip roof, HOLLOW INTERIOR!)
    add_palace_hall(
        bag, 0, -75, 8.0, 60.0, 32.0, col_h=8.2, bays_x=11,
        double_eave=True, plaque_text="太和殿", plaque_col=col,
        detail="high", hollow_interior=True, add_ribs=True
    )
    # 2. ZHONGHEDIAN (中和殿 - square pyramidal roof with gilded finial)
    add_palace_hall(
        bag, 0, -15, 8.0, 23.0, 23.0, col_h=6.4, bays_x=3,
        double_eave=False, pyramidal=True, plaque_text="中和殿", plaque_col=col, detail="medium"
    )
    # 3. BAOHEDIAN (保和殿 - 9 bays, double-eave hip roof)
    add_palace_hall(
        bag, 0, 40, 8.0, 48.0, 24.0, col_h=7.2, bays_x=9,
        double_eave=True, plaque_text="保和殿", plaque_col=col, detail="medium"
    )

    # --- CEREMONIAL PROPS ON TAIHEDIAN TERRACE (铜鼎、铜缸、铜鹤、铜龟、嘉量、修正后的日晷) ---
    def add_vat(x, y, z, gilded=True):
        add_cylinder(bm_m, x, y, z + 0.25, 0.90, 0.84, 0.50, 12)
        t = bm_g if gilded else bm_br
        add_cylinder(t, x, y, z + 0.72, 0.64, 0.90, 0.48, 14)
        add_cylinder(t, x, y, z + 1.16, 0.90, 0.80, 0.42, 14)
        add_cylinder(t, x, y, z + 1.40, 0.84, 0.86, 0.10, 14)

    def add_burner(x, y, z):
        add_box(bm_m, x, y, z + 0.35, 1.30, 1.30, 0.70)
        for ang in (0, 2 * math.pi / 3, 4 * math.pi / 3):
            add_cylinder(bm_br, x + 0.30 * math.cos(ang), y + 0.30 * math.sin(ang), z + 1.02, 0.08, 0.09, 0.68, 8)
        add_cylinder(bm_br, x, y, z + 1.52, 0.44, 0.54, 0.55, 12)
        add_cylinder(bm_br, x, y, z + 1.98, 0.50, 0.14, 0.36, 12)
        add_cylinder(bm_br, x, y, z + 2.24, 0.09, 0.04, 0.20, 8)

    def add_crane_tortoise(x, y, z, is_crane=True):
        add_box(bm_m, x, y, z + 0.45, 1.20, 1.20, 0.90)
        if is_crane:
            add_cylinder(bm_br, x - 0.11, y, z + 1.32, 0.04, 0.04, 0.86, 8)
            add_cylinder(bm_br, x + 0.11, y, z + 1.32, 0.04, 0.04, 0.86, 8)
            add_cylinder(bm_br, x, y, z + 1.90, 0.25, 0.30, 0.52, 10)
            add_cylinder(bm_br, x, y - 0.16, z + 2.48, 0.07, 0.05, 0.80, 8)
            add_box(bm_br, x, y - 0.30, z + 2.86, 0.10, 0.30, 0.08)
        else:
            add_cylinder(bm_br, x, y, z + 1.12, 0.46, 0.34, 0.38, 10)
            add_box(bm_br, x, y - 0.46, z + 1.18, 0.18, 0.34, 0.18)

    # Row of gilded vats along base of terrace
    for vx in (-26.0, -15.5, 15.5, 26.0):
        add_vat(vx, -108.5, 0.0, gilded=True)
    # Ceremonial bronze burners on top terrace
    for bx in (-24.0, -17.5, -11.0, 11.0, 17.5, 24.0):
        add_burner(bx, -93.5, 8.0)
    # Bronze cranes & tortoises flanking central entrance
    for sx in (-1.0, 1.0):
        add_crane_tortoise(sx * 6.5, -94.0, 8.0, is_crane=True)
        add_crane_tortoise(sx * 4.2, -95.2, 8.0, is_crane=False)

    # FIXED EAST SUNDIAL (日晷 - properly proportioned marble pedestal + bronze-rimmed dial + bronze gnomon needle!)
    sx_d, sy_d, sz_d = 14.0, -93.5, 8.0
    add_box(bm_m, sx_d, sy_d, sz_d + 0.25, 1.35, 1.35, 0.50)   # Lower Sumeru plinth
    add_box(bm_m, sx_d, sy_d, sz_d + 0.72, 1.00, 1.00, 0.45)   # Carved middle waist
    add_cylinder(bm_m, sx_d, sy_d, sz_d + 1.20, 0.20, 0.16, 0.55, 10)  # Support pillar
    tilt = Matrix.Translation((sx_d, sy_d, sz_d + 1.62)) @ Matrix.Rotation(math.radians(40.0), 4, 'X')
    # Proportional marble dial (radius 0.46m instead of giant 0.68m white disc!)
    res = bmesh.ops.create_cone(bm_m, cap_ends=True, cap_tris=False, segments=20, radius1=0.46, radius2=0.46, depth=0.09)
    _xform(bm_m, res["verts"], tilt)
    # Dark bronze outer ring & central hub + unmistakable bronze gnomon needle (晷针)
    res = bmesh.ops.create_cone(bm_br, cap_ends=True, cap_tris=False, segments=20, radius1=0.49, radius2=0.49, depth=0.06)
    _xform(bm_br, res["verts"], tilt)
    res = bmesh.ops.create_cone(bm_br, cap_ends=True, cap_tris=False, segments=10, radius1=0.035, radius2=0.02, depth=0.95)
    _xform(bm_br, res["verts"], tilt)

    # WEST GRAIN MEASURE PAVILION (嘉量亭) symmetric at X = -14.0
    add_box(bm_m, -14.0, -93.5, 8.55, 1.35, 1.35, 1.10)
    add_box(bm_m, -14.0, -93.5, 9.65, 1.05, 1.05, 1.10)
    add_cylinder(bm_g, -14.0, -93.5, 10.55, 0.88, 0.08, 0.68, 4, rot_z=math.radians(45.0))

    bag.flush()

# ===========================================================================
# ZONE 3: Inner Court (乾清门、后三宫、养心殿、东西六宫及外围主要宫殿区)
# ===========================================================================
def build_inner_court(col, mats):
    bag = BMeshBag("InnerCourt", col, mats)
    bm_wall = bag.get("red_wall")
    bm_yt = bag.get("yellow_tile")
    bm_m = bag.get("marble")
    bm_rw = bag.get("royal_walkway")
    bm_br = bag.get("bronze")
    bm_g = bag.get("gold")

    # --- QIANQING GATE (乾清门) & Dividing Wall between Outer & Inner Courts at Y = +145 ---
    add_box(bm_wall, -108, 145, 3.2, 160, 1.4, 6.4)
    add_box(bm_wall,  108, 145, 3.2, 160, 1.4, 6.4)
    add_box(bm_yt, -108, 145, 6.65, 160, 2.0, 0.6)
    add_box(bm_yt,  108, 145, 6.65, 160, 2.0, 0.6)

    z_qqm = add_marble_terrace(bag, 0, 145, 0.0, 28.0, 16.0, tiers=1, tier_h=1.8, stairs_south=True, stairs_north=True, detail="medium")
    add_palace_hall(bag, 0, 145, z_qqm, 22.0, 11.5, col_h=5.2, bays_x=5, plaque_text="乾清门", plaque_col=col, detail="medium")
    # Flanking Inner Left/Right Gates (内左门/内右门) + Jingyun/Longzong Gates (景运门/隆宗门)
    for sx in (-1.0, 1.0):
        add_palace_hall(bag, sx * 42, 145, 0.5, 11.0, 7.0, col_h=4.2, bays_x=3, detail="low")
        add_palace_hall(bag, sx * 120, 112, 0.6, 16.0, 10.0, col_h=4.8, bays_x=5, rot_z=math.radians(90.0 * sx), detail="low")
    # Grand Council duty rooms (军机处值房) just inside Longzong Gate
    add_palace_hall(bag, -94, 134, 0.3, 24.0, 6.5, col_h=3.4, bays_x=5, detail="low")

    # --- REAR THREE PALACES (后三宫: 乾清宫、交泰殿、坤宁宫) ---
    # Continuous raised axial marble walkway (甬路) from Qianqing Gate to Kunning Gate
    add_box(bm_m, 0, 242, 1.25, 14.0, 178.0, 2.50)
    add_box(bm_m, -6.8, 242, 2.95, 0.32, 178.0, 0.90)
    add_box(bm_m,  6.8, 242, 2.95, 0.32, 178.0, 0.90)

    # 1. QIANQING PALACE (乾清宫 - 9 bays, double-eave hip roof, HOLLOW INTERIOR!)
    z_qqg = add_marble_terrace(
        bag, 0, 205, 0.0, 64.0, 38.0, tiers=1, tier_h=2.6,
        stairs_south=True, stairs_north=False, triple_south=True, dragon_ramp_south=True, detail="high"
    )
    add_palace_hall(
        bag, 0, 205, z_qqg, 50.0, 25.0, col_h=7.2, bays_x=9,
        double_eave=True, plaque_text="乾清宫", plaque_col=col,
        detail="high", hollow_interior=True, add_ribs=True
    )
    # Ceremonial bronze burners & vats on Qianqing terrace
    for sx in (-1.0, 1.0):
        add_cylinder(bm_g, sx * 16.0, 189.0, z_qqg + 0.85, 0.65, 0.85, 1.1, 12)
        add_cylinder(bm_br, sx * 10.0, 189.0, z_qqg + 1.10, 0.45, 0.50, 1.4, 10)

    # 2. JIAOTAI HALL (交泰殿 - square pyramidal roof with gilded finial)
    z_jtd = add_marble_terrace(bag, 0, 252, 0.0, 32.0, 32.0, tiers=1, tier_h=2.6, stairs_south=False, stairs_north=False, detail="medium")
    add_palace_hall(
        bag, 0, 252, z_jtd, 22.0, 22.0, col_h=5.8, bays_x=3,
        double_eave=False, pyramidal=True, plaque_text="交泰殿", plaque_col=col, detail="medium"
    )

    # 3. KUNNING PALACE (坤宁宫 - 9 bays, double-eave hip roof)
    z_kng = add_marble_terrace(
        bag, 0, 296, 0.0, 58.0, 32.0, tiers=1, tier_h=2.6,
        stairs_south=False, stairs_north=True, detail="medium"
    )
    add_palace_hall(
        bag, 0, 296, z_kng, 46.0, 21.0, col_h=6.6, bays_x=9,
        double_eave=True, plaque_text="坤宁宫", plaque_col=col, detail="medium"
    )
    # KUNNING GATE (坤宁门 - entrance to Imperial Garden)
    add_palace_hall(bag, 0, 332, 0.6, 15.0, 9.0, col_h=4.4, bays_x=3, plaque_text="坤宁门", plaque_col=col, detail="low")

    # Enclosing walls & East/West side corridors of Rear Three Palaces courtyard
    for sx in (-1.0, 1.0):
        add_box(bm_wall, sx * 60, 238, 3.0, 1.2, 186, 6.0)
        add_box(bm_yt, sx * 60, 238, 6.25, 1.8, 186, 0.55)
        add_box(bm_wall, sx * 54, 212, 2.3, 6.5, 110, 4.6)
        add_curved_roof(bm_yt, bag.get("yellow_ridge"), sx * 54, 212, 4.7, 112.0, 8.8, 104.0, 2.2, nx=10, ny=4, rot_z=math.radians(90.0))

    # --- HALL OF MENTAL CULTIVATION (养心殿 - X = -98, Y = +205, 工-shaped plan, HOLLOW INTERIOR!) ---
    yx, yy = -98.0, 205.0
    # Courtyard enclosure
    add_box(bm_wall, yx, yy - 39, 2.5, 58, 1.0, 5.0)
    add_box(bm_wall, yx, yy + 35, 2.5, 58, 1.0, 5.0)
    add_box(bm_wall, yx - 29, yy - 2, 2.5, 1.0, 74, 5.0)
    add_box(bm_wall, yx + 29, yy - 2, 2.5, 1.0, 74, 5.0)
    add_palace_hall(bag, yx, yy - 39, 0.4, 11.0, 6.2, col_h=3.8, bays_x=3, plaque_text="养心门", plaque_col=col, detail="low")
    # Front hall (养心殿前殿 - hollow interior!)
    z_yx = add_marble_terrace(bag, yx, yy, 0.0, 38.0, 19.0, tiers=1, tier_h=1.2, stairs_south=True, detail="medium")
    add_palace_hall(
        bag, yx, yy, z_yx, 32.0, 14.0, col_h=5.2, bays_x=7,
        double_eave=False, plaque_text="养心殿", plaque_col=col,
        detail="high", hollow_interior=True
    )
    # Central connecting gallery (穿堂) & Rear living hall (后殿)
    add_palace_hall(bag, yx, yy + 10.5, z_yx, 10.0, 8.0, col_h=4.6, bays_x=3, detail="low")
    add_palace_hall(bag, yx, yy + 20.5, z_yx, 30.0, 11.5, col_h=4.8, bays_x=5, detail="medium")

    # --- EASTERN SIX PALACES (东六宫: 景仁、承乾、钟粹、延禧、永和、景阳) ---
    for ex in (100.0, 166.0):
        for ey in (192.0, 258.0, 324.0):
            add_courtyard_compound(bag, ex, ey, 54.0, 56.0, roof_key="yellow_tile")

    # --- WESTERN SIX PALACES (西六宫: 永寿、翊坤、储秀、太极、长春、咸福) ---
    for wx in (-100.0, -166.0):
        for wy in (270.0, 326.0, 382.0):
            add_courtyard_compound(bag, wx, wy, 54.0, 48.0, roof_key="yellow_tile")

    # --- SURROUNDING MAJOR PALACE COMPOUNDS (filling the 753m x 961m city authentically) ---
    # 1. Wenhua Hall (文华殿 - Southeast, green glazed roofs!)
    add_courtyard_compound(bag, 255.0, -210.0, 96.0, 115.0, roof_key="green_tile")
    # 2. Wuying Hall (武英殿 - Southwest)
    add_courtyard_compound(bag, -255.0, -210.0, 96.0, 115.0, roof_key="yellow_tile")
    # 3. Cining Palace (慈宁宫 - West)
    add_courtyard_compound(bag, -268.0, 105.0, 92.0, 130.0, roof_key="yellow_tile")
    add_courtyard_compound(bag, -268.0, 265.0, 92.0, 120.0, roof_key="yellow_tile")
    # 4. Ningshou Palace Complex (宁寿宫区 / 乾隆花园 - Northeast)
    add_courtyard_compound(bag, 275.0, 200.0, 104.0, 128.0, roof_key="yellow_tile")
    add_courtyard_compound(bag, 275.0, 345.0, 104.0, 122.0, roof_key="yellow_tile")
    # 3-story Changyin Ge Opera Pavilion (畅音阁) in Ningshou area
    add_palace_hall(bag, 315.0, 290.0, 0.8, 16.0, 16.0, col_h=9.0, bays_x=3, double_eave=True, detail="low")
    # 5. Nan Sansuo (南三所 - East, green glazed roofs!)
    add_courtyard_compound(bag, 275.0, 42.0, 98.0, 108.0, roof_key="green_tile")
    # 6. Auxiliary service halls & palace alleys (内阁大堂、箭亭、东西长街宫墙)
    add_courtyard_compound(bag, 255.0, -75.0, 86.0, 85.0, roof_key="yellow_tile")
    add_courtyard_compound(bag, -255.0, -55.0, 86.0, 95.0, roof_key="yellow_tile")
    # Long red palace street walls (东西长街)
    for sx in (-1.0, 1.0):
        add_box(bm_wall, sx * 206, 160, 2.8, 1.2, 520, 5.6)
        add_box(bm_yt, sx * 206, 160, 5.85, 1.8, 520, 0.55)

    bag.flush()

# ===========================================================================
# ZONE 4: Imperial Garden (御花园: 钦安殿、万春亭、千秋亭、堆秀山御景亭、古柏、水池与铺装)
# ===========================================================================
def build_imperial_garden(col, mats):
    bag = BMeshBag("ImperialGarden", col, mats)
    bm_wall = bag.get("red_wall")
    bm_yt = bag.get("yellow_tile")
    bm_yr = bag.get("yellow_ridge")
    bm_gt = bag.get("green_tile")
    bm_m = bag.get("marble")
    bm_rw = bag.get("royal_walkway")
    bm_w = bag.get("water")
    bm_rk = bag.get("rockery")
    bm_g = bag.get("gold")
    bm_ch = bag.get("caihua")
    bm_rd = bag.get("red_wood")

    # Garden enclosure walls (X in [-64, +64], Y in [335, 452])
    add_box(bm_wall, -64, 393, 2.5, 1.1, 118, 5.0)
    add_box(bm_wall,  64, 393, 2.5, 1.1, 118, 5.0)
    add_box(bm_yt, -64, 393, 5.25, 1.7, 118, 0.5)
    add_box(bm_yt,  64, 393, 5.25, 1.7, 118, 0.5)

    # Decorative garden paving paths (花石子路)
    add_box(bm_rw, 0, 394, 0.08, 6.0, 116.0, 0.16)
    add_box(bm_rw, 0, 382, 0.08, 112.0, 4.2, 0.16)
    add_box(bm_rw, 0, 426, 0.08, 112.0, 3.8, 0.16)

    # --- QIN'AN HALL (钦安殿 - central Taoist sanctuary of the Imperial Garden) ---
    # Inner red enclosure wall + Tianyi Gate (天一门)
    add_box(bm_wall, -22, 395, 2.1, 0.9, 52, 4.2)
    add_box(bm_wall,  22, 395, 2.1, 0.9, 52, 4.2)
    add_box(bm_wall, 0, 421, 2.1, 45, 0.9, 4.2)
    add_box(bm_yt, -22, 395, 4.4, 1.4, 52, 0.45)
    add_box(bm_yt,  22, 395, 4.4, 1.4, 52, 0.45)
    add_box(bm_yt, 0, 421, 4.4, 45, 1.4, 0.45)
    add_palace_hall(bag, 0, 368, 0.3, 10.5, 6.2, col_h=3.6, bays_x=3, detail="medium")
    z_qa = add_marble_terrace(bag, 0, 396, 0.0, 26.0, 20.0, tiers=1, tier_h=1.4, stairs_south=True, detail="medium")
    add_palace_hall(bag, 0, 396, z_qa, 20.0, 13.5, col_h=5.2, bays_x=5, double_eave=True, plaque_text="钦安殿", plaque_col=col, detail="medium")

    # --- WANCHUN PAVILION (万春亭, East) & QIANQIU PAVILION (千秋亭, West) ---
    # Iconic 上圆下方 (square base, circular upper conical roof) double-eave pavilions!
    for sx in (-1.0, 1.0):
        px, py = sx * 40.0, 382.0
        add_box(bm_m, px, py, 0.5, 12.0, 12.0, 1.0)
        # Square lower colonnade + lower eave
        for cx_o in (-4.4, 0.0, 4.4):
            for cy_o in (-4.4, 4.4):
                add_cylinder(bm_rd, px + cx_o, py + cy_o, 3.4, 0.28, 0.26, 4.8, 10)
        add_cylinder(bm_rd, px - 4.4, py, 3.4, 0.28, 0.26, 4.8, 10)
        add_cylinder(bm_rd, px + 4.4, py, 3.4, 0.28, 0.26, 4.8, 10)
        add_box(bm_wall, px, py, 3.1, 7.6, 7.6, 4.2)
        add_box(bm_ch, px, py, 5.9, 9.6, 9.6, 0.9)
        add_curved_roof(bm_yt, bm_yr, px, py, 6.4, 13.5, 13.5, 0.0, 2.6, nx=10, ny=5, corner_upturn=0.7)
        # Circular upper drum + conical golden roof + finial
        add_cylinder(bm_wall, px, py, 8.8, 4.0, 4.0, 1.8, 16)
        add_cylinder(bm_ch, px, py, 9.9, 4.3, 4.3, 0.7, 16)
        add_round_conical_roof(bm_yt, bm_g, px, py, 10.3, 6.2, 4.8, segs=20, finial=True)

    # --- FUBI & CHENGRUI WATERSIDE PAVILIONS (浮碧亭 / 澄瑞亭) with stone ponds ---
    for sx in (-1.0, 1.0):
        fx, fy = sx * 36.0, 422.0
        add_box(bm_m, fx, fy, 0.15, 15.0, 13.0, 0.5)
        add_box(bm_w, fx, fy, 0.25, 13.4, 11.4, 0.35)
        add_palace_hall(bag, fx, fy, 0.5, 7.2, 7.2, col_h=3.6, bays_x=3, pyramidal=True, roof_key="green_tile", detail="low")

    # --- DUIXIU ROCKERY HILL & YUJING PAVILION (堆秀山与御景亭 - Northeast corner of garden) ---
    rx, ry = 48.0, 438.0
    rng = random.Random(1780)
    # Sculpted layered Taihu limestone rockery mass (~10m high)
    rock_layers = [
        (0, 0, 2.2, 16.0, 13.0, 4.4),
        (-2.5, 1.2, 4.8, 11.5, 9.5, 4.2),
        (2.8, -1.0, 4.5, 10.5, 8.5, 3.8),
        (0.0, 0.5, 7.2, 8.5, 7.5, 3.8),
    ]
    for dx, dy, dz, sx_r, sy_r, sz_r in rock_layers:
        res = bmesh.ops.create_icosphere(bm_rk, subdivisions=2, radius=1.0)
        for v in res["verts"]:
            n = 1.0 + rng.uniform(-0.18, 0.18)
            v.co = Vector((rx + dx + v.co.x * sx_r * 0.52 * n, ry + dy + v.co.y * sy_r * 0.52 * n, dz + v.co.z * sz_r * 0.52 * n))
    # Stone stair ramp up rockery
    add_box(bm_m, rx - 4.0, ry - 5.5, 2.6, 2.2, 7.5, 5.0)
    # Yujing Pavilion (御景亭) perched on top of Duixiu Hill!
    add_box(bm_m, rx, ry + 0.5, 9.2, 6.8, 6.8, 0.6)
    add_palace_hall(bag, rx, ry + 0.5, 9.5, 5.6, 5.6, col_h=3.2, bays_x=3, pyramidal=True, roof_key="yellow_tile", detail="low")

    # --- ANCIENT CYPRESS TREES (御花园古柏 + 慈宁花园古柏) ---
    garden_trees = [
        (-52, 348, 12.5), (-38, 352, 11.0), (-26, 356, 13.0), (26, 354, 12.0), (40, 350, 11.5), (54, 356, 13.2),
        (-54, 374, 11.8), (-24, 374, 10.5), (24, 372, 11.2), (55, 376, 12.6),
        (-55, 398, 13.5), (-30, 400, 12.2), (30, 402, 11.5), (54, 404, 12.8),
        (-54, 424, 12.0), (-20, 434, 11.4), (-8, 440, 13.0), (10, 440, 12.4), (22, 436, 11.0),
        (-48, 444, 12.6), (-32, 445, 11.5), (32, 445, 10.8),
        # Cining Garden & Ningshou Garden cypresses
        (-255, 22, 11.5), (-278, 18, 12.5), (-242, 12, 10.5), (-285, 32, 12.0),
        (240, 420, 12.0), (262, 430, 11.0), (288, 425, 12.5), (312, 418, 11.5),
    ]
    for idx, (tx, ty, th) in enumerate(garden_trees):
        add_cypress_tree(bag, tx, ty, 0.0, height=th, seed=300 + idx)

    bag.flush()

# ===========================================================================
# ZONE 5: Three Schematic Interiors (太和殿内景、乾清宫内景、养心殿内景)
# ===========================================================================
def build_interiors(col, mats):
    bag = BMeshBag("Interiors", col, mats)
    bm_g = bag.get("throne_gold")
    bm_rw = bag.get("red_wood")
    bm_dw = bag.get("dark_wood")
    bm_ch = bag.get("caihua")
    bm_silk = bag.get("silk_yellow")
    bm_br = bag.get("bronze")
    bm_pb = bag.get("plaque_blue")
    bm_p = bag.get("window_paper")

    def add_light(name, loc, energy, color=(1.0, 0.85, 0.62), radius=2.5):
        ld = bpy.data.lights.new(name=name, type="POINT")
        ld.energy = energy
        ld.color = color
        ld.shadow_soft_size = radius
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = loc
        link_obj(lo, col)

    def add_throne_and_screen(cx, cy, z_dais, scale=1.0, n_panels=7):
        # Carved Dragon Throne (雕龙金漆宝座)
        add_box(bm_g, cx, cy, z_dais + 0.55 * scale, 1.85 * scale, 1.25 * scale, 0.65 * scale)
        add_box(bm_silk, cx, cy, z_dais + 0.92 * scale, 1.55 * scale, 1.05 * scale, 0.16 * scale)
        # Backrest & armrests
        add_box(bm_g, cx, cy + 0.52 * scale, z_dais + 1.55 * scale, 1.85 * scale, 0.22 * scale, 1.35 * scale)
        add_box(bm_g, cx, cy + 0.52 * scale, z_dais + 2.35 * scale, 1.35 * scale, 0.26 * scale, 0.40 * scale)
        for sx in (-1.0, 1.0):
            add_box(bm_g, cx + sx * 0.84 * scale, cy, z_dais + 1.15 * scale, 0.20 * scale, 1.20 * scale, 0.55 * scale)
        # Footstool
        add_box(bm_g, cx, cy - 0.95 * scale, z_dais + 0.16 * scale, 1.25 * scale, 0.55 * scale, 0.32 * scale)
        # Multi-panel Gilded Folding Screen (雕龙屏风) behind throne
        pw = 0.72 * scale
        for pi in range(n_panels):
            off = pi - (n_panels - 1) * 0.5
            ph = (3.6 - abs(off) * 0.28) * scale
            px = cx + off * (pw * 1.04)
            py = cy + 1.55 * scale - abs(off) * 0.16 * scale
            add_box(bm_g, px, py, z_dais + ph * 0.5, pw, 0.14 * scale, ph)
            add_box(bm_dw, px, py - 0.06 * scale, z_dais + ph * 0.5, pw * 0.78, 0.06 * scale, ph * 0.84)

    # -----------------------------------------------------------------------
    # 1. TAIHEDIAN INTERIOR (太和殿内景 - at X=0, Y=-75, floor Z=8.60)
    # -----------------------------------------------------------------------
    ty, tzf = -75.0, 8.65
    # 6 Monumental Gilded Dragon Columns (盘龙金柱) flanking the central throne bay
    for gx in (-5.2, 5.2):
        for gy in (ty - 5.2, ty + 0.8, ty + 6.8):
            add_cylinder(bm_g, gx, gy, tzf + 4.05, 0.56, 0.52, 8.1, 14)
            # Sculpted spiral golden dragon relief rings
            for rz in (1.8, 3.2, 4.6, 6.0):
                add_cylinder(bm_g, gx, gy, tzf + rz, 0.64, 0.64, 0.24, 12)
    # Secondary vermilion interior columns
    for rx in (-15.0, -10.0, 10.0, 15.0):
        for ry in (ty - 5.2, ty + 4.5):
            add_cylinder(bm_rw, rx, ry, tzf + 4.05, 0.46, 0.42, 8.1, 12)

    # 7-step Gilded Sumeru Throne Dais (须弥座宝座高台)
    dais_h = 1.85
    add_box(bm_g, 0, ty + 1.8, tzf + dais_h * 0.5, 9.2, 6.4, dais_h)
    add_box(bm_dw, 0, ty + 1.8, tzf + dais_h + 0.04, 8.6, 5.8, 0.08)
    # Triple gilded stairs up to dais
    for sx_st in (-2.8, 0.0, 2.8):
        for s in range(7):
            frac = (s + 1) / 7.0
            add_box(bm_g, sx_st, ty - 1.4 - (1.0 - frac) * 2.2, tzf + dais_h * frac * 0.5, 1.5, 0.36, dais_h * frac)
    # Dragon Throne & 7-panel screen
    add_throne_and_screen(0.0, ty + 1.4, tzf + dais_h, scale=1.18, n_panels=7)
    # Flanking incense burners & golden cranes on dais
    for sx in (-1.0, 1.0):
        add_cylinder(bm_br, sx * 3.4, ty + 0.2, tzf + dais_h + 0.75, 0.28, 0.34, 1.5, 10)
        add_cylinder(bm_g, sx * 2.4, ty - 0.5, tzf + dais_h + 0.95, 0.16, 0.22, 1.9, 10)

    # Octagonal Coffered Caisson Ceiling (蟠龙藻井) suspended above throne!
    z_ceil = tzf + 8.05
    add_box(bm_ch, 0, ty, z_ceil, 54.0, 26.0, 0.35)
    # Octagonal coffered caisson rim + stepped gilded tiers + Xuanyuan Mirror (轩辕镜)
    add_cylinder(bm_dw, 0, ty + 1.2, z_ceil - 0.18, 4.9, 4.7, 0.35, 8)
    for ti, (rad, dz) in enumerate([(4.4, -0.35), (3.3, -0.10), (2.2, 0.15), (1.2, 0.35)]):
        add_cylinder(bm_g if ti % 2 == 0 else bm_dw, 0, ty + 1.2, z_ceil + dz, rad, rad * 0.86, 0.36, 8)
    add_cylinder(bm_g, 0, ty + 1.2, z_ceil - 0.35, 0.42, 0.42, 0.65, 12)
    # Painted crossbeams
    for by_off in (-5.2, 0.8, 6.8):
        add_box(bm_ch, 0, ty + by_off, z_ceil - 0.55, 52.0, 0.85, 0.95)

    # Warm interior lighting for Taihedian
    add_light("Light_Taihedian_Throne", (0, ty - 3.5, tzf + 5.2), 4500.0, (1.0, 0.80, 0.48), 2.5)
    add_light("Light_Taihedian_Caisson", (0, ty + 1.2, tzf + 6.8), 2400.0, (1.0, 0.76, 0.42), 2.0)
    add_light("Light_Taihedian_FillL", (-9.0, ty - 4.0, tzf + 4.5), 1800.0, (1.0, 0.84, 0.60), 3.0)
    add_light("Light_Taihedian_FillR", ( 9.0, ty - 4.0, tzf + 4.5), 1800.0, (1.0, 0.84, 0.60), 3.0)

    # -----------------------------------------------------------------------
    # 2. QIANQING PALACE INTERIOR (乾清宫内景 - at X=0, Y=+205, floor Z=3.20)
    # -----------------------------------------------------------------------
    qy, qzf = 205.0, 3.22
    for gx in (-4.4, 4.4):
        for gy in (qy - 4.2, qy + 4.2):
            add_cylinder(bm_g, gx, gy, qzf + 3.55, 0.46, 0.42, 7.1, 12)
    for rx in (-10.5, 10.5):
        for ry in (qy - 4.2, qy + 4.2):
            add_cylinder(bm_rw, rx, ry, qzf + 3.55, 0.40, 0.36, 7.1, 12)
    # 3-step throne dais + throne + 5-panel screen
    qd_h = 1.25
    add_box(bm_g, 0, qy + 1.5, qzf + qd_h * 0.5, 7.6, 5.2, qd_h)
    add_box(bm_dw, 0, qy + 1.5, qzf + qd_h + 0.04, 7.1, 4.7, 0.08)
    for s in range(4):
        frac = (s + 1) / 4.0
        add_box(bm_g, 0, qy - 1.1 - (1.0 - frac) * 1.6, qzf + qd_h * frac * 0.5, 2.2, 0.42, qd_h * frac)
    add_throne_and_screen(0.0, qy + 1.2, qzf + qd_h, scale=1.0, n_panels=5)
    # Ceiling & beams
    qz_c = qzf + 7.05
    add_box(bm_ch, 0, qy, qz_c, 45.0, 20.0, 0.30)
    add_box(bm_ch, 0, qy + 1.0, qz_c - 0.45, 44.0, 0.72, 0.80)
    # Famous "正大光明" Imperial Plaque hanging above the throne!
    add_box(bm_g, 0, qy + 0.85, qz_c - 1.15, 3.6, 0.20, 1.35)
    add_box(bm_pb, 0, qy + 0.75, qz_c - 1.15, 3.2, 0.08, 1.02)
    add_plaque_text(
        "Plaque_ZhengDaGuangMing", "正大光明",
        (0.0, qy + 0.68, qz_c - 1.16), (math.radians(90.0), 0.0, 0.0),
        size=0.66, col=col, mat_gold=mats["gold"]
    )
    add_light("Light_Qianqing_Main", (0, qy - 3.5, qzf + 4.4), 3800.0, (1.0, 0.82, 0.52), 2.4)
    add_light("Light_Qianqing_Plaque", (0, qy - 1.5, qzf + 5.6), 1600.0, (1.0, 0.80, 0.50), 1.8)

    # -----------------------------------------------------------------------
    # 3. YANGXIN HALL INTERIOR (养心殿内景 - at X=-98, Y=+205, floor Z=1.66)
    # -----------------------------------------------------------------------
    yx, yy, yzf = -98.0, 205.0, 1.66
    # Dark nanmu columns & beams
    for dx in (-3.6, 3.6):
        for dy in (-2.5, 2.5):
            add_cylinder(bm_dw, yx + dx, yy + dy, yzf + 2.55, 0.30, 0.28, 5.1, 10)
    # Low throne dais + throne + imperial desk (御案)
    yd_h = 0.65
    add_box(bm_dw, yx, yy + 1.2, yzf + yd_h * 0.5, 5.8, 3.8, yd_h)
    add_throne_and_screen(yx, yy + 1.3, yzf + yd_h, scale=0.82, n_panels=5)
    # Imperial study desk (御案) draped in yellow silk in front of throne
    add_box(bm_dw, yx, yy - 0.15, yzf + yd_h + 0.42, 2.1, 0.72, 0.84)
    add_box(bm_silk, yx, yy - 0.15, yzf + yd_h + 0.85, 1.9, 0.66, 0.08)
    # East & West Warm Chamber carved wooden partitions (东暖阁/西暖阁隔断)
    for sx in (-1.0, 1.0):
        px = yx + sx * 5.6
        add_box(bm_dw, px, yy + 0.4, yzf + 2.5, 0.24, 9.2, 5.0)
        add_box(bm_p, px - sx * 0.14, yy + 0.4, yzf + 3.0, 0.08, 7.6, 2.6)
    # Yellow silk curtain inside East Warm Chamber (东暖阁黄帘)
    add_box(bm_silk, yx + 6.4, yy + 1.5, yzf + 2.0, 2.2, 0.12, 3.4)
    # Ceiling & "中正仁和" plaque above throne
    yz_c = yzf + 5.10
    add_box(bm_ch, yx, yy, yz_c, 28.0, 11.5, 0.25)
    add_box(bm_g, yx, yy + 0.85, yz_c - 0.85, 2.8, 0.16, 1.05)
    add_box(bm_pb, yx, yy + 0.77, yz_c - 0.85, 2.5, 0.08, 0.80)
    add_plaque_text(
        "Plaque_ZhongZhengRenHe", "中正仁和",
        (yx, yy + 0.70, yz_c - 0.86), (math.radians(90.0), 0.0, 0.0),
        size=0.52, col=col, mat_gold=mats["gold"]
    )
    add_light("Light_Yangxin_Main", (yx, yy - 2.6, yzf + 3.3), 2400.0, (1.0, 0.80, 0.50), 2.0)
    add_light("Light_Yangxin_Side", (yx + 3.0, yy - 1.5, yzf + 3.0), 900.0, (1.0, 0.78, 0.48), 1.8)

    bag.flush()

# ===========================================================================
# Lighting, World, EEVEE Setup & Camera Presets
# ===========================================================================
def setup_world_lighting_and_eevee():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_raytracing = False
    scene.eevee.use_shadows = True
    scene.eevee.shadow_resolution_scale = 1.0

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.65

    # Nishita Physical Morning Sky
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
    sky.sun_elevation = math.radians(22.0)
    sky.sun_rotation = math.radians(-132.0)
    sky.altitude = 50.0
    sky.air_density = 1.15
    sky.dust_density = 1.25
    sky.ozone_density = 1.1
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    col_lights = get_or_create_collection("Lighting")

    # Sun shining from South-East onto South facades (matching Taihedian preview)
    sun_d = bpy.data.lights.new("MorningSun", type="SUN")
    sun_d.energy = 11.5
    sun_d.color = (1.0, 0.89, 0.73)
    sun_d.angle = math.radians(1.0)
    sun_o = bpy.data.objects.new("MorningSun", sun_d)
    sun_o.rotation_euler = (math.radians(62.0), 0.0, math.radians(-38.0))
    link_obj(sun_o, col_lights)

    # Warm courtyard bounce fill
    b_d = bpy.data.lights.new("CourtyardBounce", type="SUN")
    b_d.energy = 1.9
    b_d.color = (1.0, 0.88, 0.74)
    b_d.use_shadow = False
    b_o = bpy.data.objects.new("CourtyardBounce", b_d)
    b_o.rotation_euler = (math.radians(125.0), 0.0, math.radians(35.0))
    link_obj(b_o, col_lights)

    # Cool NW sky fill
    s_d = bpy.data.lights.new("SkyFill", type="SUN")
    s_d.energy = 1.2
    s_d.color = (0.76, 0.86, 1.0)
    s_d.use_shadow = False
    s_o = bpy.data.objects.new("SkyFill", s_d)
    s_o.rotation_euler = (math.radians(55.0), 0.0, math.radians(140.0))
    link_obj(s_o, col_lights)

def setup_cameras():
    col = get_or_create_collection("Cameras")
    presets = [
        ("Cam_01_Aerial_Overview",    (-490, -760, 440), (0, -10, 8),       28.0),
        ("Cam_02_Central_Axis",       (0, -565, 98),     (0, 60, 12),       26.0),
        ("Cam_03_Taihedian_Detail",   (-22, -138, 12.5), (0, -75, 16.0),    28.0),
        ("Cam_04_Meridian_Bridges",   (-46, -438, 17.5), (4, -352, 11.5),   26.0),
        ("Cam_05_Inner_Court",        (-145, 96, 86),    (10, 250, 10),     28.0),
        ("Cam_06_Imperial_Garden",    (-62, 326, 36),    (12, 404, 7),      26.0),
        ("Cam_07_CornerTower_Moat",   (-478, -578, 25),  (-376, -476, 15),  32.0),
        ("Cam_08_Interior_Taihedian", (0, -87.0, 11.2),  (0, -73.0, 12.6),  22.0),
        ("Cam_09_Interior_Qianqing",  (0, 194.2, 5.2),   (0, 206.0, 6.5),   24.0),
        ("Cam_10_Interior_Yangxin",   (-98, 198.2, 3.3), (-98, 206.5, 4.1), 24.0),
    ]
    cams = []
    for name, loc, tgt, lens in presets:
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_width = 36.0
        cd.clip_start = 0.2
        cd.clip_end = 3500.0
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        direction = Vector(tgt) - Vector(loc)
        co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        link_obj(co, col)
        cams.append(co)
    bpy.context.scene.camera = cams[0]
    return cams

def main():
    clear_scene()
    mats = build_materials()

    col_outer = get_or_create_collection("01_OuterDefenses_Moat_Walls")
    col_court = get_or_create_collection("02_OuterCourt_ThreeGreatHalls")
    col_inner = get_or_create_collection("03_InnerCourt_Palaces")
    col_garden = get_or_create_collection("04_ImperialGarden")
    col_interiors = get_or_create_collection("05_Interiors")

    print("Building Outer Defenses (Moat, Walls, 4 Gates, 4 Corner Towers)...")
    build_outer_defenses(col_outer, mats)
    print("Building Outer Court (Inner Golden Water, 5 Bridges, Taihe Gate, Three Great Halls)...")
    build_outer_court(col_court, mats)
    print("Building Inner Court (Qianqing Gate, Rear Three Palaces, Yangxin Hall, Six Palaces)...")
    build_inner_court(col_inner, mats)
    print("Building Imperial Garden (Qin'an Hall, Pavilions, Duixiu Rockery, Cypresses)...")
    build_imperial_garden(col_garden, mats)
    print("Building Three Interiors (Taihedian, Qianqing Palace, Yangxin Hall)...")
    build_interiors(col_interiors, mats)

    setup_world_lighting_and_eevee()
    setup_cameras()

    blend_path = "/workspace/Qing_Imperial_Palace/scene/forbidden_city_full.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    total_verts = sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH")
    total_faces = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"SAVED_BLEND: {blend_path}")
    print(f"OBJECTS: {len(bpy.data.objects)}, VERTS: {total_verts}, FACES: {total_faces}")

if __name__ == "__main__":
    main()
