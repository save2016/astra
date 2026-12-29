# 景山 + 皇城 + 北京城 around a copy of the Forbidden City model. Schematic, same kit as the gardens.
import sys, math, random, os, time
T0=time.time()
def tick(m):
    print("TICK", m, round(time.time()-T0,1), flush=True)
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/gardens")
from garden_kit import *
import garden_kit as gk

SRC = "/workspace/Qing_Imperial_Palace/scene/forbidden_city_full.blend"
OUT = "/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend"
GZ = -0.05  # outer ground top

bpy.ops.wm.open_mainfile(filepath=SRC)
# drop the palace inspection cameras in the copy only; new cameras are added below
for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
    bpy.data.objects.remove(o, do_unlink=True)

mats = garden_materials()
mats["grey_brick"] = gk._simple_mat("CityGreyBrick", (0.30, 0.30, 0.29), 0.85)
mats["grey_roof"] = gk._simple_mat("HutongGreyRoof", (0.25, 0.25, 0.25), 0.8)
mats["grey_wall"] = gk._simple_mat("HutongGreyWall", (0.42, 0.41, 0.39), 0.85)
mats["street"] = gk._simple_mat("StreetEarth", (0.45, 0.42, 0.36), 0.9)
mats["altar"] = gk._simple_mat("AltarEarth", (0.62, 0.56, 0.40), 0.85)
mats["soil_e"] = gk._simple_mat("SoilEast", (0.16, 0.30, 0.45), 0.8)
mats["soil_s"] = gk._simple_mat("SoilSouth", (0.55, 0.16, 0.12), 0.8)
mats["soil_w"] = gk._simple_mat("SoilWest", (0.80, 0.78, 0.70), 0.8)
mats["soil_n"] = gk._simple_mat("SoilNorth", (0.10, 0.10, 0.10), 0.8)
mats["soil_c"] = gk._simple_mat("SoilCenter", (0.70, 0.60, 0.20), 0.8)

def bag_for(prefix, colname):
    return new_bag(prefix, colname, mats)

# ---------------------------------------------------------------- extended ground
gbag = bag_for("SurroundGround", "00_SurroundGround")
og = gbag.get("outer_ground")
# existing ground covers |x|,|y| <= 2600 with top at -0.05; extend around it
add_box(og, 0, 4800, -1.05, 11000, 4400, 2.0)     # north strip y 2600..7000
add_box(og, 0, -5200, -1.05, 11000, 5200, 2.0)    # south strip y -2600..-7800
add_box(og, -4050, 0, -1.05, 2900, 5200, 2.0)     # west
add_box(og, 4050, 0, -1.05, 2900, 5200, 2.0)      # east
gbag.flush()

def wall_line(bag, key_w, key_t, x0, y0, x1, y1, h, t, gaps=(), z0=GZ, cap=0.5):
    """Straight wall from (x0,y0) to (x1,y1) axis aligned, with gaps [(center_along, width)]."""
    horiz = abs(x1 - x0) >= abs(y1 - y0)
    a0, a1 = (min(x0, x1), max(x0, x1)) if horiz else (min(y0, y1), max(y0, y1))
    cuts = sorted((c - w / 2, c + w / 2) for c, w in gaps)
    segs = []
    cur = a0
    for c0, c1 in cuts:
        if c0 > cur:
            segs.append((cur, c0))
        cur = max(cur, c1)
    if cur < a1:
        segs.append((cur, a1))
    for s0, s1 in segs:
        L = s1 - s0
        if L < 0.3:
            continue
        c = (s0 + s1) / 2
        if horiz:
            cx, cy, sx, sy = c, y0, L, t
        else:
            cx, cy, sx, sy = x0, c, t, L
        add_box(bag.get(key_w), cx, cy, z0 + h / 2, sx, sy, h)
        if key_t:
            add_box(bag.get(key_t), cx, cy, z0 + h + cap / 2, sx + 0.6, sy + 0.6, cap)


