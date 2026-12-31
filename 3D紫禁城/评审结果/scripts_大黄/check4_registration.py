import numpy as np
from PIL import Image, ImageDraw
import csv, json, math

IMG_PATH = "/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace/references/乾隆十五年京城全图_紫禁城裁切.png"
im = Image.open(IMG_PATH).convert("RGB")
gray = np.array(im.convert("L"), dtype=np.float64)
H, W = gray.shape
print(f"Image loaded: {W}x{H}")

# Helper: find darkest band (wall centerline) along a profile perpendicular to wall
def find_wall_x(y0, y1, x0, x1):
    strip = gray[y0:y1, x0:x1].mean(axis=0)
    # Wall is dark double-line (inner+outer masonry); find centroid of pixels below 25th percentile
    thr = np.percentile(strip, 20)
    idx = np.where(strip <= thr)[0]
    return x0 + float(np.mean(idx)), x0 + int(np.argmin(strip))

def find_wall_y(x0, x1, y0, y1):
    strip = gray[y0:y1, x0:x1].mean(axis=1)
    thr = np.percentile(strip, 20)
    idx = np.where(strip <= thr)[0]
    return y0 + float(np.mean(idx)), y0 + int(np.argmin(strip))

# Measure West & East wall X along Y (from North to South across the two horizontal seams y~765 and y~1405)
wall_profile = []
for y_mid in [260, 400, 600, 720, 820, 1000, 1200, 1360, 1425, 1435]:
    wx_c, wx_min = find_wall_x(y_mid-10, y_mid+10, 175, 220)
    ex_c, ex_min = find_wall_x(y_mid-10, y_mid+10, 1145, 1195)
    wall_profile.append({
        "Y_crop": y_mid, "Y_full": 3700 + y_mid,
        "西墙X_crop": round(wx_c, 1), "东墙X_crop": round(ex_c, 1),
        "东西墙距px": round(ex_c - wx_c, 1),
        "东西中点X_crop": round((wx_c + ex_c)/2, 1),
    })

print("=== WALL X PROFILE (NORTH TO SOUTH) ===")
for r in wall_profile:
    print(" ", r)

# Independent visual + profile picks in crop coordinates (1600x1950):
# Let's measure North & South wall Y near corners and gates:
nw_y, _ = find_wall_y(210, 290, 190, 220)
ne_y, _ = find_wall_y(1110, 1165, 190, 220)
sw_y, _ = find_wall_y(210, 290, 1420, 1450)
se_y, _ = find_wall_y(1090, 1155, 1420, 1450)
nw_x, _ = find_wall_x(215, 280, 178, 210)
ne_x, _ = find_wall_x(215, 280, 1160, 1190)
sw_x, _ = find_wall_x(1415, 1445, 180, 212)
se_x, _ = find_wall_x(1415, 1445, 1150, 1185)
print(f"Auto wall intersections (crop px):")
print(f"  NW=({nw_x:.1f}, {nw_y:.1f})  NE=({ne_x:.1f}, {ne_y:.1f})")
print(f"  SW=({sw_x:.1f}, {sw_y:.1f})  SE=({se_x:.1f}, {se_y:.1f})")

# Independent manual-verified picks (combining direct visual reading on 3x/2x zoomed grids + wall-centerline profile):
# Crop offset to full 10808x5808 Wikimedia map is (+4700, +3700).
# - NW corner platform center (wall centerline intersection): (190.5, 206.0)
# - NE corner platform center (wall centerline intersection): (1176.0, 204.0)
# - SW corner platform center (wall centerline intersection): (195.5, 1433.5)
# - SE corner platform center (wall centerline intersection): (1166.5, 1430.5)
# - Shenwumen central axis on north wall: (682.0, 205.5)  [left/right gate piers 633 & 734 -> 683.5; wall gap 648..744 -> 696; tower roof 652..710 -> 681; curved wing walls 620..745 -> 682.5]
# - Wumen central axis on south wall: (694.0, 1432.0)  [west wing 597..622, east wing 768..795 -> outer mid 696, inner mid 695; main gate roof 665..732 -> ~694]
# Let's also test sensitivity with Wumen = (690.0, 1432.0) (logs CSV value) and (696.0, 1432.0)!

picks_crop = {
    "控制点1_西南角楼墩台": (195.5, 1433.5),
    "控制点2_东南角楼墩台": (1166.5, 1430.5),
    "控制点3_西北角楼墩台": (190.5, 206.0),
    "控制点4_东北角楼墩台": (1176.0, 204.0),
    "核验点1_神武门中轴":   (682.0, 205.5),
    "核验点2_午门中轴":     (694.0, 1432.0),
}

