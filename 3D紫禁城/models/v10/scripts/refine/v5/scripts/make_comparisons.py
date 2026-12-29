from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont

BEFORE = "/workspace/Qing_Imperial_Palace/refine/v4/before_stills"
AFTER  = "/workspace/Qing_Imperial_Palace/refine/v5/renders"
OUT    = "/workspace/Qing_Imperial_Palace/refine/v5/comparisons"
os.makedirs(OUT, exist_ok=True)

FONT_PATH = str(Path(__file__).resolve().parents[4] / "fonts" / "NotoSerifCJK-Bold.ttc")
font_title = ImageFont.truetype(FONT_PATH, 28) if os.path.exists(FONT_PATH) else ImageFont.load_default()
font_sub   = ImageFont.truetype(FONT_PATH, 20) if os.path.exists(FONT_PATH) else ImageFont.load_default()

def load_fit(path, w, h):
    im = Image.open(path).convert("RGB")
    return im.resize((w, h), Image.Resampling.LANCZOS)

def make_sheet(out_name, title, rows):
    # rows: list of (label, before_rel, after_rel)
    cw, ch = 840, 472
    pad = 18
    hdr = 56
    rh = 32
    W = pad * 3 + cw * 2
    H = hdr + len(rows) * (rh + ch + pad) + pad
    canvas = Image.new("RGB", (W, H), (24, 26, 30))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 14), title, fill=(245, 240, 225), font=font_title)

    y = hdr
    for label, b_rel, a_rel in rows:
        draw.text((pad, y + 4), f"{label} — 改前 (v3)", fill=(200, 205, 215), font=font_sub)
        draw.text((pad * 2 + cw, y + 4), f"{label} — 改后 (v5)", fill=(160, 235, 175), font=font_sub)
        y += rh
        b_im = load_fit(os.path.join(BEFORE, b_rel), cw, ch)
        a_im = load_fit(os.path.join(AFTER, a_rel), cw, ch)
        canvas.paste(b_im, (pad, y))
        canvas.paste(a_im, (pad * 2 + cw, y))
        y += ch + pad

    out_path = os.path.join(OUT, out_name)
    canvas.save(out_path, "PNG", optimize=True)
    print("SAVED:", out_path, canvas.size)

make_sheet(
    "v5_compare_01_lakes_yuanmingyuan_chengde.png",
    "v5 前后对比 1：湖岸轮廓与空地补植（圆明园福海 / 圆明园俯瞰 / 承德湖区）",
    [
        ("圆明园福海", "yuanmingyuan/Cam_YM_03_Fuhai.png", "yuanmingyuan/Cam_YM_03_Fuhai.png"),
        ("圆明园俯瞰", "yuanmingyuan/Cam_YM_01_Aerial.png", "yuanmingyuan/Cam_YM_01_Aerial.png"),
        ("承德避暑山庄湖区", "chengde_bishushanzhuang/Cam_CD_03_Lakes.png", "chengde_bishushanzhuang/Cam_CD_03_Lakes.png"),
    ],
)

make_sheet(
    "v5_compare_02_lakes_beihai_jingmingyuan_nanyuan.png",
    "v5 前后对比 2：湖岸与空地（北海西苑 / 玉泉山静明园 / 南苑）",
    [
        ("北海西苑俯瞰", "beihai_xiyuan/Cam_BH_01_Aerial.png", "beihai_xiyuan/Cam_BH_01_Aerial.png"),
        ("玉泉山静明园俯瞰", "jingmingyuan_yuquanshan/Cam_JM_01_Aerial.png", "jingmingyuan_yuquanshan/Cam_JM_01_Aerial.png"),
        ("南苑俯瞰", "nanyuan/Cam_NY_01_Aerial.png", "nanyuan/Cam_NY_01_Aerial.png"),
    ],
)

make_sheet(
    "v5_compare_03_trees_flowers_buildings_closeup.png",
    "v5 前后对比 3：树木高低造型、花坛与独立建筑细节（近景）",
    [
        ("御花园近景", "forbidden_city_with_gardens/Cam_06_Imperial_Garden.png", "forbidden_city_with_gardens/Cam_06_Imperial_Garden.png"),
        ("清漪园前山", "qingyiyuan/Cam_QY_02_FrontHill.png", "qingyiyuan/Cam_QY_02_FrontHill.png"),
        ("畅春园澹宁居", "changchunyuan/Cam_CC_02_Danningju.png", "changchunyuan/Cam_CC_02_Danningju.png"),
    ],
)

make_sheet(
    "v5_compare_04_bridges_hills_beijing.png",
    "v5 前后对比 4：桥拱与胡同保留验证（清漪园十七孔桥 / 香山静宜园 / 景山与北京）",
    [
        ("清漪园十七孔桥与西堤", "qingyiyuan/Cam_QY_03_Lake_Bridge.png", "qingyiyuan/Cam_QY_03_Lake_Bridge.png"),
        ("香山静宜园东坡", "jingyiyuan_xiangshan/Cam_JY_02_EastSlope.png", "jingyiyuan_xiangshan/Cam_JY_02_EastSlope.png"),
        ("景山与皇城", "jingshan_huangcheng_beijing/Cam_SB_03_Jingshan.png", "jingshan_huangcheng_beijing/Cam_SB_03_Jingshan.png"),
    ],
)
