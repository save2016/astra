"""Independent READ-ONLY audit script for Yuanmingyuan Y6 (commit 1faad0f) vs Y0-Y5 (1412218).
Author: 大黄 (independent review; does NOT use repo check*.py).
"""

import csv
import json
import math
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/workspace/review-dahuang")
QIP = REPO / "3D紫禁城" / "Qing_Imperial_Palace"
ENTRY_Y6 = QIP / "blender" / "圆明三园_结构校核.blend"
MOD_CC_Y6 = QIP / "modules" / "yuanmingyuan" / "长春园与西洋楼.blend"
ENTRY_Y5 = Path("/tmp/ymy_1412218/blender/圆明三园_结构校核.blend")
OUT_DIR = REPO / "3D紫禁城" / "评审结果" / "scripts_大黄_圆明园Y6"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Official 40 scenes of Yuanmingyuan (圆明园四十景)
FORTY_SCENES = [
    "正大光明", "勤政亲贤", "九洲清晏", "镂月开云", "天然图画",
    "碧桐书院", "慈云普护", "上下天光", "杏花春馆", "坦坦荡荡",
    "茹古涵今", "长春仙馆", "万方安和", "武陵春色", "山高水长",
    "月地云居", "鸿慈永祜", "汇芳书院", "日天琳宇", "澹泊宁静",
    "映水兰香", "水木明瑟", "濂溪乐处", "多稼如云", "鱼跃鸢飞",
    "北远山村", "西峰秀色", "四宜书屋", "方壶胜境", "澡身浴德",
    "平湖秋月", "蓬岛瑶台", "接秀山房", "别有洞天", "夹镜鸣琴",
    "涵虚朗鉴", "廓然大公", "坐石临流", "曲院风荷", "洞天深处",
]
# Aliases used in repo (e.g., 淡泊宁静 for 澹泊宁静, 日光琳宇 for 日天琳宇, 安佑宫 for 鸿慈永祜)
SCENE_ALIASES = {
    "澹泊宁静": ["澹泊宁静", "淡泊宁静"],
    "日天琳宇": ["日天琳宇", "日光琳宇"],
    "鸿慈永祜": ["鸿慈永祜", "安佑宫"],
}

WHITELIST_NAMED = {
    "YMY_万方安和_卍字殿",
    "YMY_海岳开襟_圆形石岛台",
    "YMY_方壶胜境_临水月台",
    "YMY_上下天光_水榭曲廊",
    "YMY_蓬岛瑶台_东岛桥",
    "YMY_蓬岛瑶台_西岛桥",
    "YMY_绮春园_残桥",
}

def is_whitelisted(name):
    return name in WHITELIST_NAMED or name.startswith("YMY_桥_")

def world_top_area(obj):
    if obj is None or obj.type != "MESH":
        return 0.0
    mw = obj.matrix_world
    verts = [mw @ v.co for v in obj.data.vertices]
    area = 0.0
    for p in obj.data.polygons:
        if len(p.vertices) < 3:
            continue
        # compute world normal & area via fan triangulation
        v0 = verts[p.vertices[0]]
        n_sum = Vector((0.0, 0.0, 0.0))
        for k in range(1, len(p.vertices) - 1):
            e1 = verts[p.vertices[k]] - v0
            e2 = verts[p.vertices[k + 1]] - v0
            n_sum += e1.cross(e2)
        if n_sum.z > 0:
            # Check if top-facing (normal.z > 0.5)
            mag = n_sum.length
            if mag > 1e-12 and (n_sum.z / mag) > 0.5:
                area += 0.5 * mag
    return area

def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def build_bvh(obj):
    mw = obj.matrix_world
    verts = [mw @ v.co for v in obj.data.vertices]
    polys = [list(p.vertices) for p in obj.data.polygons]
    return BVHTree.FromPolygons(verts, polys)

def poly_area_2d(ring):
    s = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return abs(s) * 0.5

def poly_perim_2d(ring):
    p = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % n]
        p += math.hypot(x1 - x0, y1 - y0)
    return p

def pt_in_poly_2d(x, y, ring):
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-15) + xi):
            inside = not inside
        j = i
    return inside