def gable_roof(bm, cx, cy, z0, w, d, h):
    """Cheap grey gable roof prism (ridge along X) for the many hutong houses."""
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - d / 2, cy + d / 2
    v = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                  (x0, cy, z0 + h), (x1, cy, z0 + h))]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (0, 3, 2, 1)):
        bm.faces.new([v[i] for i in f])

def grey_hall(bag, cx, cy, z0, w, d, h=4.0, rot_z=0.0):
    """Common grey-brick house with grey tiled roof."""
    add_box(bag.get("grey_wall"), cx, cy, z0 + h / 2, w, d, h, rot_z=rot_z)
    gable_roof(bag.get("grey_roof"), cx, cy, z0 + h, w + 1.6, d + 1.6, 1.8)

# ================================================================ 景山
js = bag_for("Jingshan", "06_Jingshan")
jcol = fc.get_or_create_collection("06_Jingshan")
# park enclosure: south of Shenwu moat outer edge ~554, park runs to ~1300
PX0, PX1, PY0, PY1 = -300, 300, 600, 1330
wall_rect(js, PX0, PY0, PX1, PY1, h=4.0, t=1.4, gaps=[("S", 0, 26), ("N", 0, 22)])
garden_gate(js, 0, PY0, 24, plaque="景山", col=jcol)
garden_gate(js, 0, PY1, 20, rot_z=math.radians(180), plaque=None)
path(js, 0, PY0, 0, 660, w=8, z=GZ + 0.08)
# five peaks on an east-west ridge, centre peak highest
peaks = [(-190, 27.0, 78, 70), (-95, 35.0, 82, 76), (0, 45.0, 92, 84), (95, 35.0, 82, 76), (190, 27.0, 78, 70)]
HY = 800
for i, (px, ph, rx, ry) in enumerate(peaks):
    hill(js, px, HY, rx, ry, ph, seed=11 + i, rough=0.05, key="hill", base=-10.0)
def peak_z(px, ph, rx, ry, x, y):
    return hill_height(px, HY, rx, ry, ph, x, y, base=-10.0)
# connecting ridge so the five peaks read as one hill
hill(js, 0, HY, 300, 70, 20.0, seed=3, rough=0.04, key="hill", base=-12.0)
pav_roofs = ["glazed_multi", "green_tile", "yellow_tile", "green_tile", "glazed_multi"]
pav_names = ["辑芳亭", "富览亭", "万春亭", "周赏亭", "观妙亭"]
for i, (px, ph, rx, ry) in enumerate(peaks):
    z = peak_z(px, ph, rx, ry, px, HY)
    # stone platform on the summit
    add_box(js.get("marble"), px, HY, z + 0.4, 16 if i == 2 else 12, 16 if i == 2 else 12, 1.0)
    if i == 2:
        pavilion(js, px, HY, z + 0.9, size=13.0, roof_key="yellow_tile", double=True)
        pavilion(js, px, HY, z + 0.9 + 6.2, size=9.0, roof_key="yellow_tile")
    else:
        pavilion(js, px, HY, z + 0.9, size=9.0, roof_key=pav_roofs[i], double=True)
# 绮望楼 at the south foot, on axis
hall(js, 0, 672, GZ, 34, 12, roof_key="yellow_tile", bays=7, col_h=5.0, plaque="绮望楼", col=jcol)
# trees on slopes
rng = random.Random(1780)
placed = 0; tries = 0
while placed < 150 and tries < 4000:
    tries += 1
    x = rng.uniform(PX0 + 15, PX1 - 15); y = rng.uniform(PY0 + 15, 1010)
    z = max([peak_z(px, ph, rx, ry, x, y) for px, ph, rx, ry in peaks] + [hill_height(0, HY, 300, 70, 20.0, x, y, base=-12.0)])
    if abs(x) < 14 and y < 760:
        continue
    if any(abs(x - px) < 11 and abs(y - HY) < 11 for px, *_ in peaks):
        continue
    add_cypress_tree(js, x, y, max(GZ, z - 0.6), height=rng.uniform(7, 11), seed=50 + placed)
    placed += 1
