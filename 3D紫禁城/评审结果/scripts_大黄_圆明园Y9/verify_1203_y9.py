"""Independent 样1203号 water-color mask audit for Y9:
1) Re-checks the 7 kept YMY_Water_1203_* polygons against the olive-green water mask AND raw RGB.
2) Reconstructs ALL large water-color blobs on ymy_dipan_1203.png outside OSM waters & the 7 kept polygons
   to identify the 6 excluded lakes and verify which Y9 buildings/hills they actually conflict with.
"""
import csv, json, math, re
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
OUT = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y9")
img = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGB")
W, H = img.size
px = img.load()

reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
cx, cy = reg["affine_x"], reg["affine_y"]
def px_to_world(u, v):
    return (cx[0]*u + cx[1]*v + cx[2], cy[0]*u + cy[1]*v + cy[2])

# Invert affine for world -> px
det = cx[0]*cy[1] - cx[1]*cy[0]
def world_to_px(x, y):
    dx, dy = x - cx[2], y - cy[2]
    return ((cy[1]*dx - cx[1]*dy)/det, (-cy[0]*dx + cx[0]*dy)/det)

def pip(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1)%n]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1+1e-12) + x1:
            inside = not inside
    return inside

# Build Y9 olive-green water mask + 3x3 majority denoise
raw_mask = [[False]*W for _ in range(H)]
for v in range(H):
    for u in range(W):
        r, g, b = px[u, v]
        s = r + g + b
        if -5 <= (r - g) <= 12 and (g - b) >= 10 and (g - b) > 1.25 * max(0, r - g) and 330 <= s <= 585:
            raw_mask[v][u] = True

mask = [[False]*W for _ in range(H)]
for v in range(1, H-1):
    for u in range(1, W-1):
        c = sum(1 for dv in (-1,0,1) for du in (-1,0,1) if raw_mask[v+dv][u+du])
        mask[v][u] = c >= 5

# Parse 7 kept Y9 water polygons
src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
pat = re.compile(r'\("(YMY_Water_1203_[^"]+)",\s*tr\(\[([^\]]+)\]\)', re.S)
kept = []
for m in pat.finditer(src):
    name = m.group(1)
    pts = [(int(a), int(b)) for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m.group(2))]
    kept.append((name, pts))

# Recompute overlap for the 7 kept polygons
kept_rows = []
kept_px_set = set()
for name, pts in kept:
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    n_in = n_raw = n_den = 0
    sr = sg = sb = 0
    for v in range(max(0, min(ys)), min(H, max(ys)+1)):
        for u in range(max(0, min(xs)), min(W, max(xs)+1)):
            if pip(u+0.5, v+0.5, pts):
                n_in += 1; kept_px_set.add((u, v))
                if raw_mask[v][u]: n_raw += 1
                if mask[v][u]: n_den += 1
                r, g, b = px[u, v]; sr += r; sg += g; sb += b
    # Approximate world area via shoelace
    wpts = [px_to_world(u, v) for u, v in pts]
    area_m2 = 0.5 * abs(sum(wpts[i][0]*wpts[(i+1)%len(wpts)][1] - wpts[(i+1)%len(wpts)][0]*wpts[i][1] for i in range(len(wpts))))
    kept_rows.append([name, len(pts), n_in, round(area_m2/1e4, 3), round(n_raw/max(1,n_in)*100, 1), round(n_den/max(1,n_in)*100, 1), round(sr/max(1,n_in),1), round(sg/max(1,n_in),1), round(sb/max(1,n_in),1)])

print("=== 7 KEPT Y9 1203 WATER POLYGONS (INDEPENDENT RECOMPUTATION) ===")
for r in kept_rows:
    print(f"  {r[0]}: n={r[1]}, px={r[2]}, area={r[3]}ha, raw_mask={r[4]}%, denoised_mask={r[5]}%, RGB=({r[6]},{r[7]},{r[8]})")

# Rasterize OSM waters onto 800x537 px grid to exclude already-present OSM water!
osm = json.loads((ROOT / "references" / "ymy_osm_registered.json").read_text(encoding="utf-8"))
osm_px = [[False]*W for _ in range(H)]
for w in osm["waters"]:
    for ring in w["outer_rings"]:
        ppts = [world_to_px(x, y) for x, y in ring]
        xs = [p[0] for p in ppts]; ys = [p[1] for p in ppts]
        for v in range(max(0, int(min(ys))-2), min(H, int(max(ys))+3)):
            for u in range(max(0, int(min(xs))-2), min(W, int(max(xs))+3)):
                if pip(u+0.5, v+0.5, ppts):
                    osm_px[v][u] = True

# Also rasterize 1780 park outline in px to stay inside park
# Simple bounding box of park in px: u in [25, 760], v in [15, 495]
bldg_hills = json.loads((OUT / "y9_bldg_hill_aabbs.json").read_text(encoding="utf-8"))

