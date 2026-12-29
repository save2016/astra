import bpy, bmesh, os, math
from mathutils import Vector

print("=== TASK 4: BEIJING vs PKG_V9 PALACE ===")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("delivery_refined/pkg_v9/scene/forbidden_city_with_gardens_refined.blend"))
fc_cols = {c.name: len(c.objects) for c in bpy.data.collections}
print("pkg_v9 FC collections:", fc_cols)
for o in bpy.data.objects:
    if "Taihedian" in o.name or "OuterCourt_yellow_tile" in o.name or "InnerGardens" in o.name:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print("  FC obj:", o.name, "cols:", [c.name for c in o.users_collection],
              "XY:", [round(min(v.x for v in bb),1), round(max(v.x for v in bb),1), round(min(v.y for v in bb),1), round(max(v.y for v in bb),1)])

bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/jingshan_huangcheng_beijing_refined.blend"))
bj_cols = {c.name: len(c.objects) for c in bpy.data.collections}
print("Beijing collections:", bj_cols)
for o in bpy.data.objects:
    if "OuterCourt_yellow_tile" in o.name or "ImperialGarden" in o.name:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print("  BJ obj:", o.name, "cols:", [c.name for c in o.users_collection],
              "XY:", [round(min(v.x for v in bb),1), round(max(v.x for v in bb),1), round(min(v.y for v in bb),1), round(max(v.y for v in bb),1)])

print("\n=== TASK 5: NANYUAN WALLS & GATES ===")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/nanyuan_refined.blend"))
for o in bpy.data.objects:
    if o.type == 'FONT':
        print("  NY Font:", o.name, repr(o.data.body), [round(x,1) for x in o.location], "rot:", [round(math.degrees(x),1) for x in o.rotation_euler], "size:", o.data.size)
# Inspect red_wall components in Nanyuan
rw = bpy.data.objects.get("Nanyuan_red_wall")
if rw:
    bm = bmesh.new(); bm.from_mesh(rw.data); bm.verts.ensure_lookup_table()
    mw = rw.matrix_world; vis = set(); comps = []
    for v in bm.verts:
        if v.index in vis: continue
        st = [v]; vis.add(v.index); pts = []
        while st:
            cur = st.pop(); pts.append(mw @ cur.co)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in vis: vis.add(ov.index); st.append(ov)
        xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
        if max(max(xs)-min(xs), max(ys)-min(ys)) > 200 or min(ys) < -1850 or max(ys) > 1850 or min(xs) < -2400 or max(xs) > 2400:
            comps.append((round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1), round(min(zs),2), round(max(zs),2), len(pts)))
    bm.free()
    print("  Nanyuan outer wall comps (x0,x1,y0,y1,z0,z1,nverts):")
    for c in sorted(comps):
        print("   ", c)

print("\n=== TASK 8: QINGYIYUAN FRONT HILL FLOWERS ===")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/qingyiyuan_refined.blend"))
for cname in ["V4_Vegetation", "V5_Vegetation", "V7_Vegetation"]:
    col = bpy.data.collections.get(cname)
    if not col: continue
    prefixes = {}
    fh = 0
    for o in col.objects:
        p = "_".join(o.name.split("_")[:3])
        prefixes[p] = prefixes.get(p, 0) + 1
        x, y, z = o.matrix_world.translation
        if -350 <= x <= 350 and -120 <= y <= 260:
            fh += 1
    print(f"  {cname}: total={len(col.objects)}, front_hill_box={fh}, prefixes={dict(list(sorted(prefixes.items()))[:15])}")
