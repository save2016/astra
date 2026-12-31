"""Item 7: Raster trial registration (栅格试配准) of 1750 Qianlong Capital Map (Wikimedia Commons Northern Half 10808x5808 px) against Forbidden City model datum.
- 4 control points: SW, SE, NW, NE corner-tower platform centers.
- 2 independent check points: Shenwumen & Wumen wall-centerline centers.
- Computes both Similarity (4-DOF) and Affine (6-DOF) transforms, per-point residuals in metres, and compares against preset tolerances (±5.0 m control RMS, ±8.0 m check points).
- Generates logs/京城全图栅格试配准36.csv, logs/专项36_栅格试配准.csv, and overlay image preview/433_乾隆十五年京城全图_紫禁城栅格试配准叠合图.png.
- Does NOT move model coordinates and does NOT mark as 正式配准.
"""

import csv
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]

# Preset tolerances (stated BEFORE fitting)
TOL_CTRL_RMS = 5.0   # m (stitched 1750 raster; formal vector standard = 1.50 m)
TOL_CHECK_PT = 8.0   # m

# Picked pixel coords in full 10808x5808 Wikimedia Commons Northern Half image
# (Crop references/乾隆十五年京城全图_紫禁城裁切.png has origin x0=4700, y0=3700)
CTRL_PTS = [
    ("控制点1_西南角楼墩台", (-376.5, -476.5), (4896.0, 5134.0)),
    ("控制点2_东南角楼墩台", ( 376.5, -476.5), (5866.0, 5130.0)),
    ("控制点3_西北角楼墩台", (-376.5,  476.5), (4890.0, 3906.0)),
    ("控制点4_东北角楼墩台", ( 376.5,  476.5), (5876.0, 3904.0)),
]
CHECK_PTS = [
    ("独立验证点1_神武门中轴", (0.0,  476.5), (5379.0, 3906.0)),
    ("独立验证点2_午门中轴",   (0.0, -476.5), (5390.0, 5132.0)),
]

# Flip pixel Y to mathematical +Y north: v_north = -py
src_ctrl = np.array([[p[0], -p[1]] for _, _, p in CTRL_PTS], dtype=float)
dst_ctrl = np.array([[m[0],  m[1]] for _, m, _ in CTRL_PTS], dtype=float)

# 1. 4-DOF Similarity fit (X = a*u - b*v + tx, Y = b*u + a*v + ty)
A_sim = []
b_sim = []
for (u, v), (x, y) in zip(src_ctrl, dst_ctrl):
    A_sim.append([u, -v, 1.0, 0.0])
    b_sim.append(x)
    A_sim.append([v,  u, 0.0, 1.0])
    b_sim.append(y)
p_sim, _, _, _ = np.linalg.lstsq(np.array(A_sim), np.array(b_sim), rcond=None)
a, b, tx_s, ty_s = p_sim
scale_m_per_px = math.hypot(a, b)
rot_deg_sim = math.degrees(math.atan2(b, a))

def apply_sim(px, py):
    u, v = px, -py
    return (a * u - b * v + tx_s, b * u + a * v + ty_s)

# 2. 6-DOF Affine fit (X = a1*u + a2*v + tx, Y = b1*u + b2*v + ty)
A_aff = np.column_stack([src_ctrl[:, 0], src_ctrl[:, 1], np.ones(len(src_ctrl))])
px_aff, _, _, _ = np.linalg.lstsq(A_aff, dst_ctrl[:, 0], rcond=None)
py_aff, _, _, _ = np.linalg.lstsq(A_aff, dst_ctrl[:, 1], rcond=None)
sx_aff = math.hypot(px_aff[0], py_aff[0])
sy_aff = math.hypot(px_aff[1], py_aff[1])

def apply_aff(px, py):
    u, v = px, -py
    return (px_aff[0] * u + px_aff[1] * v + px_aff[2], py_aff[0] * u + py_aff[1] * v + py_aff[2])

rows = []
ctrl_errs_sim = []
ctrl_errs_aff = []
chk_errs_sim = []
chk_errs_aff = []

for role, pts_list in [("控制点", CTRL_PTS), ("独立验证点", CHECK_PTS)]:
    for name, (mx, my), (px, py) in pts_list:
        sx, sy = apply_sim(px, py)
        ax, ay = apply_aff(px, py)
        es = math.hypot(sx - mx, sy - my)
        ea = math.hypot(ax - mx, ay - my)
        if role == "控制点":
            ctrl_errs_sim.append(es)
            ctrl_errs_aff.append(ea)
        else:
            chk_errs_sim.append(es)
            chk_errs_aff.append(ea)
        rows.append([
            role, name, f"({px:.1f},{py:.1f})", f"({mx:.2f},{my:.2f})",
            f"({sx:.2f},{sy:.2f})", f"{es:.3f}",
            f"({ax:.2f},{ay:.2f})", f"{ea:.3f}",
            f"相似尺度={scale_m_per_px:.4f}m/px(rot={rot_deg_sim:.3f}deg); 仿射sx={sx_aff:.4f},sy={sy_aff:.4f}m/px",
        ])

rms_sim = math.sqrt(sum(e * e for e in ctrl_errs_sim) / len(ctrl_errs_sim))
rms_aff = math.sqrt(sum(e * e for e in ctrl_errs_aff) / len(ctrl_errs_aff))
max_chk_sim = max(chk_errs_sim)
max_chk_aff = max(chk_errs_aff)