def ellipse_fit_metrics(ring):
    """Fit axis-aligned ellipse to ring and return (cx, cy, rx, ry, rms_res, max_res)."""
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    rx = 0.5 * (max(xs) - min(xs))
    ry = 0.5 * (max(ys) - min(ys))
    if rx < 1e-6 or ry < 1e-6:
        return (cx, cy, rx, ry, 999.0, 999.0)
    errs = []
    for x, y in ring:
        dx, dy = x - cx, y - cy
        # radial distance from ellipse along ray from center
        t = math.hypot(dx / rx, dy / ry)
        if t > 1e-9:
            r_actual = math.hypot(dx, dy)
            r_ell = r_actual / t
            errs.append(abs(r_actual - r_ell))
    rms = math.sqrt(sum(e * e for e in errs) / len(errs)) if errs else 0.0
    mx = max(errs) if errs else 0.0
    return (cx, cy, rx, ry, rms, mx)

def find_layer_col(layer_col, target_name):
    if layer_col.collection.name == target_name:
        return layer_col
    for ch in layer_col.children:
        res = find_layer_col(ch, target_name)
        if res is not None:
            return res
    return None

def collect_water_components(water_obj):
    """Find connected components of top-facing polygons of water_obj."""
    mw = water_obj.matrix_world
    verts = [mw @ v.co for v in water_obj.data.vertices]
    top_polys = []
    vert_to_polys = defaultdict(list)
    for idx, p in enumerate(water_obj.data.polygons):
        if len(p.vertices) < 3:
            continue
        v0 = verts[p.vertices[0]]
        n_sum = Vector((0.0, 0.0, 0.0))
        for k in range(1, len(p.vertices) - 1):
            n_sum += (verts[p.vertices[k]] - v0).cross(verts[p.vertices[k + 1]] - v0)
        mag = n_sum.length
        if mag > 1e-12 and (n_sum.z / mag) > 0.5:
            area = 0.5 * mag
            pid = len(top_polys)
            top_polys.append((list(p.vertices), area))
            for vi in p.vertices:
                vert_to_polys[vi].append(pid)
    visited = [False] * len(top_polys)
    comps = []
    for i in range(len(top_polys)):
        if visited[i]:
            continue
        q = deque([i])
        visited[i] = True
        area_sum = 0.0
        vset = set()
        while q:
            u = q.popleft()
            vlist, a = top_polys[u]
            area_sum += a
            for vi in vlist:
                vset.add(vi)
                for nb in vert_to_polys[vi]:
                    if not visited[nb]:
                        visited[nb] = True
                        q.append(nb)
        xs = [verts[vi].x for vi in vset]
        ys = [verts[vi].y for vi in vset]
        comps.append({
            "area_ha": round(area_sum / 1e4, 4),
            "area_m2": round(area_sum, 1),
            "vert_count": len(vset),
            "cx": round(0.5 * (min(xs) + max(xs)), 1),
            "cy": round(0.5 * (min(ys) + max(ys)), 1),
            "dx": round(max(xs) - min(xs), 1),
            "dy": round(max(ys) - min(ys), 1),
        })
    comps.sort(key=lambda c: -c["area_m2"])
    return comps

# ==============================================================================
# PART A: AUDIT Y6 (1faad0f)
# ==============================================================================
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y6), load_ui=False, use_scripts=False)

report = {}

# --- CHECK 1: Areas & Water objects ---
terrain_objs = {}
for name in ["YMY_Park_Footprint_Base", "YMY_Park_Land", "YMY_Water_1780_Network", "YMY_WaterRef_Fuhai_1780", "YMY_Outer_Ground", "YMY_Outer_Wall", "YMY_Partition_Walls"]:
    o = bpy.data.objects.get(name)
    if o:
        bb = world_bbox(o)
        terrain_objs[name] = {
            "exists": True,
            "visible": o.visible_get(),
            "hide_viewport": o.hide_viewport,
            "hide_render": o.hide_render,
            "top_area_ha": round(world_top_area(o) / 1e4, 4),
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "bbox": [round(v, 3) for v in bb],
        }
    else:
        terrain_objs[name] = {"exists": False}

