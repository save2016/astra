# Shared schematic garden kit, same procedural style as the Forbidden City model.
import sys, math, random
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/scripts")
import bpy, bmesh
from mathutils import Vector, Matrix
import build_forbidden_city as fc

add_box = fc.add_box
add_cylinder = fc.add_cylinder
add_curved_roof = fc.add_curved_roof
add_round_conical_roof = fc.add_round_conical_roof
add_palace_hall = fc.add_palace_hall
add_marble_terrace = fc.add_marble_terrace
add_cypress_tree = fc.add_cypress_tree
add_plaque_text = fc.add_plaque_text
BMeshBag = fc.BMeshBag

def _simple_mat(name, color, rough=0.8, metal=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

def garden_materials():
    mats = fc.build_materials()
    mats["grass"] = _simple_mat("GardenGrass", (0.20, 0.27, 0.13), 0.92)
    mats["lawn"] = _simple_mat("GardenLawn", (0.26, 0.33, 0.16), 0.9)
    mats["hill"] = _simple_mat("GardenHill", (0.24, 0.28, 0.15), 0.9)
    mats["earth"] = _simple_mat("GardenEarth", (0.36, 0.32, 0.24), 0.9)
    mats["willow"] = _simple_mat("WillowFoliage", (0.16, 0.27, 0.09), 0.85)
    mats["blossom"] = _simple_mat("BlossomFoliage", (0.62, 0.36, 0.40), 0.8)
    mats["lotus"] = _simple_mat("LotusLeaf", (0.12, 0.30, 0.14), 0.7)
    mats["pink_wall"] = _simple_mat("WesternPinkWall", (0.66, 0.45, 0.40), 0.6)
    mats["grey_stone"] = _simple_mat("WesternGreyStone", (0.55, 0.54, 0.50), 0.7)
    mats["white_stupa"] = _simple_mat("WhiteStupa", (0.86, 0.85, 0.80), 0.55)
    mats["glazed_blue"] = _simple_mat("BlueGlazed", (0.06, 0.14, 0.38), 0.25)
    mats["glazed_multi"] = _simple_mat("ColoredGlaze", (0.20, 0.36, 0.30), 0.3)
    mats["path"] = _simple_mat("GardenPath", (0.50, 0.47, 0.41), 0.8)
    return mats

def new_bag(prefix, colname, mats):
    col = fc.get_or_create_collection(colname)
    return BMeshBag(prefix, col, mats, smooth_keys=("red_wood", "bronze", "gold", "throne_gold", "bark", "cypress", "willow", "blossom", "white_stupa"))

# ---------------- terrain ----------------
def add_ellipse(bm, cx, cy, cz, rx, ry, h, segs=40, rot_z=0.0):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=1.0, radius2=1.0, depth=h)
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((rx, ry, 1.0, 1.0))
    fc._xform(bm, res["verts"], mat)

def add_ellipsoid(bm, cx, cy, cz, rx, ry, rz, seed=0, rough=0.0, sub=3):
    rng = random.Random(seed)
    res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in res["verts"]:
        n = 1.0 + (rng.uniform(-rough, rough) if rough > 0 else 0.0)
        v.co = Vector((cx + v.co.x * rx * n, cy + v.co.y * ry * n, cz + v.co.z * rz * n))

def lake(bag, cx, cy, rx, ry, rot_z=0.0, segs=44):
    """Water surface slightly above the lawn, with a low stone bank ring."""
    add_ellipse(bag.get("dark_stone"), cx, cy, 0.10, rx + 3.0, ry + 3.0, 0.22, segs, rot_z)
    add_ellipse(bag.get("water"), cx, cy, 0.16, rx, ry, 0.16, segs, rot_z)

def pond_rect(bag, cx, cy, w, d):
    add_box(bag.get("dark_stone"), cx, cy, 0.10, w + 3.0, d + 3.0, 0.22)
    add_box(bag.get("water"), cx, cy, 0.16, w, d, 0.16)

def island(bag, cx, cy, rx, ry, h=0.7, rot_z=0.0, key="lawn"):
    add_ellipse(bag.get("dark_stone"), cx, cy, h * 0.5, rx + 1.2, ry + 1.2, h, 32, rot_z)
    add_ellipse(bag.get(key), cx, cy, h + 0.04, rx, ry, 0.12, 32, rot_z)
    return h + 0.1

