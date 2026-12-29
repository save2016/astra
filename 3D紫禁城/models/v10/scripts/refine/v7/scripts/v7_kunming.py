
import bpy, bmesh, sys, math, json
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

def get_kunming(objname):
    o = bpy.data.objects[objname]
    bm = bmesh.new(); bm.from_mesh(o.data)
    isls = v5_lakes._extract_islands(bm)
    res = None
    for iv in isls:
        cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
        if rx > 300 and ry > 300:
            res = (iv, ordered_loop(bm, iv, z1), z0, z1, cx, cy)
            break
    return bm, res

# Replacement section, in loop order (from north-west toward east then south).
NEW = [
    # north shore, starting just after (-193, 69)
    (-176.0, 66.0),
    (-160.0, 74.0),   # small north bay
    (-146.0, 80.0),
    (-132.0, 74.0),
    (-120.0, 58.0),
    (-110.0, 38.0),   # headland starts
    (-100.0, 20.0),
    (-88.0, 8.0),
    (-74.0, 2.0),     # broad headland tip
    (-60.0, 4.0),
    (-48.0, 12.0),
    (-36.0, 24.0),
    (-24.0, 38.0),
    (-12.0, 54.0),
    (0.0, 70.0),
    (14.0, 82.0),
    (30.0, 88.0),     # wide north bay
    (48.0, 90.0),
    (66.0, 88.0),
    (82.0, 82.0),
    (96.0, 72.0),
    (110.0, 62.0),
    (124.0, 54.0),
    (138.0, 50.0),    # shallow cove
    (152.0, 52.0),
    (166.0, 58.0),
    (180.0, 66.0),
    (194.0, 72.0),
    (208.0, 74.0),
    (222.0, 70.0),
    (236.0, 62.0),
    (250.0, 52.0),
    (264.0, 44.0),    # headland
    (278.0, 42.0),
    (292.0, 46.0),
    (306.0, 54.0),
    (320.0, 64.0),
    (334.0, 74.0),
    (348.0, 82.0),
    (362.0, 86.0),    # northeast bay
    (376.0, 84.0),
    (390.0, 76.0),
    (402.0, 64.0),
    (412.0, 50.0),
    (420.0, 34.0),
    (426.0, 18.0),
    (430.0, 2.0),
    (432.0, -14.0),
    # east shore
    (436.0, -30.0),
    (446.0, -44.0),
    (462.0, -56.0),
    (482.0, -66.0),
    (504.0, -76.0),   # east bay pushing toward dyke
    (526.0, -86.0),
    (546.0, -98.0),
    (562.0, -112.0),
    (572.0, -128.0),
    (576.0, -144.0),  # deepest part of bay
    (572.0, -160.0),
    (562.0, -174.0),
    (548.0, -186.0),
    (532.0, -198.0),
    (518.0, -210.0),
    (508.0, -224.0),  # headland
    (504.0, -238.0),
    (506.0, -252.0),
    (514.0, -266.0),
    (528.0, -278.0),
    (546.0, -290.0),
    (566.0, -300.0),
    (586.0, -310.0),
    (606.0, -320.0),
    (624.0, -330.0),
    (640.0, -342.0),
    (652.0, -356.0),
    (660.0, -372.0),
    (666.0, -390.0),
    (670.0, -410.0),
    (672.0, -432.0),
    (673.0, -456.0),
    (673.0, -480.0),
    (672.0, -500.0),
    (664.0, -512.0),
    (646.0, -516.5),
    (620.0, -514.0),
    (594.0, -510.0),
    (564.4, -506.3),
]

def resample(pts, step=9.0):
    out = [pts[0]]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]
        d = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(d / step)))
        for k in range(1, n + 1):
            t = k / n
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return out

def offset_outward(loop, dist):
    # loop orientation: compute signed area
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
        # average normal of adjacent edges
        def enorm(ax, ay, bx, by):
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy) or 1.0
            # right normal for CCW is outward? For CCW interior is left, outward is right: (dy, -dx)
            if ccw:
                return dy / L, -dx / L
            return -dy / L, dx / L
        n1 = enorm(px, py, x, y)
        n2 = enorm(x, y, nx_, ny_)
        nx = n1[0] + n2[0]; ny = n1[1] + n2[1]
        L = math.hypot(nx, ny) or 1.0
        nx /= L; ny /= L
        # miter scale
        dot = nx * n1[0] + ny * n1[1]
        scale = dist / max(dot, 0.4)
        out.append((x + nx * scale, y + ny * scale))
    return out

def rebuild(objname, new_loop_fn, z_expect=None):
    o = bpy.data.objects[objname]
    bm, res = get_kunming(objname)
    iv, loop, z0, z1, cx, cy = res
    # find indices of anchors
    def nearest(pt):
        return min(range(len(loop)), key=lambda i: (loop[i][0]-pt[0])**2 + (loop[i][1]-pt[1])**2)
    ia = nearest((-193.4, 69.2))
    ib = nearest((564.4, -506.3))
    print(objname, "loop", len(loop), "anchors", ia, loop[ia], ib, loop[ib], "z", z0, z1)
    # determine direction: we want section from ia to ib going through north/east (increasing index in original dump)
    # check next point after ia
    nxt = loop[(ia + 1) % len(loop)]
    forward = nxt[0] > loop[ia][0]  # toward east
    print(" forward", forward, "next", nxt)
    if forward:
        if ia < ib:
            kept = loop[ib:] + loop[:ia+1]
        else:
            kept = loop[ib:ia+1]
        section = NEW
    else:
        raise SystemExit("unexpected order")
    # kept starts at ib and ends at ia; append section which goes from after ia to ib
    new_loop = kept + section[:-1] if math.hypot(section[-1][0]-loop[ib][0], section[-1][1]-loop[ib][1]) < 1 else kept + section
    # avoid duplicate ia
    new_loop = new_loop_fn(new_loop)
    # delete island
    bmesh.ops.delete(bm, geom=list(iv), context='VERTS')
    v5_lakes._build_extruded_poly(bm, new_loop, z0, z1, cx, cy)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    o.data.update()
    bm.free()
    return new_loop

water_loop = rebuild("Qingyiyuan_water", lambda L: L)
bank_loop = rebuild("Qingyiyuan_dark_stone", lambda L: offset_outward(L, 3.2))
json.dump({"water": water_loop, "bank": bank_loop}, open("/workspace/Qing_Imperial_Palace/refine/v7/scripts/kunming_v7_loops.json", "w"))
bpy.ops.wm.save_as_mainfile(filepath="/workspace/Qing_Imperial_Palace/refine/v7/qingyiyuan_lake_test.blend", compress=True)
print("saved test")