all_water_objs = [o.name for o in bpy.data.objects if "Water" in o.name]
water_obj_y6 = bpy.data.objects.get("YMY_Water_1780_Network")
land_obj_y6 = bpy.data.objects.get("YMY_Park_Land")
base_obj_y6 = bpy.data.objects.get("YMY_Park_Footprint_Base")
water_bvh_y6 = build_bvh(water_obj_y6)
land_bvh_y6 = build_bvh(land_obj_y6)
base_bvh_y6 = build_bvh(base_obj_y6)

water_comps = collect_water_components(water_obj_y6)

report["check1_terrain_objs"] = terrain_objs
report["check1_all_water_objs"] = all_water_objs
report["check1_water_components_count"] = len(water_comps)
report["check1_water_components_top20"] = water_comps[:20]

# --- CHECK 2: Houhu Nine Islands & 九洲清晏 ---
HOUHU_NAMES = ["九洲清晏", "镂月开云", "天然图画", "碧桐书院", "慈云普护", "上下天光", "杏花春馆", "坦坦荡荡", "茹古涵今"]
# Compute Houhu water center from OSM reference
osm_path = QIP / "references" / "ymy_osm_registered.json"
osm_data = json.loads(osm_path.read_text(encoding="utf-8"))
houhu_osm = next((w for w in osm_data["waters"] if "40724042" in str(w.get("id", "")) or "后湖" in str(w.get("name", ""))), None)
if houhu_osm:
    hpts = houhu_osm["outer_rings"][0]
    hh_cx = sum(p[0] for p in hpts) / len(hpts)
    hh_cy = sum(p[1] for p in hpts) / len(hpts)
else:
    hh_cx, hh_cy = -590.0, -70.0

houhu_scenes = {}
for sname in HOUHU_NAMES:
    matched = [o for o in bpy.context.view_layer.objects if o.type == "MESH" and o.visible_get() and sname in o.name]
    if matched:
        bbs = [world_bbox(o) for o in matched]
        x0 = min(b[0] for b in bbs); x1 = max(b[1] for b in bbs)
        y0 = min(b[2] for b in bbs); y1 = max(b[3] for b in bbs)
        z0 = min(b[4] for b in bbs); z1 = max(b[5] for b in bbs)
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        # azimuth: 0=N, 90=E, 180=S, 270=W
        az = (math.degrees(math.atan2(cx - hh_cx, cy - hh_cy)) + 360.0) % 360.0
        dist = math.hypot(cx - hh_cx, cy - hh_cy)
        houhu_scenes[sname] = {
            "objs": [o.name for o in matched],
            "cx": round(cx, 1), "cy": round(cy, 1),
            "dx": round(x1 - x0, 1), "dy": round(y1 - y0, 1), "dz": round(z1 - z0, 1),
            "azimuth_deg": round(az, 1),
            "dist_from_houhu_m": round(dist, 1),
        }
    else:
        houhu_scenes[sname] = {"objs": []}

# Land connectivity grid around Houhu (X in [-900, -320], Y in [-320, 220], step 4.0m)
gx0, gx1, gy0, gy1, gstep = -900.0, -320.0, -320.0, 220.0, 4.0
nx = int((gx1 - gx0) / gstep) + 1
ny = int((gy1 - gy0) / gstep) + 1
is_land = [[False] * ny for _ in range(nx)]
for ix in range(nx):
    x = gx0 + ix * gstep
    for iy in range(ny):
        y = gy0 + iy * gstep
        wloc, _, _, _ = water_bvh_y6.ray_cast(Vector((x, y, 2.0)), Vector((0.0, 0.0, -1.0)), 4.0)
        if wloc is None:
            lloc, _, _, _ = land_bvh_y6.ray_cast(Vector((x, y, 2.0)), Vector((0.0, 0.0, -1.0)), 4.0)
            if lloc is not None:
                is_land[ix][iy] = True

# Flood fill dry land components
comp_id = [[-1] * ny for _ in range(nx)]
comp_sizes = {}
cid = 0
for ix in range(nx):
    for iy in range(ny):
        if is_land[ix][iy] and comp_id[ix][iy] == -1:
            q = deque([(ix, iy)])
            comp_id[ix][iy] = cid
            cnt = 0
            touches_border = False
            while q:
                ux, uy = q.popleft()
                cnt += 1
                if ux == 0 or ux == nx - 1 or uy == 0 or uy == ny - 1:
                    touches_border = True
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    vx, vy = ux + dx, uy + dy
                    if 0 <= vx < nx and 0 <= vy < ny and is_land[vx][vy] and comp_id[vx][vy] == -1:
                        comp_id[vx][vy] = cid
                        q.append((vx, vy))
            comp_sizes[cid] = {"cells": cnt, "area_ha": round(cnt * gstep * gstep / 1e4, 3), "touches_border_mainland": touches_border}
            cid += 1

