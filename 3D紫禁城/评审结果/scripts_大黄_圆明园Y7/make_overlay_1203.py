
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
OUT = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y7")

reg = json.loads((ROOT / "references" / "ymy_dipan_1203_reg.json").read_text(encoding="utf-8"))
ax = reg["affine_x"]
ay = reg["affine_y"]

# Invert 2x2 affine: [x - ax2; y - ay2] = [[ax0, ax1], [ay0, ay1]] [u; v]
det = ax[0] * ay[1] - ax[1] * ay[0]
def world_to_px(x, y):
    dx = x - ax[2]
    dy = y - ay[2]
    u = (ay[1] * dx - ax[1] * dy) / det
    v = (-ay[0] * dx + ax[0] * dy) / det
    return (u, v)

# Parse ymy_terrain.py by importing only build_1780_traced_waters? Wait: ymy_terrain imports bpy!
# Instead, safely exec just clean_ring, make_canal_poly, and build_1780_traced_waters in pure python!
src = (ROOT / "scripts" / "ymy_terrain.py").read_text(encoding="utf-8")
ns = {"math": math}
def clean_ring(pts, ccw=True):
    return list(pts)
ns["clean_ring"] = clean_ring

# Extract make_canal_poly and build_1780_traced_waters
import ast
tree = ast.parse(src)
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in ("make_canal_poly", "build_1780_traced_waters"):
        code = compile(ast.Module(body=[node], type_ignores=[]), "<ymy_terrain>", "exec")
        exec(code, ns)

def px_to_world(u, v):
    return (round(ax[0] * u + ax[1] * v + ax[2], 2), round(ay[0] * u + ay[1] * v + ay[2], 2))

traced = ns["build_1780_traced_waters"](px_to_world)

# Also inspect AST of build_1780_traced_waters to see which entries use tr(...) vs make_canal_poly(...) vs raw world coords
im = Image.open(ROOT / "references" / "ymy_dipan_1203.png").convert("RGBA")
overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

summary = []
for name, ring, cat, source, grade in traced:
    px_pts = [world_to_px(x, y) for x, y in ring]
    is_canal = "河" in name
    fill = (255, 50, 50, 110) if is_canal else (0, 160, 255, 100)
    outline = (255, 0, 0, 255) if is_canal else (0, 80, 255, 255)
    draw.polygon(px_pts, fill=fill, outline=outline)
    u_avg = sum(p[0] for p in px_pts) / len(px_pts)
    v_avg = sum(p[1] for p in px_pts) / len(px_pts)
    summary.append({"name": name, "n_pts": len(ring), "is_canal": is_canal, "u_avg": round(u_avg, 1), "v_avg": round(v_avg, 1), "source": source, "grade": grade})

# Draw GCPs (green circles) and Check points (yellow squares)
for p in reg["gcps"]:
    u, v = p["px"]
    draw.ellipse([u-5, v-5, u+5, v+5], fill=(0, 220, 0, 220), outline=(0, 0, 0, 255), width=2)
    # Also draw where OSM projects to in pixel space
    uo, vo = world_to_px(p["osm"][0], p["osm"][1])
    draw.line([(u, v), (uo, vo)], fill=(0, 255, 0, 255), width=2)

for p in reg["checks"]:
    u, v = p["px"]
    draw.rectangle([u-5, v-5, u+5, v+5], fill=(255, 220, 0, 220), outline=(0, 0, 0, 255), width=2)
    uo, vo = world_to_px(p["osm"][0], p["osm"][1])
    draw.line([(u, v), (uo, vo)], fill=(255, 220, 0, 255), width=2)

out_img = Image.alpha_composite(im, overlay).convert("RGB")
out_path = OUT / "overlay_y7_waters_on_1203.png"
out_img.save(out_path)
print("OVERLAY_SAVED:", out_path, "count=", len(summary))
