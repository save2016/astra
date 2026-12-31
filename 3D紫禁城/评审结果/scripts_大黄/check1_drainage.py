import bpy, bmesh, csv, math, json
from collections import deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = "/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace"
OUT_CSV = "/workspace/review-dahuang/3D紫禁城/评审结果/独立复核_排水36收水口_大黄.csv"
OUT_JSON = "/workspace/review-dahuang/3D紫禁城/评审结果/scripts_大黄/check1_summary.json"

bpy.ops.wm.open_mainfile(filepath=BASE + "/blender/宫城_结构校核.blend")

def get_components(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    visited = set()
    comps = []
    for v in bm.verts:
        if v.index in visited:
            continue
        q = deque([v])
        visited.add(v.index)
        pts = []
        f_idx = set()
        while q:
            c = q.popleft()
            pts.append(c.co.copy())
            for f in c.link_faces:
                f_idx.add(f.index)
            for e in c.link_edges:
                ov = e.other_vert(c)
                if ov.index not in visited:
                    visited.add(ov.index)
                    q.append(ov)
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        # Check if bottom/top faces are tilted along Y or X
        # Find verts near ymin and ymax
        ymin, ymax = min(ys), max(ys)
        xmin, xmax = min(xs), max(xs)
        z_at_ymin = [p.z for p in pts if abs(p.y - ymin) < 1e-4]
        z_at_ymax = [p.z for p in pts if abs(p.y - ymax) < 1e-4]
        z_at_xmin = [p.z for p in pts if abs(p.x - xmin) < 1e-4]
        z_at_xmax = [p.z for p in pts if abs(p.x - xmax) < 1e-4]
        comps.append({
            "verts": len(pts), "faces": len(f_idx),
            "xmin": xmin, "xmax": xmax, "ymin": ymin, "ymax": ymax, "zmin": min(zs), "zmax": max(zs),
            "cx": (xmin+xmax)/2, "cy": (ymin+ymax)/2, "cz": (min(zs)+max(zs))/2,
            "dx": xmax-xmin, "dy": ymax-ymin, "dz": max(zs)-min(zs),
            "zmin_at_ymin": min(z_at_ymin) if z_at_ymin else min(zs),
            "zmin_at_ymax": min(z_at_ymax) if z_at_ymax else min(zs),
            "zmin_at_xmin": min(z_at_xmin) if z_at_xmin else min(zs),
            "zmin_at_xmax": min(z_at_xmax) if z_at_xmax else min(zs),
        })
    bm.free()
    return comps

def bbox_gap_3d(a, b):
    gx = max(0.0, max(a["xmin"] - b["xmax"], b["xmin"] - a["xmax"]))
    gy = max(0.0, max(a["ymin"] - b["ymax"], b["ymin"] - a["ymax"]))
    gz = max(0.0, max(a["zmin"] - b["zmax"], b["zmin"] - a["zmax"]))
    return math.sqrt(gx*gx + gy*gy + gz*gz), gx, gy, gz

def bbox_gap_xy(a, b):
    gx = max(0.0, max(a["xmin"] - b["xmax"], b["xmin"] - a["xmax"]))
    gy = max(0.0, max(a["ymin"] - b["ymax"], b["ymin"] - a["ymax"]))
    return math.sqrt(gx*gx + gy*gy), gx, gy

# 1. Extract 36 inlets (0.56 x 0.56 frames) from 三台·三层排水明沟与台脚散水
o_ming = bpy.data.objects["三台·三层排水明沟与台脚散水"]
c_ming = get_components(o_ming)
inlet_frames = [c for c in c_ming if abs(c["dx"] - 0.56) < 0.02 and abs(c["dy"] - 0.56) < 0.02]
inlet_grates = [c for c in c_ming if abs(c["dx"] - 0.34) < 0.02 and abs(c["dy"] - 0.34) < 0.02]
print(f"Found {len(inlet_frames)} inlet frames and {len(inlet_grates)} inlet grates")

# Assign tier & side to each inlet
def tier_of_z(z):
    if z < 4.0: return 1
    elif z < 6.5: return 2
    else: return 3

for inf in inlet_frames:
    inf["tier"] = tier_of_z(inf["cz"])
    inf["side"] = "西" if inf["cx"] < 0 else "东"

inlet_frames.sort(key=lambda c: (c["side"], c["tier"], c["cy"]))

# 2. Extract components of 三台·暗沟排水主干与金水河出口
o_culv = bpy.data.objects["三台·暗沟排水主干与金水河出口"]
c_culv = get_components(o_culv)

vpipes = []
branches = []
mains = []
outlets = []
grates_out = []

for i, c in enumerate(c_culv):
    c["idx"] = i
    if abs(c["dx"] - 0.36) < 0.02 and abs(c["dy"] - 0.36) < 0.02 and c["dz"] > 2.0:
        c["side"] = "西" if c["cx"] < 0 else "东"
        c["tier"] = 1 if c["zmax"] < 4.5 else (2 if c["zmax"] < 6.8 else 3)
        vpipes.append(c)
    elif abs(c["dy"] - 0.42) < 0.02 and abs(c["dz"] - 0.42) < 0.02 and c["dx"] > 0.8:
        c["side"] = "西" if c["cx"] < 0 else "东"
        branches.append(c)
    elif abs(c["dx"] - 0.90) < 0.05 and c["dy"] > 10.0:
        c["side"] = "西" if c["cx"] < 0 else "东"
        mains.append(c)
    elif abs(c["dx"] - 1.80) < 0.05 and abs(c["dy"] - 0.60) < 0.05:
        c["side"] = "西" if c["cx"] < 0 else "东"
        outlets.append(c)
    else:
        grates_out.append(c)

print(f"Culvert parts: vpipes={len(vpipes)}, branches={len(branches)}, mains={len(mains)}, outlets={len(outlets)}, outlet_bars={len(grates_out)}")

# 3. Build exact solid containment checker for 三台 (comp 0,1,2 of 三台连座与转角栏板)
o_santai = bpy.data.objects["三台连座与转角栏板"]
bm_s = bmesh.new()
bm_s.from_mesh(o_santai.data)
bm_s.transform(o_santai.matrix_world)
bm_s.verts.ensure_lookup_table()
bm_s.faces.ensure_lookup_table()

# Extract the 3 large terrace platform components (the ones with >100 faces)
visited = set()
terrace_bms = []
for v in bm_s.verts:
    if v.index in visited: continue
    q = deque([v]); visited.add(v.index)
    vset = set(); fset = set()
    while q:
        cur = q.popleft()
        vset.add(cur.index)
        for f in cur.link_faces: fset.add(f.index)
        for e in cur.link_edges:
            ov = e.other_vert(cur)
            if ov.index not in visited:
                visited.add(ov.index); q.append(ov)
    if len(fset) >= 100:
        xs = [bm_s.verts[i].co.x for i in vset]
        ys = [bm_s.verts[i].co.y for i in vset]
        zs = [bm_s.verts[i].co.z for i in vset]
        # Build a separate bmesh for this tier solid
        bm_t = bmesh.new()
        vmap = {}
        for vi in vset:
            vmap[vi] = bm_t.verts.new(bm_s.verts[vi].co)
        bm_s.faces.ensure_lookup_table()
        for fi in fset:
            f = bm_s.faces[fi]
            try:
                bm_t.faces.new([vmap[vv.index] for vv in f.verts])
            except ValueError:
                pass
        bmesh.ops.triangulate(bm_t, faces=bm_t.faces[:])
        bvh = BVHTree.FromBMesh(bm_t)
        terrace_bms.append({
            "tier": tier_of_z((min(zs)+max(zs))/2),
            "zmin": min(zs), "zmax": max(zs),
            "xmin": min(xs), "xmax": max(xs), "ymin": min(ys), "ymax": max(ys),
            "bvh": bvh, "bm": bm_t
        })

bm_s.free()
terrace_bms.sort(key=lambda t: t["tier"])
for t in terrace_bms:
    print(f"Terrace tier {t['tier']}: x=[{t['xmin']:.2f},{t['xmax']:.2f}] y=[{t['ymin']:.2f},{t['ymax']:.2f}] z=[{t['zmin']:.4f},{t['zmax']:.4f}]")

# Point-in-closed-mesh test using raycast along (+1, 0.137, 0.073)
def point_in_bvh(bvh, pt):
    direction = Vector((0.987, 0.137, 0.083)).normalized()
    hits = 0
    origin = pt.copy()
    for _ in range(32):
        loc, norm, idx, dist = bvh.ray_cast(origin, direction)
        if loc is None:
            break
        hits += 1
        origin = loc + direction * 1e-4
    return (hits % 2) == 1

def point_inside_santai_or_ground(pt):
    # Underground (below Z=0) is buried under courtyard paving (except inside Jinshui river channel)
    if pt.z <= 0.0 + 1e-4:
        return True, "地下"
    for t in terrace_bms:
        if t["zmin"] - 1e-4 <= pt.z <= t["zmax"] + 1e-4:
            if point_in_bvh(t["bvh"], pt):
                return True, f"三台第{t['tier']}层台体内"
    return False, "外露空气中"

# Check Jinshui river water body & bank
o_river = bpy.data.objects["内金水河水体"]
c_river = get_components(o_river)[0]
print(f"内金水河水体: x=[{c_river['xmin']:.2f},{c_river['xmax']:.2f}] y=[{c_river['ymin']:.2f},{c_river['ymax']:.2f}] z=[{c_river['zmin']:.3f},{c_river['zmax']:.3f}]")

# Check main culvert continuity & slope for West and East
main_report = {}
for side in ["西", "东"]:
    sm = sorted([m for m in mains if m["side"] == side], key=lambda c: -c["ymax"]) # North to South
    out = [o for o in outlets if o["side"] == side][0]
    segs = []
    reverse_slopes = []
    gaps = []
    for k, m in enumerate(sm):
        # Check if individual segment is sloped or flat
        is_flat = abs(m["zmin_at_ymax"] - m["zmin_at_ymin"]) < 1e-5
        seg_info = {
            "seg": k, "idx": m["idx"],
            "y_north": round(m["ymax"], 4), "y_south": round(m["ymin"], 4),
            "zmin_north": round(m["zmin_at_ymax"], 4), "zmin_south": round(m["zmin_at_ymin"], 4),
            "zmin": round(m["zmin"], 4), "zmax": round(m["zmax"], 4),
            "is_flat_box": is_flat,
        }
        segs.append(seg_info)
        if k > 0:
            prev = sm[k-1]
            # y overlap (prev goes south to prev.ymin, cur starts north at cur.ymax)
            y_overlap = m["ymax"] - prev["ymin"] # positive means overlap, negative means gap
            dz_step = m["zmin"] - prev["zmin"] # negative means descending
            if y_overlap < -1e-4:
                gaps.append((k-1, k, round(-y_overlap, 4)))
            if dz_step > 1e-4:
                reverse_slopes.append((k-1, k, round(prev["zmin"], 4), round(m["zmin"], 4)))
    # Check last segment to outlet
    last = sm[-1]
    gap_out, _, _, _ = bbox_gap_3d(last, out)
    # Check outlet to river
    gap_riv, gx_r, gy_r, gz_r = bbox_gap_3d(out, c_river)
    main_report[side] = {
        "seg_count": len(sm),
        "all_flat_boxes": all(s["is_flat_box"] for s in segs),
        "y_range": [round(sm[-1]["ymin"], 4), round(sm[0]["ymax"], 4)],
        "zmin_north_to_south": [segs[0]["zmin"], segs[-1]["zmin"]],
        "zmax_north_to_south": [segs[0]["zmax"], segs[-1]["zmax"]],
        "step_dz": round(segs[1]["zmin"] - segs[0]["zmin"], 5),
        "y_overlap_between_segs": round(sm[1]["ymax"] - sm[0]["ymin"], 4),
        "gaps": gaps,
        "reverse_slopes": reverse_slopes,
        "outlet_bbox": [round(out["xmin"],3), round(out["xmax"],3), round(out["ymin"],3), round(out["ymax"],3), round(out["zmin"],3), round(out["zmax"],3)],
        "gap_main_to_outlet": round(gap_out, 4),
        "gap_outlet_to_river": round(gap_riv, 4),
        "river_z": [round(c_river["zmin"],3), round(c_river["zmax"],3)],
    }

print("MAIN CULVERT REPORT:", json.dumps(main_report, ensure_ascii=False, indent=2))

# 4. Per-inlet tracing (36 inlets)
rows = []
for idx, inf in enumerate(inlet_frames, 1):
    side = inf["side"]
    tier = inf["tier"]
    # Find nearest vertical pipe on same side & tier (and also overall nearest)
    same_side_vp = [vp for vp in vpipes if vp["side"] == side]
    nearest_vp = min(same_side_vp, key=lambda vp: math.hypot(vp["cx"] - inf["cx"], vp["cy"] - inf["cy"]))
    xy_dist_center = math.hypot(nearest_vp["cx"] - inf["cx"], nearest_vp["cy"] - inf["cy"])
    gap_in_vp, gx_iv, gy_iv, gz_iv = bbox_gap_3d(inf, nearest_vp)
    
    # Find branch connected to this vpipe
    nearest_br = min([b for b in branches if b["side"] == side],
                     key=lambda b: bbox_gap_3d(nearest_vp, b)[0])
    gap_vp_br, _, _, _ = bbox_gap_3d(nearest_vp, nearest_br)
    
    # Find main segment connected to this branch
    side_mains = [m for m in mains if m["side"] == side]
    nearest_mn = min(side_mains, key=lambda m: bbox_gap_3d(nearest_br, m)[0])
    gap_br_mn, _, _, _ = bbox_gap_3d(nearest_br, nearest_mn)
    
    # Check slope: inlet z -> vpipe bottom z -> branch bottom z -> main bottom z -> outlet bottom z
    br_slope_ok = (nearest_br["zmin"] <= nearest_vp["zmin"] + 1e-4) and (nearest_mn["zmin"] <= nearest_br["zmin"] + 1e-4)
    # Check if branch itself is flat
    br_flat = abs(nearest_br["zmin_at_xmin"] - nearest_br["zmin_at_xmax"]) < 1e-5
    
    # Check exposure of vertical pipe: sample 20 points along its axis from z=0.05 to z=zmax, plus 4 corners at top & mid
    exposed_reasons = []
    # Check above terrace top of its tier
    t_zmax = terrace_bms[tier - 1]["zmax"]
    if nearest_vp["zmax"] > t_zmax + 0.01:
        exposed_reasons.append(f"竖管顶Z={nearest_vp['zmax']:.2f}高出第{tier}层台面Z={t_zmax:.2f}达{nearest_vp['zmax']-t_zmax:.2f}m")
    # Sample along vertical pipe axis inside Z > 0
    exposed_z_samples = []
    n_samples = 20
    for s in range(n_samples + 1):
        z = 0.05 + (nearest_vp["zmax"] - 0.05) * s / n_samples
        if z <= 0.0: continue
        inside, where = point_inside_santai_or_ground(Vector((nearest_vp["cx"], nearest_vp["cy"], z)))
        if not inside:
            exposed_z_samples.append(round(z, 2))
    if exposed_z_samples:
        exposed_reasons.append(f"竖管轴线在Z=[{min(exposed_z_samples):.2f},{max(exposed_z_samples):.2f}]处于台体外空气中({len(exposed_z_samples)}/{n_samples+1}采样点)")
    
    # Also check if inlet itself is outside its tier or if vpipe is outside terrace footprint at Z=0.5
    in_at_05, _ = point_inside_santai_or_ground(Vector((nearest_vp["cx"], nearest_vp["cy"], 0.5)))
    if not in_at_05:
        exposed_reasons.append("竖管底部Z=0.5m即位于三台实心台体之外(露空)")
    
    # Check if branch or main ever sticks above Z=0
    if nearest_br["zmax"] > 0.0:
        exposed_reasons.append(f"支管顶Z={nearest_br['zmax']:.3f}>0露地")
    if nearest_mn["zmax"] > 0.0:
        exposed_reasons.append(f"主暗沟顶Z={nearest_mn['zmax']:.3f}>0露地")

    # Overall connection judgment
    inlet_to_vp_connected = (gap_in_vp <= 0.05)
    vp_to_br_connected = (gap_vp_br <= 0.01)
    br_to_mn_connected = (gap_br_mn <= 0.01)
    fully_connected = inlet_to_vp_connected and vp_to_br_connected and br_to_mn_connected and (main_report[side]["gap_main_to_outlet"] <= 0.01)
    
    rows.append({
        "编号": f"IN_{idx:02d}",
        "侧别": side,
        "台层": f"第{tier}层",
        "收水口X": round(inf["cx"], 3),
        "收水口Y": round(inf["cy"], 3),
        "收水口Z": round(inf["zmin"], 3),
        "最近竖管编号": f"C{nearest_vp['idx']:03d}",
        "最近竖管X": round(nearest_vp["cx"], 3),
        "最近竖管Y": round(nearest_vp["cy"], 3),
        "竖管Z范围": f"[{nearest_vp['zmin']:.3f},{nearest_vp['zmax']:.3f}]",
        "收水口到竖管中心XY距m": round(xy_dist_center, 3),
        "收水口到竖管3D间隙m": round(gap_in_vp, 3),
        "竖管到支管间隙m": round(gap_vp_br, 4),
        "支管到主暗沟间隙m": round(gap_br_mn, 4),
        "支管底Z": round(nearest_br["zmin"], 4),
        "主暗沟接入段底Z": round(nearest_mn["zmin"], 4),
        "出口底Z": round(main_report[side]["outlet_bbox"][4], 4),
        "全线连通": "是" if fully_connected else "否",
        "支管水平无坡": "是" if br_flat else "否",
        "存在倒坡": "否" if br_slope_ok else "是",
        "是否外露": "是" if exposed_reasons else "否",
        "问题详述": "；".join(
            ([f"收水口与竖管脱节(XY偏{xy_dist_center:.2f}m,3D间隙{gap_in_vp:.2f}m)"] if not inlet_to_vp_connected else []) +
            ([f"竖管与支管断开({gap_vp_br:.3f}m)"] if not vp_to_br_connected else []) +
            ([f"支管与主暗沟断开({gap_br_mn:.3f}m)"] if not br_to_mn_connected else []) +
            exposed_reasons
        ) or "无"
    })

with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# Also check ALL 36 vpipes directly (since some inlets might map to same vpipe!)
vpipe_exposure = []
for vp in vpipes:
    tier = vp["tier"]
    t_zmax = terrace_bms[tier - 1]["zmax"]
    exp_pts = []
    for s in range(21):
        z = 0.05 + (vp["zmax"] - 0.05) * s / 20
        inside, _ = point_inside_santai_or_ground(Vector((vp["cx"], vp["cy"], z)))
        if not inside:
            exp_pts.append(round(z, 2))
    # nearest inlet
    ni = min(inlet_frames, key=lambda inf: math.hypot(inf["cx"]-vp["cx"], inf["cy"]-vp["cy"]))
    vpipe_exposure.append({
        "idx": f"C{vp['idx']:03d}", "side": vp["side"], "tier": tier,
        "x": round(vp["cx"],2), "y": round(vp["cy"],2), "zmax": round(vp["zmax"],2),
        "tier_zmax": round(t_zmax,2), "poke_above": round(vp["zmax"]-t_zmax, 3),
        "exposed_z_count": len(exp_pts), "exposed_z_range": [min(exp_pts), max(exp_pts)] if exp_pts else None,
        "nearest_inlet_xy": round(math.hypot(ni["cx"]-vp["cx"], ni["cy"]-vp["cy"]), 3),
    })

summary = {
    "inlet_count": len(rows),
    "fully_connected": sum(1 for r in rows if r["全线连通"] == "是"),
    "disconnected": sum(1 for r in rows if r["全线连通"] == "否"),
    "inlet_vp_gap_min_max": [min(r["收水口到竖管3D间隙m"] for r in rows), max(r["收水口到竖管3D间隙m"] for r in rows)],
    "inlet_vp_xy_min_max": [min(r["收水口到竖管中心XY距m"] for r in rows), max(r["收水口到竖管中心XY距m"] for r in rows)],
    "vp_br_disconnected": sum(1 for r in rows if r["竖管到支管间隙m"] > 0.01),
    "br_mn_disconnected": sum(1 for r in rows if r["支管到主暗沟间隙m"] > 0.01),
    "reverse_slope_count": sum(1 for r in rows if r["存在倒坡"] == "是"),
    "exposed_inlet_linked_vp": sum(1 for r in rows if r["是否外露"] == "是"),
    "all_36_vpipes_exposed_count": sum(1 for v in vpipe_exposure if v["exposed_z_count"] > 0),
    "vpipes_poking_above_terrace": sum(1 for v in vpipe_exposure if v["poke_above"] > 0.01),
    "vpipes_completely_outside_terrace_at_z05": sum(1 for v in vpipe_exposure if v["exposed_z_count"] == 21),
    "main_report": main_report,
    "vpipe_exposure_sample": vpipe_exposure[:18],
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print("SUMMARY_JSON:", json.dumps({k: v for k, v in summary.items() if k != "vpipe_exposure_sample"}, ensure_ascii=False, indent=2))
print("WEST 18 VPIPES EXPOSURE:")
for v in vpipe_exposure[:18]:
    print(" ", v)
