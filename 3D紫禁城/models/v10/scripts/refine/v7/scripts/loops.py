
import bpy, bmesh, sys, math
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes
def outline(name, cond):
    o = bpy.data.objects[name]
    bm = bmesh.new(); bm.from_mesh(o.data)
    isls = v5_lakes._extract_islands(bm)
    for iv in isls:
        cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
        if not cond(cx, cy, rx, ry): continue
        top = [v for v in iv if abs(v.co.z - z1) < 0.05]
        vs = set(top)
        adj = {}
        for e in bm.edges:
            a1, b1 = e.verts
            if a1 in vs and b1 in vs and sum(1 for f in e.link_faces if all(v in vs for v in f.verts)) == 1:
                adj.setdefault(a1, []).append(b1); adj.setdefault(b1, []).append(a1)
        seen=set(); loops=[]
        for v in adj:
            if v in seen: continue
            loop=[v]; seen.add(v); prev=None; cur=v
            while True:
                nxt=[n for n in adj[cur] if n is not prev and n not in seen]
                if not nxt: break
                prev, cur = cur, nxt[0]; loop.append(cur); seen.add(cur)
            loops.append(loop)
        # interior top verts
        inner = [v for v in top if v not in adj]
        print(name, "loops", [len(L) for L in loops], "inner top", len(inner), "inner sample", [(round(v.co.x,1), round(v.co.y,1)) for v in inner[:5]])
        # face count
        faces = set(f for v in iv for f in v.link_faces)
        print(" faces", len(faces), "ngons", sorted(set(len(f.verts) for f in faces)))
        res = [[(v.co.x, v.co.y) for v in L] for L in loops]
        bm.free()
        return res
    bm.free()
w = outline("Qingyiyuan_water", lambda cx,cy,rx,ry: rx>300 and ry>300)
b = outline("Qingyiyuan_dark_stone", lambda cx,cy,rx,ry: rx>300 and ry>300)
import json
json.dump({"water": w, "bank": b}, open("/workspace/Qing_Imperial_Palace/refine/v7/scripts/kunming_loops.json","w"))