# Find connected components of mask[v][u] NOT in osm_px and NOT in kept_px_set inside park!
vis = [[False]*W for _ in range(H)]
blobs = []
for v in range(20, 490):
    for u in range(30, 755):
        if mask[v][u] and not osm_px[v][u] and (u, v) not in kept_px_set and not vis[v][u]:
            comp = []
            q = deque([(u, v)]); vis[v][u] = True
            while q:
                cu, cv = q.popleft(); comp.append((cu, cv))
                for du, dv in ((1,0),(-1,0),(0,1),(0,-1)):
                    nu, nv = cu+du, cv+dv
                    if 20<=nv<490 and 30<=nu<755 and mask[nv][nu] and not osm_px[nv][nu] and (nu, nv) not in kept_px_set and not vis[nv][nu]:
                        vis[nv][nu] = True; q.append((nu, nv))
            if len(comp) >= 120: # >= ~0.15 ha
                us = [p[0] for p in comp]; vs = [p[1] for p in comp]
                mu, mv = sum(us)/len(us), sum(vs)/len(vs)
                wx, wy = px_to_world(mu, mv)
                # Area: ~3.443 * 3.693 = 12.715 m^2/px -> /1e4 ha
                est_ha = len(comp) * 12.715 / 1e4
                # Check conflict with Y9 buildings & hills!
                # Convert comp bbox to world bbox
                wcorners = [px_to_world(a, b) for a in (min(us), max(us)) for b in (min(vs), max(vs))]
                bx0, bx1 = min(p[0] for p in wcorners), max(p[0] for p in wcorners)
                by0, by1 = min(p[1] for p in wcorners), max(p[1] for p in wcorners)
                # Check actual pixel hit inside bldg/hill AABBs
                conflicts = []
                for bh in bldg_hills:
                    a = bh["aabb"]
                    if a[1] < bx0 or a[0] > bx1 or a[3] < by0 or a[2] > by1:
                        continue
                    # Count comp pixels falling inside a
                    hits = 0
                    for cu, cv in comp[::3]:
                        pxw, pyw = px_to_world(cu, cv)
                        if a[0] <= pxw <= a[1] and a[2] <= pyw <= a[3]:
                            hits += 1
                    if hits > 0:
                        conflicts.append(bh["name"])
                blobs.append({
                    "px_count": len(comp), "est_ha": round(est_ha, 3),
                    "u_range": [min(us), max(us)], "v_range": [min(vs), max(vs)],
                    "center_px": [round(mu,1), round(mv,1)], "center_world": [round(wx,1), round(wy,1)],
                    "n_conflicts": len(conflicts), "conflicts": conflicts[:8], "comp": comp,
                })

blobs.sort(key=lambda b: -b["px_count"])
print(f"\n=== RECONSTRUCTED NON-OSM, NON-KEPT WATER-MASK BLOBS (>=120 px, total={len(blobs)}) ===")
for idx, b in enumerate(blobs[:15], 1):
    print(f"  #{idx}: px={b['px_count']} (~{b['est_ha']}ha) center_px={b['center_px']} world={b['center_world']} conflicts({b['n_conflicts']})={b['conflicts'][:5]}")

# Draw overlay image
overlay = img.copy()
draw = ImageDraw.Draw(overlay, "RGBA")
# Draw top 10 excluded blobs in orange-red
for idx, b in enumerate(blobs[:10], 1):
    col = (255, 70, 0, 140) if b["n_conflicts"] > 0 else (255, 200, 0, 140)
    for cu, cv in b["comp"]:
        overlay.putpixel((cu, cv), (220, 60, 20) if b["n_conflicts"] > 0 else (220, 180, 20))
# Draw 7 kept polygons in bright cyan
for name, pts in kept:
    draw.polygon(pts, fill=(0, 200, 255, 110), outline=(0, 255, 255, 255))
# Draw GCPs & CHKs
for p in reg["gcps"]:
    u, v = p["px"]; draw.ellipse([u-5, v-5, u+5, v+5], fill=(0, 220, 0, 230), outline=(0,0,0,255))
for p in reg["checks"]:
    u, v = p["px"]; draw.rectangle([u-5, v-5, u+5, v+5], fill=(255, 230, 0, 230), outline=(0,0,0,255))

overlay.save(OUT / "verify_1203_y9_overlay.png")
with (OUT / "audit_y9_water_1203_kept.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "n_verts", "px_area", "est_ha", "raw_mask_pct", "denoised_mask_pct", "mean_R", "mean_G", "mean_B"])
    w.writerows(kept_rows)
with (OUT / "audit_y9_water_1203_excluded_blobs.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["rank", "px_count", "est_ha", "u_min", "u_max", "v_min", "v_max", "world_x", "world_y", "n_conflicts", "conflicts"])
    for idx, b in enumerate(blobs[:15], 1):
        w.writerow([idx, b["px_count"], b["est_ha"], b["u_range"][0], b["u_range"][1], b["v_range"][0], b["v_range"][1], b["center_world"][0], b["center_world"][1], b["n_conflicts"], "; ".join(b["conflicts"])])