# Model world coordinates (extracted independently from Blender 宫城_结构校核.blend)
# Corner tower platforms (角楼墩台_SW/SE/NW/NE): (±376.50, ±476.50)
# South/North wall centerlines at X=0: (0.00, -476.50) and (0.00, +476.50)
# (Note: 午门城台与券洞 center is at (0.00, -474.00), 神武门城台与券洞 center is at (0.00, +476.00))
model_xy_wall = {
    "控制点1_西南角楼墩台": (-376.50, -476.50),
    "控制点2_东南角楼墩台": ( 376.50, -476.50),
    "控制点3_西北角楼墩台": (-376.50,  476.50),
    "控制点4_东北角楼墩台": ( 376.50,  476.50),
    "核验点1_神武门中轴":   (   0.00,  476.50),
    "核验点2_午门中轴":     (   0.00, -476.50),
}
model_xy_gate = dict(model_xy_wall)
model_xy_gate["核验点1_神武门中轴"] = (0.00,  476.00)
model_xy_gate["核验点2_午门中轴"]   = (0.00, -474.00)

ctrl_keys = ["控制点1_西南角楼墩台", "控制点2_东南角楼墩台", "控制点3_西北角楼墩台", "控制点4_东北角楼墩台"]
chk_keys  = ["核验点1_神武门中轴", "核验点2_午门中轴"]

# Fit 4-parameter similarity (with Y-flip since image Y goes down, world Y goes north):
# X = a*u + b*v + tx
# Y = b*u - a*v + ty   (orientation-reversing similarity: scale s=sqrt(a^2+b^2), rotation)
def fit_similarity(uvs, xys):
    A = []
    B = []
    for (u, v), (x, y) in zip(uvs, xys):
        A.append([u, v, 1.0, 0.0])
        B.append(x)
        A.append([-v, u, 0.0, 1.0]) # Wait: let's derive properly!
    # For Y-flip + rotation theta + scale s:
    # u' = u, v' = -v -> X = s*cos(t)*u - s*sin(t)*(-v) + tx = a*u + b*v + tx
    #                    Y = s*sin(t)*u + s*cos(t)*(-v) + ty = b*u - a*v + ty
    A = []
    B = []
    for (u, v), (x, y) in zip(uvs, xys):
        A.append([ u,  v, 1.0, 0.0])
        B.append(x)
        A.append([-v,  u, 0.0, 1.0]) # check: if a=cos, b=sin -> Y = b*u - a*v + ty = -a*v + b*u + ty!
    A = []
    B = []
    for (u, v), (x, y) in zip(uvs, xys):
        A.append([ u,  v, 1.0, 0.0]) # a*u + b*v + tx = X
        B.append(x)
        A.append([-v,  u, 0.0, 1.0]) # -a*v + b*u + ty = Y
        B.append(y)
    params, _, _, _ = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)
    a, b, tx, ty = params
    s = math.hypot(a, b)
    rot_deg = math.degrees(math.atan2(b, a))
    def pred(u, v):
        return (a*u + b*v + tx, -a*v + b*u + ty)
    return pred, {"scale_m_per_px": s, "rot_deg": rot_deg, "a": a, "b": b, "tx": tx, "ty": ty}

# Fit 6-parameter affine:
# X = a1*u + a2*v + tx
# Y = b1*u + b2*v + ty
def fit_affine(uvs, xys):
    M = np.array([[u, v, 1.0] for u, v in uvs])
    xs = np.array([x for x, y in xys])
    ys = np.array([y for x, y in xys])
    px, _, _, _ = np.linalg.lstsq(M, xs, rcond=None)
    py, _, _, _ = np.linalg.lstsq(M, ys, rcond=None)
    sx = math.hypot(px[0], py[0])
    sy = math.hypot(px[1], py[1])
    def pred(u, v):
        return (px[0]*u + px[1]*v + px[2], py[0]*u + py[1]*v + py[2])
    return pred, {"sx_m_per_px": sx, "sy_m_per_px": sy, "px": px.tolist(), "py": py.tolist()}

ctrl_uv = [picks_crop[k] for k in ctrl_keys]
ctrl_xy = [model_xy_wall[k] for k in ctrl_keys]

sim_pred, sim_info = fit_similarity(ctrl_uv, ctrl_xy)
aff_pred, aff_info = fit_affine(ctrl_uv, ctrl_xy)

print("\n=== REGISTRATION RESULTS (INDEPENDENT PICKS) ===")
print(f"Similarity: scale={sim_info['scale_m_per_px']:.4f} m/px, rot={sim_info['rot_deg']:.3f} deg")
print(f"Affine:     sx={aff_info['sx_m_per_px']:.4f} m/px, sy={aff_info['sy_m_per_px']:.4f} m/px")

