
import bpy, bmesh, sys, math
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes

out_blend = sys.argv[sys.argv.index("--") + 1]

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

def get_kunming(objname):
    o = bpy.data.objects[objname]
    bm = bmesh.new(); bm.from_mesh(o.data)
    for iv in v5_lakes._extract_islands(bm):
        cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
        if rx > 300 and ry > 300:
            return bm, iv, ordered_loop(bm, iv, z1), z0, z1, cx, cy
    raise SystemExit("no kunming " + objname)

def nearest(loop, pt):
    return min(range(len(loop)), key=lambda i: (loop[i][0]-pt[0])**2 + (loop[i][1]-pt[1])**2)

# Inward bay and a smaller headland on the long lower-east shore.
# Coordinates stay west of the current shore so water cannot cross the east dyke.
BAY = [
    (528.0, -278.0),
    (548.0, -292.0),
    (575.0, -300.0),  # small headland, still inside old shore
    (590.0, -312.0),
    (575.0, -328.0),
    (548.0, -342.0),
    (522.0, -358.0),
    (508.0, -378.0),  # broad bay
    (512.0, -398.0),
    (532.0, -416.0),
    (562.0, -432.0),
    (598.0, -448.0),
    (632.0, -466.0),
    (658.0, -486.0),
    (672.0, -500.0),
]

def splice(loop, start_pt, end_pt, repl):
    ia = nearest(loop, start_pt)
    ib = nearest(loop, end_pt)
    n = len(loop)
    # walk from ia to ib in the direction that passes the lower east shore
    def walk(step):
        seq = [ia]
        i = ia
        while i != ib:
            i = (i + step) % n
            seq.append(i)
            if len(seq) > n:
                raise SystemExit("walk fail")
        return seq
    fwd = walk(1)
    back = walk(-1)
    def mid_x(seq):
        return max(loop[i][0] for i in seq)
    use = fwd if mid_x(fwd) > mid_x(back) else back
    print("splice", ia, loop[ia], ib, loop[ib], "len", len(use), "maxx", mid_x(use))
    drop = set(use[1:-1])
    # rebuild loop keeping order, replacing dropped span
    # start at ia, insert repl, continue after ib
    step = 1 if use == fwd else -1
    new = []
    i = ib
    # collect kept from ib to ia along the other direction
    while True:
        new.append(loop[i])
        if i == ia:
            break
        i = (i + step) % n
    # new starts at ib and ends at ia, going around the west/south/north
    # then append replacement from after start to end, oriented ia -> ib
    orient = list(repl)
    if math.hypot(orient[0][0]-loop[ia][0], orient[0][1]-loop[ia][1]) > math.hypot(orient[-1][0]-loop[ia][0], orient[-1][1]-loop[ia][1]):
        orient = list(reversed(orient))
    # new ends at ia; append orient[1:] which ends at ib, but ib already at start
    new = new + orient[1:-1]
    return new

def offset_outward(loop, dist):
    area = 0.0
    n = len(loop)
    for i in range(n):
        x0, y0 = loop[i]; x1, y1 = loop[(i + 1) % n]
        area += x0 * y1 - x1 * y0
    ccw = area > 0
    out = []
    for i in range(n):
        px, py = loop[(i - 1) % n]
        x, y = loop[i]
        nx_, ny_ = loop[(i + 1) % n]
        def enorm(ax, ay, bx, by):
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy) or 1.0
            if ccw:
                return dy / L, -dx / L
            return -dy / L, dx / L
        n1 = enorm(px, py, x, y)
        n2 = enorm(x, y, nx_, ny_)
        nx = n1[0] + n2[0]; ny = n1[1] + n2[1]
        L = math.hypot(nx, ny) or 1.0
        nx /= L; ny /= L
        dot = nx * n1[0] + ny * n1[1]
        scale = dist / max(dot, 0.4)
        out.append((x + nx * scale, y + ny * scale))
    return out

bm, iv, loop, z0, z1, cx, cy = get_kunming("Qingyiyuan_water")
new_loop = splice(loop, (528.0, -278.0), (672.0, -500.0), BAY)
print("new loop", len(new_loop), "xmax", max(p[0] for p in new_loop))
bmesh.ops.delete(bm, geom=list(iv), context="VERTS")
v5_lakes._build_extruded_poly(bm, new_loop, z0, z1, cx, cy)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
o = bpy.data.objects["Qingyiyuan_water"]
bm.to_mesh(o.data); o.data.update(); bm.free()

bm, iv, loop, z0, z1, cx, cy = get_kunming("Qingyiyuan_dark_stone")
bank_loop = offset_outward(new_loop, 3.2)
print("bank z", z0, z1, "old loop", len(loop))
bmesh.ops.delete(bm, geom=list(iv), context="VERTS")
v5_lakes._build_extruded_poly(bm, bank_loop, z0, z1, cx, cy)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
o = bpy.data.objects["Qingyiyuan_dark_stone"]
bm.to_mesh(o.data); o.data.update(); bm.free()

bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
print("saved", out_blend)