for sname, info in houhu_scenes.items():
    if info["objs"]:
        ix = max(0, min(nx - 1, int(round((info["cx"] - gx0) / gstep))))
        iy = max(0, min(ny - 1, int(round((info["cy"] - gy0) / gstep))))
        c = comp_id[ix][iy]
        info["land_component_id"] = c
        info["land_component_info"] = comp_sizes.get(c, None)

report["check2_houhu_center"] = [round(hh_cx, 1), round(hh_cy, 1)]
report["check2_houhu_scenes"] = houhu_scenes
report["check2_distinct_land_components_for_9_scenes"] = len(set(v.get("land_component_id") for v in houhu_scenes.values() if v.get("land_component_id") is not None))

# --- CHECK 3: Independent water overlap, bridges, OOB, Z, 3D clashes ---
skip_prefixes = ("YMY_Water_", "YMY_WaterRef_", "YMY_Island_", "YMY_Park_", "YMY_Outer_Ground")
vis_objs = [o for o in bpy.context.view_layer.objects if o.type == "MESH" and o.visible_get() and not o.name.startswith(skip_prefixes)]

y6_obj_records = {}
water_hits_all = []
bridge_audit = []
oob_issues = []
z_issues = []
bvhs_y6 = {}

for o in vis_objs:
    bb = world_bbox(o)
    mw = o.matrix_world
    verts_w = [mw @ v.co for v in o.data.vertices]
    cx, cy = 0.5 * (bb[0] + bb[1]), 0.5 * (bb[2] + bb[3])
    dx, dy, dz = bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4]
    y6_obj_records[o.name] = {
        "cx": round(cx, 2), "cy": round(cy, 2),
        "dx": round(dx, 2), "dy": round(dy, 2), "dz": round(dz, 2),
        "min_z": round(bb[4], 3), "max_z": round(bb[5], 3),
        "verts": len(o.data.vertices), "faces": len(o.data.polygons),
        "whitelisted": is_whitelisted(o.name),
    }

    # OOB check: test all vertices against base_bvh_y6
    oob_cnt = 0
    for v in verts_w:
        loc, _, _, _ = base_bvh_y6.ray_cast(Vector((v.x, v.y, 2.0)), Vector((0.0, 0.0, -1.0)), 6.0)
        if loc is None:
            oob_cnt += 1
    if oob_cnt > 0:
        oob_issues.append({"name": o.name, "oob_verts": oob_cnt, "total_verts": len(verts_w), "bbox": [round(x, 2) for x in bb]})

    # Z check (non-whitelisted should sit near LAND_Z=0.40)
    if not is_whitelisted(o.name):
        if bb[4] > 0.45 or bb[4] < 0.35:
            z_issues.append({"name": o.name, "min_z": round(bb[4], 3), "max_z": round(bb[5], 3), "note": "floating" if bb[4] > 0.45 else "below_land_z"})
    else:
        if bb[4] > 0.45:
            z_issues.append({"name": o.name, "min_z": round(bb[4], 3), "max_z": round(bb[5], 3), "note": "whitelisted_floating"})

    # Dense water overlap check: test ALL vertices (not just 60!) + 2D grid inside bbox for bridges/buildings
    vert_water_hits = 0
    for v in verts_w:
        loc, _, _, _ = water_bvh_y6.ray_cast(Vector((v.x, v.y, 2.0)), Vector((0.0, 0.0, -1.0)), 4.0)
        if loc is not None:
            vert_water_hits += 1

    # Also test 2D grid over object's own BVH (raycast down onto object first, then onto water!)
    obvh = build_bvh(o)
    bvhs_y6[o.name] = obvh
    step = max(1.0, min(2.0, max(dx, dy) / 25.0))
    if dx * dy > 50000:  # huge walls like YMY_Outer_Wall / YMY_Partition_Walls: sample edges/verts directly
        grid_total = len(verts_w)
        grid_water = vert_water_hits
        est_water_area_m2 = None
    else:
        grid_total = 0
        grid_water = 0
        x = bb[0] + 0.5 * step
        while x < bb[1]:
            y = bb[2] + 0.5 * step
            while y < bb[3]:
                oloc, _, _, _ = obvh.ray_cast(Vector((x, y, bb[5] + 2.0)), Vector((0.0, 0.0, -1.0)), dz + 4.0)
                if oloc is not None:
                    grid_total += 1
                    wloc, _, _, _ = water_bvh_y6.ray_cast(Vector((x, y, 2.0)), Vector((0.0, 0.0, -1.0)), 4.0)
                    if wloc is not None:
                        grid_water += 1
                y += step
            x += step
        est_water_area_m2 = round(grid_water * step * step, 1)

    if vert_water_hits > 0 or grid_water > 0:
        water_hits_all.append({
            "name": o.name,
            "whitelisted": is_whitelisted(o.name),
            "vert_water_hits": vert_water_hits,
            "total_verts": len(verts_w),
            "grid_water_hits": grid_water,
            "grid_total_hits": grid_total,
            "water_pct": round(100.0 * grid_water / max(1, grid_total), 1),
            "est_water_area_m2": est_water_area_m2,
        })

    if "桥" in o.name:
        bridge_audit.append({
            "name": o.name,
            "cx": round(cx, 1), "cy": round(cy, 1),
            "dx": round(dx, 1), "dy": round(dy, 1),
            "grid_water_hits": grid_water,
            "grid_total_hits": grid_total,
            "water_pct": round(100.0 * grid_water / max(1, grid_total), 1),
            "over_water": grid_water > 0,
        })

