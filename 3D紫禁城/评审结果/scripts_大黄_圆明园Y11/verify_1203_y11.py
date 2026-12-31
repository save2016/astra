"""Independent 样1203号 RAW water-mask audit for Y11 & pixel-exact check of 濂溪乐处北湖 vs Y9."""
import csv, json, re
from pathlib import Path
from PIL import Image

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
OUT = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y11")
img = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGB")
W, H = img.size; px = img.load()
def pip(x, y, poly):
    inside = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1)%n]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1+1e-12) + x1: inside = not inside
    return inside

raw_m = [[(-5 <= (px[u,v][0]-px[u,v][1]) <= 12 and (px[u,v][1]-px[u,v][2]) >= 10 and (px[u,v][1]-px[u,v][2]) > 1.25*max(0, px[u,v][0]-px[u,v][1]) and 330 <= sum(px[u,v]) <= 585) for u in range(W)] for v in range(H)]

src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
pat = re.compile(r'\("(YMY_Water_1203_[^"]+)",\s*tr\(\[([^\]]+)\]\)', re.S)
y11_polys = [(m.group(1), [(int(a), int(b)) for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m.group(2))]) for m in pat.finditer(src)]
y9_base = json.loads((ROOT / "references" / "ymy_water_1203_y9_baseline.json").read_text(encoding="utf-8"))

rows = []
for name, pts in y11_polys:
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ni = nr = 0
    for v in range(max(0,min(ys)), min(H,max(ys)+1)):
        for u in range(max(0,min(xs)), min(W,max(xs)+1)):
            if pip(u+0.5, v+0.5, pts):
                ni += 1
                if raw_m[v][u]: nr += 1
    bpts = [tuple(p) for p in y9_base.get(name, [])]
    exact_match = (pts == bpts)
    rows.append([name, len(pts), ni, round(nr/max(1,ni)*100, 2), exact_match])

print("=== Y11 7 WATER BODIES RAW OVERLAP & PIXEL-EXACT MATCH VS Y9 ===")
for r in rows:
    print(f"  {r[0]}: verts={r[1]}, px={r[2]}, RAW={r[3]}%, exact_vs_Y9={r[4]}")

with (OUT / "audit_y11_water_1203_raw.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["name", "n_verts", "px_area", "raw_mask_pct", "exact_vs_y9"]); w.writerows(rows)
