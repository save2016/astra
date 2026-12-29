# 清漪园（今颐和园）schematic model, Qianlong-era layout (c. 1780)
import sys, math, random
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/gardens")
from garden_kit import *
import garden_kit as gk

OUT = "/workspace/Qing_Imperial_Palace/gardens/qingyiyuan/qingyiyuan.blend"

# 万寿山 main hill
HX, HY, HRX, HRY, HH = -40.0, 330.0, 560.0, 230.0, 58.0

def hz(x, y):
    return max(0.0, hill_height(HX, HY, HRX, HRY, HH, x, y))

def build():
    fc.clear_scene()
    mats = garden_materials()
    big_ground(mats, 10000)
    bag = new_bag("Qingyiyuan", "01_Qingyiyuan", mats)
    col = fc.get_or_create_collection("01_Qingyiyuan")
    rng = random.Random(1764)

    # land base
    add_box(bag.get("grass"), 0, 0, -0.05, 2100, 1900, 0.2)
    # 昆明湖: large lake south of the hill, plus west lakes beyond 西堤
    lake(bag, 60, -330, 760, 470, segs=72)
    # 西堤 from north shore to south shore, slightly west
    dx0, dx1 = -330, -420
    # dike as elongated island strip
    for i in range(24):
        t = i / 23
        x = dx0 + (dx1 - dx0) * t
        y = 120 - t * 880
        add_ellipse(bag.get("lawn"), x, y, 0.35, 16, 26, 0.7, 16)
    # six bridges on west堤 (schematic arched)
    for i, t in enumerate([0.12, 0.27, 0.42, 0.56, 0.70, 0.85]):
        x = dx0 + (dx1 - dx0) * t
        y = 120 - t * 880
        bridge(bag, x - 4, y - 26, x + 4, y + 26, w=7, arch=1.6 if i != 3 else 3.2)
    label(col, mats, "西堤", -470, -300, 0.6, 16)

    # 万寿山
    hill(bag, HX, HY, HRX, HRY, HH, seed=5, rough=0.04)
    label(col, mats, "万寿山", HX - 300, HY + 150, hz(HX - 300, HY + 150) + 1.0, 26)

    # south foot of hill: 长廊 along the shore, east-west, slightly curved
    pts = []
    for i in range(25):
        x = -520 + i * 42
        y = 95 + 18 * math.sin(math.pi * i / 24)
        pts.append((x, y))
    corridor(bag, pts, w=5.0, z0=0.2, roof_key="dark_stone")
    # four pavilions on the corridor
    for x in (-400, -190, 60, 270):
        pavilion(bag, x, 96, 0.2, 8.0, roof_key="yellow_tile", double=True)
    label(col, mats, "长廊", -60, 50, 0.5, 16)

    # central axis of front hill: 大报恩延寿寺 (predecessor of 排云殿) and 佛香阁
    ax = -40
    hall(bag, ax, 125, 0.3, 30, 11, roof_key="yellow_tile", bays=5, plaque="大报恩延寿寺", col=col)
    z1 = hz(ax, 175)
    hall(bag, ax, 175, z1, 40, 16, roof_key="yellow_tile", bays=7, double=True, col_h=5.4)
    for s in (-1, 1):
        hall(bag, ax + s * 42, 165, hz(ax + s * 42, 165), 18, 8, roof_key="yellow_tile", bays=3, rot_z=math.radians(90))
    # stone terrace for 佛香阁
    fx, fy = ax, 250
    fz = hz(fx, fy)
    add_box(bag.get("dark_stone"), fx, fy, fz * 0.5 + 1.0, 46, 40, fz + 2.0)
    top = fz + 2.0
    # octagonal three-storey 佛香阁 (Qianlong original)
    for k, (r, h) in enumerate([(15, 7.0), (12.5, 6.2), (10, 5.6)]):
        zb = top + sum([7.0, 6.2, 5.6][:k]) + k * 1.6
        add_cylinder(bag.get("red_wood"), fx, fy, zb + h * 0.5, r * 0.72, r * 0.68, h, 8)
        for i in range(8):
            a = math.pi / 8 + i * math.pi / 4
            add_cylinder(bag.get("red_wood"), fx + math.cos(a) * r * 0.78, fy + math.sin(a) * r * 0.78, zb + h * 0.5, 0.35, 0.32, h, 8)
        add_cylinder(bag.get("yellow_tile"), fx, fy, zb + h + 0.8, r * 1.15, r * 0.55, 1.8, 8)
    add_cylinder(bag.get("gold"), fx, fy, top + 7 + 6.2 + 5.6 + 4.8 + 2.2, 1.2, 0.1, 3.0, 8)
    label(col, mats, "佛香阁", fx + 40, fy - 30, top + 1, 12)

    # 智慧海 on summit: beamless hall
    sx, sy = ax, 345
    sz = hz(sx, sy)
    add_box(bag.get("glazed_multi"), sx, sy, sz + 4.0, 26, 14, 8.0)
    add_curved_roof(bag.get("yellow_tile"), bag.get("yellow_ridge"), sx, sy, sz + 8.2, 30, 18, 16, 3.0, nx=8, ny=4, corner_upturn=0.5)
    label(col, mats, "智慧海", sx, sy + 22, sz + 1, 10)

    # rear hill 后溪河 and 苏州街 schematic
    lake(bag, -40, 640, 520, 45, segs=48)
    for i in range(14):
        x = -420 + i * 60
        hall(bag, x, 600 if i % 2 == 0 else 685, 0.1, 16, 7, roof_key="dark_stone", bays=3)
    label(col, mats, "后溪河", 300, 640, 0.5, 14)

    # 惠山园 (later 谐趣园) northeast
    pond_rect(bag, 560, 250, 70, 50)
    corridor(bag, [(515, 215), (605, 215), (605, 285), (515, 285), (515, 215)], w=3.6, z0=0.1)
    hall(bag, 560, 300, 0.1, 24, 9, roof_key="dark_stone", bays=5, plaque="惠山园", col=col)
    pavilion(bag, 520, 250, 0.2, 6, roof_key="green_tile")
    label(col, mats, "惠山园", 560, 190, 0.4, 11)

    # 石舫 at west end of long corridor
    add_box(bag.get("marble"), -560, 80, 0.9, 34, 9, 1.6)
    hall(bag, -560, 80, 1.6, 22, 7, roof_key="dark_stone", bays=3)
    pavilion(bag, -548, 80, 6.0, 6, roof_key="dark_stone")
    label(col, mats, "石舫", -560, 55, 0.5, 9)

    # 南湖岛 and 十七孔桥
    top = island(bag, 40, -520, 70, 60, h=1.2)
    hall(bag, 40, -490, top, 26, 14, roof_key="yellow_tile", bays=5, double=True, plaque="望蟾阁", col=col, col_h=6.5)
    hall(bag, 40, -545, top, 20, 10, roof_key="dark_stone", bays=3, plaque="龙王庙", col=col)
    label(col, mats, "南湖岛", 40, -600, 0.5, 12)
    # 十七孔桥 from island east to east dike
    bridge(bag, 105, -520, 470, -560, w=9, arch=9.0)
    # arches suggestion: piers
    pavilion(bag, 490, -565, 0.3, 16, roof_key="yellow_tile", round_=True, double=True)  # 廓如亭
    label(col, mats, "十七孔桥", 290, -600, 0.6, 12)
    # 铜牛
    add_box(bag.get("bronze"), 520, -520, 1.4, 4.5, 2.0, 2.2)
    add_cylinder(bag.get("bronze"), 522.5, -520, 2.6, 0.7, 0.5, 1.2, 8)

    # east dike
    add_box(bag.get("lawn"), 700, -300, 0.25, 40, 820, 0.5)
    # 东宫门
    garden_gate(bag, 760, -120, 28, rot_z=math.radians(90), plaque="东宫门", col=col)
    hall(bag, 700, -60, 0.3, 30, 14, roof_key="grey_stone" if "grey_stone" in mats else "dark_stone", bays=5)
    label(col, mats, "勤政殿一带", 640, -20, 0.5, 10)
    # 文昌阁 southeast gate
    add_box(bag.get("red_wall"), 700, -700, 5.0, 26, 22, 10)
    pavilion(bag, 700, -700, 10.0, 12, roof_key="yellow_tile", double=True)
    label(col, mats, "文昌阁", 700, -735, 0.5, 10)

    # west islands: 团城岛, 藻鉴堂
    top = island(bag, -600, -250, 40, 36, h=0.9)
    hall(bag, -600, -250, top, 18, 10, roof_key="dark_stone", bays=3)
    label(col, mats, "团城岛", -600, -300, 0.5, 9)
    top = island(bag, -640, -560, 46, 34, h=0.9)
    hall(bag, -640, -560, top, 20, 10, roof_key="dark_stone", bays=3)
    label(col, mats, "藻鉴堂", -640, -610, 0.5, 9)

    # garden walls: east and north; south shore low
    wall_rect(bag, -1000, -900, 820, 820, h=4.0, t=1.6, gaps=[("E", -120, 30), ("S", 700, 24)])

    # trees on hill and shores
    for k in range(160):
        x = rng.uniform(-560, 480); y = rng.uniform(140, 540)
        z = hz(x, y)
        if z < 1.0:
            continue
        # avoid axis buildings
        if abs(x - ax) < 40 and 110 < y < 370:
            continue
        add_cypress_tree(bag, x, y, z - 0.3, height=rng.uniform(7, 11), seed=900 + k)
    for k in range(40):
        willow(bag, -500 + k * 26, 70, 0.1, h=rng.uniform(6.5, 8.5), seed=1200 + k)
    for k in range(30):
        willow(bag, 690, -680 + k * 26, 0.4, h=rng.uniform(6.5, 8.5), seed=1300 + k)

    label(col, mats, "清漪园（今颐和园）", 60, -860, 0.5, 30)
    label(col, mats, "昆明湖", 200, -250, 0.5, 28)

    bag.flush()
    setup_scene_look()
    add_camera("Cam_QY_01_Aerial", (-1500, -1900, 1200), (0, -50, 0), 30.0)
    add_camera("Cam_QY_02_FrontHill", (-260, -330, 95), (-40, 250, 28), 32.0)
    add_camera("Cam_QY_03_Lake_Bridge", (620, -1050, 160), (120, -480, 5), 30.0)
    add_camera("Cam_QY_04_WestDyke", (-980, -700, 220), (-450, -250, 0), 30.0)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, len(bpy.data.objects))

build()
