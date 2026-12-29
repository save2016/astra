# 承德避暑山庄 schematic model, Qianlong-era layout.
import sys, math, random
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/gardens")
from garden_kit import *
import garden_kit as gk

OUT = "/workspace/Qing_Imperial_Palace/surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang.blend"

def build():
    fc.clear_scene()
    mats = garden_materials()
    big_ground(mats, 12000)
    bag = new_bag("Chengde", "01_Chengde", mats)
    col = fc.get_or_create_collection("01_Chengde")
    rng = random.Random(1780)
    add_box(bag.get("grass"), 0, 200, -0.04, 4200, 5200, 0.18)

    # palace zone at the south
    wall_rect(bag, -280, -1500, 280, -1080, h=5.0, t=1.8, gaps=[("S", 0, 28)])
    garden_gate(bag, 0, -1500, 26, plaque="丽正门", col=col)
    hall(bag, 0, -1420, 0.2, 36, 14, roof_key="dark_stone", bays=5, plaque="避暑山庄", col=col)
    z = add_marble_terrace(bag, 0, -1320, 0.0, 56, 30, tiers=1, tier_h=1.3, stairs_south=True, detail="low")
    hall(bag, 0, -1320, z, 46, 18, roof_key="dark_stone", bays=7, plaque="澹泊敬诚", col=col, col_h=5.4)
    hall(bag, 0, -1230, 0.3, 38, 15, roof_key="dark_stone", bays=5, plaque="烟波致爽", col=col)
    for s in (-1, 1):
        hall(bag, s * 70, -1300, 0.2, 28, 10, roof_key="dark_stone", bays=5, rot_z=math.radians(90))
    label(col, mats, "正宫", 140, -1320, 0.4, 16)

    # lake district, east-centre
    lakes = [
        (420, -700, 260, 180),
        (620, -360, 200, 150),
        (300, -180, 180, 140),
        (700, -40, 160, 130),
        (180, 80, 150, 110),
        (520, 220, 220, 140),
    ]
    for cx, cy, rx, ry in lakes:
        lake(bag, cx, cy, rx, ry, segs=40)
    # islands
    top = island(bag, 430, -690, 55, 38, h=0.9)
    hall(bag, 430, -690, top, 24, 12, roof_key="dark_stone", bays=5, plaque="烟雨楼", col=col)
    pavilion(bag, 430, -660, top, size=7, roof_key="green_tile")
    top = island(bag, 620, -350, 40, 28, h=0.8)
    pavilion(bag, 620, -350, top, size=8, roof_key="yellow_tile")
    top = island(bag, 310, -170, 36, 26, h=0.8)
    hall(bag, 310, -170, top, 18, 9, roof_key="dark_stone", bays=3)
    bridge(bag, 420, -920, 430, -740, w=6, arch=1.2)
    bridge(bag, 520, -520, 600, -400, w=5, arch=1.0)
    bridge(bag, 300, -40, 220, 40, w=5, arch=0.8)
    label(col, mats, "塞湖", 700, -700, 0.5, 22)

    # 永佑寺 and pagoda, north of lakes
    wall_rect(bag, 40, 420, 260, 760, h=4.0, t=1.3, gaps=[("S", 0, 16)])
    garden_gate(bag, 150, 420, 16, plaque="永佑寺", col=col)
    hall(bag, 150, 500, 0.2, 28, 12, roof_key="yellow_tile", bays=5)
    hall(bag, 150, 580, 0.3, 24, 11, roof_key="yellow_tile", bays=5)
    # pagoda
    px, py = 150, 680
    add_box(bag.get("marble"), px, py, 1.0, 18, 18, 2.0)
    for k in range(9):
        rr = 6.2 - k * 0.28
        zb = 2.0 + k * 3.4
        add_cylinder(bag.get("yellow_tile"), px, py, zb + 1.7, rr, rr * 0.94, 3.4, 8)
        add_cylinder(bag.get("yellow_ridge"), px, py, zb + 3.5, rr + 1.8, rr + 0.6, 0.5, 8)
    add_cylinder(bag.get("gold"), px, py, 2.0 + 9 * 3.4 + 1.8, 0.8, 0.08, 3.4, 8)
    label(col, mats, "永佑寺舍利塔", 230, 680, 0.4, 12)

    # mountain area, west and north
    hills = [
        (-900, -200, 520, 700, 70, 2),
        (-1100, 700, 480, 560, 90, 3),
        (-600, 1400, 620, 480, 80, 5),
        (-200, 1900, 500, 360, 60, 7),
        (500, 1700, 420, 320, 46, 8),
    ]
    for hx, hy, rx, ry, hh, seed in hills:
        hill(bag, hx, hy, rx, ry, hh, seed=seed, rough=0.06, key="hill", base=-8)

    def hz(x, y):
        z = 0.0
        for hx, hy, rx, ry, hh, seed in hills:
            z = max(z, hill_height(hx, hy, rx, ry, hh, x, y, base=-8))
        return z

    # hilltop pavilions
    for i, (hx, hy, rx, ry, hh, seed) in enumerate(hills[:4]):
        z = hz(hx, hy)
        pavilion(bag, hx, hy, max(0.2, z), size=8, roof_key="green_tile" if i % 2 == 0 else "yellow_tile")

    # outer palace wall, schematic irregular rectangle following the park
    wall_rect(bag, -1700, -1650, 1300, 2300, h=5.2, t=2.2, gaps=[("S", 0, 36), ("E", -200, 24)])
    garden_gate(bag, 1300, -200, 20, rot_z=math.radians(-90), plaque="德汇门", col=col)

    # trees on mountain slopes and around lakes
    placed = 0
    tries = 0
    while placed < 360 and tries < 7000:
        tries += 1
        x = rng.uniform(-1600, 1100)
        y = rng.uniform(-1500, 2150)
        if -300 < x < 300 and -1520 < y < -1060:
            continue
        if 20 < x < 280 and 400 < y < 780:
            continue
        z = hz(x, y)
        # skip open water roughly
        wet = False
        for cx, cy, rx, ry in lakes:
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 < 1.05:
                wet = True
                break
        if wet:
            continue
        if z < 2.0 and rng.random() < 0.72:
            continue
        add_cypress_tree(bag, x, y, max(0.0, z - 0.4), height=rng.uniform(7, 12), seed=300 + placed)
        placed += 1
    print("TREES", placed, flush=True)

    label(col, mats, "避暑山庄", -200, -1580, 0.4, 40)
    label(col, mats, "山区", -1000, 200, 20, 28)
    bag.flush()
    setup_scene_look()
    cams = [
        ("Cam_CD_01_Aerial", (-2200, -2800, 2100), (0, 200, 0), 32),
        ("Cam_CD_02_Palace", (0, -2100, 160), (0, -1300, 4), 32),
        ("Cam_CD_03_Lakes", (1100, -1200, 280), (450, -400, 0), 30),
        ("Cam_CD_04_Pagoda", (420, 200, 160), (150, 680, 16), 32),
        ("Cam_CD_05_Mountains", (-200, -200, 420), (-800, 800, 30), 30),
    ]
    for c in cams:
        cam = add_camera(*c)
        cam.data.clip_end = 30000
    bpy.context.scene.camera = bpy.data.objects[cams[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, len(bpy.data.objects))

build()