# 寿皇殿 complex north of the hill
SX0, SX1, SY0, SY1 = -120, 120, 1015, 1300
wall_rect(js, SX0, SY0, SX1, SY1, h=4.2, t=1.4, gaps=[("S", 0, 20)])
garden_gate(js, 0, SY0, 20, plaque="寿皇门", col=jcol)
hall(js, 0, 1075, GZ, 30, 11, roof_key="yellow_tile", bays=5)
z = add_marble_terrace(js, 0, 1140, GZ, 52, 30, tiers=1, tier_h=1.4, stairs_south=True, detail="low")
hall(js, 0, 1140, z, 44, 20, roof_key="yellow_tile", bays=9, double=True, plaque="寿皇殿", col=jcol, col_h=6.0)
hall(js, 0, 1215, GZ, 40, 16, roof_key="yellow_tile", bays=7, plaque="寿皇殿后殿", col=jcol)
for s in (-1, 1):
    hall(js, s * 62, 1140, GZ, 26, 9, roof_key="yellow_tile", bays=5, rot_z=math.radians(90))
    hall(js, s * 55, 1075, GZ, 18, 8, roof_key="yellow_tile", bays=3, rot_z=math.radians(90))
for k in range(14):
    s = -1 if k % 2 == 0 else 1
    add_cypress_tree(js, s * rng.uniform(80, 110), rng.uniform(1040, 1280), GZ, height=rng.uniform(9, 12), seed=300 + k)
label(jcol, mats, "景山", 150, 640, GZ + 0.3, 22)
label(jcol, mats, "寿皇殿", 150, 1140, GZ + 0.3, 16)
js.flush(); tick("jingshan")

# ================================================================ 皇城
hc = bag_for("Huangcheng", "07_Huangcheng")
hcol = fc.get_or_create_collection("07_Huangcheng")
IX0, IX1, IYS, IYN = -1700, 1500, -1030, 1870
WH, WT = 6.5, 2.4
wall_line(hc, "red_wall", "yellow_tile", IX0, IYS, IX1, IYS, WH, WT, gaps=[(0, 70)])          # south, 天安门
wall_line(hc, "red_wall", "yellow_tile", IX0, IYN, IX1, IYN, WH, WT, gaps=[(0, 40)])          # north, 地安门
wall_line(hc, "red_wall", "yellow_tile", IX0, IYS, IX0, IYN, WH, WT, gaps=[(500, 30)])        # west, 西安门
wall_line(hc, "red_wall", "yellow_tile", IX1, IYS, IX1, IYN, WH, WT, gaps=[(500, 30)])        # east, 东安门
fc.add_gate_tower(hc, 0, IYS, base_w=66, base_d=24, base_h=12.0, arches=5, plaque_text="天安门", plaque_col=hcol)
fc.add_gate_tower(hc, 0, IYN, base_w=40, base_d=18, base_h=9.0, arches=3, rot_z=math.radians(180), plaque_text="地安门", plaque_col=hcol)
fc.add_gate_tower(hc, IX0, 500, base_w=30, base_d=14, base_h=8.0, arches=1, rot_z=math.radians(90), plaque_text="西安门", plaque_col=hcol)
fc.add_gate_tower(hc, IX1, 500, base_w=30, base_d=14, base_h=8.0, arches=1, rot_z=math.radians(-90), plaque_text="东安门", plaque_col=hcol)
# 端门 between 天安门 and 午门
fc.add_gate_tower(hc, 0, -847, base_w=50, base_d=20, base_h=10.0, arches=3, plaque_text="端门", plaque_col=hcol)
# side walls of the court between 天安门, 端门 and the palace moat
for s in (-1, 1):
    wall_line(hc, "red_wall", "yellow_tile", s * 120, IYS, s * 120, -560, 4.6, 1.4)