# 3D BVHTree clash check across all vis_objs
clashes_3d = []
n_vis = len(vis_objs)
bbs_list = [world_bbox(o) for o in vis_objs]
for i in range(n_vis):
    bi = bbs_list[i]
    oi = vis_objs[i]
    for j in range(i + 1, n_vis):
        bj = bbs_list[j]
        if not (bi[0] + 0.05 < bj[1] and bj[0] + 0.05 < bi[1] and
                bi[2] + 0.05 < bj[3] and bj[2] + 0.05 < bi[3] and
                bi[4] + 0.05 < bj[5] and bj[4] + 0.05 < bi[5]):
            continue
        oj = vis_objs[j]
        hits = bvhs_y6[oi.name].overlap(bvhs_y6[oj.name])
        if hits:
            clashes_3d.append((oi.name, oj.name, len(hits)))

report["check3_total_vis_objs"] = n_vis
report["check3_non_whitelisted_water_hits"] = [x for x in water_hits_all if not x["whitelisted"]]
report["check3_whitelisted_water_hits"] = [x for x in water_hits_all if x["whitelisted"]]
report["check3_bridge_audit"] = bridge_audit
report["check3_oob_issues"] = oob_issues
report["check3_z_issues"] = z_issues
report["check3_clashes_3d"] = clashes_3d

# --- CHECK 4: Template reuse & 40-scenes coverage ---
bldg_objs = [o for o in vis_objs if not o.name.startswith(("YMY_Hill_", "YMY_Outer_Wall", "YMY_Partition_Walls"))]
vf_sig = Counter((len(o.data.vertices), len(o.data.polygons)) for o in bldg_objs)
dim_sig = Counter((round(y6_obj_records[o.name]["dx"], 1), round(y6_obj_records[o.name]["dy"], 1), round(y6_obj_records[o.name]["dz"], 1)) for o in bldg_objs)

vf_groups = defaultdict(list)
for o in bldg_objs:
    vf_groups[(len(o.data.vertices), len(o.data.polygons))].append(o.name)

repeated_vf = {f"v{k[0]}_f{k[1]}": v for k, v in sorted(vf_groups.items(), key=lambda kv: -len(kv[1])) if len(v) >= 2}
repeated_vf_total_objs = sum(len(v) for v in repeated_vf.values())