rows = []
for k in ctrl_keys + chk_keys:
    u, v = picks_crop[k]
    mx, my = model_xy_wall[k]
    sx, sy = sim_pred(u, v)
    ax, ay = aff_pred(u, v)
    s_dx, s_dy = sx - mx, sy - my
    a_dx, a_dy = ax - mx, ay - my
    s_err = math.hypot(s_dx, s_dy)
    a_err = math.hypot(a_dx, a_dy)
    # Also compute error against gate platform center if check point
    gx, gy = model_xy_gate[k]
    s_err_gate = math.hypot(sx - gx, sy - gy)
    a_err_gate = math.hypot(ax - gx, ay - gy)
    typ = "控制点" if k in ctrl_keys else "核验点"
    print(f"  {k}: crop=({u:.1f},{v:.1f}) full=({u+4700:.1f},{v+3700:.1f}) | model=({mx:.2f},{my:.2f}) | sim=({sx:.2f},{sy:.2f}) err={s_err:.3f}m (dx={s_dx:+.2f},dy={s_dy:+.2f}) | aff=({ax:.2f},{ay:.2f}) err={a_err:.3f}m (dx={a_dx:+.2f},dy={a_dy:+.2f})")
    rows.append({
        "类型": typ, "点位": k,
        "裁切图像素(1600x1950)": f"({u:.1f},{v:.1f})",
        "折算全图像素(+4700,+3700)": f"({u+4700:.1f},{v+3700:.1f})",
        "模型城墙轴线坐标m": f"({mx:.2f},{my:.2f})",
        "相似变换映射m": f"({sx:.2f},{sy:.2f})",
        "相似残差dX_m": round(s_dx, 3), "相似残差dY_m": round(s_dy, 3), "相似总残差m": round(s_err, 3),
        "仿射变换映射m": f"({ax:.2f},{ay:.2f})",
        "仿射残差dX_m": round(a_dx, 3), "仿射残差dY_m": round(a_dy, 3), "仿射总残差m": round(a_err, 3),
        "相对城台中心残差(相似/仿射)m": f"{s_err_gate:.3f}/{a_err_gate:.3f}" if typ == "核验点" else "-",
        "变换参数": f"相似s={sim_info['scale_m_per_px']:.4f}m/px,rot={sim_info['rot_deg']:.3f}deg; 仿射sx={aff_info['sx_m_per_px']:.4f},sy={aff_info['sy_m_per_px']:.4f}m/px"
    })

out_csv = "/workspace/review-dahuang/3D紫禁城/评审结果/独立复核_京城全图选点与配准_大黄.csv"
with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

out_prof = "/workspace/review-dahuang/3D紫禁城/评审结果/独立复核_京城全图拼缝与东西墙量测_大黄.csv"
with open(out_prof, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(wall_profile[0].keys()))
    w.writeheader(); w.writerows(wall_profile)

# Render verification montage showing our exact picked crosshairs!
vis_regions = [
    ("NW", "控制点3_西北角楼墩台", 150, 165, 90, 90),
    ("SWM", "核验点1_神武门中轴", 620, 165, 130, 90),
    ("NE", "控制点4_东北角楼墩台", 1130, 165, 90, 90),
    ("SW", "控制点1_西南角楼墩台", 150, 1385, 90, 90),
    ("WUM", "核验点2_午门中轴", 615, 1385, 175, 90),
    ("SE", "控制点2_东南角楼墩台", 1120, 1385, 90, 90),
]
sc = 3
tiles = []
for tag, k, x0, y0, w, h in vis_regions:
    crop = im.crop((x0, y0, x0+w, y0+h)).resize((w*sc, h*sc), Image.NEAREST)
    draw = ImageDraw.Draw(crop)
    u, v = picks_crop[k]
    px, py = (u - x0)*sc, (v - y0)*sc
    draw.line([(px-15, py), (px+15, py)], fill=(255,0,0), width=2)
    draw.line([(px, py-15), (px, py+15)], fill=(255,0,0), width=2)
    draw.ellipse([(px-5, py-5), (px+5, py+5)], outline=(0,200,0), width=2)
    draw.rectangle([(0,0), (w*sc, 18)], fill=(255,255,200))
    draw.text((4, 2), f"{tag} ({u:.1f},{v:.1f})", fill=(0,0,0))
    tiles.append(crop)

tw = max(t.width for t in tiles)
th = tiles[0].height
mont = Image.new("RGB", (tw*3, th*2), (240,240,240))
for i, t in enumerate(tiles):
    mont.paste(t, ((i%3)*tw, (i//3)*th))
mont.save("/tmp/map_picks_verify.png")
print("Saved /tmp/map_picks_verify.png")
