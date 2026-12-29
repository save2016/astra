# Remaining imperial gardens, schematic: 畅春园, 玉泉山静明园, 香山静宜园, 北海（西苑）
import sys, math, random
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/gardens")
from garden_kit import *
import garden_kit as gk

BASE = "/workspace/Qing_Imperial_Palace/gardens"

def trees_on(bag, rng, n, x0, x1, y0, y1, zfun=None, avoid=(), seed0=0, h=(7, 11)):
    k = 0; tries = 0
    while k < n and tries < n * 20:
        tries += 1
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1)
        if any((x - ax) ** 2 / rx ** 2 + (y - ay) ** 2 / ry ** 2 < 1.0 for ax, ay, rx, ry in avoid):
            continue
        z = zfun(x, y) if zfun else 0.0
        if zfun and z < 1.0:
            continue
        add_cypress_tree(bag, x, y, max(0.0, z - 0.3), height=rng.uniform(*h), seed=seed0 + k)
        k += 1

def pagoda(bag, x, y, z0, levels=7, r0=5.0, key="glazed_multi", h=3.6):
    add_box(bag.get("marble"), x, y, z0 + 0.8, r0 * 2.8, r0 * 2.8, 1.6)
    for k in range(levels):
        r = r0 - k * (r0 * 0.07)
        zb = z0 + 1.6 + k * h
        add_cylinder(bag.get(key), x, y, zb + h * 0.5, r, r * 0.94, h, 8)
        add_cylinder(bag.get("yellow_tile") if key != "white_stupa" else bag.get("white_stupa"), x, y, zb + h + 0.25, r + 1.6, r + 0.7, 0.55, 8)
    add_cylinder(bag.get("gold"), x, y, z0 + 1.6 + levels * h + 1.6, 0.8, 0.08, 3.2, 8)

def cameras_save(path, cams):
    setup_scene_look()
    for c in cams:
        add_camera(*c)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("SAVED", path, len(bpy.data.objects))

