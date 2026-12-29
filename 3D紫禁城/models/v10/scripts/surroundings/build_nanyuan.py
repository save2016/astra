# 南苑 schematic model, Qianlong-era imperial hunting park south of Beijing.
import sys, math, random
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/gardens")
from garden_kit import *
import garden_kit as gk

OUT = "/workspace/Qing_Imperial_Palace/surroundings/nanyuan/nanyuan.blend"

def build():
    fc.clear_scene()
    mats = garden_materials()
    mats["grey_wall"] = gk._simple_mat("NanyuanWall", (0.46, 0.42, 0.36), 0.88)
    big_ground(mats, 12000)
    bag = new_bag("Nanyuan", "01_Nanyuan", mats)
    col = fc.get_or_create_collection("01_Nanyuan")
    rng = random.Random(1780)

    add_box(bag.get("grass"), 0, 0, -0.04, 5200, 4200, 0.18)

    # outer enclosure, schematic rectangle of the hunting park
    X0, X1, Y0, Y1 = -2400, 2400, -1900, 1900
    def earth_wall(x0, y0, x1, y1, gaps=()):
        horiz = abs(x1 - x0) >= abs(y1 - y0)
        a0, a1 = (min(x0, x1), max(x0, x1)) if horiz else (min(y0, y1), max(y0, y1))
        cuts = sorted((c - w / 2, c + w / 2) for c, w in gaps)
        segs, cur = [], a0
        for c0, c1 in cuts:
            if c0 > cur:
                segs.append((cur, c0))
            cur = max(cur, c1)
        if cur < a1:
            segs.append((cur, a1))
        for s0, s1 in segs:
            L = s1 - s0
            c = (s0 + s1) / 2
            if horiz:
                add_box(bag.get("grey_wall"), c, y0, 2.4, L, 6.0, 4.8)
            else:
                add_box(bag.get("grey_wall"), x0, c, 2.4, 6.0, L, 4.8)
    earth_wall(X0, Y0, X1, Y0, gaps=[(0, 40), (-900, 24), (900, 24)])
    earth_wall(X0, Y1, X1, Y1, gaps=[(0, 28)])
    earth_wall(X0, Y0, X0, Y1, gaps=[(0, 24)])
    earth_wall(X1, Y0, X1, Y1, gaps=[(200, 24)])

    garden_gate(bag, 0, Y0, 32, plaque="南红门", col=col)
    garden_gate(bag, -900, Y0, 22, plaque="西红门", col=col)
    garden_gate(bag, 900, Y0, 22, plaque="东红门", col=col)
    garden_gate(bag, 0, Y1, 24, rot_z=math.radians(180), plaque="北红门", col=col)

    # axial road from 南红门 northward
    path(bag, 0, Y0 + 20, 0, 200, w=10, z=0.08)

    # 旧衙门行宫, west of centre
    def palace_court(cx, cy, name, w=160, d=140):
        wall_rect(bag, cx - w/2, cy - d/2, cx + w/2, cy + d/2, h=4.0, t=1.4, gaps=[("S", 0, 16)])
        garden_gate(bag, cx, cy - d/2, 16, plaque=name, col=col)
        z = add_marble_terrace(bag, cx, cy - 8, 0.0, 48, 26, tiers=1, tier_h=1.2, stairs_south=True, detail="low")
        hall(bag, cx, cy - 8, z, 40, 16, roof_key="yellow_tile", bays=7, plaque=name, col=col, col_h=5.2)
        hall(bag, cx, cy + 32, 0.3, 32, 13, roof_key="yellow_tile", bays=5)
        for s in (-1, 1):
            hall(bag, cx + s * (w/2 - 16), cy - 6, 0.2, 22, 8, roof_key="yellow_tile", bays=3, rot_z=math.radians(90))
    palace_court(-520, -200, "旧衙门行宫", 180, 160)
    palace_court(620, -80, "新衙门行宫", 170, 150)

    # 元灵宫 temple, north
    wall_rect(bag, -90, 620, 90, 860, h=4.0, t=1.3, gaps=[("S", 0, 16)])
    garden_gate(bag, 0, 620, 16, plaque="元灵宫", col=col)
    hall(bag, 0, 700, 0.2, 28, 12, roof_key="yellow_tile", bays=5)
    z = add_marble_terrace(bag, 0, 770, 0.0, 40, 24, tiers=1, tier_h=1.3, stairs_south=True, detail="low")
    hall(bag, 0, 770, z, 32, 16, roof_key="yellow_tile", bays=5, double=True, plaque="元灵宫", col=col, col_h=5.6)

    # lakes and marshes
    lake(bag, -200, 200, 280, 160)
    lake(bag, 280, 420, 180, 120)
    lake(bag, -1100, 500, 260, 180)
    lake(bag, 1300, -700, 220, 140)
    lake(bag, -1400, -800, 180, 110)
    island(bag, -180, 210, 46, 30, h=0.8)
    pavilion(bag, -180, 210, 0.9, size=8, roof_key="green_tile")
    bridge(bag, -200, 20, -200, 160, w=5, arch=1.0)

    # low hills
    hill(bag, 1500, 900, 280, 180, 18, seed=4, rough=0.05, key="hill", base=-4)
    hill(bag, -1600, 1100, 240, 160, 14, seed=6, rough=0.05, key="hill", base=-4)

    # woodland, schematic cypress groves, kept off buildings and lakes
    avoid = [
        (-520, -200, 120, 110), (620, -80, 110, 100), (0, 740, 110, 140),
        (-200, 200, 300, 180), (280, 420, 200, 140), (-1100, 500, 280, 200),
        (1300, -700, 240, 160), (-1400, -800, 200, 130),
        (0, -900, 40, 900),
    ]
    placed = 0
    tries = 0
    while placed < 420 and tries < 8000:
        tries += 1
        x = rng.uniform(X0 + 40, X1 - 40)
        y = rng.uniform(Y0 + 40, Y1 - 40)
        if any((x-ax)**2/rx**2 + (y-ay)**2/ry**2 < 1 for ax, ay, rx, ry in avoid):
            continue
        add_cypress_tree(bag, x, y, 0.0, height=rng.uniform(7, 12), seed=200 + placed)
        placed += 1
    print("TREES", placed, flush=True)

    label(col, mats, "南苑", 0, -1750, 0.4, 48)
    label(col, mats, "旧衙门行宫", -520, -310, 0.4, 16)
    label(col, mats, "新衙门行宫", 620, -180, 0.4, 16)
    bag.flush()
    setup_scene_look()
    cams = [
        ("Cam_NY_01_Aerial", (-2800, -3200, 2200), (0, 0, 0), 32),
        ("Cam_NY_02_NanHongmen", (0, -2500, 180), (0, -200, 0), 30),
        ("Cam_NY_03_Jiuyamen", (-900, -620, 140), (-520, -200, 4), 32),
        ("Cam_NY_04_Lakes", (200, -200, 220), (-100, 300, 0), 30),
    ]
    for c in cams:
        cam = add_camera(*c)
        cam.data.clip_end = 30000
    bpy.context.scene.camera = bpy.data.objects[cams[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, len(bpy.data.objects))

build()