def hill(bag, cx, cy, rx, ry, h, seed=1, rough=0.06, key="hill", base=-6.0):
    add_ellipsoid(bag.get(key), cx, cy, base, rx, ry, h - base, seed, rough, 3)

def hill_height(cx, cy, rx, ry, h, x, y, base=-6.0):
    rz = h - base
    q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
    if q >= 1.0:
        return 0.0
    return base + rz * math.sqrt(1.0 - q)

def wall_rect(bag, x0, y0, x1, y1, h=4.2, t=1.6, gaps=()):
    """Vermilion garden wall with yellow coping. gaps: list of (side, center, width)."""
    bm_w = bag.get("red_wall"); bm_t = bag.get("yellow_tile")
    def seg(side, a0, a1):
        if a1 - a0 < 0.5:
            return
        c = (a0 + a1) * 0.5; L = a1 - a0
        if side == "S": cx, cy, sx, sy = c, y0, L, t
        elif side == "N": cx, cy, sx, sy = c, y1, L, t
        elif side == "W": cx, cy, sx, sy = x0, c, t, L
        else: cx, cy, sx, sy = x1, c, t, L
        add_box(bm_w, cx, cy, h * 0.5, sx, sy, h)
        add_box(bm_t, cx, cy, h + 0.22, sx + (0.5 if sx > sy else 0.6), sy + (0.6 if sx > sy else 0.5), 0.45)
    for side, a, b in (("S", x0, x1), ("N", x0, x1), ("W", y0, y1), ("E", y0, y1)):
        cuts = sorted([(c - w * 0.5, c + w * 0.5) for s, c, w in gaps if s == side])
        cur = a
        for g0, g1 in cuts:
            seg(side, cur, g0); cur = max(cur, g1)
        seg(side, cur, b)

def garden_gate(bag, cx, cy, w=22.0, rot_z=0.0, plaque=None, col=None):
    add_palace_hall(bag, cx, cy, 0.0, w, 8.0, col_h=4.6, bays_x=5 if w > 18 else 3, rot_z=rot_z,
                    roof_key="yellow_tile", plaque_text=plaque, plaque_col=col, detail="low")

def path(bag, x0, y0, x1, y1, w=4.0, z=0.07):
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    add_box(bag.get("path"), (x0 + x1) * 0.5, (y0 + y1) * 0.5, z, L, w, 0.12, rot_z=ang)

def bridge(bag, x0, y0, x1, y1, w=6.0, arch=1.2, z0=0.3):
    """Gently arched stone bridge with marble rails."""
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    n = max(6, int(L / 4))
    bm_m = bag.get("marble"); bm_d = bag.get("dark_stone")
    for i in range(n):
        t = (i + 0.5) / n
        px = x0 + (x1 - x0) * t; py = y0 + (y1 - y0) * t
        z = z0 + arch * math.sin(math.pi * t)
        add_box(bm_m, px, py, z, L / n + 0.1, w, 0.5, rot_z=ang)
        for s in (-1, 1):
            ox = -math.sin(ang) * s * (w * 0.5 - 0.2); oy = math.cos(ang) * s * (w * 0.5 - 0.2)
            add_box(bm_m, px + ox, py + oy, z + 0.75, L / n + 0.1, 0.25, 0.9, rot_z=ang)
        # pier down to water
        if 0.15 < t < 0.85 and i % 2 == 0:
            add_box(bm_d, px, py, (z - 0.3) * 0.5 - 0.2, 1.2, w * 0.9, max(0.3, z - 0.1), rot_z=ang)

