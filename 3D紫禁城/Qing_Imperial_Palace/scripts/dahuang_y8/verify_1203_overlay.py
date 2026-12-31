import json, re, math, csv
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/workspace/astra-ymy/3D紫禁城/Qing_Imperial_Palace")
OUT = Path("/workspace/astra-ymy/3D紫禁城/Qing_Imperial_Palace/logs/dahuang_y9_gate")
img = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGB")
W, H = img.size
px = img.load()

# Parse the 17 tr([...]) calls directly from ymy_terrain.py
src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
pat = re.compile(r'\("(YMY_Water_1203_[^"]+)",\s*tr\(\[([^\]]+)\]\)', re.S)
polys = []
for m in pat.finditer(src):
    name = m.group(1)
    pts = [(int(a), int(b)) for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m.group(2))]
    polys.append((name, pts))

# Point-in-polygon helper
def pip(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            inside = not inside
    return inside

# Sample RGB inside each polygon vs whole-image water color (on 样1203号, painted water is greenish/teal/cyan-grey: B+G > 2*R or G>R)
# Let's check actual RGB stats of known Fuhai water pixel (e.g. around (400, 174) = Fuhai lake) and land paper
fuhai_samples = [px[u, v] for u in range(360, 410, 5) for v in range(150, 200, 5)]
f_r = sum(c[0] for c in fuhai_samples)/len(fuhai_samples)
f_g = sum(c[1] for c in fuhai_samples)/len(fuhai_samples)
f_b = sum(c[2] for c in fuhai_samples)/len(fuhai_samples)
print(f"Image size: {W}x{H}; Fuhai reference water RGB mean: ({f_r:.1f}, {f_g:.1f}, {f_b:.1f})")

overlay = img.copy()
draw = ImageDraw.Draw(overlay, "RGBA")

rows = []
for name, pts in polys:
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    minx, maxx = max(0, min(xs)), min(W-1, max(xs))
    miny, maxy = max(0, min(ys)), min(H-1, max(ys))
    n_in = 0
    n_teal = 0 # water pigment on 样1203号: greenish-blue/greyish-green (G >= R - 5 and B >= R - 15 and brightness < 215)
    sr = sg = sb = 0
    for u in range(minx, maxx + 1):
        for v in range(miny, maxy + 1):
            if pip(u + 0.5, v + 0.5, pts):
                r, g, b = px[u, v]
                n_in += 1
                sr += r; sg += g; sb += b
                # On 样1203号, aged paper is warm yellow/tan (R > G > B, R - B > 15), while painted water is cool grey-green/blue (R - B < 12 or G >= R - 3)
                if (r - b) < 12 or (g >= r - 2):
                    n_teal += 1
    mr, mg, mb = (sr/n_in, sg/n_in, sb/n_in) if n_in else (0,0,0)
    water_ratio = (n_teal / n_in) if n_in else 0.0
    rows.append([name, len(pts), minx, maxx, miny, maxy, n_in, round(mr,1), round(mg,1), round(mb,1), round(mr-mb,1), round(water_ratio*100,1)])
    # Draw on overlay
    col = (0, 180, 255, 90) if water_ratio >= 0.4 else (255, 60, 0, 110)
    draw.polygon(pts, fill=col, outline=(255, 255, 0, 220))

# Draw GCPs (green circles) and Checks (yellow squares)
reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
for p in reg["gcps"]:
    u, v = p["px"]
    draw.ellipse([u-5, v-5, u+5, v+5], fill=(0, 220, 0, 220), outline=(0, 0, 0, 255))
for p in reg["checks"]:
    u, v = p["px"]
    draw.rectangle([u-5, v-5, u+5, v+5], fill=(255, 220, 0, 220), outline=(0, 0, 0, 255))

overlay.save(OUT / "verify_1203_overlay.png")
with (OUT / "audit_y8_water_1203_pixels.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "n_verts", "u_min", "u_max", "v_min", "v_max", "px_area", "mean_R", "mean_G", "mean_B", "R_minus_B", "cool_water_px_pct"])
    w.writerows(rows)

print(f"Parsed {len(polys)} 1203 water polygons:")
for r in rows:
    print(f"  {r[0]}: n={r[1]}, u={r[2]}..{r[3]}, v={r[4]}..{r[5]}, px={r[6]}, RGB=({r[7]},{r[8]},{r[9]}), R-B={r[10]}, cool_pct={r[11]}%")

# Also verify regJson OSM coords against ymy_osm_registered.json landmarks!
osm = json.loads((ROOT / "references" / "ymy_osm_registered.json").read_text(encoding="utf-8"))
lm_map = {}
for lm in osm.get("landmarks", []):
    lm_map[lm.get("name", "")] = (lm.get("x"), lm.get("y"))
print("\n=== REG OSM COORDS vs ymy_osm_registered.json ===")
for kind, arr in (("GCP", reg["gcps"]), ("CHK", reg["checks"])):
    for p in arr:
        hit = None
        for k, v in lm_map.items():
            if p["name"] in k or k in p["name"]:
                d = math.hypot(p["osm"][0]-v[0], p["osm"][1]-v[1])
                if hit is None or d < hit[1]:
                    hit = (k, d, v)
        if hit:
            print(f"  [{kind}] {p['name']}: reg_osm={p['osm']} vs osm_lm '{hit[0]}'={hit[2]} (diff={hit[1]:.2f}m)")
        else:
            print(f"  [{kind}] {p['name']}: reg_osm={p['osm']} (no direct landmark name match in osm json)")