# ------------------------------------------------------------------ 畅春园
def build_changchun():
    fc.clear_scene()
    mats = garden_materials()
    big_ground(mats)
    bag = new_bag("Changchunyuan", "01_Changchunyuan", mats)
    col = fc.get_or_create_collection("01_Changchunyuan")
    rng = random.Random(1713)
    add_box(bag.get("grass"), 0, 60, -0.05, 900, 1300, 0.2)
    wall_rect(bag, -440, -580, 440, 700, h=4.0, gaps=[("S", 0, 30)])
    garden_gate(bag, 0, -580, 26, plaque="畅春园大宫门", col=col)
    # 九经三事殿 / 春晖堂 court
    hall(bag, 0, -520, 0.0, 24, 9, roof_key="dark_stone", bays=5)
    z = add_marble_terrace(bag, 0, -460, 0.0, 46, 26, tiers=1, tier_h=1.2, stairs_south=True, detail="low")
    hall(bag, 0, -460, z, 38, 16, roof_key="dark_stone", bays=7, plaque="九经三事", col=col, col_h=5.2)
    hall(bag, 0, -410, 0.2, 32, 13, roof_key="dark_stone", bays=5, plaque="春晖堂", col=col)
    for s in (-1, 1):
        hall(bag, s * 40, -440, 0.2, 18, 7, roof_key="dark_stone", bays=3, rot_z=math.radians(90))
    # 澹宁居 on island in central lake
    lake(bag, 0, -230, 230, 130)
    top = island(bag, 0, -230, 70, 46, h=0.9)
    hall(bag, 0, -222, top, 36, 15, roof_key="dark_stone", bays=7, plaque="澹宁居", col=col, col_h=5.0)
    hall(bag, 0, -250, top, 24, 9, roof_key="dark_stone", bays=5)
    for s in (-1, 1):
        hall(bag, s * 42, -232, top, 14, 6, roof_key="dark_stone", bays=3, rot_z=math.radians(90))
    bridge(bag, 0, -360, 0, -276, w=6, arch=1.0)
    bridge(bag, 0, -184, 0, -100, w=6, arch=1.0)
    label(col, mats, "澹宁居", 0, -290, 1.2, 11)
    # northern lakes and isles
    lake(bag, -180, 120, 170, 120)
    lake(bag, 200, 160, 150, 140)
    lake(bag, 20, 430, 260, 120)
    lake(bag, -60, 630, 200, 40)
    for i, (ix, iy, rx, ry) in enumerate([(-180, 120, 40, 30), (200, 160, 36, 30), (-60, 430, 46, 32), (150, 440, 30, 24), (-200, 420, 30, 22)]):
        top = island(bag, ix, iy, rx, ry, h=0.8)
        scenic_group(bag, ix, iy, top, rx * 1.2, ry * 1.2, roof_key="dark_stone", seed=20 + i, trees=False)
    bridge(bag, -180, 40, -180, 90, w=4, arch=0.6)
    bridge(bag, 200, 20, 200, 130, w=4, arch=0.6)
    bridge(bag, -60, 310, -60, 398, w=4, arch=0.6)
    groups = [("瑞景轩", -330, -200), ("延爽楼", 330, -200), ("渊鉴斋", -340, 20), ("云涯馆", 350, 20),
              ("剑山", -340, 300), ("玩芳斋", 340, 330), ("蕊珠院", -300, 560), ("买卖街", 300, 580),
              ("恩慕寺", 0, 560), ("清溪书屋", -120, -20)]
    for i, (nm, gx, gy) in enumerate(groups):
        scenic_group(bag, gx, gy, 0.0, 42, 34, roof_key="dark_stone", seed=40 + i)
        label(col, mats, nm, gx, gy - 28, 0.3, 9)
    for i, (hx, hy, rx, ry, hh) in enumerate([(-360, -380, 50, 40, 6), (360, -380, 50, 40, 6), (-380, 180, 40, 70, 7), (380, 200, 40, 70, 7), (0, 660, 120, 25, 5)]):
        hill(bag, hx, hy, rx, ry, hh, seed=70 + i)
    trees_on(bag, rng, 90, -420, 420, -560, 680, avoid=[(0, -230, 240, 140), (-180, 120, 180, 130), (200, 160, 160, 150), (20, 430, 270, 130), (-60, 630, 210, 50), (0, -470, 80, 80)], seed0=100)
    for k in range(24):
        willow(bag, -220 + k * 19, -370 if k % 2 else -95, 0.0, h=rng.uniform(7, 9), seed=300 + k)
    label(col, mats, "畅春园", 0, -640, 0.4, 28)
    bag.flush()
    cameras_save(f"{BASE}/changchunyuan/changchunyuan.blend", [
        ("Cam_CC_01_Aerial", (-900, -1300, 900), (0, 40, 0), 30.0),
        ("Cam_CC_02_Danningju", (-260, -560, 120), (0, -230, 4), 30.0),
    ])