def corridor(bag, pts, w=4.2, z0=0.0, roof_key="grey"):
    """Covered walkway (长廊 / 游廊) along a polyline: red columns + tiled roof."""
    bm_r = bag.get("red_wood"); bm_roof = bag.get("dark_stone") if roof_key == "grey" else bag.get(roof_key)
    bm_ch = bag.get("caihua")
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.atan2(y1 - y0, x1 - x0)
        n = max(1, int(L / 3.6))
        for i in range(n + 1):
            t = i / n
            px = x0 + (x1 - x0) * t; py = y0 + (y1 - y0) * t
            for s in (-1, 1):
                ox = -math.sin(ang) * s * w * 0.5; oy = math.cos(ang) * s * w * 0.5
                add_cylinder(bm_r, px + ox, py + oy, z0 + 1.7, 0.16, 0.15, 3.4, 6)
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        add_box(bm_ch, cx, cy, z0 + 3.55, L, w + 0.3, 0.35, rot_z=ang)
        # gable roof: two slabs sloping down to each side of the walkway
        for s in (-1, 1):
            ox = -math.sin(ang) * s * (w * 0.36); oy = math.cos(ang) * s * (w * 0.36)
            res = bmesh.ops.create_cube(bm_roof, size=1.0)
            m = (Matrix.Translation((cx + ox, cy + oy, z0 + 4.2)) @ Matrix.Rotation(ang, 4, 'Z')
                 @ Matrix.Rotation(s * math.radians(22.0), 4, 'X') @ Matrix.Diagonal((L + 0.6, w * 0.82, 0.22, 1.0)))
            fc._xform(bm_roof, res["verts"], m)
        add_box(bm_roof, cx, cy, z0 + 4.75, L + 0.6, 0.35, 0.3, rot_z=ang)

def pavilion(bag, cx, cy, z0, size=7.0, roof_key="yellow_tile", round_=False, double=False):
    if round_:
        bm_m = bag.get("marble"); bm_r = bag.get("red_wood")
        add_cylinder(bm_m, cx, cy, z0 + 0.3, size * 0.62, size * 0.6, 0.6, 16)
        for i in range(8):
            a = 2 * math.pi * i / 8
            add_cylinder(bm_r, cx + math.cos(a) * size * 0.42, cy + math.sin(a) * size * 0.42, z0 + 0.6 + 1.9, 0.18, 0.16, 3.8, 8)
        add_round_conical_roof(bag.get(roof_key), bag.get("gold"), cx, cy, z0 + 4.6, size * 0.78, size * 0.42, segs=18, finial=True)
    else:
        add_palace_hall(bag, cx, cy, z0, size, size, col_h=3.4, bays_x=3, pyramidal=True, double_eave=double,
                        roof_key=roof_key, detail="low")

def hall(bag, cx, cy, z0, w, d, roof_key="grey", bays=5, rot_z=0.0, double=False, plaque=None, col=None, col_h=4.4):
    add_palace_hall(bag, cx, cy, z0, w, d, col_h=col_h, bays_x=bays, rot_z=rot_z, roof_key=roof_key,
                    double_eave=double, plaque_text=plaque, plaque_col=col, detail="low")

def scenic_group(bag, cx, cy, z0, w=26.0, d=20.0, roof_key="grey", seed=0, trees=True):
    """Small garden courtyard group: main hall north, two side wings, low wall."""
    rng = random.Random(seed)
    bm_w = bag.get("red_wall")
    add_box(bm_w, cx, cy + d * 0.5, z0 + 1.6, w, 0.7, 3.2)
    add_box(bm_w, cx - w * 0.5, cy, z0 + 1.6, 0.7, d, 3.2)
    add_box(bm_w, cx + w * 0.5, cy, z0 + 1.6, 0.7, d, 3.2)
    add_box(bm_w, cx - w * 0.3, cy - d * 0.5, z0 + 1.6, w * 0.4, 0.7, 3.2)
    add_box(bm_w, cx + w * 0.3, cy - d * 0.5, z0 + 1.6, w * 0.4, 0.7, 3.2)
    hall(bag, cx, cy + d * 0.22, z0, w * 0.55, d * 0.32, roof_key=roof_key, bays=5)
    for s in (-1, 1):
        hall(bag, cx + s * w * 0.36, cy - d * 0.12, z0, d * 0.36, 5.0, roof_key=roof_key, bays=3, rot_z=math.radians(90))
    if trees:
        for k in range(3):
            tx = cx + rng.uniform(-w * 0.45, w * 0.45); ty = cy - d * 0.5 - rng.uniform(3, 8)
            add_cypress_tree(bag, tx, ty, z0, height=rng.uniform(8, 11), seed=seed * 7 + k)

