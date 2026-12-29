# 圆明三园 schematic model: 圆明园 + 长春园 + 绮春园 (1780, Qianlong era)
import sys, math, random
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/gardens")
from garden_kit import *
import garden_kit as gk

OUT = "/workspace/Qing_Imperial_Palace/gardens/yuanmingyuan/yuanmingyuan.blend"

def build():
    fc.clear_scene()
    mats = garden_materials()
    big_ground(mats)
    bag = new_bag("Yuanmingyuan", "01_Yuanmingyuan", mats)
    col = fc.get_or_create_collection("01_Yuanmingyuan")
    rng = random.Random(1780)

    # Site: lawn inside walls. 圆明园 west, 长春园 east, 绮春园 southeast.
    # Coordinates schematic, metres, +X east +Y north.
    add_box(bag.get("grass"), -330, 60, -0.05, 1560, 1700, 0.2)     # 圆明园
    add_box(bag.get("grass"), 800, 300, -0.05, 700, 1220, 0.2)      # 长春园
    add_box(bag.get("grass"), 790, -640, -0.05, 720, 640, 0.2)      # 绮春园

    # ---------- 圆明园 walls ----------
    wall_rect(bag, -1100, -780, 440, 900, gaps=[("S", -420, 40), ("E", 150, 18)])
    garden_gate(bag, -420, -780, 30, plaque="大宫门", col=col)
    # outer court offices flanking the south gate
    for s in (-1, 1):
        for k in range(4):
            add_box(bag.get("red_wall"), -420 + s * (70 + k * 42), -830, 1.8, 34, 9, 3.6)
            add_curved_roof(bag.get("dark_stone"), bag.get("dark_stone"), -420 + s * (70 + k * 42), -830, 3.7, 38, 13, 26, 2.0, nx=6, ny=3, corner_upturn=0.3)
    pond_rect(bag, -420, -900, 150, 40)  # 前湖外人工湖

    # 出入贤良门 + 正大光明殿
    hall(bag, -420, -700, 0.0, 26, 9, roof_key="yellow_tile", bays=5, plaque="出入贤良门", col=col)
    z = add_marble_terrace(bag, -420, -630, 0.0, 52, 30, tiers=1, tier_h=1.4, stairs_south=True, detail="low")
    hall(bag, -420, -630, z, 42, 20, roof_key="yellow_tile", bays=7, plaque="正大光明", col=col, col_h=5.6)
    for s in (-1, 1):
        hall(bag, -420 + s * 40, -640, 0.2, 18, 7, roof_key="dark_stone", bays=5, rot_z=math.radians(90))
    # 勤政亲贤 east of 正大光明
    scenic_group(bag, -290, -640, 0.0, 40, 34, roof_key="dark_stone", seed=3)

    # 前湖
    lake(bag, -420, -520, 120, 55)

    # ---------- 九洲: 后湖 and nine islands ----------
    lake(bag, -420, -300, 190, 150)
    islands = [
        ("九州清晏", -420, -395, 62, 34),
        ("镂月开云", -300, -380, 40, 28),
        ("天然图画", -235, -300, 36, 40),
        ("碧桐书院", -250, -205, 38, 30),
        ("慈云普护", -350, -160, 42, 30),
        ("上下天光", -480, -160, 44, 30),
        ("杏花春馆", -585, -215, 42, 34),
        ("坦坦荡荡", -600, -320, 38, 34),
        ("茹古涵今", -540, -395, 38, 28),
    ]
    for i, (nm, ix, iy, rx, ry) in enumerate(islands):
        top = island(bag, ix, iy, rx, ry, h=0.8)
        if nm == "九州清晏":
            hall(bag, ix, iy + 6, top, 34, 14, roof_key="yellow_tile", bays=5, plaque="九州清晏", col=col, col_h=5.0)
            hall(bag, ix, iy - 12, top, 26, 10, roof_key="yellow_tile", bays=5)
            for s in (-1, 1):
                hall(bag, ix + s * 30, iy - 2, top, 14, 6, roof_key="dark_stone", bays=3, rot_z=math.radians(90))
        else:
            scenic_group(bag, ix, iy, top, rx * 1.25, ry * 1.2, roof_key="dark_stone", seed=10 + i, trees=False)
        label(col, mats, nm, ix, iy - ry - 12, top + 0.3, 11.0)
        for k in range(3):
            a = rng.uniform(0, 2 * math.pi)
            add_cypress_tree(bag, ix + math.cos(a) * rx * 0.8, iy + math.sin(a) * ry * 0.8, top, height=rng.uniform(8, 11), seed=50 + i * 3 + k)
    # bridges between islands (schematic)
    bridge(bag, -420, -450, -420, -560, w=5, arch=0.6)  # 前湖 -> 九州
    bridge(bag, -360, -395, -340, -385, w=4, arch=0.5)
    bridge(bag, -560, -160, -520, -160, w=4, arch=0.5)

    # surrounding scenic groups of 九州
    for i, (nm, gx, gy) in enumerate([
        ("山高水长", -880, -520), ("万方安和", -820, -250), ("武陵春色", -800, -60),
        ("濂溪乐处", -760, 120), ("汇芳书院", -640, 200), ("月地云居", -520, 250),
    ]):
        scenic_group(bag, gx, gy, 0.0, 44, 36, roof_key="dark_stone", seed=30 + i)
        label(col, mats, nm, gx, gy - 30, 0.3, 10.0)
    # 万方安和: swastika-plan hall on the water (卍字殿)
    lake(bag, -820, -330, 70, 45)
    top = island(bag, -820, -330, 30, 26, h=0.5)
    for (dx, dy, sx, sy) in [(0, 0, 10, 34), (0, 0, 34, 10), (-12, 12, 10, 14), (12, 12, 10, 14), (-12, -12, 14, 10), (12, -12, 14, 10)]:
        add_box(bag.get("red_wood"), -820 + dx, -330 + dy, top + 2.0, sx, sy, 4.0)
        add_box(bag.get("dark_stone"), -820 + dx, -330 + dy, top + 4.6, sx + 2.5, sy + 2.5, 1.2)

    # northwest small gardens
    for i, (nm, gx, gy) in enumerate([
        ("鸿慈永祜", -900, 330), ("日天琳宇", -780, 380), ("文源阁", -640, 400),
        ("澹泊宁静", -900, 560), ("映水兰香", -760, 600), ("水木明瑟", -600, 560), ("舍卫城", -440, 520),
    ]):
        scenic_group(bag, gx, gy, 0.0, 42, 34, roof_key="dark_stone", seed=40 + i)
        label(col, mats, nm, gx, gy - 28, 0.3, 10.0)
    # 舍卫城 small square city wall
    wall_rect(bag, -480, 480, -400, 560, h=5.0, t=2.2, gaps=[("S", -440, 8)])

    # ---------- 福海 ----------
    lake(bag, 120, 60, 290, 300)
    # 蓬岛瑶台 three islands
    for i, (dx, dy, r) in enumerate([(0, 20, 34), (-52, -30, 24), (52, -30, 24)]):
        top = island(bag, 120 + dx, 60 + dy, r, r * 0.85, h=0.8)
        if i == 0:
            hall(bag, 120 + dx, 60 + dy, top, 22, 12, roof_key="yellow_tile", bays=5, plaque="蓬岛瑶台", col=col)
        else:
            pavilion(bag, 120 + dx, 60 + dy, top, 8.0, roof_key="green_tile")
    bridge(bag, 120, 82, 120, 30 - 0, w=3.5, arch=0.4)
    label(col, mats, "福海", 120, 250, 0.4, 26.0)
    # shores of 福海
    for i, (nm, gx, gy) in enumerate([
        ("平湖秋月", -200, 200), ("苏堤春晓", -210, 20), ("澡身浴德", -190, -160),
        ("曲院风荷", 60, -290), ("坐石临流", 250, -280), ("西峰秀色", 380, -120),
        ("廓然大公", 400, 80), ("方壶胜境", 360, 300), ("涵虚朗鉴", 150, 400),
        ("接秀山房", -40, 400), ("别有洞天", -200, 360),
    ]):
        scenic_group(bag, gx, gy, 0.0, 40, 32, roof_key="dark_stone", seed=60 + i)
        label(col, mats, nm, gx, gy - 26, 0.3, 9.0)
    lotus_patch(bag, 20, -200, 50, seed=5, n=30)
    lotus_patch(bag, 250, 150, 45, seed=6, n=24)

    # ---------- northern strip (北远山村) ----------
    lake(bag, -330, 740, 680, 55)
    for i, (nm, gx) in enumerate([("鱼跃鸢飞", -900), ("北远山村", -680), ("多稼如云", -460), ("四宜书屋", -240), ("紫碧山房", -20), ("天宇空明", 200)]):
        gy = 830 if i % 2 == 0 else 650
        scenic_group(bag, gx, gy, 0.0, 40, 30, roof_key="dark_stone", seed=80 + i)
        label(col, mats, nm, gx, gy - 24, 0.3, 9.0)
    for k in range(26):
        willow(bag, -980 + k * 52, 690 if k % 2 else 800, 0.0, h=rng.uniform(7, 9), seed=200 + k)

    # low earth hills scattered (堆山)
    for i, (hx, hy, rx, ry, hh) in enumerate([
        (-880, -380, 60, 40, 7), (-700, -120, 50, 60, 8), (-860, 180, 55, 45, 6),
        (-560, 330, 50, 36, 6), (-250, 470, 70, 40, 7), (420, 220, 40, 60, 6),
        (-1000, -650, 50, 40, 5), (380, -200, 36, 50, 5), (-640, -640, 60, 40, 5),
    ]):
        hill(bag, hx, hy, rx, ry, hh, seed=300 + i)

    # ---------- 长春园 ----------
    wall_rect(bag, 450, -300, 1150, 900, gaps=[("S", 800, 30), ("W", 150, 18), ("S", 520, 14)])
    garden_gate(bag, 800, -300, 24, plaque="长春园", col=col)
    lake(bag, 800, -80, 250, 150)  # southern water
    hall(bag, 800, -230, 0.0, 30, 12, roof_key="yellow_tile", bays=7)  # 澹怀堂
    bridge(bag, 720, -150, 720, 10, w=6, arch=1.0)  # 长春桥
    # 含经堂 group
    scenic_group(bag, 800, 150, 0.0, 70, 60, roof_key="yellow_tile", seed=90)
    hall(bag, 800, 175, 0.3, 40, 16, roof_key="yellow_tile", bays=7, plaque="含经堂", col=col, col_h=5.2)
    hall(bag, 800, 215, 0.3, 36, 14, roof_key="yellow_tile", bays=7)  # 淳化轩
    label(col, mats, "长春园", 800, -20, 0.5, 24.0)
    scenic_group(bag, 640, 150, 0.0, 46, 40, roof_key="dark_stone", seed=91)  # 思永斋
    scenic_group(bag, 980, 170, 0.0, 44, 40, roof_key="dark_stone", seed=92)  # 玉玲珑馆
    scenic_group(bag, 1060, 420, 0.0, 44, 40, roof_key="dark_stone", seed=93)  # 狮子林
    for k in range(8):
        rock(bag, 1040 + (k % 4) * 9, 400 + (k // 4) * 10, 0.0, s=rng.uniform(2.5, 4.0), seed=400 + k)
    lake(bag, 800, 420, 200, 110)
    # 海岳开襟: round stone terrace in lake with pavilion
    add_cylinder(bag.get("marble"), 660, 420, 1.6, 16, 15, 3.2, 24)
    pavilion(bag, 660, 420, 3.2, 12, roof_key="yellow_tile", round_=True)
    label(col, mats, "海岳开襟", 660, 395, 3.6, 9.0)
    scenic_group(bag, 960, 520, 0.0, 40, 32, roof_key="dark_stone", seed=94)
    # 多宝琉璃塔
    tx, ty = 560, 560
    add_box(bag.get("marble"), tx, ty, 0.8, 12, 12, 1.6)
    mx, my = 640, 830
    for k in range(5):
        sx = 84 - k * 15; sy = 56 - k * 10
        for syy in (-1, 1):
            add_box(bag.get("grey_stone"), mx, my + syy * sy * 0.5, 0.7, sx, 1.0, 1.4)
        for sxx in (-1, 1):
            add_box(bag.get("grey_stone"), mx + sxx * sx * 0.5, my, 0.7, 1.0, sy, 1.4)
    pavilion(bag, mx, my, 0.0, 5.0, roof_key="grey_stone", round_=True)
    label(col, mats, "万花阵", mx, my + 45, 0.3, 8.0)
    western_building(bag, 800, 770, 46, 20, 13, wings=True)    # 海晏堂
    label(col, mats, "海晏堂", 800, 725, 0.3, 8.0)
    fountain(bag, 800, 725, 8)
    western_building(bag, 950, 790, 36, 18, 14, wings=True)    # 远瀛观
    label(col, mats, "远瀛观", 950, 830, 0.3, 8.0)
    # 大水法 fountain south of 远瀛观: niche + pool
    add_box(bag.get("grey_stone"), 950, 760, 6.0, 16, 2.5, 12)
    add_box(bag.get("marble"), 950, 758, 11.5, 18, 3.2, 1.2)
    pond_rect(bag, 950, 735, 30, 18)
    fountain(bag, 950, 735, 5)
    label(col, mats, "大水法", 950, 712, 0.3, 8.0)
    # 线法山 & 线法墙
    hill(bag, 1070, 770, 26, 22, 9, seed=77, key="hill")
    pavilion(bag, 1070, 770, 8.2, 6.0, roof_key="green_tile", round_=True)
    for k in range(5):
        add_box(bag.get("grey_stone"), 1120, 720 + k * 22, 3.0, 1.2, 16, 6.0)
    label(col, mats, "西洋楼", 800, 880, 0.4, 16.0)

    # ---------- 绮春园 ----------
    wall_rect(bag, 440, -950, 1150, -310, gaps=[("S", 1000, 26), ("N", 520, 14)])
    garden_gate(bag, 1000, -950, 22, plaque="绮春园宫门", col=col)
    lake(bag, 640, -560, 150, 110)
    lake(bag, 960, -520, 110, 90)
    lake(bag, 760, -820, 90, 55)
    # palace zone southeast: 迎晖殿、中和堂、敷春堂
    hall(bag, 1000, -890, 0.0, 24, 9, roof_key="yellow_tile", bays=5, plaque="迎晖殿", col=col)
    hall(bag, 1000, -840, 0.0, 28, 11, roof_key="yellow_tile", bays=5)
    hall(bag, 1000, -790, 0.0, 32, 13, roof_key="yellow_tile", bays=7, plaque="敷春堂", col=col)
    for s in (-1, 1):
        hall(bag, 1000 + s * 34, -840, 0.0, 16, 6, roof_key="dark_stone", bays=3, rot_z=math.radians(90))
    top = island(bag, 960, -520, 26, 22, h=0.7)  # 凤麟洲
    pavilion(bag, 960, -520, top, 8, roof_key="green_tile")
    label(col, mats, "凤麟洲", 960, -555, 1.0, 8.0)
    pavilion(bag, 760, -820, 0.2, 7, roof_key="green_tile", round_=True)  # 鉴碧亭 area
    for i, (nm, gx, gy) in enumerate([
        ("展诗应律", 800, -640), ("春泽斋", 560, -720), ("清夏堂", 880, -700),
        ("含晖楼", 520, -420), ("畅和堂", 560, -880), ("澄心堂", 700, -380), ("正觉寺", 1080, -400),
    ]):
        scenic_group(bag, gx, gy, 0.0, 38, 30, roof_key="dark_stone", seed=110 + i)
        label(col, mats, nm, gx, gy - 24, 0.3, 8.0)
    for i, (hx, hy) in enumerate([(500, -600), (860, -880), (1100, -600), (700, -470)]):
        hill(bag, hx, hy, 40, 30, 5.5, seed=500 + i)
    label(col, mats, "绮春园", 800, -600, 0.5, 22.0)
    label(col, mats, "圆明园", -420, -470, 0.5, 26.0)

    # trees along walls and shores
    for k in range(60):
        x = rng.uniform(-1060, 400); y = rng.choice([rng.uniform(-760, -700), rng.uniform(860, 890)])
        add_cypress_tree(bag, x, y, 0.0, height=rng.uniform(8, 12), seed=600 + k)
    for k in range(40):
        a = rng.uniform(0, 2 * math.pi)
        wx = 120 + math.cos(a) * 310; wy = 60 + math.sin(a) * 320
        if -1100 < wx < 430:
            willow(bag, wx, wy, 0.0, h=rng.uniform(7, 9.5), seed=700 + k)

    bag.flush()
    setup_scene_look()
    add_camera("Cam_YM_01_Aerial", (-1250, -1750, 1150), (20, -20, 0), 30.0)
    add_camera("Cam_YM_02_Jiuzhou", (-760, -820, 260), (-420, -320, 0), 30.0)
    add_camera("Cam_YM_03_Fuhai", (-260, -520, 300), (140, 80, 0), 30.0)
    add_camera("Cam_YM_04_Xiyanglou", (790, 470, 150), (800, 780, 4), 26.0)
    add_camera("Cam_YM_05_Qichunyuan", (800, -1350, 330), (800, -640, 0), 30.0)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, len(bpy.data.objects))

build()