# ------------------------------------------------------------------ 玉泉山静明园
def build_jingming():
    fc.clear_scene()
    mats = garden_materials()
    big_ground(mats)
    bag = new_bag("Jingmingyuan", "01_Jingmingyuan", mats)
    col = fc.get_or_create_collection("01_Jingmingyuan")
    rng = random.Random(1751)
    add_box(bag.get("grass"), 0, 0, -0.05, 1300, 1500, 0.2)
    wall_rect(bag, -640, -740, 640, 740, h=4.0, gaps=[("S", 60, 28)])
    garden_gate(bag, 60, -740, 24, plaque="静明园", col=col)
    # lakes around the hill: 玉泉湖 south, east lake
    lake(bag, 40, -420, 420, 200)
    lake(bag, 400, 60, 150, 300)
    lake(bag, -420, -60, 130, 260)
    lake(bag, -60, 520, 360, 110)
    # 玉泉山: twin peaks
    P1 = (-60, 60, 230, 330, 62)
    P2 = (-120, 330, 150, 150, 48)
    hill(bag, *P1, seed=3, rough=0.05)
    hill(bag, *P2, seed=4, rough=0.05)
    def zf(x, y):
        return max(hill_height(*P1, x, y), hill_height(*P2, x, y), 0.0)
    # 玉峰塔 on the summit
    top = zf(-60, 60)
    pagoda(bag, -60, 60, top - 1.0, levels=7, r0=6.0)
    label(col, mats, "玉峰塔", -60, 10, top + 1, 12)
    label(col, mats, "玉泉山", -250, 200, zf(-250, 200) + 1, 20)
    # temples on slopes
    for nm, x, y, w in [("华藏海", -60, -150, 30), ("香岩寺", 80, -60, 24), ("圣缘寺", -200, -40, 22), ("妙高寺", -120, 250, 20), ("仁育宫", 60, 200, 22)]:
        z = zf(x, y)
        hall(bag, x, y, z, w, w * 0.45, roof_key="yellow_tile", bays=5)
        label(col, mats, nm, x, y - w * 0.5 - 10, z + 0.5, 8)
    # 玉泉趵突 spring pavilion at south foot
    pond_rect(bag, 60, -230, 40, 26)
    pavilion(bag, 60, -230, 0.3, 7, roof_key="green_tile")
    label(col, mats, "玉泉趵突", 60, -262, 0.4, 9)
    # south palace zone
    scenic_group(bag, 60, -680, 0.0, 60, 40, roof_key="dark_stone", seed=5)
    for i, (nm, gx, gy) in enumerate([("廓然大公", -300, -660), ("芙蓉晴照", 330, -660), ("裂帛湖光", -470, -330), ("竹炉山房", 470, -300), ("清音斋", 420, 420), ("涵漪斋", -380, 420), ("峡雪琴音", -200, 660), ("风篁清听", 160, 660)]):
        scenic_group(bag, gx, gy, 0.0, 42, 34, roof_key="dark_stone", seed=10 + i)
        label(col, mats, nm, gx, gy - 28, 0.3, 9)
    top = island(bag, 40, -420, 40, 28, h=0.8)
    pavilion(bag, 40, -420, top, 8, roof_key="green_tile")
    bridge(bag, 40, -620, 40, -448, w=5, arch=1.0)
    trees_on(bag, rng, 170, -300, 200, -220, 470, zfun=zf, avoid=[(-60, 60, 30, 30), (-60, -150, 30, 20)], seed0=200)
    for k in range(24):
        willow(bag, -360 + k * 34, -630, 0.0, h=rng.uniform(7, 9), seed=400 + k)
    label(col, mats, "玉泉山静明园", 60, -800, 0.4, 26)
    bag.flush()
    cameras_save(f"{BASE}/jingmingyuan_yuquanshan/jingmingyuan_yuquanshan.blend", [
        ("Cam_JM_01_Aerial", (-1000, -1500, 950), (0, -50, 10), 30.0),
        ("Cam_JM_02_YuFengTa", (420, -760, 170), (-60, 60, 60), 34.0),
    ])