def willow(bag, cx, cy, z0, h=8.0, seed=0):
    rng = random.Random(seed)
    add_cylinder(bag.get("bark"), cx, cy, z0 + h * 0.28, 0.32, 0.22, h * 0.56, 6)
    for k in range(4):
        a = rng.uniform(0, 2 * math.pi); off = rng.uniform(0.3, 1.4)
        res = bmesh.ops.create_icosphere(bag.get("willow"), subdivisions=1, radius=1.0)
        rr = h * rng.uniform(0.28, 0.38)
        fc._xform(bag.get("willow"), res["verts"], Matrix.Translation((cx + off * math.cos(a), cy + off * math.sin(a), z0 + h * rng.uniform(0.55, 0.72)))
                  @ Matrix.Diagonal((rr, rr, rr * 1.25, 1.0)))

def lotus_patch(bag, cx, cy, r, seed=0, n=14):
    rng = random.Random(seed)
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi); rr = r * math.sqrt(rng.random())
        add_cylinder(bag.get("lotus"), cx + rr * math.cos(a), cy + rr * math.sin(a), 0.27, rng.uniform(0.8, 1.4), rng.uniform(0.8, 1.4), 0.06, 7)

def rock(bag, cx, cy, z0, s=3.0, seed=0):
    add_ellipsoid(bag.get("rockery"), cx, cy, z0 + s * 0.5, s * 0.6, s * 0.5, s, seed, 0.2, 2)

def label(col, mats, text, x, y, z, size=18.0):
    o = add_plaque_text("Label_" + text, text, (x, y, z), (0.0, 0.0, 0.0), size * 1.6, col, mats["dark_wood"])
    o.data.extrude = 0.12
    return o

# western-style (西洋楼) schematic
def western_building(bag, cx, cy, w, d, h, stories=2, wings=True):
    bm_p = bag.get("pink_wall"); bm_s = bag.get("grey_stone"); bm_m = bag.get("marble"); bm_g = bag.get("grey_stone")
    add_box(bm_s, cx, cy, 0.6, w + 6, d + 6, 1.2)
    add_box(bm_p, cx, cy, 1.2 + h * 0.5, w, d, h)
    # pilasters / columns on south face
    n = max(4, int(w / 4))
    for i in range(n + 1):
        x = cx - w * 0.5 + i * (w / n)
        add_cylinder(bm_m, x, cy - d * 0.5 - 0.5, 1.2 + h * 0.45, 0.45, 0.4, h * 0.9, 8)
    add_box(bm_m, cx, cy - d * 0.5 - 0.5, 1.2 + h * 0.93, w + 1.5, 1.6, 0.8)
    # hipped grey roof
    add_curved_roof(bm_g, bm_g, cx, cy, 1.2 + h + 0.2, w + 2.0, d + 2.0, max(1.0, w - d), 3.2, nx=6, ny=3, corner_upturn=0.1)
    if wings:
        for s in (-1, 1):
            wx = cx + s * (w * 0.5 + 9)
            add_box(bm_p, wx, cy + 2, 1.2 + h * 0.3, 12, d * 0.5, h * 0.6)
            add_curved_roof(bm_g, bm_g, wx, cy + 2, 1.2 + h * 0.6 + 0.2, 14, d * 0.5 + 2, 6, 2.2, nx=5, ny=3, corner_upturn=0.1)
            # curved colonnade link
            for k in range(4):
                add_cylinder(bm_m, cx + s * (w * 0.5 + 1.5 + k * 2.0), cy - d * 0.25, 2.8, 0.35, 0.32, 3.2, 8)

def fountain(bag, cx, cy, r=6.0):
    add_ellipse(bag.get("marble"), cx, cy, 0.3, r + 1.2, r + 1.2, 0.6, 24)
    add_ellipse(bag.get("water"), cx, cy, 0.55, r, r, 0.2, 24)
    add_cylinder(bag.get("marble"), cx, cy, 1.4, 1.0, 0.6, 1.8, 10)
    add_cylinder(bag.get("bronze"), cx, cy, 2.8, 0.5, 0.2, 1.2, 8)

def setup_scene_look():
    fc.setup_world_lighting_and_eevee()

def add_camera(name, loc, tgt, lens):
    col = fc.get_or_create_collection("Cameras")
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.5
    cd.clip_end = 12000.0
    co = bpy.data.objects.new(name, cd)
    co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    fc.link_obj(co, col)
    return co

def big_ground(mats, size=9000):
    col = fc.get_or_create_collection("00_Ground")
    bag = BMeshBag("Ground", col, mats)
    add_box(bag.get("outer_ground"), 0, 0, -1.6, size, size, 2.0)
    bag.flush()
