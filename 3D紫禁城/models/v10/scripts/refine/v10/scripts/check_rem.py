import bpy, bmesh, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def build_bvh(objs):
    bm = bmesh.new()
    for o in objs:
        if o.type!='MESH' or not o.data.polygons: continue
        me=o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bvh = BVHTree.FromBMesh(bm); bm.free(); return bvh

def ray_z(bvh, x, y):
    loc, _, _, _ = bvh.ray_cast(Vector((x, y, 500.0)), Vector((0, 0, -1)), 1000.0)
    return loc.z if loc is not None else None

# 1. Check Chengde 3 bridges exact PCA endpoints
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/chengde_bishushanzhuang_refined.blend"))
print("=== CHENGDE BRIDGES ===")
w = build_bvh([bpy.data.objects["Chengde_water"]])
l = build_bvh([bpy.data.objects["Chengde_lawn"], bpy.data.objects["Chengde_hill"], bpy.data.objects["Chengde_grass"]])
m = bpy.data.objects["Chengde_marble"]
bm = bmesh.new(); bm.from_mesh(m.data); mw = m.matrix_world
for name, box in [
    ("B1_SW", (415, 440, -870, -730)),
    ("B2_Mid", (540, 610, -485, -390)),
    ("B3_Back", (210, 275, -15, 55)),
]:
    pts = [mw@v.co for v in bm.verts if box[0]<=(mw@v.co).x<=box[1] and box[2]<=(mw@v.co).y<=box[3]]
    if not pts: continue
    # PCA in XY
    cx = sum(p.x for p in pts)/len(pts); cy = sum(p.y for p in pts)/len(pts)
    sxx = sum((p.x-cx)**2 for p in pts); syy = sum((p.y-cy)**2 for p in pts); sxy = sum((p.x-cx)*(p.y-cy) for p in pts)
    ang = 0.5 * math.atan2(2*sxy, sxx-syy)
    ux, uy = math.cos(ang), math.sin(ang)
    projs = [((p.x-cx)*ux + (p.y-cy)*uy, p) for p in pts]
    pmin = min(projs, key=lambda t: t[0]); pmax = max(projs, key=lambda t: t[0])
    e1 = (cx + ux*pmin[0], cy + uy*pmin[0])
    e2 = (cx + ux*pmax[0], cy + uy*pmax[0])
    # trace from e1 in -u direction and e2 in +u direction to land
    def trace(ex, ey, dx, dy):
        for d in range(0, 150):
            px, py = ex + dx*d, ey + dy*d
            wz = ray_z(w, px, py); lz = ray_z(l, px, py)
            if wz is None or (lz is not None and lz > wz + 0.02):
                return d, round(px,1), round(py,1)
        return None
    print(f"  {name}: dir=({ux:.3f},{uy:.3f}) len={pmax[0]-pmin[0]:.1f} e1=({e1[0]:.1f},{e1[1]:.1f})->land:{trace(e1[0],e1[1],-ux,-uy)} | e2=({e2[0]:.1f},{e2[1]:.1f})->land:{trace(e2[0],e2[1],ux,uy)}")
bm.free()

# 2. Check Yuanmingyuan 3 bridges + labels near them
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/yuanmingyuan_refined.blend"))
print("\n=== YUANMINGYUAN BRIDGES ===")
w = build_bvh([bpy.data.objects["Yuanmingyuan_water"]])
l = build_bvh([bpy.data.objects["Yuanmingyuan_lawn"], bpy.data.objects["Yuanmingyuan_hill"], bpy.data.objects["Yuanmingyuan_grass"]])
m = bpy.data.objects["Yuanmingyuan_marble"]
bm = bmesh.new(); bm.from_mesh(m.data); mw = m.matrix_world
for name, box in [
    ("YM_Jiuzhou", (-430, -410, -565, -470)),
    ("YM_Pengdao", (110, 130, 25, 55)),
    ("YM_FuhaiEast", (710, 730, -155, 15)),
]:
    pts = [mw@v.co for v in bm.verts if box[0]<=(mw@v.co).x<=box[1] and box[2]<=(mw@v.co).y<=box[3]]
    if not pts: continue
    cx = sum(p.x for p in pts)/len(pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    def trace_y(x, y, dy):
        for d in range(0, 120):
            py = y + dy*d
            wz = ray_z(w, x, py); lz = ray_z(l, x, py)
            if wz is None or (lz is not None and lz > wz + 0.02):
                return d, round(py,1)
        return None
    print(f"  {name}: x={cx:.1f} y=[{y0:.1f}..{y1:.1f}] south->land:{trace_y(cx,y0,-1)} north->land:{trace_y(cx,y1,1)}")
bm.free()

# 3. Check ALL FONT labels across all 9 scenes that sit on roads/bridges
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
print("\n=== LABELS OVERLAPPING MARBLE/PATH/WATER ===")
for sname, spath in SCENES:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(spath))
    surf_objs = [o for o in bpy.data.objects if o.type=='MESH' and not any(k in c.name for c in o.users_collection for k in ["Vegetation","V4_ArchDetail","08_Beijing"]) and any(k in o.name.lower() for k in ["marble","path","deck","bridge","walkway"])]
    if not surf_objs: continue
    bvh_s = build_bvh(surf_objs)
    for f in [o for o in bpy.data.objects if o.type=='FONT']:
        # Only horizontal ground labels (rot.x near 0), not vertical plaques on buildings
        if abs(f.rotation_euler.x) > 0.5: continue
        bb = [f.matrix_world @ Vector(c) for c in f.bound_box]
        x0, x1 = min(v.x for v in bb), max(v.x for v in bb)
        y0, y1 = min(v.y for v in bb), max(v.y for v in bb)
        hits = 0
        for ix in range(5):
            for iy in range(3):
                px = x0 + (x1-x0)*ix/4.0
                py = y0 + (y1-y0)*iy/2.0
                z = ray_z(bvh_s, px, py)
                if z is not None and z < 3.5:
                    hits += 1
        if hits > 0:
            print(f"  {sname}: {f.name} '{f.data.body}' loc={[round(v,1) for v in f.location]} size={f.data.size:.1f} bbox_xy=[{x0:.1f}..{x1:.1f}, {y0:.1f}..{y1:.1f}] hits={hits}/15")