all_names_str = " ".join(o.name for o in bpy.data.objects)
present_scenes = []
missing_scenes = []
for s in FORTY_SCENES:
    aliases = SCENE_ALIASES.get(s, [s])
    if any(a in all_names_str for a in aliases):
        present_scenes.append(s)
    else:
        missing_scenes.append(s)

report["check4_bldg_count"] = len(bldg_objs)
report["check4_unique_vf_sigs"] = len(vf_sig)
report["check4_repeated_vf_total_objs"] = repeated_vf_total_objs
report["check4_repeated_vf_groups"] = {k: {"count": len(v), "sample": v[:8]} for k, v in list(repeated_vf.items())[:15]}
report["check4_unique_dim_sigs"] = len(dim_sig)
report["check4_present_40_scenes_count"] = len(present_scenes)
report["check4_missing_40_scenes"] = missing_scenes

# --- CHECK 5: 远瀛观 in entry blend ---
yyg_entry = {}
for o in bpy.data.objects:
    if "远瀛观" in o.name or "大水法" in o.name or "观水法" in o.name:
        bb = world_bbox(o)
        yyg_entry[o.name] = {
            "collections": [c.name for c in o.users_collection],
            "hide_viewport": o.hide_viewport,
            "hide_render": o.hide_render,
            "hide_get": o.hide_get(),
            "visible_get": o.visible_get(),
            "in_view_layer": o.name in bpy.context.view_layer.objects,
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "bbox": [round(v, 2) for v in bb],
        }
col_1780_entry = bpy.data.collections.get("1780后添建")
lc_1780_entry = find_layer_col(bpy.context.view_layer.layer_collection, "1780后添建")
report["check5_entry_yyg_objs"] = yyg_entry
report["check5_entry_col_1780"] = {
    "exists": col_1780_entry is not None,
    "hide_viewport": col_1780_entry.hide_viewport if col_1780_entry else None,
    "hide_render": col_1780_entry.hide_render if col_1780_entry else None,
    "objects": [o.name for o in col_1780_entry.objects] if col_1780_entry else [],
    "layer_col_exclude": lc_1780_entry.exclude if lc_1780_entry else None,
    "layer_col_hide_viewport": lc_1780_entry.hide_viewport if lc_1780_entry else None,
}

# --- CHECK 5b: Open 长春园与西洋楼.blend directly ---
bpy.ops.wm.open_mainfile(filepath=str(MOD_CC_Y6), load_ui=False, use_scripts=False)
col_1780_mod = bpy.data.collections.get("1780后添建")
lc_1780_mod = find_layer_col(bpy.context.view_layer.layer_collection, "1780后添建")
yyg_mod = {}
for o in bpy.data.objects:
    if "远瀛观" in o.name:
        yyg_mod[o.name] = {
            "collections": [c.name for c in o.users_collection],
            "hide_viewport": o.hide_viewport,
            "hide_render": o.hide_render,
            "hide_get": o.hide_get(),
            "visible_get": o.visible_get(),
        }
report["check5_module_yyg_objs"] = yyg_mod
report["check5_module_col_1780"] = {
    "exists": col_1780_mod is not None,
    "hide_viewport": col_1780_mod.hide_viewport if col_1780_mod else None,
    "hide_render": col_1780_mod.hide_render if col_1780_mod else None,
    "layer_col_exclude": lc_1780_mod.exclude if lc_1780_mod else None,
    "layer_col_hide_viewport": lc_1780_mod.hide_viewport if lc_1780_mod else None,
}

# ==============================================================================
# PART B: COMPARE AGAINST Y5 (1412218) — movement & water-notching
# ==============================================================================
bpy.ops.wm.open_mainfile(filepath=str(ENTRY_Y5), load_ui=False, use_scripts=False)

y5_water_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("YMY_Water_")]
y5_water_bvhs = [build_bvh(o) for o in y5_water_objs]

def pt_in_y5_water(x, y):
    for bvh in y5_water_bvhs:
        loc, _, _, _ = bvh.ray_cast(Vector((x, y, 2.0)), Vector((0.0, 0.0, -1.0)), 4.0)
        if loc is not None:
            return True
    return False

