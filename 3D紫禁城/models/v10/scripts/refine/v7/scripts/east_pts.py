
import bpy, bmesh, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes

def ordered_loop(bm, iverts, z1):
    top = [v for v in iverts if abs(v.co.z - z1) < 0.05]
    vs = set(top)
    adj = {}
    for e in bm.edges:
        a1, b1 = e.verts
        if a1 in vs and b1 in vs and sum(1 for f in e.link_faces if all(v in vs for v in f.verts)) == 1:
            adj.setdefault(a1, []).append(b1); adj.setdefault(b1, []).append(a1)
    start = next(iter(adj))
    loop = [start]; prev = None; cur = start
    while True:
        nxt = [n for n in adj[cur] if n is not prev and n is not start]
        if not nxt:
            break
        prev, cur = cur, nxt[0]
        loop.append(cur)
    return [(v.co.x, v.co.y) for v in loop]

o = bpy.data.objects['Qingyiyuan_water']
bm = bmesh.new(); bm.from_mesh(o.data)
for iv in v5_lakes._extract_islands(bm):
    cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
    if rx > 300 and ry > 300:
        loop = ordered_loop(bm, iv, z1)
        for i,(x,y) in enumerate(loop):
            print(i, round(x,1), round(y,1))
bm.free()
