# Add schematic 慈宁宫花园, 建福宫花园, 乾隆花园 to a COPY of the Forbidden City.
# Never saves over scene/forbidden_city_full.blend.
import sys, math, random
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/gardens")
from garden_kit import *
import garden_kit as gk
import bmesh

SRC = "/workspace/Qing_Imperial_Palace/scene/forbidden_city_full.blend"
OUT = "/workspace/Qing_Imperial_Palace/scene/forbidden_city_with_gardens.blend"

bpy.ops.wm.open_mainfile(filepath=SRC)
mats = garden_materials()

def delete_faces(prefix, inside):
    removed = 0
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.name.startswith(prefix):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        kill = [f for f in bm.faces if inside(f.calc_center_median())]
        if kill:
            removed += len(kill)
            bmesh.ops.delete(bm, geom=kill, context="FACES")
            loose = [v for v in bm.verts if not v.link_faces]
            if loose:
                bmesh.ops.delete(bm, geom=loose, context="VERTS")
            bm.to_mesh(o.data)
            o.data.update()
        bm.free()
    return removed

# The northeast compound at (275, 345) is the generic stand-in labelled 宁寿宫区 / 乾隆花园.
# Remove it, but keep 畅音阁 at the southeast corner (about x 303-328, y 278-310).
def in_qianlong_placeholder(p):
    if not (221.0 < p.x < 329.5 and 282.0 < p.y < 408.5):
        return False
    if p.x >= 298.0 and p.y <= 313.5:
        return False
    return True

n = delete_faces("InnerCourt_", in_qianlong_placeholder)
print("REMOVED_PLACEHOLDER_FACES", n, flush=True)

bag = new_bag("InnerGardens", "09_InnerGardens", mats)
col = fc.get_or_create_collection("09_InnerGardens")
rng = random.Random(1780)

def rockery(cx, cy, z0, s=4.0, seed=0):
    rock(bag, cx, cy, z0, s=s, seed=seed)

# ---------------------------------------------------------------- 慈宁宫花园
# Shallow strip south of 慈宁宫 (south wall y=40) and north of the service court (north wall y=-7.5).
CX0, CX1, CY0, CY1 = -352.0, -214.0, -4.0, 34.0
wall_rect(bag, CX0, CY0, CX1, CY1, h=3.6, t=1.0, gaps=[("N", -268, 10)])
path(bag, -268, CY1, -268, 16, w=3.2, z=0.08)
pond_rect(bag, -300, 14, 28, 12)
pond_rect(bag, -236, 14, 28, 12)
z = add_marble_terrace(bag, -268, 16, 0.0, 28, 16, tiers=1, tier_h=1.0, stairs_south=True, detail="low")
hall(bag, -268, 16, z, 22, 11, roof_key="yellow_tile", bays=5, plaque="咸若馆", col=col, col_h=4.6)
hall(bag, -332, 18, 0.2, 16, 8, roof_key="yellow_tile", bays=3, plaque="宝相楼", col=col)
hall(bag, -228, 26, 0.2, 16, 8, roof_key="yellow_tile", bays=3, plaque="吉云楼", col=col)
pavilion(bag, -318, 4, 0.1, size=7.0, roof_key="green_tile")
pavilion(bag, -218, 4, 0.1, size=7.0, roof_key="green_tile")
for i, (rx, ry) in enumerate([(-340, 26), (-222, 8), (-286, 2), (-250, 2)]):
    rockery(rx if rx > -360 else rx, ry, 0.0, s=3.2, seed=40 + i)
label(col, mats, "慈宁宫花园", -268, -1.5, 0.3, 8)

# ---------------------------------------------------------------- 建福宫花园
# Northwest open ground, north of the west compound that ends at y=325, west of the long street wall x=-206.
JX0, JX1, JY0, JY1 = -356.0, -216.0, 336.0, 456.0
wall_rect(bag, JX0, JY0, JX1, JY1, h=3.8, t=1.1, gaps=[("S", -286, 12), ("E", 396, 10)])
garden_gate(bag, -286, JY0, 14, plaque="建福宫花园", col=col)
path(bag, -286, JY0, -286, 430, w=3.4, z=0.08)
path(bag, JX0 + 8, 396, JX1 - 8, 396, w=3.0, z=0.08)
# 延春阁, tall pavilion, centre-north
z = add_marble_terrace(bag, -286, 424, 0.0, 22, 22, tiers=1, tier_h=1.2, stairs_south=True, detail="low")
pavilion(bag, -286, 424, z, size=14.0, roof_key="yellow_tile", double=True)
pavilion(bag, -286, 424, z + 7.2, size=10.0, roof_key="yellow_tile", double=True)
hall(bag, -286, 372, 0.2, 26, 12, roof_key="yellow_tile", bays=5, plaque="静怡轩", col=col, col_h=4.6)
hall(bag, -330, 396, 0.2, 18, 9, roof_key="yellow_tile", bays=3, rot_z=math.radians(90), plaque="慧曜楼", col=col)
hall(bag, -242, 396, 0.2, 18, 9, roof_key="yellow_tile", bays=3, rot_z=math.radians(90))
pond_rect(bag, -330, 352, 22, 14)
pond_rect(bag, -242, 444, 20, 12)
for i, (rx, ry, s) in enumerate([(-338, 430, 5.0), (-236, 360, 4.6), (-312, 348, 3.6), (-258, 440, 4.0), (-320, 410, 3.4)]):
    rockery(rx, ry, 0.0, s=s, seed=80 + i)
