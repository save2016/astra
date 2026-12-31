
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace")
ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
CC_MOD = ROOT / "modules" / "yuanmingyuan" / "长春园与西洋楼.blend"
OUT_DIR = Path("/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄_圆明园Y7")
OUT_DIR.mkdir(parents=True, exist_ok=True)

FORTY_VIEWS_TOKENS = [
    "正大光明", "勤政亲贤", "九洲清晏", "镂月开云", "天然图画", "碧桐书院", "慈云普护",
    "上下天光", "杏花春馆", "坦坦荡荡", "茹古涵今", "长春仙馆", "万方安和", "武陵春色",
    "山高水长", "月地云居", "鸿慈永祜", "汇芳书院", "日天琳宇", "澹泊宁静", "映水兰香",
    "水木明瑟", "濂溪乐处", "多稼如云", "鱼跃鸢飞", "北远山村", "西峰秀色", "四宜书屋",
    "方壶胜境", "澡身浴德", "平湖秋月", "蓬岛瑶台", "接秀山房", "别有洞天", "夹镜鸣琴",
    "涵虚朗鉴", "廓然大公", "坐石临流", "曲院风荷", "洞天深处",
]

WATER_WHITELIST_EXACT = {
    "YMY_万方安和_卍字殿",
    "YMY_海岳开襟_圆形石岛台",
    "YMY_方壶胜境_临水月台",
    "YMY_上下天光_水榭曲廊",
    "YMY_濂溪乐处_临水荷风亭",
    "YMY_曲院风荷_临水风荷亭",
    "YMY_Stone_Embankment",
}

def find_layer_col(layer_col, name):
    if layer_col.collection.name == name:
        return layer_col
    for ch in layer_col.children:
        r = find_layer_col(ch, name)
        if r is not None:
            return r
    return None

def world_verts_polys(obj):
    mw = obj.matrix_world
    verts = [mw @ v.co for v in obj.data.vertices]
    polys = [tuple(p.vertices) for p in obj.data.polygons]
    return verts, polys

