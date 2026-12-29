import bpy, bmesh, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def get_comps(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    mw = obj.matrix_world
    vis = set()
    comps = []
    for v in bm.verts:
        if v.index in vis: continue
        st = [v]; vis.add(v.index); pts = []
        while st:
            cur = st.pop(); pts.append(mw @ cur.co)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in vis: vis.add(ov.index); st.append(ov)
        xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
        comps.append({
            "obj": obj.name, "x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys),
            "z0": min(zs), "z1": max(zs), "dx": max(xs)-min(xs), "dy": max(ys)-min(ys),
            "cx": (min(xs)+max(xs))/2, "cy": (min(ys)+max(ys))/2, "n": len(pts)
        })
    bm.free()
    return comps

def build_bvh_filtered(objs, min_platform_area=None):
    bm = bmesh.new()
    for o in objs:
        if o.type != 'MESH' or not o.data.polygons: continue
        if min_platform_area is None:
            me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
        else:
            # only include components that are wide platforms (dx>15 and dy>15 and z1>=0.45 and z0<=1.2)
            tbm = bmesh.new(); tbm.from_mesh(o.data); tbm.verts.ensure_lookup_table()
            mw = o.matrix_world; vis = set(); keep_verts = set()
            for v in tbm.verts:
                if v.index in vis: continue
                st = [v]; vis.add(v.index); vs = []
                while st:
                    cur = st.pop(); vs.append(cur)
                    for e in cur.link_edges:
                        ov = e.other_vert(cur)
                        if ov.index not in vis: vis.add(ov.index); st.append(ov)
                pts = [mw @ x.co for x in vs]
                dx = max(p.x for p in pts)-min(p.x for p in pts)
                dy = max(p.y for p in pts)-min(p.y for p in pts)
                z1 = max(p.z for p in pts); z0 = min(p.z for p in pts)
                if dx >= 15.0 and dy >= 15.0 and z1 >= 0.45 and z0 <= 1.2:
                    for x in vs: keep_verts.add(x.index)
            if keep_verts:
                for v in list(tbm.verts):
                    if v.index not in keep_verts:
                        tbm.verts.remove(v)
                tbm.transform(mw)
                me = bpy.data.meshes.new("_tmp")
                tbm.to_mesh(me)
                bm.from_mesh(me)
                bpy.data.meshes.remove(me)
            tbm.free()
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh

def ray_z(bvh, x, y):
    loc, _, _, _ = bvh.ray_cast(Vector((x, y, 500.0)), Vector((0, 0, -1)), 1000.0)
    return loc.z if loc is not None else None

def is_water(bvh_w, bvh_l, x, y):
    wz = ray_z(bvh_w, x, y)
    if wz is None: return False
    lz = ray_z(bvh_l, x, y)
    return (lz is None or lz <= wz + 0.02)

def dist_to_land(bvh_w, bvh_l, x, y, dx_dir, dy_dir, max_d=120.0):
    for d in range(1, int(max_d)+1):
        px, py = x + dx_dir*d, y + dy_dir*d
        if not is_water(bvh_w, bvh_l, px, py):
            return d
    return None

SCENES = [
    ("beihai_xiyuan", "refine/v10/before/beihai_xiyuan_refined.blend"),
    ("changchunyuan", "refine/v10/before/changchunyuan_refined.blend"),
    ("chengde_bishushanzhuang", "refine/v10/before/chengde_bishushanzhuang_refined.blend"),
    ("jingmingyuan_yuquanshan", "refine/v10/before/jingmingyuan_yuquanshan_refined.blend"),
    ("jingshan_huangcheng_beijing", "refine/v10/before/jingshan_huangcheng_beijing_refined.blend"),
    ("jingyiyuan_xiangshan", "refine/v10/before/jingyiyuan_xiangshan_refined.blend"),
    ("nanyuan", "refine/v10/before/nanyuan_refined.blend"),
    ("qingyiyuan", "refine/v10/before/qingyiyuan_refined.blend"),
    ("yuanmingyuan", "refine/v10/before/yuanmingyuan_refined.blend"),
]

for sname, spath in SCENES:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(spath))
    water_objs = [o for o in bpy.data.objects if o.type=='MESH' and ("water" in o.name.lower() or any("water" in m.name.lower() for m in o.data.materials if m))]
    land_objs = [o for o in bpy.data.objects if o.type=='MESH' and not any("Vegetation" in c.name for c in o.users_collection) and any(k in o.name.lower() for k in ["lawn","hill","grass","ground"])]
    ds_objs = [o for o in bpy.data.objects if o.type=='MESH' and "dark_stone" in o.name.lower() and not any(k in c.name for c in o.users_collection for k in ["Vegetation","V4_ArchDetail","08_Beijing"])]
    if not water_objs: continue
    bvh_w = build_bvh_filtered(water_objs)
    # Build combined land bvh: land_objs + wide dark_stone platforms
    bm_land = bmesh.new()
    for o in land_objs:
        if o.type!='MESH' or not o.data.polygons: continue
        me = o.data.copy(); me.transform(o.matrix_world); bm_land.from_mesh(me); bpy.data.meshes.remove(me)
    for o in ds_objs:
        tbm = bmesh.new(); tbm.from_mesh(o.data); tbm.verts.ensure_lookup_table()
        mw = o.matrix_world; vis = set(); keep = set()
        for v in tbm.verts:
            if v.index in vis: continue
            st=[v]; vis.add(v.index); vs=[]
            while st:
                cur=st.pop(); vs.append(cur)
                for e in cur.link_edges:
                    ov=e.other_vert(cur)
                    if ov.index not in vis: vis.add(ov.index); st.append(ov)
            pts=[mw@x.co for x in vs]
            dx=max(p.x for p in pts)-min(p.x for p in pts)
            dy=max(p.y for p in pts)-min(p.y for p in pts)
            z1=max(p.z for p in pts); z0=min(p.z for p in pts)
            if dx>=15.0 and dy>=15.0 and z1>=0.45 and z0<=1.2:
                for x in vs: keep.add(x.index)
        if keep:
            for v in list(tbm.verts):
                if v.index not in keep: tbm.verts.remove(v)
            tbm.transform(mw); me=bpy.data.meshes.new("_t"); tbm.to_mesh(me); bm_land.from_mesh(me); bpy.data.meshes.remove(me)
        tbm.free()
    bvh_l = BVHTree.FromBMesh(bm_land); bm_land.free()

    # Now inspect marble objects ONLY (bridges & paths are marble!)
    marble_objs = [o for o in bpy.data.objects if o.type=='MESH' and not any(k in c.name for c in o.users_collection for k in ["Vegetation","V4_ArchDetail","08_Beijing"]) and ("marble" in o.name.lower() or "deck" in o.name.lower() or "bridge" in o.name.lower())]
    wcomps = []
    for o in marble_objs:
        for c in get_comps(o):
            if c["z0"] > 6.0 or c["z1"] < 0.2: continue
            # check if over water
            pts = [(c["cx"], c["cy"]), (c["x0"]+0.2, c["cy"]), (c["x1"]-0.2, c["cy"]), (c["cx"], c["y0"]+0.2), (c["cx"], c["y1"]-0.2)]
            if any(is_water(bvh_w, bvh_l, px, py) for px, py in pts):
                wcomps.append(c)

    # Cluster marble water comps within 5m
    used = [False]*len(wcomps); clusters = []
    for i in range(len(wcomps)):
        if used[i]: continue
        used[i]=True; grp=[wcomps[i]]; q=[wcomps[i]]
        while q:
            a=q.pop()
            for j in range(len(wcomps)):
                if used[j]: continue
                b=wcomps[j]
                dx=max(0.0, max(a["x0"]-b["x1"], b["x0"]-a["x1"]))
                dy=max(0.0, max(a["y0"]-b["y1"], b["y0"]-a["y1"]))
                if dx<5.0 and dy<5.0:
                    used[j]=True; grp.append(b); q.append(b)
        clusters.append(grp)

    print(f"=== {sname}: {len(clusters)} marble-over-water bridge clusters ===")
    for ci, grp in enumerate(clusters):
        x0=min(c["x0"] for c in grp); x1=max(c["x1"] for c in grp)
        y0=min(c["y0"] for c in grp); y1=max(c["y1"] for c in grp)
        z0=min(c["z0"] for c in grp); z1=max(c["z1"] for c in grp)
        dx=x1-x0; dy=y1-y0; cx=(x0+x1)/2; cy=(y0+y1)/2
        if max(dx, dy) < 6.0: continue
        if dx >= dy:
            e1w = is_water(bvh_w, bvh_l, x0-0.5, cy)
            e2w = is_water(bvh_w, bvh_l, x1+0.5, cy)
            d1 = dist_to_land(bvh_w, bvh_l, x0, cy, -1, 0) if e1w else 0
            d2 = dist_to_land(bvh_w, bvh_l, x1, cy, 1, 0) if e2w else 0
            axis = "X"
        else:
            e1w = is_water(bvh_w, bvh_l, cx, y0-0.5)
            e2w = is_water(bvh_w, bvh_l, cx, y1+0.5)
            d1 = dist_to_land(bvh_w, bvh_l, cx, y0, 0, -1) if e1w else 0
            d2 = dist_to_land(bvh_w, bvh_l, cx, y1, 0, 1) if e2w else 0
            axis = "Y"
        status = "OK" if (not e1w and not e2w) else f"GAP(e1={d1}m, e2={d2}m)"
        if status != "OK":
            print(f"  [{axis}] ({len(grp)}c) XY=[{x0:.1f}..{x1:.1f}, {y0:.1f}..{y1:.1f}] {dx:.1f}x{dy:.1f} Z=[{z0:.2f}..{z1:.2f}] -> {status}")

    # Also check cameras with clip_start < 10
    for cam in [o for o in bpy.data.objects if o.type=='CAMERA' and o.data.clip_start < 10]:
        # find min distance to scene mesh vertices (approx via bound_box or ray)
        loc = cam.matrix_world.translation
        # cast rays in camera forward cone
        fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        print(f"  Cam {cam.name}: clip_start={cam.data.clip_start}, loc={[round(x,1) for x in loc]}, z={loc.z:.1f}")