# axial paving from 天安门 to the moat bridge
add_box(hc.get("royal_walkway"), 0, (-560 + IYS) / 2, GZ + 0.06, 14, -560 - IYS, 0.1)

# 皇城外郛: T-shaped square south of 天安门, 千步廊, 大清门, 长安左/右门
TY = -1230   # south side of the transverse square
wall_line(hc, "red_wall", "yellow_tile", -440, IYS, -440, TY, 4.6, 1.4)
wall_line(hc, "red_wall", "yellow_tile", 440, IYS, 440, TY, 4.6, 1.4)
wall_line(hc, "red_wall", "yellow_tile", -440, TY, -80, TY, 4.6, 1.4, gaps=[(-440, 26)])
wall_line(hc, "red_wall", "yellow_tile", 80, TY, 440, TY, 4.6, 1.4, gaps=[(440, 26)])
QY = -1500
wall_line(hc, "red_wall", "yellow_tile", -80, TY, -80, QY, 4.2, 1.2)
wall_line(hc, "red_wall", "yellow_tile", 80, TY, 80, QY, 4.2, 1.2)
wall_line(hc, "red_wall", "yellow_tile", -80, QY, 80, QY, 4.6, 1.4, gaps=[(0, 30)])
# 千步廊 colonnades
for s in (-1, 1):
    corridor(hc, [(s * 62, TY - 8), (s * 62, QY + 8)], w=5.0, z0=GZ, roof_key="grey")
fc.add_gate_tower(hc, 0, QY, base_w=30, base_d=14, base_h=7.0, arches=3, plaque_text="大清门", plaque_col=hcol)
for s, nm in ((1, "长安左门"), (-1, "长安右门")):
    fc.add_gate_tower(hc, s * 440, (IYS + TY) / 2, base_w=30, base_d=12, base_h=6.0, arches=3, rot_z=math.radians(90 * s), plaque_text=nm, plaque_col=hcol)
add_box(hc.get("royal_walkway"), 0, (IYS + QY) / 2, GZ + 0.05, 12, IYS - QY, 0.1)

