
from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont

V4 = "/workspace/Qing_Imperial_Palace/refine/v4"
os.makedirs(f"{V4}/comparisons", exist_ok=True)

font_path = str(Path(__file__).resolve().parents[4] / "fonts" / "NotoSerifCJK-Bold.ttc")
f_title = ImageFont.truetype(font_path, 26)
f_sub = ImageFont.truetype(font_path, 18)

SHEETS = [
    ("compare_01_lakes_shores.png", "v4 对比 1/4：自然湖岸线（告别规则圆/椭圆）", [
        ("承德避暑山庄·湖区", "chengde_bishushanzhuang", "Cam_CD_03_Lakes"),
        ("圆明园·福海", "yuanmingyuan", "Cam_YM_03_Fuhai"),
        ("玉泉山静明园·鸟瞰", "jingmingyuan_yuquanshan", "Cam_JM_01_Aerial"),
    ]),
    ("compare_02_trees_and_flowers.png", "v4 对比 2/4：高低错落树木 + 空地补植树丛/灌木 + 园林花卉", [
        ("清漪园·万寿山前山", "qingyiyuan", "Cam_QY_02_FrontHill"),
        ("香山静宜园·东坡园林", "jingyiyuan_xiangshan", "Cam_JY_02_EastSlope"),
        ("北海西苑·琼华岛", "beihai_xiyuan", "Cam_BH_02_Qionghuadao"),
    ]),
    ("compare_03_buildings_and_bridges.png", "v4 对比 3/4：独立建筑细化（屋脊/宝顶/瓦垄/斗拱/匾额/窗格）+ 桥岛完好", [
        ("圆明园·九州清晏", "yuanmingyuan", "Cam_YM_02_Jiuzhou"),
        ("畅春园·淡宁居", "changchunyuan", "Cam_CC_02_Danningju"),
        ("清漪园·十七孔桥与廓如亭", "qingyiyuan", "Cam_QY_03_Lake_Bridge"),
    ]),
    ("compare_04_imperial_gardens_jingshan.png", "v4 对比 4/4：宫内花园/景山/南苑空地补植与花卉", [
        ("紫禁城·御花园", "forbidden_city_with_gardens", "Cam_06_Imperial_Garden"),
        ("景山与皇城·景山五峰", "jingshan_huangcheng_beijing", "Cam_SB_03_Jingshan"),
        ("南苑·旧衙门行宫与林地", "nanyuan", "Cam_NY_03_Jiuyamen"),
    ]),
]

W, H = 720, 405
PAD = 18
HDR = 56
ROW_HDR = 30

for out_name, title, rows in SHEETS:
    cw = W * 2 + PAD * 3
    ch = HDR + len(rows) * (H + ROW_HDR + PAD) + PAD
    canvas = Image.new("RGB", (cw, ch), (244, 242, 236))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, cw, HDR], fill=(42, 46, 52))
    draw.text((PAD, 14), title, fill=(250, 248, 242), font=f_title)
    for idx, (label, sc, cam) in enumerate(rows):
        y0 = HDR + PAD + idx * (H + ROW_HDR + PAD)
        draw.text((PAD, y0 + 2), f"{label}  —  v3 优化前 (Before)", fill=(70, 72, 78), font=f_sub)
        draw.text((W + PAD * 2, y0 + 2), f"{label}  —  v4 优化后 (After)", fill=(28, 92, 54), font=f_sub)
        im_b = Image.open(f"{V4}/before_renders/{sc}/{cam}.png").convert("RGB").resize((W, H), Image.LANCZOS)
        im_a = Image.open(f"{V4}/stage/{sc}/{cam}.png").convert("RGB").resize((W, H), Image.LANCZOS)
        canvas.paste(im_b, (PAD, y0 + ROW_HDR))
        canvas.paste(im_a, (W + PAD * 2, y0 + ROW_HDR))
    canvas.save(f"{V4}/comparisons/{out_name}", optimize=True)
    print("WROTE", out_name)
