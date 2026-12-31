import json, re, difflib, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
img = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGB")
W, H = img.size
arr = np.array(img, dtype=np.int16)
R, G, B = arr[:,:,0], arr[:,:,1], arr[:,:,2]

chk = (ROOT / "scripts" / "check_ymy_terrain.py").read_text(encoding="utf-8")
ns = {}
exec(re.search(r"def is_olive_water.*?(?=\ndef |\nclass )", chk, re.S).group(0), ns)
is_olive_water = ns["is_olive_water"]
raw_m = np.array([[is_olive_water(int(R[v,u]), int(G[v,u]), int(B[v,u])) for u in range(W)] for v in range(H)], dtype=bool)
soft_green = (G > R) & (G - B >= 6) & (~raw_m)

U = np.array([[g["px"][0], g["px"][1], 1.0] for g in reg["gcps"]], dtype=float)
X = np.array([g["osm"][0] for g in reg["gcps"]], dtype=float)
Y = np.array([g["osm"][1] for g in reg["gcps"]], dtype=float)
ax, _, _, _ = np.linalg.lstsq(U, X, rcond=None)
ay, _, _, _ = np.linalg.lstsq(U, Y, rcond=None)
M = np.array([[ax[0], ax[1]], [ay[0], ay[1]]], dtype=float)
t = np.array([ax[2], ay[2]], dtype=float)
Minv = np.linalg.inv(M)
def w2p(x, y):
    uv = Minv @ (np.array([x, y]) - t)
    return (float(uv[0]), float(uv[1]))

sys.path.insert(0, str(ROOT / "scripts"))
import ymy_terrain as yt23
p2w = lambda u, v: (float(ax[0]*u + ax[1]*v + ax[2]), float(ay[0]*u + ay[1]*v + ay[2]))
def unpack(lst): return {x[0]: next(el for el in x if isinstance(el, list)) for x in lst}
w23 = unpack(yt23.build_1780_traced_waters(p2w))
Path("/tmp/ymy_terrain_y22.py").write_text(subprocess.check_output(["git", "-C", "/workspace/review-dahuang", "show", "8a9d08d:3D紫禁城/Qing_Imperial_Palace/scripts/ymy_terrain.py"]).decode("utf-8"))
sys.path.insert(0, "/tmp")
import ymy_terrain_y22 as yt22
w22 = unpack(yt22.build_1780_traced_waters(p2w))

p22 = w22["YMY_Water_1203_濂溪乐处北湖"]
p23 = w23["YMY_Water_1203_濂溪乐处北湖"]
def poly_area(pts):
    return 0.5 * abs(sum(pts[i][0]*pts[(i+1)%len(pts)][1] - pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts))))
def rasterize(pts):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([w2p(x, y) for x, y in pts], fill=1)
    return np.array(im, dtype=bool)

a22, a23 = poly_area(p22), poly_area(p23)
m22, m23 = rasterize(p22), rasterize(p23)
added = m23 & (~m22)
removed = m22 & (~m23)
print(f"BEIHU_POLY: Y22 verts={len(p22)} area={a22:.1f}m2 ({a22/1e4:.4f}ha) | Y23 verts={len(p23)} area={a23:.1f}m2 ({a23/1e4:.4f}ha) | delta={a23-a22:+.1f}m2 ({(a23-a22)/a22*100:+.2f}%)")
print(f"BEIHU_Y22_PX: n_in={int(m22.sum())} n_raw={int((m22&raw_m).sum())} ov_raw={100*(m22&raw_m).sum()/m22.sum():.2f}%")
print(f"BEIHU_Y23_PX: n_in={int(m23.sum())} n_raw={int((m23&raw_m).sum())} ov_raw={100*(m23&raw_m).sum()/m23.sum():.2f}%")
print(f"BEIHU_DIFF: added={int(added.sum())} (raw_water={int((added&raw_m).sum())}, non_water={int((added&~raw_m).sum())}) | removed={int(removed.sum())} (RAW_WATER_LOST={int((removed&raw_m).sum())}, soft_green_lost={int((removed&soft_green).sum())}, dry_removed={int((removed&~raw_m&~soft_green).sum())})")

cfg = json.loads((ROOT / "references" / "ymy_diff_reasons.json").read_text(encoding="utf-8"))
def norm(t):
    t = re.sub(r"YMY_[\w\u4e00-\u9fff]+", "", t)
    t = re.sub(r"[0-9]+(?:\.[0-9]+)?(?:mm|cm|m|ha|%|px|栋|件|处|座|景|年)?", "", t)
    t = re.sub(r"[\s\-—_.,;:()（）【】《》、，。：；/\\+]+", "", t)
    return t
norms = [(c["id"], norm(c["description"])) for c in cfg["causes"]]
best = (0.0, "", "")
for i in range(len(norms)):
    for j in range(i+1, len(norms)):
        r = difflib.SequenceMatcher(None, norms[i][1], norms[j][1]).ratio()
        if r > best[0]: best = (r, norms[i][0], norms[j][0])
print(f"INDEP_MAX_SIM={best[0]:.4f} pair=({best[1]}, {best[2]}) causes={len(norms)} total_obj_assignments={sum(len(c['objects']) for c in cfg['causes'])}")
