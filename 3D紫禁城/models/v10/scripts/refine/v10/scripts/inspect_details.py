import bpy, bmesh, os, math
from mathutils import Vector

def comp_bboxes(obj, filter_fn=None):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    mw = obj.matrix_world; vis = set(); out = []
    for v in bm.verts:
        if v.index in vis: continue
        st=[v]; vis.add(v.index); pts=[]
        while st:
            cur=st.pop(); pts.append(mw@cur.co)
            for e in cur.link_edges:
                ov=e.other_vert(cur)
                if ov.index not in vis: vis.add(ov.index); st.append(ov)
        xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
        d = {"x0":min(xs),"x1":max(xs),"y0":min(ys),"y1":max(ys),"z0":min(zs),"z1":max(zs),"n":len(pts)}
        if filter_fn is None or filter_fn(d):
            out.append(d)
    bm.free()
    return out

print("=== 1. NANYUAN OUTER WALLS, GATES, AND LAKE ROAD ===")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/nanyuan_refined.blend"))
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    if any("Vegetation" in c.name for c in o.users_collection): continue
    # find components near y=-1900, x=900 or x=-900, or huge outer walls
    big = comp_bboxes(o, lambda d: max(d["x1"]-d["x0"], d["y1"]-d["y0"]) > 500)
    if big:
        print(f"  BIG in {o.name}:")
        for b in big:
            print(f"    X=[{b['x0']:.1f}..{b['x1']:.1f}] Y=[{b['y0']:.1f}..{b['y1']:.1f}] Z=[{b['z0']:.2f}..{b['z1']:.2f}]")
    gate_e = comp_bboxes(o, lambda d: 870 < (d["x0"]+d["x1"])/2 < 930 and -1930 < (d["y0"]+d["y1"])/2 < -1870)
    gate_w = comp_bboxes(o, lambda d: -930 < (d["x0"]+d["x1"])/2 < -870 and -1930 < (d["y0"]+d["y1"])/2 < -1870)
    if gate_e or gate_w:
        print(f"  GATE comps in {o.name}: E={len(gate_e)}, W={len(gate_w)}")

# Find road near south shore of Nanyuan lake (around x=-200..300, y=-400..200)
nm = bpy.data.objects.get("Nanyuan_marble")
if nm:
    roads = comp_bboxes(nm, lambda d: max(d["x1"]-d["x0"], d["y1"]-d["y0"]) > 40 and d["z1"] < 2.0)
    print("  Nanyuan_marble long roads/paths:")
    for r in roads:
        print(f"    X=[{r['x0']:.1f}..{r['x1']:.1f}] Y=[{r['y0']:.1f}..{r['y1']:.1f}] Z=[{r['z0']:.2f}..{r['z1']:.2f}]")

print("\n=== 2. BEIHAI NORTH SHORE (五龙亭) ===")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/beihai_xiyuan_refined.blend"))
for oname in ["Beihai_marble", "Beihai_red_wood", "Beihai_yellow_tile", "Beihai_green_tile", "Beihai_dark_stone"]:
    o = bpy.data.objects.get(oname)
    if not o: continue
    cs = comp_bboxes(o, lambda d: -350 < (d["x0"]+d["x1"])/2 < -50 and 450 < (d["y0"]+d["y1"])/2 < 620)
    print(f"  {oname} in Wulongting box: {len(cs)} comps")
    for c in cs[:12]:
        if max(c["x1"]-c["x0"], c["y1"]-c["y0"]) > 5:
            print(f"    X=[{c['x0']:.1f}..{c['x1']:.1f}] Y=[{c['y0']:.1f}..{c['y1']:.1f}] Z=[{c['z0']:.2f}..{c['z1']:.2f}]")

print("\n=== 3. QINGYIYUAN V7_VEGETATION PREFIXES ===")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/qingyiyuan_refined.blend"))
col = bpy.data.collections.get("V7_Vegetation")
if col:
    pref = {}
    for o in col.objects:
        k = o.name.split("_")[0] + "_" + (o.name.split("_")[1] if len(o.name.split("_"))>1 else "")
        pref[k] = pref.get(k, 0) + 1
    print("  V7_Vegetation prefixes:", pref)
    # Check Y distribution of V7_Vegetation in front hill
    prom = [o for o in col.objects if -220 <= o.location.x <= 220 and -120 <= o.location.y <= 35]
    mid = [o for o in col.objects if -260 <= o.location.x <= 260 and 35 < o.location.y <= 220]
    print(f"  Front hill promontory (y<=35): {len(prom)}, mid slope (35<y<=220): {len(mid)}")

print("\n=== 4. BEIJING vs PKG_V9 OBJECT DIFF ===")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("delivery_refined/pkg_v9/scene/forbidden_city_with_gardens_refined.blend"))
fc_objs = {}
for c in bpy.data.collections:
    if c.name in ("Cameras", "Lighting"): continue
    fc_objs[c.name] = {o.name: (o.type, len(o.data.polygons) if o.type=='MESH' else 0) for o in c.objects}

bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/jingshan_huangcheng_beijing_refined.blend"))
bj_objs = {}
for c in bpy.data.collections:
    bj_objs[c.name] = {o.name: (o.type, len(o.data.polygons) if o.type=='MESH' else 0) for o in c.objects}

for cname, objs in fc_objs.items():
    if cname not in bj_objs:
        print(f"  MISSING COL in BJ: {cname} ({len(objs)} objs)")
    else:
        missing = [k for k in objs if k not in bj_objs[cname]]
        diff_p = [k for k in objs if k in bj_objs[cname] and objs[k] != bj_objs[cname][k]]
        if missing or diff_p:
            print(f"  DIFF COL {cname}: missing={len(missing)} {missing[:5]}, diff_polys={len(diff_p)} {diff_p[:5]}")
        else:
            print(f"  SAME COL {cname}: {len(objs)} objs match")
