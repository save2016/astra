import bpy, bmesh, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def get_bvh(objs):
    bm = bmesh.new()
    for o in objs:
        if not o or o.type!='MESH' or not o.data.polygons: continue
        me=o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bvh = BVHTree.FromBMesh(bm); bm.free(); return bvh

def is_w(bw, bl, x, y):
    lw,_,_,_ = bw.ray_cast(Vector((x,y,500)), Vector((0,0,-1)), 1000)
    if lw is None: return False
    ll,_,_,_ = bl.ray_cast(Vector((x,y,500)), Vector((0,0,-1)), 1000)
    return ll is None or ll.z <= lw.z + 0.02

def nearest_land(bw, bl, x, y, rmax=80):
    best = None
    for r in range(2, rmax+1, 2):
        for a in range(0, 360, 10):
            rad = math.radians(a)
            px, py = x + r*math.cos(rad), y + r*math.sin(rad)
            if not is_w(bw, bl, px, py):
                return (r, round(px,1), round(py,1), a)
    return None

# 1. Chengde B3_Back
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/chengde_bishushanzhuang_refined.blend"))
bw = get_bvh([bpy.data.objects["Chengde_water"]])
bl = get_bvh([bpy.data.objects["Chengde_lawn"], bpy.data.objects["Chengde_hill"], bpy.data.objects["Chengde_grass"]])
print("Chengde B3_Back (220,40) nearest land:", nearest_land(bw, bl, 220, 40, 120))
for d in range(0, 60, 5):
    px, py = 220 - 0.707*d, 40 + 0.707*d
    print(f"  d={d}: ({px:.1f},{py:.1f}) water={is_w(bw,bl,px,py)}")

# 2. Yuanmingyuan YM_Pengdao
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/yuanmingyuan_refined.blend"))
bw = get_bvh([bpy.data.objects["Yuanmingyuan_water"]])
bl = get_bvh([bpy.data.objects["Yuanmingyuan_lawn"], bpy.data.objects["Yuanmingyuan_hill"], bpy.data.objects["Yuanmingyuan_grass"]])
print("YM Pengdao (120,30) nearest land:", nearest_land(bw, bl, 120, 30, 120))
# Check lawn island bboxes near Fuhai (x in -100..400, y in -200..250)
bm = bmesh.new(); bm.from_mesh(bpy.data.objects["Yuanmingyuan_lawn"].data); mw = bpy.data.objects["Yuanmingyuan_lawn"].matrix_world
vis=set()
for v in bm.verts:
    if v.index in vis: continue
    st=[v]; vis.add(v.index); pts=[]
    while st:
        cur=st.pop(); pts.append(mw@cur.co)
        for e in cur.link_edges:
            ov=e.other_vert(cur)
            if ov.index not in vis: vis.add(ov.index); st.append(ov)
    cx=sum(p.x for p in pts)/len(pts); cy=sum(p.y for p in pts)/len(pts)
    if -50 < cx < 300 and -150 < cy < 200:
        print(f"  YM Fuhai lawn island: X=[{min(p.x for p in pts):.1f}..{max(p.x for p in pts):.1f}] Y=[{min(p.y for p in pts):.1f}..{max(p.y for p in pts):.1f}]")
bm.free()

# 3. Changchunyuan [-180, 39.9..90]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/changchunyuan_refined.blend"))
bw = get_bvh([bpy.data.objects["Changchunyuan_water"]])
bl = get_bvh([bpy.data.objects["Changchunyuan_lawn"], bpy.data.objects["Changchunyuan_hill"], bpy.data.objects["Changchunyuan_grass"]])
print("CC (-180, 40) nearest land:", nearest_land(bw, bl, -180, 40, 60))

# 4. Beijing [-1010, 668.4..1010] and [-760, -237.1..-199.9]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/jingshan_huangcheng_beijing_refined.blend"))
bw = get_bvh([bpy.data.objects["Huangcheng_water"]])
bl = get_bvh([bpy.data.objects["Huangcheng_lawn"], bpy.data.objects["Huangcheng_hill"], bpy.data.objects["SurroundGround_outer_ground"]])
print("BJ (-1010, 1010) nearest land:", nearest_land(bw, bl, -1010, 1010, 40))
print("BJ (-760, -200) nearest land:", nearest_land(bw, bl, -760, -200, 60))
print("BJ (-760, -237) nearest land:", nearest_land(bw, bl, -760, -237, 60))

# 5. Nanyuan_path shoreline intersection
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/before/nanyuan_refined.blend"))
bw = get_bvh([bpy.data.objects["Nanyuan_water"]])
bl = get_bvh([bpy.data.objects["Nanyuan_lawn"], bpy.data.objects["Nanyuan_hill"], bpy.data.objects["Nanyuan_grass"]])
for y in range(20, 205, 10):
    print(f"  NY path x=0 y={y}: water={is_w(bw,bl,0,y)}")
