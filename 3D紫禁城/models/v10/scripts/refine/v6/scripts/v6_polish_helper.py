
import bpy, bmesh, json, math, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes

mode = sys.argv[sys.argv.index("--") + 1]

if mode == "extract_fuhai":
    # Extract exact Fuhai water & dark_stone polygons from v6/before/yuanmingyuan_refined.blend (which IS v5's output!)
    wobj = bpy.data.objects.get("Yuanmingyuan_water")
    dsobj = bpy.data.objects.get("Yuanmingyuan_dark_stone")
    bm_w = bmesh.new(); bm_w.from_mesh(wobj.data)
    w_isls = v5_lakes._extract_islands(bm_w)
    fuhai_w = None
    for idx, iv in enumerate(w_isls):
        cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
        if rx > 220 and ry > 220 and abs(cx - 101.7) < 80 and abs(cy - 64.3) < 80:
            # Extract top ring ordered by angle around (cx, cy)
            ring = [(v.co.x, v.co.y) for v in iv if abs(v.co.z - z1) < 0.05 and math.hypot(v.co.x - cx, v.co.y - cy) > 20.0]
            ring.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
            fuhai_w = {"cx": cx, "cy": cy, "z0": z0, "z1": z1, "pts": ring}
            print(f"Found Fuhai water isl[{idx}]: n={len(ring)} c=({cx:.1f},{cy:.1f}) r=({rx:.1f},{ry:.1f})")
            break
    bm_w.free()

    fuhai_d = None
    if dsobj and fuhai_w:
        bm_d = bmesh.new(); bm_d.from_mesh(dsobj.data)
        d_isls = v5_lakes._extract_islands(bm_d)
        for idx, iv in enumerate(d_isls):
            cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
            if rx > 220 and ry > 220 and abs(cx - fuhai_w["cx"]) < 20 and abs(cy - fuhai_w["cy"]) < 20 and z1 < 1.5:
                ring = [(v.co.x, v.co.y) for v in iv if abs(v.co.z - z1) < 0.05 and math.hypot(v.co.x - cx, v.co.y - cy) > 20.0]
                ring.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
                fuhai_d = {"cx": cx, "cy": cy, "z0": z0, "z1": z1, "pts": ring}
                print(f"Found Fuhai bank isl[{idx}]: n={len(ring)} c=({cx:.1f},{cy:.1f})")
                break
        bm_d.free()

    with open("/workspace/Qing_Imperial_Palace/refine/v6/scripts/v5_fuhai.json", "w") as f:
        json.dump({"water": fuhai_w, "bank": fuhai_d}, f)
    print("Saved v5_fuhai.json")

elif mode == "inspect_qy":
    # Inspect objects near eastern shore & northeast road of Kunming Lake
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data: continue
        if any(k in o.name.lower() for k in ("yellow_tile", "red_wood", "marble", "wall", "bridge", "road", "path", "stone")):
            mw = o.matrix_world
            # Find clusters near x > 400, y in [-650, 150]
            pts = [mw @ v.co for v in o.data.vertices]
            near = [p for p in pts if p.x > 420 and -650 < p.y < 150]
            if near:
                xs = [p.x for p in near]; ys = [p.y for p in near]; zs = [p.z for p in near]
                print(f"QY east {o.name}: n={len(near)} x=[{min(xs):.1f},{max(xs):.1f}] y=[{min(ys):.1f},{max(ys):.1f}] z=[{min(zs):.1f},{max(zs):.1f}]")
