"""Independent 样1203号 RAW water-mask audit for Y10 & pixel-by-pixel diff of 濂溪乐处北湖 (Y9 vs Y10)."""
import csv, json, re
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
OUT = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y10")
img = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGB")
W, H = img.size; px = img.load()

reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
cx, cy = reg["affine_x"], reg["affine_y"]
def px_to_world(u, v): return (cx[0]*u + cx[1]*v + cx[2], cy[0]*u + cy[1]*v + cy[2])
def poly_ha(pts):
    w = [px_to_world(u, v) for u, v in pts]
    return 0.5*abs(sum(w[i][0]*w[(i+1)%len(w)][1] - w[(i+1)%len(w)][0]*w[i][1] for i in range(len(w))))/1e4
def pip(x, y, poly):
    inside = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1)%n]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1+1e-12) + x1: inside = not inside
    return inside

raw_m = [[(-5 <= (px[u,v][0]-px[u,v][1]) <= 12 and (px[u,v][1]-px[u,v][2]) >= 10 and (px[u,v][1]-px[u,v][2]) > 1.25*max(0, px[u,v][0]-px[u,v][1]) and 330 <= sum(px[u,v]) <= 585) for u in range(W)] for v in range(H)]
den_m = [[False]*W for _ in range(H)]
for v in range(1, H-1):
    for u in range(1, W-1):
        den_m[v][u] = sum(1 for dv in (-1,0,1) for du in (-1,0,1) if raw_m[v+dv][u+du]) >= 5

src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
pat = re.compile(r'\("(YMY_Water_1203_[^"]+)",\s*tr\(\[([^\]]+)\]\)', re.S)
y10_polys = [(m.group(1), [(int(a), int(b)) for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m.group(2))]) for m in pat.finditer(src)]

rows = []
for name, pts in y10_polys:
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ni = nr = nd = 0
    for v in range(max(0,min(ys)), min(H,max(ys)+1)):
        for u in range(max(0,min(xs)), min(W,max(xs)+1)):
            if pip(u+0.5, v+0.5, pts):
                ni += 1
                if raw_m[v][u]: nr += 1
                if den_m[v][u]: nd += 1
    rows.append([name, len(pts), ni, round(poly_ha(pts), 3), round(nr/max(1,ni)*100, 2), round(nd/max(1,ni)*100, 2)])

print("=== ALL 7 Y10 1203 WATER BODIES (INDEPENDENT RAW & 3x3 RECOMPUTATION) ===")
for r in rows:
    print(f"  {r[0]}: verts={r[1]}, px={r[2]}, area={r[3]}ha, RAW={r[4]}%, 3x3={r[5]}%")

# Compare Y9 vs Y10 濂溪乐处北湖 pixel-by-pixel!
y9_lx = [(149, 55), (152, 58), (172, 56), (176, 58), (172, 62), (179, 65), (188, 61), (187, 59), (181, 59), (181, 57), (194, 55), (194, 60), (191, 62), (194, 65), (194, 79), (189, 75), (190, 81), (170, 77), (150, 77), (147, 79), (152, 81), (146, 81), (144, 78), (135, 80), (135, 76), (144, 73), (135, 67), (135, 62)]
y10_lx = dict(y10_polys)["YMY_Water_1203_濂溪乐处北湖"]

y9_set = set(); y10_set = set()
for v in range(45, 95):
    for u in range(125, 205):
        if pip(u+0.5, v+0.5, y9_lx): y9_set.add((u, v))
        if pip(u+0.5, v+0.5, y10_lx): y10_set.add((u, v))

trimmed = y9_set - y10_set
added = y10_set - y9_set
trim_water = sum(1 for u, v in trimmed if raw_m[v][u])
trim_nonwater = len(trimmed) - trim_water
add_water = sum(1 for u, v in added if raw_m[v][u])
add_nonwater = len(added) - add_water

print(f"\n=== 濂溪乐处北湖 Y9 vs Y10 PIXEL DIFF ===")
print(f"  Y9:  verts={len(y9_lx)}, px={len(y9_set)}, area={poly_ha(y9_lx):.4f} ha")
print(f"  Y10: verts={len(y10_lx)}, px={len(y10_set)}, area={poly_ha(y10_lx):.4f} ha (delta={poly_ha(y10_lx)-poly_ha(y9_lx):.4f} ha, {len(y10_set)-len(y9_set)} px)")
print(f"  Trimmed (Y9 - Y10): {len(trimmed)} px -> {trim_water} ON WATER ({trim_water/max(1,len(trimmed))*100:.1f}%), {trim_nonwater} non-water ({trim_nonwater/max(1,len(trimmed))*100:.1f}%)")
print(f"  Added   (Y10 - Y9): {len(added)} px -> {add_water} ON WATER ({add_water/max(1,len(added))*100:.1f}%), {add_nonwater} non-water ({add_nonwater/max(1,len(added))*100:.1f}%)")

# Render zoomed 6x crop around 濂溪乐处北湖 (u=125..205, v=45..95)
crop = img.crop((125, 45, 205, 95)).copy()
for u, v in trimmed:
    crop.putpixel((u-125, v-45), (0, 220, 60) if raw_m[v][u] else (220, 0, 220))
for u, v in added:
    crop.putpixel((u-125, v-45), (0, 180, 255) if raw_m[v][u] else (255, 160, 0))
zoom = crop.resize((80*6, 50*6), Image.NEAREST)
draw = ImageDraw.Draw(zoom)
draw.polygon([((u-125)*6+3, (v-45)*6+3) for u, v in y9_lx], outline=(255, 40, 40))
draw.polygon([((u-125)*6+3, (v-45)*6+3) for u, v in y10_lx], outline=(0, 255, 255))
zoom.save(OUT / "verify_1203_y10_lianxi_diff.png")

with (OUT / "audit_y10_water_1203_raw.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "n_verts", "px_area", "est_ha", "raw_mask_pct", "3x3_mask_pct"])
    w.writerows(rows)