# ------------------------------------------------------------------ 香山静宜园
def build_jingyi():
    fc.clear_scene()
    mats = garden_materials()
    big_ground(mats)
    bag = new_bag("Jingyiyuan", "01_Jingyiyuan", mats)
    col = fc.get_or_create_collection("01_Jingyiyuan")
    rng = random.Random(1746)
    add_box(bag.get("grass"), 0, 0, -0.05, 1900, 1700, 0.2)
    peaks = [(-520, 120, 420, 520, 150), (-150, 380, 380, 360, 120), (-760, -260, 300, 300, 80), (60, 80, 260, 300, 60)]
    for i, p in enumerate(peaks):
        hill(bag, *p, seed=10 + i, rough=0.07)
    def zf(x, y):
        return max([hill_height(*p, x, y) for p in peaks] + [0.0])
    # garden wall enclosing east slope and foothill palace area
    wall_rect(bag, -1000, -800, 820, 800, h=4.0, gaps=[("E", -300, 30)])
    garden_gate(bag, 820, -300, 26, rot_z=math.radians(90), plaque="静宜园", col=col)
    # 勤政殿 court near east gate
    hall(bag, 720, -300, 0.0, 22, 9, roof_key="dark_stone", bays=5)
    hall(bag, 640, -300, 0.2, 36, 15, roof_key="dark_stone", bays=7, plaque="勤政殿", col=col, col_h=5.0)
    for s in (-1, 1):
        hall(bag, 680, -300 + s * 40, 0.2, 18, 7, roof_key="dark_stone", bays=3)
    # 二十八景, schematic groups on foothills
    spots = [("璎珞岩", 420, -120), ("绿云舫", 380, -300), ("虚朗斋", 470, -470), ("璎珞岩下", 300, -560),
             ("香山寺", 120, -40), ("洪光寺", -60, -260), ("来青轩", 40, 200), ("璎珞", 250, 120),
             ("碧云寺", 330, 420), ("昭庙", 500, 250), ("见心斋", 560, 20), ("玉华岫", 180, 520)]
    for i, (nm, gx, gy) in enumerate(spots):
        z = zf(gx, gy)
        if nm == "见心斋":
            pond_rect(bag, gx, gy, 46, 34)
            corridor(bag, [(gx - 30, gy - 24), (gx + 30, gy - 24), (gx + 30, gy + 24), (gx - 30, gy + 24), (gx - 30, gy - 24)], w=3.2)
            pavilion(bag, gx, gy, 0.3, 7, roof_key="green_tile", round_=True)
        elif nm == "昭庙":
            hall(bag, gx, gy - 20, z, 26, 12, roof_key="yellow_tile", bays=5)
            add_cylinder(bag.get("white_stupa"), gx, gy + 14, z + 9, 6, 4.5, 14, 16)
            add_cylinder(bag.get("gold"), gx, gy + 14, z + 18, 3.2, 0.3, 5, 12)
        elif nm == "碧云寺":
            for k in range(3):
                hall(bag, gx, gy - 30 + k * 26, z + k * 1.5, 34 - k * 4, 12, roof_key="dark_stone", bays=5)
            pagoda(bag, gx, gy + 50, z + 4, levels=7, r0=4.5)  # 金刚宝座塔 schematic
        else:
            scenic_group(bag, gx, gy, z, 40, 32, roof_key="dark_stone", seed=30 + i, trees=False)
        label(col, mats, nm, gx, gy - 30, z + 0.4, 9)
    # 香炉峰 summit rocks
    for k in range(5):
        rock(bag, -520 + rng.uniform(-20, 20), 120 + rng.uniform(-20, 20), zf(-520, 120) - 1, s=rng.uniform(6, 10), seed=60 + k)
    label(col, mats, "香炉峰", -520, 60, zf(-520, 60) + 2, 14)
    # streams / ponds at foot
    lake(bag, 600, -620, 120, 60)
    lake(bag, 650, 600, 100, 70)
    trees_on(bag, rng, 320, -980, 760, -760, 760, zfun=lambda x, y: max(zf(x, y), 1.2), avoid=[(gx, gy, 30, 26) for _, gx, gy in spots] + [(680, -300, 80, 70)], seed0=300, h=(7, 12))
    label(col, mats, "香山静宜园", 500, -860, 0.4, 28)
    bag.flush()
    cameras_save(f"{BASE}/jingyiyuan_xiangshan/jingyiyuan_xiangshan.blend", [
        ("Cam_JY_01_Aerial", (1500, -1700, 1100), (-100, 0, 30), 30.0),
        ("Cam_JY_02_EastSlope", (1250, -700, 260), (250, -50, 40), 32.0),
    ])