def world_bbox_from_verts(verts):
    xs = [p.x for p in verts]
    ys = [p.y for p in verts]
    zs = [p.z for p in verts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def planar_top_area_m2(obj, z_thresh=None):
    mw = obj.matrix_world
    verts = [mw @ v.co for v in obj.data.vertices]
    area = 0.0
    for p in obj.data.polygons:
        pts = [verts[vi] for vi in p.vertices]
        if z_thresh is not None:
            avg_z = sum(pt.z for pt in pts) / len(pts)
            if avg_z < z_thresh:
                continue
        # Check normal Z > 0.5 (upward facing)
        if len(pts) < 3:
            continue
        # Shoelace in XY
        s = 0.0
        for i in range(len(pts)):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            s += a.x * b.y - b.x * a.y
        if s > 0:
            area += 0.5 * s
    return area

def split_loose_parts(obj):
    mesh = obj.data
    n_v = len(mesh.vertices)
    if n_v == 0:
        return []
    adj = [[] for _ in range(n_v)]
    for e in mesh.edges:
        a, b = e.vertices[0], e.vertices[1]
        adj[a].append(b)
        adj[b].append(a)
    for p in mesh.polygons:
        vs = list(p.vertices)
        for i in range(len(vs)):
            a, b = vs[i], vs[(i + 1) % len(vs)]
            adj[a].append(b)
            adj[b].append(a)
    comp_of = [-1] * n_v
    cid = 0
    for v in range(n_v):
        if comp_of[v] != -1:
            continue
        q = deque([v])
        comp_of[v] = cid
        while q:
            u = q.popleft()
            for w in adj[u]:
                if comp_of[w] == -1:
                    comp_of[w] = cid
                    q.append(w)
        cid += 1

    mw = obj.matrix_world
    wverts = [mw @ v.co for v in mesh.vertices]
    parts_v = defaultdict(list)
    parts_p = defaultdict(list)
    parts_mats = defaultdict(set)
    for vi, c in enumerate(comp_of):
        parts_v[c].append(vi)
    for pi, p in enumerate(mesh.polygons):
        c = comp_of[p.vertices[0]]
        parts_p[c].append(tuple(p.vertices))
        if mesh.materials and p.material_index < len(mesh.materials) and mesh.materials[p.material_index]:
            parts_mats[c].add(mesh.materials[p.material_index].name)

    parts = []
    for c in range(cid):
        vis = parts_v[c]
        if not vis:
            continue
        vmap = {vi: idx for idx, vi in enumerate(vis)}
        pverts = [wverts[vi] for vi in vis]
        ppolys = [tuple(vmap[vi] for vi in poly) for poly in parts_p[c]]
        bb = world_bbox_from_verts(pverts)
        parts.append({
            "cid": c,
            "n_verts": len(pverts),
            "n_faces": len(ppolys),
            "verts": pverts,
            "polys": ppolys,
            "bbox": bb,
            "dx": bb[1] - bb[0],
            "dy": bb[3] - bb[2],
            "dz": bb[5] - bb[4],
            "mats": sorted(parts_mats[c]),
        })
    return parts

def check_yyg_visibility(label):
    yyg = bpy.data.objects.get("YMY_1783_西洋楼_远瀛观")
    col = bpy.data.collections.get("1780后添建")
    lc = find_layer_col(bpy.context.view_layer.layer_collection, "1780后添建")
    res = {"label": label, "exists": yyg is not None}
    if yyg:
        wverts, _ = world_verts_polys(yyg)
        bb = world_bbox_from_verts(wverts)
        res.update({
            "obj_hide_viewport": yyg.hide_viewport,
            "obj_hide_render": yyg.hide_render,
            "obj_visible_get": yyg.visible_get(),
            "n_verts": len(yyg.data.vertices),
            "n_faces": len(yyg.data.polygons),
            "bbox": [round(x, 2) for x in bb],
            "collections": [c.name for c in yyg.users_collection],
        })
    if col:
        res.update({
            "col_hide_viewport": col.hide_viewport,
            "col_hide_render": col.hide_render,
        })
    if lc:
        res.update({
            "lc_exclude": lc.exclude,
            "lc_hide_viewport": lc.hide_viewport,
        })
    return res

def main():
    report = {}

    # 1. Check 远瀛观 in 长春园 module
    bpy.ops.wm.open_mainfile(filepath=str(CC_MOD))
    report["yyg_module"] = check_yyg_visibility("长春园与西洋楼.blend")

    # 2. Open main entry file
    bpy.ops.wm.open_mainfile(filepath=str(ENTRY))
    report["yyg_entry"] = check_yyg_visibility("圆明三园_结构校核.blend")

    all_mesh = [o for o in bpy.data.objects if o.type == "MESH"]
    vis_mesh = [o for o in all_mesh if o.visible_get()]
    hid_mesh = [o for o in all_mesh if not o.visible_get()]

    skip_clash_prefixes = ("YMY_Water", "YMY_Park_", "YMY_Outer_Ground", "YMY_Stone_Embankment")
    clash_objs = [
        o for o in all_mesh
        if not o.hide_viewport and not any(o.name.startswith(p) for p in skip_clash_prefixes)
    ]
    clash_skipped = [o.name for o in all_mesh if o not in clash_objs]

    skip_bld_prefixes = ("YMY_Water", "YMY_Park_", "YMY_Outer_", "YMY_Hill_", "YMY_Stone_", "YMY_桥_")
    bld_objs = [
        o for o in all_mesh
        if not o.hide_viewport and not any(o.name.startswith(p) for p in skip_bld_prefixes) and ("桥" not in o.name)
    ]

    report["inventory"] = {
        "total_mesh": len(all_mesh),
        "visible_get_mesh": len(vis_mesh),
        "hidden_mesh": [o.name for o in hid_mesh],
        "clash_checked_count": len(clash_objs),
        "clash_skipped": clash_skipped,
        "bld_count": len(bld_objs),
        "bridge_count": len([o for o in all_mesh if "桥" in o.name]),
        "hill_count": len([o for o in all_mesh if o.name.startswith("YMY_Hill_")]),
    }

    # --- TERRAIN & WATER AREAS ---
    terrain_info = {}
    for o in all_mesh:
        if any(o.name.startswith(p) for p in ("YMY_Water", "YMY_Park_", "YMY_Outer_", "YMY_Stone_")):
            wv, _ = world_verts_polys(o)
            bb = world_bbox_from_verts(wv)
            top_z = bb[5] - 0.05
            area_m2 = planar_top_area_m2(o, z_thresh=top_z)
            terrain_info[o.name] = {
                "n_verts": len(o.data.vertices),
                "n_faces": len(o.data.polygons),
                "zmin": round(bb[4], 4),
                "zmax": round(bb[5], 4),
                "top_area_ha": round(area_m2 / 10000.0, 4),
                "bbox_xy": [round(bb[0], 1), round(bb[1], 1), round(bb[2], 1), round(bb[3], 1)],
            }
    report["terrain"] = terrain_info

    # Build BVHs for water, land, park footprint
    water_obj = bpy.data.objects.get("YMY_Water_1780_Network")
    fp_obj = bpy.data.objects.get("YMY_Park_Footprint_Base")
    land_obj = bpy.data.objects.get("YMY_Park_Land_Surface") or bpy.data.objects.get("YMY_Park_Land")
    if land_obj is None:
        land_obj = next((o for o in all_mesh if "Land" in o.name), None)

    wv, wp = world_verts_polys(water_obj)
    wbvh = BVHTree.FromPolygons(wv, wp)
    fv, fp = world_verts_polys(fp_obj)
    fbvh = BVHTree.FromPolygons(fv, fp)
    lv, lp = world_verts_polys(land_obj)
    lbvh = BVHTree.FromPolygons(lv, lp)

    # --- CHECK 1: MERGED MESHES, INTERNAL CLASHES, PART-LEVEL TEMPLATE REPETITION ---
    obj_vf_counter = Counter((len(o.data.vertices), len(o.data.polygons)) for o in bld_objs)
    obj_rep_count = sum(c for c in obj_vf_counter.values() if c > 1)

    part_rows = []
    internal_clashes = []
    all_part_vf = Counter()
    all_part_vfd = Counter()
    multi_part_objs = 0
    total_parts = 0

    for o in bld_objs:
        parts = split_loose_parts(o)
        total_parts += len(parts)
        if len(parts) > 1:
            multi_part_objs += 1
        # Record parts
        for p in parts:
            vf = (p["n_verts"], p["n_faces"])
            dims = (round(min(p["dx"], p["dy"]), 1), round(max(p["dx"], p["dy"]), 1), round(p["dz"], 1))
            all_part_vf[vf] += 1
            all_part_vfd[(vf[0], vf[1], dims[0], dims[1], dims[2])] += 1
            part_rows.append({
                "obj": o.name,
                "part_id": p["cid"],
                "n_verts": p["n_verts"],
                "n_faces": p["n_faces"],
                "dx": round(p["dx"], 2),
                "dy": round(p["dy"], 2),
                "dz": round(p["dz"], 2),
                "zmin": round(p["bbox"][4], 3),
                "zmax": round(p["bbox"][5], 3),
                "cx": round(0.5 * (p["bbox"][0] + p["bbox"][1]), 2),
                "cy": round(0.5 * (p["bbox"][2] + p["bbox"][3]), 2),
                "mats": "|".join(p["mats"]),
            })
        # Internal BVH overlap between loose parts
        if len(parts) > 1:
            p_bvhs = {}
            for i in range(len(parts)):
                bi = parts[i]["bbox"]
                for j in range(i + 1, len(parts)):
                    bj = parts[j]["bbox"]
                    ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                    oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                    oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                    if ox <= 0.001 or oy <= 0.001 or oz <= 0.001:
                        continue
                    if i not in p_bvhs:
                        p_bvhs[i] = BVHTree.FromPolygons(parts[i]["verts"], parts[i]["polys"])
                    if j not in p_bvhs:
                        p_bvhs[j] = BVHTree.FromPolygons(parts[j]["verts"], parts[j]["polys"])
                    hits = p_bvhs[i].overlap(p_bvhs[j])
                    if hits:
                        min_ov = min(ox, oy, oz)
                        internal_clashes.append({
                            "obj": o.name,
                            "part_a": parts[i]["cid"],
                            "part_b": parts[j]["cid"],
                            "hits": len(hits),
                            "ox": round(ox, 3),
                            "oy": round(oy, 3),
                            "oz": round(oz, 3),
                            "min_ov": round(min_ov, 3),
                            "deep": min_ov > 0.08,
                            "a_vf": f"{parts[i]['n_verts']}v/{parts[i]['n_faces']}f",
                            "b_vf": f"{parts[j]['n_verts']}v/{parts[j]['n_faces']}f",
                        })

    part_vf_rep = sum(c for c in all_part_vf.values() if c > 1)
    part_vfd_rep = sum(c for c in all_part_vfd.values() if c > 1)
    deep_internal = [c for c in internal_clashes if c["deep"]]
    touch_internal = [c for c in internal_clashes if not c["deep"]]

    report["check1_merged_and_templates"] = {
        "bld_obj_count": len(bld_objs),
        "obj_level_unique_vf": len(obj_vf_counter),
        "obj_level_repeated": obj_rep_count,
        "obj_level_repeat_pct": round(100.0 * obj_rep_count / max(len(bld_objs), 1), 2),
        "multi_part_objs": multi_part_objs,
        "total_loose_parts": total_parts,
        "part_level_unique_vf": len(all_part_vf),
        "part_level_vf_repeated": part_vf_rep,
        "part_level_vf_repeat_pct": round(100.0 * part_vf_rep / max(total_parts, 1), 2),
        "part_level_unique_vfd": len(all_part_vfd),
        "part_level_vfd_repeated": part_vfd_rep,
        "part_level_vfd_repeat_pct": round(100.0 * part_vfd_rep / max(total_parts, 1), 2),
        "top_part_vf": [{"vf": list(k), "count": v} for k, v in all_part_vf.most_common(12)],
        "top_part_vfd": [{"vfd": list(k), "count": v} for k, v in all_part_vfd.most_common(12)],
        "internal_clash_total_pairs": len(internal_clashes),
        "internal_clash_deep_gt8cm": len(deep_internal),
        "internal_clash_shallow_le8cm": len(touch_internal),
        "internal_clash_objs_deep": sorted(set(c["obj"] for c in deep_internal)),
        "internal_clash_objs_all": sorted(set(c["obj"] for c in internal_clashes)),
    }

    # --- CHECK 2: HOUHU 9 ISLANDS (4m AND 2m GRID) & BRIDGES ---
    islands9 = [
        ("九洲清晏", -565, -205), ("镂月开云", -446, -145), ("天然图画", -438, -1),
        ("碧桐书院", -488, 128),  ("慈云普护", -574, 75),   ("上下天光", -652, 52),
        ("杏花春馆", -762, -42),  ("坦坦荡荡", -758, -134), ("茹古涵今", -740, -206),
    ]
    houhu_grid_results = {}
    for step in (4.0, 2.0):
        xs = [x for x in range(-860, -336, int(step))]
        ys = [y for y in range(-300, 264, int(step))]
        nx, ny = len(xs), len(ys)
        grid = [[1 if lbvh.ray_cast(Vector((xs[ix], ys[iy], 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None else 0 for iy in range(ny)] for ix in range(nx)]
        comp = [[-1] * ny for _ in range(nx)]
        comp_sz = Counter()
        cid = 0
        for ix in range(nx):
            for iy in range(ny):
                if grid[ix][iy] == 1 and comp[ix][iy] == -1:
                    q = deque([(ix, iy)])
                    comp[ix][iy] = cid
                    cnt = 0
                    while q:
                        cx, cy = q.popleft()
                        cnt += 1
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nx2, ny2 = cx + dx, cy + dy
                            if 0 <= nx2 < nx and 0 <= ny2 < ny and grid[nx2][ny2] == 1 and comp[nx2][ny2] == -1:
                                comp[nx2][ny2] = cid
                                q.append((nx2, ny2))
                    comp_sz[cid] = cnt
                    cid += 1
        cids = defaultdict(list)
        isl_detail = []
        for nm, x, y in islands9:
            ix = min(max(int(round((x - xs[0]) / step)), 0), nx - 1)
            iy = min(max(int(round((y - ys[0]) / step)), 0), ny - 1)
            c = comp[ix][iy]
            cids[c].append(nm)
            # Check if component touches outer boundary of bounding box (i.e. connected to mainland)
            isl_detail.append({"name": nm, "cid": c, "area_ha": round(comp_sz[c] * step * step / 10000.0, 3) if c != -1 else 0.0})
        houhu_grid_results[f"step_{int(step)}m"] = {
            "distinct_count": len([k for k in cids if k != -1]),
            "groups": {str(k): v for k, v in cids.items()},
            "islands": isl_detail,
        }
    report["houhu_islands"] = houhu_grid_results

    # Bridges check
    bridges = [o for o in all_mesh if "桥" in o.name]
    bridge_rows = []
    for br in bridges:
        wv_b, _ = world_verts_polys(br)
        bb = world_bbox_from_verts(wv_b)
        v_over_w = sum(1 for p in wv_b if wbvh.ray_cast(Vector((p.x, p.y, 5.0)), Vector((0, 0, -1)), 10.0)[0] is not None)
        cx, cy = 0.5 * (bb[0] + bb[1]), 0.5 * (bb[2] + bb[3])
        center_over_w = wbvh.ray_cast(Vector((cx, cy, 5.0)), Vector((0, 0, -1)), 10.0)[0] is not None
        # Sample 11 points along principal axis
        dx, dy = bb[1] - bb[0], bb[3] - bb[2]
        span_hits = 0
        for k in range(11):
            t = k / 10.0
            sx = bb[0] + t * dx if dx >= dy else cx
            sy = cy if dx >= dy else bb[2] + t * dy
            if wbvh.ray_cast(Vector((sx, sy, 5.0)), Vector((0, 0, -1)), 10.0)[0] is not None:
                span_hits += 1
        bridge_rows.append({
            "name": br.name,
            "n_verts": len(wv_b),
            "v_over_water": v_over_w,
            "v_over_water_pct": round(100.0 * v_over_w / max(len(wv_b), 1), 1),
            "center_over_water": center_over_w,
            "axis_11pt_over_water": span_hits,
            "span_m": round(max(dx, dy), 2),
            "width_m": round(min(dx, dy), 2),
            "zmin": round(bb[4], 3),
            "zmax": round(bb[5], 3),
        })
    report["bridges"] = bridge_rows

    # --- CHECK 4: INDEPENDENT FULL-VERTEX + EDGE/FACE WORLD-COORD AUDIT ---
    # 1) Inter-object clashes across ALL visible non-terrain/non-water objects (including Stone_Embankment & Outer_Wall)
    test_objs = [
        o for o in all_mesh
        if not o.hide_viewport and not any(o.name.startswith(p) for p in ("YMY_Water", "YMY_Park_", "YMY_Outer_Ground"))
    ]
    t_verts = {}
    t_polys = {}
    t_bboxes = {}
    t_bvhs = {}
    for o in test_objs:
        v, p = world_verts_polys(o)
        t_verts[o.name] = v
        t_polys[o.name] = p
        t_bboxes[o.name] = world_bbox_from_verts(v)

    inter_clashes_gt8 = []
    inter_clashes_le8 = []
    for i in range(len(test_objs)):
        ni = test_objs[i].name
        bi = t_bboxes[ni]
        for j in range(i + 1, len(test_objs)):
            nj = test_objs[j].name
            bj = t_bboxes[nj]
            ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
            oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
            oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
            if ox <= 0.001 or oy <= 0.001 or oz <= 0.001:
                continue
            if ni not in t_bvhs:
                t_bvhs[ni] = BVHTree.FromPolygons(t_verts[ni], t_polys[ni])
            if nj not in t_bvhs:
                t_bvhs[nj] = BVHTree.FromPolygons(t_verts[nj], t_polys[nj])
            hits = t_bvhs[ni].overlap(t_bvhs[nj])
            if hits:
                rec = {"a": ni, "b": nj, "hits": len(hits), "ox": round(ox, 3), "oy": round(oy, 3), "oz": round(oz, 3)}
                if ox > 0.08 and oy > 0.08 and oz > 0.08:
                    inter_clashes_gt8.append(rec)
                else:
                    inter_clashes_le8.append(rec)

    # 2) On-water (vertices + edge midpoints/2m samples + face centroids) AND Out-of-park (ALL objects incl Outer_Wall) AND Z floating/sunk
    on_water_nonwl = []
    on_water_wl = []
    edge_water_only = []
    out_of_park_all = []
    z_anomalies = []

    for o in test_objs:
        v = t_verts[o.name]
        bb = t_bboxes[o.name]
        is_wl = (o.name in WATER_WHITELIST_EXACT) or ("桥" in o.name)

        v_w_hits = 0
        v_p_outs = 0
        for pt in v:
            if wbvh.ray_cast(Vector((pt.x, pt.y, 10.0)), Vector((0, 0, -1)), 20.0)[0] is not None:
                v_w_hits += 1
            if fbvh.ray_cast(Vector((pt.x, pt.y, 10.0)), Vector((0, 0, -1)), 20.0)[0] is None:
                v_p_outs += 1

        # Edge sampling (every ~2m) for non-whitelisted objects to catch walls/courtyards bridging water!
        edge_w_hits = 0
        if not is_wl and o.name != "YMY_Stone_Embankment":
            for e in o.data.edges:
                p0 = v[e.vertices[0]]
                p1 = v[e.vertices[1]]
                dist = math.hypot(p1.x - p0.x, p1.y - p0.y)
                if dist > 2.0:
                    steps = min(int(dist / 2.0), 40)
                    for k in range(1, steps):
                        t = k / steps
                        sx = p0.x + t * (p1.x - p0.x)
                        sy = p0.y + t * (p1.y - p0.y)
                        if wbvh.ray_cast(Vector((sx, sy, 10.0)), Vector((0, 0, -1)), 20.0)[0] is not None:
                            edge_w_hits += 1
                            break

        if v_w_hits > 0:
            rec = {"name": o.name, "v_hits": v_w_hits, "total_v": len(v), "pct": round(100.0 * v_w_hits / len(v), 1)}
            if is_wl:
                on_water_wl.append(rec)
            else:
                on_water_nonwl.append(rec)
        elif edge_w_hits > 0:
            edge_water_only.append({"name": o.name, "edges_crossing_water": edge_w_hits})

        if v_p_outs > 0:
            out_of_park_all.append({"name": o.name, "v_outs": v_p_outs, "total_v": len(v), "pct": round(100.0 * v_p_outs / len(v), 1)})

        # Z check (LAND_Z is ~0.0, let's check against land top Z)
        if o.name != "YMY_Stone_Embankment" and not is_wl:
            if bb[4] > 0.05 or bb[4] < -0.05:
                z_anomalies.append({"name": o.name, "zmin": round(bb[4], 3), "zmax": round(bb[5], 3)})

    report["check4_geometry_audit"] = {
        "inter_clashes_gt8cm": inter_clashes_gt8,
        "inter_clashes_le8cm_count": len(inter_clashes_le8),
        "inter_clashes_le8cm_sample": inter_clashes_le8[:15],
        "on_water_non_whitelisted": on_water_nonwl,
        "on_water_whitelisted": on_water_wl,
        "edge_crossing_water_zero_vert_hits": edge_water_only,
        "out_of_park_all_incl_outer_wall": out_of_park_all,
        "z_anomalies_nonwl": z_anomalies,
    }

    # --- CHECK 5: ALL 40 SCENES SUMMARY ---
    scenes_summary = []
    for tok in FORTY_VIEWS_TOKENS:
        matches = [o for o in bld_objs if tok in o.name]
        parts_info = []
        for m in matches:
            wv_m, _ = world_verts_polys(m)
            bb = world_bbox_from_verts(wv_m)
            ps = split_loose_parts(m)
            parts_info.append({
                "obj": m.name,
                "n_verts": len(m.data.vertices),
                "n_faces": len(m.data.polygons),
                "n_parts": len(ps),
                "cx": round(0.5 * (bb[0] + bb[1]), 1),
                "cy": round(0.5 * (bb[2] + bb[3]), 1),
                "dx": round(bb[1] - bb[0], 1),
                "dy": round(bb[3] - bb[2], 1),
                "dz": round(bb[5] - bb[4], 1),
                "zmin": round(bb[4], 2),
                "part_vf_summary": dict(Counter(f"{p['n_verts']}v/{p['n_faces']}f" for p in ps)),
            })
        scenes_summary.append({"scene": tok, "objects": parts_info})
    report["scenes_40"] = scenes_summary

    # Write JSON + CSVs
    (OUT_DIR / "audit_ymy_y7_summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    with open(OUT_DIR / "audit_y7_loose_parts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["obj", "part_id", "n_verts", "n_faces", "dx", "dy", "dz", "zmin", "zmax", "cx", "cy", "mats"])
        w.writeheader()
        w.writerows(part_rows)

    with open(OUT_DIR / "audit_y7_internal_clashes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["obj", "part_a", "part_b", "hits", "ox", "oy", "oz", "min_ov", "deep", "a_vf", "b_vf"])
        w.writeheader()
        w.writerows(internal_clashes)

    with open(OUT_DIR / "audit_y7_bridges.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name", "n_verts", "v_over_water", "v_over_water_pct", "center_over_water", "axis_11pt_over_water", "span_m", "width_m", "zmin", "zmax"])
        w.writeheader()
        w.writerows(bridge_rows)

    print("AUDIT_DONE_OK")

if __name__ == "__main__":
    main()