# Compare all named scenes flagged in Y5
FLAGGED_KEYWORDS = [
    "九洲清晏", "敷春堂", "迎晖殿", "濂溪乐处", "曲院风荷",
    "方壶胜境", "鉴碧亭", "蓬岛瑶台", "Partition_Walls",
    "坦坦荡荡", "上下天光", "镂月开云", "天然图画", "碧桐书院", "慈云普护", "杏花春馆", "茹古涵今",
    "涵虚朗鉴", "平湖秋月", "接秀山房", "夹镜鸣琴", "别有洞天",
]

comparison_rows = []
for o5 in bpy.context.view_layer.objects:
    if o5.type != "MESH" or o5.name.startswith(skip_prefixes):
        continue
    bb5 = world_bbox(o5)
    cx5, cy5 = 0.5 * (bb5[0] + bb5[1]), 0.5 * (bb5[2] + bb5[3])
    # Check if o5 centroid or verts were on water in Y5
    mw5 = o5.matrix_world
    v5_w = [mw5 @ v.co for v in o5.data.vertices]
    step5 = max(1, len(v5_w) // 80)
    y5_whits = sum(1 for vi in range(0, len(v5_w), step5) if pt_in_y5_water(v5_w[vi].x, v5_w[vi].y))
    y5_sample_n = len(range(0, len(v5_w), step5))

    y6_rec = y6_obj_records.get(o5.name)
    if y6_rec:
        dx_m = round(y6_rec["cx"] - cx5, 2)
        dy_m = round(y6_rec["cy"] - cy5, 2)
        dist_m = round(math.hypot(dx_m, dy_m), 2)
        status = "MATCHED"
    else:
        dx_m = dy_m = dist_m = None
        status = "RENAMED_OR_REMOVED"

    if y5_whits > 0 or any(k in o5.name for k in FLAGGED_KEYWORDS):
        comparison_rows.append({
            "name": o5.name,
            "status": status,
            "y5_cx": round(cx5, 1), "y5_cy": round(cy5, 1),
            "y6_cx": y6_rec["cx"] if y6_rec else None,
            "y6_cy": y6_rec["cy"] if y6_rec else None,
            "move_dist_m": dist_m,
            "y5_water_hits": f"{y5_whits}/{y5_sample_n}",
        })

# Now also analyze all 29 restored water bodies from ymy_terrain.py against Y5 water & Y6 water
sys.path.insert(0, str(QIP / "scripts"))
import ymy_terrain
restored = ymy_terrain.build_1780_restored_waters()
dry_pads = ymy_terrain.get_dry_land_pads(osm_data)

# Re-open Y6 briefly to raycast restored waters against Y6 water_bvh
# Actually we already have water_bvh_y6 in memory! (BVHTree persists in Python memory!)
restored_rows = []
for name, ring, cat in restored:
    raw_area_ha = poly_area_2d(ring) / 1e4
    perim = poly_perim_2d(ring)
    circ = (4.0 * math.pi * poly_area_2d(ring)) / (perim * perim) if perim > 0 else 0.0
    cx, cy, rx, ry, rms, mx = ellipse_fit_metrics(ring)
    # Estimate actual net new water area (inside ring, present in Y6 water, NOT in Y5 water) on 4m grid
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    step = 4.0
    in_ring = 0
    in_y6_w = 0
    in_y5_w = 0
    net_new = 0
    x = min(xs) + 0.5 * step
    while x < max(xs):
        y = min(ys) + 0.5 * step
        while y < max(ys):
            if pt_in_poly_2d(x, y, ring):
                in_ring += 1
                w6 = water_bvh_y6.ray_cast(Vector((x, y, 2.0)), Vector((0.0, 0.0, -1.0)), 4.0)[0] is not None
                w5 = pt_in_y5_water(x, y)
                if w6:
                    in_y6_w += 1
                if w5:
                    in_y5_w += 1
                if w6 and not w5:
                    net_new += 1
            y += step
        x += step
    restored_rows.append({
        "name": name,
        "category": cat,
        "verts": len(ring),
        "raw_area_ha": round(raw_area_ha, 3),
        "net_new_area_ha": round(net_new * step * step / 1e4, 3),
        "overlap_y5_ha": round(in_y5_w * step * step / 1e4, 3),
        "clipped_or_cutout_ha": round((in_ring - in_y6_w) * step * step / 1e4, 3),
        "cx": round(cx, 1), "cy": round(cy, 1),
        "rx": round(rx, 1), "ry": round(ry, 1),
        "circularity": round(circ, 4),
        "ellipse_rms_m": round(rms, 4),
        "ellipse_max_m": round(mx, 4),
        "is_math_ellipse": mx < 0.05,
    })

dry_pad_total_ha = sum(poly_area_2d(p) for p in dry_pads) / 1e4
# Estimate how much of Y5 water was carved away by dry_pads in Y6 (Y5 water present, Y6 water absent!)
carved_y5_water_m2 = 0.0
for pad in dry_pads:
    xs = [p[0] for p in pad]; ys = [p[1] for p in pad]
    step = 4.0
    x = min(xs) + 0.5 * step
    while x < max(xs):
        y = min(ys) + 0.5 * step
        while y < max(ys):
            if pt_in_poly_2d(x, y, pad):
                if pt_in_y5_water(x, y) and water_bvh_y6.ray_cast(Vector((x, y, 2.0)), Vector((0.0, 0.0, -1.0)), 4.0)[0] is None:
                    carved_y5_water_m2 += step * step
            y += step
        x += step

report["check1_restored_waters_count"] = len(restored_rows)
report["check1_restored_waters_raw_sum_ha"] = round(sum(r["raw_area_ha"] for r in restored_rows), 3)
report["check1_restored_waters_net_new_sum_ha"] = round(sum(r["net_new_area_ha"] for r in restored_rows), 3)
report["check1_restored_waters"] = restored_rows
report["check3_dry_pads_count"] = len(dry_pads)
report["check3_dry_pads_total_ha"] = round(dry_pad_total_ha, 3)
report["check3_y5_water_carved_by_dry_pads_ha"] = round(carved_y5_water_m2 / 1e4, 3)
report["check3_y5_vs_y6_flagged_comparison"] = comparison_rows

# Write JSON & CSVs
(OUT_DIR / "audit_y6_summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

with (OUT_DIR / "check1_restored_waters.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(restored_rows[0].keys()))
    w.writeheader()
    w.writerows(restored_rows)

with (OUT_DIR / "check3_y5_vs_y6_buildings.csv").open("w", newline="", encoding="utf-8") as f:
    if comparison_rows:
        w = csv.DictWriter(f, fieldnames=list(comparison_rows[0].keys()))
        w.writeheader()
        w.writerows(comparison_rows)

with (OUT_DIR / "check3_bridges.csv").open("w", newline="", encoding="utf-8") as f:
    if bridge_audit:
        w = csv.DictWriter(f, fieldnames=list(bridge_audit[0].keys()))
        w.writeheader()
        w.writerows(bridge_audit)

print("AUDIT_DONE_OK")
print("Check1 terrain areas:", {k: v.get("top_area_ha") for k, v in terrain_objs.items() if v.get("exists")})
print("Check1 restored count:", len(restored_rows), "raw_sum_ha:", report["check1_restored_waters_raw_sum_ha"], "net_new_sum_ha:", report["check1_restored_waters_net_new_sum_ha"], "math_ellipses:", sum(1 for r in restored_rows if r["is_math_ellipse"]))
print("Check2 distinct land components for 9 scenes:", report["check2_distinct_land_components_for_9_scenes"])
print("Check3 non-whitelisted water hits:", len(report["check3_non_whitelisted_water_hits"]), "whitelisted:", len(report["check3_whitelisted_water_hits"]), "3D clashes:", len(clashes_3d), "OOB:", len(oob_issues), "Z issues:", len(z_issues))
print("Check3 bridges total:", len(bridge_audit), "dry-land bridges (0% water):", sum(1 for b in bridge_audit if not b["over_water"]))
print("Check3 dry pads:", len(dry_pads), "total_ha:", report["check3_dry_pads_total_ha"], "carved_y5_water_ha:", report["check3_y5_water_carved_by_dry_pads_ha"])
print("Check4 bldg_count:", len(bldg_objs), "unique_vf:", len(vf_sig), "repeated_vf_objs:", repeated_vf_total_objs, "40_scenes:", len(present_scenes), "missing:", missing_scenes)
print("Check5 entry 1780后添建:", report["check5_entry_col_1780"])