with (ROOT / "logs/京城全图栅格试配准36.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["类型", "点位", "原图全幅像素(10808x5808)", "模型世界坐标m", "相似变换映射m", "相似残差m", "仿射变换映射m", "仿射残差m", "变换参数说明"])
    w.writerows(rows)

# Generate overlay still (960x612) projecting model walls, central axis, control & check points onto the 1750 raster crop
crop_path = ROOT / "references/乾隆十五年京城全图_紫禁城裁切.png"
im = Image.open(crop_path).convert("RGB")
x0, y0 = 4700.0, 3700.0

# Invert affine transform to map model (mx, my) -> crop pixel (cx, cy)
M_aff = np.array([[px_aff[0], px_aff[1]], [py_aff[0], py_aff[1]]])
t_aff = np.array([px_aff[2], py_aff[2]])
M_inv = np.linalg.inv(M_aff)

def model_to_crop(mx, my):
    uv = M_inv @ (np.array([mx, my]) - t_aff)
    return (float(uv[0] - x0), float(-uv[1] - y0))

dr = ImageDraw.Draw(im)
# Draw model wall centerline rectangle in bright red
corners_m = [(-376.5, -476.5), (376.5, -476.5), (376.5, 476.5), (-376.5, 476.5)]
corners_px = [model_to_crop(mx, my) for mx, my in corners_m]
for i in range(4):
    dr.line([corners_px[i], corners_px[(i + 1) % 4]], fill=(235, 30, 30), width=4)
# Draw model central axis in cyan
dr.line([model_to_crop(0.0, -528.0), model_to_crop(0.0, 528.0)], fill=(0, 190, 230), width=3)
# Draw picked control points (green circles) & check points (yellow squares)
for name, (mx, my), (px, py) in CTRL_PTS:
    cx, cy = px - x0, py - y0
    dr.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=(0, 210, 40), width=4)
for name, (mx, my), (px, py) in CHECK_PTS:
    cx, cy = px - x0, py - y0
    dr.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], outline=(255, 200, 0), width=4)

# Fit neatly into 960x612 canvas (letterboxed with legend)
canvas = Image.new("RGB", (960, 612), (28, 30, 34))
scale_fit = min(960 / im.width, 612 / im.height)
nw, nh = int(im.width * scale_fit), int(im.height * scale_fit)
im_res = im.resize((nw, nh), Image.Resampling.LANCZOS)
ox = (960 - nw) // 2
oy = (612 - nh) // 2
canvas.paste(im_res, (ox, oy))
dc = ImageDraw.Draw(canvas)
dc.text((12, 12), "1750 Qianlong Map Raster Trial Registration (Not Formal Vector)", fill=(240, 240, 240))
dc.text((12, 32), f"Sim scale={scale_m_per_px:.4f} m/px, rot={rot_deg_sim:.2f} deg", fill=(200, 230, 255))
dc.text((12, 52), f"Ctrl RMS: Sim={rms_sim:.2f}m, Aff={rms_aff:.2f}m (tol={TOL_CTRL_RMS}m)", fill=(160, 255, 160))
dc.text((12, 72), f"Check max: Sim={max_chk_sim:.2f}m, Aff={max_chk_aff:.2f}m (tol={TOL_CHECK_PT}m)", fill=(255, 230, 120))
dc.text((12, 92), "Red=Model Wall  Cyan=Axis  Green=4 Ctrl  Yellow=2 Check", fill=(230, 230, 230))
out_still = ROOT / "preview/433_乾隆十五年京城全图_紫禁城栅格试配准叠合图.png"
canvas.save(out_still)

# Write check CSV logs/专项36_栅格试配准.csv
chk_rows = [
    ["栅格试配准", "控制点(四角楼)相似变换RMS(<=5.0m)", round(rms_sim, 3), "通过" if rms_sim <= TOL_CTRL_RMS else "失败"],
    ["栅格试配准", "控制点(四角楼)仿射变换RMS(<=5.0m)", round(rms_aff, 3), "通过" if rms_aff <= TOL_CTRL_RMS else "失败"],
    ["栅格试配准", "独立验证点(午门/神武门)仿射最大残差(<=8.0m)", round(max_chk_aff, 3), "通过" if max_chk_aff <= TOL_CHECK_PT else "失败"],
    ["栅格试配准", "叠合图433生成且为960x612", f"{canvas.size[0]}x{canvas.size[1]}", "通过" if out_still.is_file() else "失败"],
]
with (ROOT / "logs/专项36_栅格试配准.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(chk_rows)

print(f"SIM: scale={scale_m_per_px:.5f} m/px, rot={rot_deg_sim:.4f} deg, ctrl_RMS={rms_sim:.3f} m, chk_errs={[round(e,3) for e in chk_errs_sim]}")
print(f"AFF: sx={sx_aff:.5f}, sy={sy_aff:.5f} m/px (aspect ratio sy/sx={sy_aff/sx_aff:.4f}), ctrl_RMS={rms_aff:.3f} m, chk_errs={[round(e,3) for e in chk_errs_aff]}")
for r in rows:
    print(" ", r[0], r[1], "pix=", r[2], "sim_err=", r[5], "m, aff_err=", r[7], "m")