for k in range(16):
    tx = rng.uniform(JX0 + 8, JX1 - 8)
    ty = rng.uniform(JY0 + 8, JY1 - 8)
    if abs(tx + 286) < 16 and 360 < ty < 436:
        continue
    add_cypress_tree(bag, tx, ty, 0.0, height=rng.uniform(8, 12), seed=120 + k)
label(col, mats, "建福宫花园", -286, 342, 0.3, 9)

# ---------------------------------------------------------------- 乾隆花园
# Replaces the generic northeast compound, north of 宁寿宫, west of 畅音阁 where they overlap.
QX0, QX1, QY0, QY1 = 224.0, 326.0, 286.0, 458.0
wall_rect(bag, QX0, QY0, QX1, QY1, h=3.8, t=1.1, gaps=[("S", 262, 10)])
garden_gate(bag, 262, QY0, 12, plaque="衍祺门", col=col)
path(bag, 262, QY0, 262, 448, w=3.2, z=0.08)
# four stacked garden courts, south to north
courts = [
    (304, "古华轩", 22, 10),
    (348, "遂初堂", 24, 11),
    (392, "萃赏楼", 22, 10),
    (436, "符望阁", 20, 12),
]
for i, (yy, nm, w, d) in enumerate(courts):
    z = add_marble_terrace(bag, 262, yy, 0.0, w + 6, d + 5, tiers=1, tier_h=0.9, stairs_south=True, detail="low")
    if nm == "符望阁":
        hall(bag, 262, yy, z, w, d, roof_key="yellow_tile", bays=5, double=True, plaque=nm, col=col, col_h=5.4)
    else:
        hall(bag, 262, yy, z, w, d, roof_key="yellow_tile", bays=5, plaque=nm, col=col, col_h=4.6)
    if i < 3:
        add_box(bag.get("red_wall"), 262, yy + 20, 1.8, 70, 0.8, 3.4)
# side buildings
hall(bag, 236, 348, 0.2, 16, 8, roof_key="yellow_tile", bays=3, rot_z=math.radians(90), plaque="禊赏亭", col=col)
hall(bag, 292, 392, 0.2, 14, 7, roof_key="yellow_tile", bays=3, rot_z=math.radians(90))
hall(bag, 300, 436, 0.2, 16, 8, roof_key="yellow_tile", bays=3, plaque="倦勤斋", col=col)
pond_rect(bag, 236, 392, 14, 12)
for i, (rx, ry, s) in enumerate([(238, 318, 4.2), (300, 326, 3.8), (238, 372, 4.6), (304, 414, 4.0), (240, 444, 3.6)]):
    rockery(rx, ry, 0.0, s=s, seed=160 + i)
label(col, mats, "乾隆花园", 300, 450, 0.3, 9)

bag.flush()

# cameras
def cam(name, loc, tgt, lens):
    c = add_camera(name, loc, tgt, lens)
    c.data.clip_end = 20000
    return c

cam("Cam_IG_01_Palace_Aerial", (-700, -900, 780), (0, 80, 0), 32)
cam("Cam_IG_02_Cining_Garden", (-268, -120, 70), (-268, 16, 2), 32)
cam("Cam_IG_03_Jianfu_Garden", (-420, 250, 110), (-286, 400, 4), 32)
cam("Cam_IG_04_Qianlong_Garden", (420, 250, 120), (270, 380, 4), 32)
cam("Cam_IG_05_North_Gardens", (0, 760, 280), (0, 380, 0), 30)
bpy.context.scene.camera = bpy.data.objects["Cam_IG_01_Palace_Aerial"]
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, len(bpy.data.objects))
