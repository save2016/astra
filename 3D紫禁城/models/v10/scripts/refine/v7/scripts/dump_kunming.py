
import bpy, bmesh, math, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes
w = bpy.data.objects["Qingyiyuan_water"]
bm = bmesh.new(); bm.from_mesh(w.data)
isls = v5_lakes._extract_islands(bm)
print("islands", len(isls))
for i, iv in enumerate(isls):
    cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
    print(f"isl {i}: n={len(iv)} c=({cx:.1f},{cy:.1f}) r=({rx:.1f},{ry:.1f}) z=[{z0:.2f},{z1:.2f}]")
    if rx > 300:
        rot, a, b = v5_lakes._fit_ellipse_params(iv, cx, cy, z1)
        print("  fit rot deg", math.degrees(rot), "a", a, "b", b)
        top = [v for v in iv if abs(v.co.z - z1) < 0.05]
        print("  top verts", len(top))
        # boundary edges
        vs = set(top)
        bedges = [e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs and (e.is_boundary or sum(1 for f in e.link_faces if all(v in vs for v in f.verts)) == 1)]
        print("  boundary edges", len(bedges))
        # adjacency
        adj = {}
        for e in bedges:
            a1, b1 = e.verts
            adj.setdefault(a1, []).append(b1); adj.setdefault(b1, []).append(a1)
        # walk loops
        seen = set(); loops = []
        for v in adj:
            if v in seen: continue
            loop = [v]; seen.add(v); prev = None; cur = v
            while True:
                nxts = [n for n in adj[cur] if n is not prev and n not in seen]
                if not nxts: break
                prev, cur = cur, nxts[0]; loop.append(cur); seen.add(cur)
            loops.append(loop)
        for L in loops:
            xs=[v.co.x for v in L]; ys=[v.co.y for v in L]
            print(f"  loop n={len(L)} x=[{min(xs):.0f},{max(xs):.0f}] y=[{min(ys):.0f},{max(ys):.0f}]")
        big = max(loops, key=len)
        with open("/workspace/Qing_Imperial_Palace/refine/v7/scripts/kunming_outline.txt", "w") as f:
            for L in loops:
                f.write("LOOP\n")
                for v in L: f.write(f"{v.co.x:.2f} {v.co.y:.2f}\n")
bm.free()