# 太庙 (east) and 社稷坛 (west)
def taimiao(cx, cy):
    w, d = 230, 330
    wall_rect(hc, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, h=4.6, t=1.6, gaps=[("S", 0, 24)])
    garden_gate(hc, cx, cy - d / 2, 24, plaque="太庙", col=hcol)
    hall(hc, cx, cy - d / 2 + 45, GZ, 36, 12, roof_key="yellow_tile", bays=5, plaque="太庙戟门", col=hcol)
    z = add_marble_terrace(hc, cx, cy - 10, GZ, 90, 46, tiers=2, tier_h=1.5, stairs_south=True, detail="low")
    hall(hc, cx, cy - 10, z, 74, 28, roof_key="yellow_tile", bays=11, double=True, plaque="太庙前殿", col=hcol, col_h=6.6)
    hall(hc, cx, cy + 70, GZ + 0.6, 60, 20, roof_key="yellow_tile", bays=9, plaque="中殿", col=hcol)
    hall(hc, cx, cy + 125, GZ + 0.6, 60, 20, roof_key="yellow_tile", bays=9, plaque="后殿", col=hcol)
    for s in (-1, 1):
        hall(hc, cx + s * 72, cy - 20, GZ, 50, 12, roof_key="yellow_tile", bays=9, rot_z=math.radians(90))
    for k in range(26):
        s = -1 if k % 2 else 1
        add_cypress_tree(hc, cx + s * rng.uniform(40, 100), cy - d / 2 + 15 + (k // 2) * 24, GZ, height=rng.uniform(10, 13), seed=600 + k)
    label(hcol, mats, "太庙", cx, cy - d / 2 - 30, GZ + 0.3, 18)
taimiao(250, -740)

def sheji(cx, cy):
    w, d = 230, 330
    wall_rect(hc, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, h=4.6, t=1.6, gaps=[("N", 0, 24)])
    garden_gate(hc, cx, cy + d / 2, 24, rot_z=math.radians(180))
    # 社稷坛: square two-tier altar, five-colour soils
    add_box(hc.get("marble"), cx, cy - 20, GZ + 0.6, 44, 44, 1.2)
    add_box(hc.get("marble"), cx, cy - 20, GZ + 1.7, 36, 36, 1.0)
    q = 17.0
    add_box(hc.get("soil_c"), cx, cy - 20, GZ + 2.25, q, q, 0.12)
    add_box(hc.get("soil_e"), cx + q, cy - 20, GZ + 2.25, q, q * 3, 0.12)
    add_box(hc.get("soil_w"), cx - q, cy - 20, GZ + 2.25, q, q * 3, 0.12)
    add_box(hc.get("soil_s"), cx, cy - 20 - q, GZ + 2.25, q, q, 0.12)
    add_box(hc.get("soil_n"), cx, cy - 20 + q, GZ + 2.25, q, q, 0.12)
    for s in (-1, 1):
        add_box(hc.get("marble"), cx + s * 25.5, cy - 20, GZ + 1.6, 0.6, 52, 1.2)
        add_box(hc.get("marble"), cx, cy - 20 + s * 25.5, GZ + 1.6, 52, 0.6, 1.2)
    hall(hc, cx, cy + 70, GZ, 40, 16, roof_key="yellow_tile", bays=5, plaque="拜殿", col=hcol, col_h=5.4)
    hall(hc, cx, cy + 120, GZ, 34, 13, roof_key="yellow_tile", bays=5, plaque="戟门", col=hcol)
    for k in range(22):
        s = -1 if k % 2 else 1
        add_cypress_tree(hc, cx + s * rng.uniform(45, 100), cy - d / 2 + 15 + (k // 2) * 28, GZ, height=rng.uniform(10, 13), seed=700 + k)
    label(hcol, mats, "社稷坛", cx, cy - d / 2 - 30, GZ + 0.3, 18)
sheji(-250, -740)

# 西苑太液池 (schematic 北海 / 中海 / 南海) west of the palace, inside 皇城
lake(hc, -1000, 1080, 330, 520)
island(hc, -1010, 1130, 120, 110, h=1.0)
hill(hc, -1010, 1130, 110, 100, 30.0, seed=8, rough=0.05, key="hill", base=-4.0)
# 白塔
bx, by = -1010, 1130
bz = hill_height(bx, by, 110, 100, 30.0, bx, by, base=-4.0)
add_cylinder(hc.get("white_stupa"), bx, by, bz + 3, 16, 13, 6, 20)
add_ellipsoid(hc.get("white_stupa"), bx, by, bz + 13, 14, 14, 12, 0, 0, 3)
add_cylinder(hc.get("white_stupa"), bx, by, bz + 27, 4, 2.5, 6, 12)
add_cylinder(hc.get("gold"), bx, by, bz + 32, 2.2, 0.1, 4, 10)
hall(hc, bx, by - 95, 1.0, 30, 12, roof_key="yellow_tile", bays=5)
bridge(hc, -1010, 560, -1010, 1010, w=8, arch=1.6)
lake(hc, -760, 150, 190, 420)
lake(hc, -800, -520, 230, 260)
bridge(hc, -760, -270, -760, -200, w=6, arch=1.0)
for k in range(50):
    a = rng.uniform(0, 2 * math.pi)
    wx = -1000 + math.cos(a) * 345; wy = 1080 + math.sin(a) * 535
    if IX0 + 20 < wx < -470:
        willow(hc, wx, wy, GZ, h=rng.uniform(7, 9), seed=800 + k)
label(hcol, mats, "西苑太液池", -1000, 500, GZ + 0.3, 22)
# east side of 皇城: storehouses / offices, schematic grey compounds
for k, (cx, cy) in enumerate([(760, -600), (1100, -600), (760, -250), (1100, -250), (760, 900), (1100, 900), (760, 1300), (1100, 1300)]):
    scenic_group(hc, cx, cy, GZ, 120, 100, roof_key="dark_stone", seed=900 + k, trees=False)
label(hcol, mats, "皇城", 1250, -980, GZ + 0.3, 30)
hc.flush(); tick("huangcheng")

# ================================================================ 北京城
bj = bag_for("Beijing", "08_Beijing")
bcol = fc.get_or_create_collection("08_Beijing")
CX0, CX1, CYS, CYN = -3500, 3200, -1940, 3500
CH, CT = 11.0, 12.0
inner_gates_s = [(0, 60), (1800, 44), (-1950, 44)]
wall_line(bj, "grey_brick", "grey_roof", CX0, CYS, CX1, CYS, CH, CT, gaps=inner_gates_s)
wall_line(bj, "grey_brick", "grey_roof", CX0, CYN, CX1, CYN, CH, CT, gaps=[(960, 44), (-1540, 44)])
wall_line(bj, "grey_brick", "grey_roof", CX0, CYS, CX0, CYN, CH, CT, gaps=[(630, 44), (2520, 44)])
wall_line(bj, "grey_brick", "grey_roof", CX1, CYS, CX1, CYN, CH, CT, gaps=[(720, 44), (2790, 44)])
def city_gate(cx, cy, rot, name, w=44):
    fc.add_gate_tower(bj, cx, cy, base_w=w, base_d=20, base_h=12.0, arches=1 if w < 50 else 3, rot_z=rot, plaque_text=name, plaque_col=bcol)
    # arrow tower in front (瓮城箭楼), simplified
    ox = math.sin(rot) * 0; 
city_gate(0, CYS, 0, "正阳门", 60)
city_gate(1800, CYS, 0, "崇文门")
city_gate(-1950, CYS, 0, "宣武门")
city_gate(960, CYN, math.radians(180), "安定门")
city_gate(-1540, CYN, math.radians(180), "德胜门")
city_gate(CX0, 630, math.radians(90), "阜成门")
city_gate(CX0, 2520, math.radians(90), "西直门")
city_gate(CX1, 720, math.radians(-90), "朝阳门")
city_gate(CX1, 2790, math.radians(-90), "东直门")
# corner towers
for cx in (CX0, CX1):
    for cy in (CYS, CYN):
        add_box(bj.get("grey_brick"), cx, cy, GZ + 7, 26, 26, 14)
        pavilion(bj, cx, cy, GZ + 14, size=16, roof_key="grey_roof", double=True)
# 正阳门箭楼 to the south
fc.add_gate_tower(bj, 0, CYS - 90, base_w=56, base_d=18, base_h=12.0, arches=0, plaque_text="正阳门箭楼", plaque_col=bcol)
for s in (-1, 1):
    wall_line(bj, "grey_brick", "grey_roof", s * 30, CYS, s * 30, CYS - 90, 9.0, 4.0)
# outer city
OX0, OX1, OYS = -3560, 3300, -5100
wall_line(bj, "grey_brick", "grey_roof", OX0, OYS, OX1, OYS, 9.0, 10.0, gaps=[(0, 50)])
wall_line(bj, "grey_brick", "grey_roof", OX0, CYS, OX0, OYS, 9.0, 10.0, gaps=[(-3300, 40)])
wall_line(bj, "grey_brick", "grey_roof", OX1, CYS, OX1, OYS, 9.0, 10.0, gaps=[(-3300, 40)])
city_gate(0, OYS, 0, "永定门", 46)
city_gate(OX0, -3300, math.radians(90), "广安门", 40)
city_gate(OX1, -3300, math.radians(-90), "广渠门", 40)
# city moat
mw = bj.get("water")
for (cx, cy, sx, sy) in [
    (0, CYN + 40, CX1 - CX0 + 160, 40), (0, CYS - 0, 0, 0),
    (CX0 - 40, (CYS + CYN) / 2, 40, CYN - CYS + 160), (CX1 + 40, (CYS + CYN) / 2, 40, CYN - CYS + 160),
    (0, OYS - 40, OX1 - OX0 + 160, 40), (OX0 - 40, (CYS + OYS) / 2, 40, CYS - OYS + 80), (OX1 + 40, (CYS + OYS) / 2, 40, CYS - OYS + 80),
]:
    if sx > 0:
        add_box(mw, cx, cy, -0.9, sx, sy, 0.3)
# moat along inner south wall, outside the outer city sides only; the front of 正阳门 has the outer city, so moat runs east/west of it outside? The inner-city south moat is inside outer city. add it.
add_box(mw, (CX0 + OX0) / 2 + 0, CYS - 40, -0.9, 0, 0, 0.1)
add_box(mw, (-3560 + -60) / 2, CYS - 45, -0.9, 3560 - 60, 36, 0.3)
add_box(mw, (60 + 3300) / 2, CYS - 45, -0.9, 3300 - 60, 36, 0.3)

# streets
st = bj.get("street")
def street(x0, y0, x1, y1, w):
    add_box(st, (x0 + x1) / 2, (y0 + y1) / 2, GZ + 0.04, abs(x1 - x0) + (w if x0 == x1 else 0), abs(y1 - y0) + (w if y0 == y1 else 0), 0.06)
# main avenues
street(0, CYN, 0, IYN, 36)             # 地安门外大街 to north
street(0, CYS, 0, QY, 40)              # 正阳门 to 大清门
street(0, CYS, 0, OYS, 40)             # outer city axis
street(CX0, -1030 - 60, IX0, -1090, 30)
street(IX1, -1090, CX1, -1090, 30)
street(-440 - 0, -1120, CX0, -1120, 0.0)
street(IX0, 500, CX0, 500, 26)
street(IX1, 500, CX1, 500, 26)
street(960, CYN, 960, IYN, 24)
street(-1540, CYN, -1540, IYN, 24)

# 鼓楼 / 钟楼
add_box(bj.get("grey_brick"), 0, 2528, GZ + 5, 50, 30, 10)
hall(bj, 0, 2528, GZ + 10, 44, 22, roof_key="grey_roof", bays=5, double=True, plaque="鼓楼", col=bcol, col_h=5.5)
add_box(bj.get("grey_brick"), 0, 2720, GZ + 7, 34, 34, 14)
pavilion(bj, 0, 2720, GZ + 14, size=18, roof_key="grey_roof", double=True)
label(bcol, mats, "鼓楼", 60, 2528, GZ + 0.3, 14)
label(bcol, mats, "钟楼", 60, 2720, GZ + 0.3, 14)

# hutong courtyard houses
def courtyard(cx, cy, w, d, seed):
    r = random.Random(seed)
    h = r.uniform(3.2, 4.0)
    # north main house
    grey_hall(bj, cx, cy + d * 0.32, GZ, w * 0.72, d * 0.26, h + 0.4)
    # side wings
    for s in (-1, 1):
        grey_hall(bj, cx + s * w * 0.34, cy - d * 0.05, GZ, d * 0.34, w * 0.2, h, rot_z=0.0)
    # south row with gate
    grey_hall(bj, cx, cy - d * 0.36, GZ, w * 0.8, d * 0.18, h)
    # perimeter low wall
    add_box(bj.get("grey_wall"), cx - w / 2, cy, GZ + 1.3, 0.5, d, 2.6)
    add_box(bj.get("grey_wall"), cx + w / 2, cy, GZ + 1.3, 0.5, d, 2.6)

def inside_reserved(x, y, m=0):
    if IX0 - 40 - m < x < IX1 + 40 + m and IYS - 40 - m < y < IYN + 40 + m:
        return True
    if -470 - m < x < 470 + m and QY - 30 < y < IYS:  # 外郛
        return True
    if abs(x) < 40 and y > IYN:
        return True
    if abs(x) < 45 and y < QY:
        return True
    return False

count = 0
spots = []
step_x, step_y = 46, 40
for gx in range(int(CX0) + 60, int(CX1) - 40, step_x):
    for gy in range(int(OYS) + 60, int(CYN) - 40, step_y):
        if gy > CYS - 50 and gy < CYS + 50:
            continue
        if gx < CX0 + 50 or gx > CX1 - 50:
            if not (gy < CYS):
                continue
        if gy < CYS and (gx < OX0 + 50 or gx > OX1 - 50):
            continue
        if inside_reserved(gx, gy, 10):
            continue
        # hutong lanes: skip every 4th row to leave east-west lanes
        if ((gy - int(OYS)) // step_y) % 5 == 0:
            continue
        if ((gx - int(CX0)) // step_x) % 7 == 0:
            continue
        spots.append((gx + 23, gy + 20))
        count += 1
print("COURTYARDS", count, flush=True); tick("house spots")
# Build ONE courtyard mesh, then place linked duplicates (shared mesh data) so
# thousands of hutong courtyards stay cheap to generate, save and render.
bj.flush(); tick("beijing flush")
_wb = BMeshBag("proto", bcol, mats)
courtyard(0, 0, 38, 32, seed=1780)
_wall_bm = bj.bms.get("grey_wall")
_roof_bm = bj.bms.get("grey_roof")
proto_mesh = bpy.data.meshes.new("HutongCourtyard")
import bmesh as _bmesh
_comb = _bmesh.new()
_off = 0
if _wall_bm is not None:
    _tmp = bpy.data.meshes.new("tmp_wall"); _wall_bm.to_mesh(_tmp)
    _comb.from_mesh(_tmp); bpy.data.meshes.remove(_tmp)
    _wall_bm.free()
for f in _comb.faces:
    f.material_index = 0
if _roof_bm is not None:
    _tmp = bpy.data.meshes.new("tmp_roof"); _roof_bm.to_mesh(_tmp)
    _n0 = len(_comb.faces)
    _comb.from_mesh(_tmp); bpy.data.meshes.remove(_tmp)
    _roof_bm.free()
    _comb.faces.ensure_lookup_table()
    for f in list(_comb.faces)[_n0:]:
        f.material_index = 1
bj.bms.clear()
_comb.to_mesh(proto_mesh); _comb.free()
proto_mesh.materials.append(mats["grey_wall"])
proto_mesh.materials.append(mats["grey_roof"])
for i, (sx, sy) in enumerate(spots):
    o = bpy.data.objects.new(f"Hutong_{i:05d}", proto_mesh)
    o.location = (sx, sy, 0.0)
    bcol.objects.link(o)
    if i % 4000 == 0:
        tick(f"instances {i}")
print("INSTANCES", len(spots), flush=True); tick("houses")
label(bcol, mats, "北京内城", 2300, 3300, GZ + 0.3, 60)
label(bcol, mats, "北京外城", 2300, -4800, GZ + 0.3, 60)
bj.flush(); tick("beijing flush")

setup_scene_look()
cams = [
    ("Cam_SB_01_Beijing_Aerial", (-4200, -7600, 4200), (0, -600, 0), 32.0),
    ("Cam_SB_02_Axis_South", (0, -3300, 900), (0, 200, 0), 30.0),
    ("Cam_SB_03_Jingshan", (-520, 250, 260), (0, 900, 20), 32.0),
    ("Cam_SB_04_Huangcheng_South", (-900, -2300, 520), (0, -800, 0), 30.0),
    ("Cam_SB_05_North_Dianmen", (700, 3300, 700), (0, 1500, 0), 30.0),
    ("Cam_SB_06_Hutong", (1900, -1700, 160), (2300, -1200, 0), 30.0),
]
for c in cams:
    cam = add_camera(*c)
    cam.data.clip_end = 40000.0
bpy.context.scene.camera = bpy.data.objects[cams[0][0]]
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, len(bpy.data.objects))