# ------------------------------------------------------------------ 北海（西苑）
def build_beihai():
    fc.clear_scene()
    mats = garden_materials()
    big_ground(mats)
    bag = new_bag("Beihai", "01_Beihai", mats)
    col = fc.get_or_create_collection("01_Beihai")
    rng = random.Random(1756)
    add_box(bag.get("grass"), 0, -80, -0.05, 1100, 1900, 0.2)
    wall_rect(bag, -540, -1020, 540, 860, h=5.0, gaps=[("S", 0, 30)])
    # 北海 lake
    lake(bag, -20, 120, 430, 560, segs=72)
    # 中海 / 南海 to the south (西苑三海)
    lake(bag, 0, -640, 260, 170)
    lake(bag, 20, -930, 200, 70)
    label(col, mats, "中海", 0, -640, 0.5, 18)
    label(col, mats, "南海", 20, -930, 0.5, 14)
    # 琼华岛
    IX, IY = -60, 40
    top = island(bag, IX, IY, 150, 130, h=1.4)
    hill(bag, IX, IY, 135, 115, 32, seed=8, rough=0.06, base=-3)
    def zf(x, y):
        return max(hill_height(IX, IY, 135, 115, 32, x, y), 1.4)
    # 白塔
    zt = zf(IX, IY)
    add_cylinder(bag.get("marble"), IX, IY, zt + 2.0, 24, 22, 4.0, 24)
    add_cylinder(bag.get("white_stupa"), IX, IY, zt + 7.0, 15, 13, 6.0, 24)
    add_ellipsoid(bag.get("white_stupa"), IX, IY, zt + 17.0, 13.5, 13.5, 11.0, sub=3)
    add_cylinder(bag.get("gold"), IX, IY, zt + 29.0, 4.0, 3.0, 3.0, 16)
    add_cylinder(bag.get("gold"), IX, IY, zt + 34.0, 2.6, 0.2, 7.0, 12)
    label(col, mats, "白塔", IX + 34, IY + 10, zt + 2, 12)
    # south slope: 永安寺
    for k, (dy, w) in enumerate([(-118, 24), (-92, 30), (-66, 26)]):
        y = IY + dy
        hall(bag, IX, y, max(1.4, zf(IX, y) * 0.5), w, 11, roof_key="yellow_tile", bays=5, plaque="永安寺" if k == 1 else None, col=col)
    # 漪澜堂 north shore of island, 阅古楼
    hall(bag, IX, IY + 112, 1.4, 50, 10, roof_key="yellow_tile", bays=9, plaque="漪澜堂", col=col)
    hall(bag, IX - 70, IY + 80, 1.4, 30, 9, roof_key="dark_stone", bays=5, rot_z=math.radians(30))
    label(col, mats, "琼华岛", IX, IY - 150, 0.5, 14)
    # bridge south from island to 团城 / south shore
    bridge(bag, IX, IY - 130, IX, -420, w=8, arch=2.0)
    # 团城
    add_cylinder(bag.get("red_wall"), IX, -450, 3.0, 34, 33, 6.0, 32)
    add_cylinder(bag.get("yellow_tile"), IX, -450, 6.2, 35, 35, 0.5, 32)
    hall(bag, IX, -450, 6.4, 22, 14, roof_key="yellow_tile", bays=5, plaque="承光殿", col=col)
    label(col, mats, "团城", IX, -495, 0.5, 10)
    # 五龙亭 north-west shore
    for i, x in enumerate([-330, -285, -240, -195, -150]):
        pavilion(bag, x, 560 - (abs(i - 2) * 14), 0.3, 11 if i == 2 else 8, roof_key="green_tile" if i % 2 else "yellow_tile", double=(i == 2))
        add_box(bag.get("marble"), x, 540 - (abs(i - 2) * 14), 0.4, 4, 30, 0.5)
    corridor(bag, [(-330, 575), (-150, 575)], w=3.4)
    label(col, mats, "五龙亭", -240, 610, 0.5, 11)
    # north shore: 西天梵境, 大西天, 阐福寺, 小西天
    for i, (nm, gx, gy) in enumerate([("西天梵境", -20, 740), ("大西天", -150, 740), ("阐福寺", 120, 745), ("小西天", 250, 700)]):
        scenic_group(bag, gx, gy, 0.0, 56, 46, roof_key="yellow_tile", seed=20 + i)
        label(col, mats, nm, gx, gy - 36, 0.3, 9)
    # 小西天 square island pavilion in pond
    pond_rect(bag, 250, 640, 70, 50)
    top2 = island(bag, 250, 640, 22, 18, h=0.8)
    pavilion(bag, 250, 640, top2, 12, roof_key="yellow_tile", double=True)
    # east shore: 画舫斋, 濠濮间, 蚕坛
    pond_rect(bag, 440, 200, 50, 40)
    scenic_group(bag, 440, 200, 0.0, 80, 70, roof_key="dark_stone", seed=31, trees=False)
    label(col, mats, "画舫斋", 440, 150, 0.3, 9)
    scenic_group(bag, 450, -60, 0.0, 50, 40, roof_key="dark_stone", seed=32)
    label(col, mats, "濠濮间", 450, -95, 0.3, 9)
    scenic_group(bag, 400, -300, 0.0, 60, 50, roof_key="dark_stone", seed=33)
    label(col, mats, "先蚕坛", 400, -340, 0.3, 9)
    # 九龙壁 north of east shore? 九龙壁 is on north shore east side
    add_box(bag.get("marble"), 330, 690, 0.6, 30, 4, 1.2)
    add_box(bag.get("glazed_multi"), 330, 690, 3.4, 28, 1.6, 4.4)
    add_curved_roof(bag.get("yellow_tile"), bag.get("yellow_ridge"), 330, 690, 5.7, 31, 4.5, 26, 1.2, nx=6, ny=3, corner_upturn=0.3)
    label(col, mats, "九龙壁", 330, 672, 0.4, 8)
    # west shore: 静心斋
    pond_rect(bag, -450, 250, 50, 36)
    scenic_group(bag, -450, 250, 0.0, 80, 70, roof_key="dark_stone", seed=34, trees=False)
    label(col, mats, "静心斋", -450, 200, 0.3, 9)
    scenic_group(bag, -450, -100, 0.0, 50, 40, roof_key="dark_stone", seed=35)
    # 琼岛春阴 stele? skip
    trees_on(bag, rng, 70, IX - 120, IX + 120, IY - 110, IY + 100, zfun=zf, avoid=[(IX, IY, 40, 40), (IX, IY - 95, 30, 40)], seed0=400)
    for k in range(40):
        a = rng.uniform(0, 2 * math.pi)
        wx = -20 + math.cos(a) * 455; wy = 120 + math.sin(a) * 585
        if -520 < wx < 520 and -1000 < wy < 840 and wy < 660:
            willow(bag, wx, wy, 0.0, h=rng.uniform(7, 9), seed=500 + k)
    label(col, mats, "北海（西苑）", 0, -1060, 0.4, 28)
    label(col, mats, "北海", 200, 300, 0.5, 26)
    bag.flush()
    cameras_save(f"{BASE}/beihai_xiyuan/beihai_xiyuan.blend", [
        ("Cam_BH_01_Aerial", (-900, -1700, 1100), (0, -80, 0), 30.0),
        ("Cam_BH_02_Qionghuadao", (-420, -520, 150), (-60, 60, 25), 32.0),
        ("Cam_BH_03_NorthShore", (-420, 380, 130), (60, 700, 5), 30.0),
    ])

which = sys.argv[-1] if len(sys.argv) > 1 else "all"
import os
for d in ["changchunyuan", "jingmingyuan_yuquanshan", "jingyiyuan_xiangshan", "beihai_xiyuan"]:
    os.makedirs(f"{BASE}/{d}", exist_ok=True)
if which in ("all", "cc"): build_changchun()
if which in ("all", "jm"): build_jingming()
if which in ("all", "jy"): build_jingyi()
if which in ("all", "bh"): build_beihai()
