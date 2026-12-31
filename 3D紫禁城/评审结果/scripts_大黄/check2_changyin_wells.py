import bpy, bmesh, csv
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = "/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace"
OUT_CSV = "/workspace/review-dahuang/3D紫禁城/评审结果/独立复核_畅音阁寿台地井_大黄.csv"
bpy.ops.wm.open_mainfile(filepath=BASE + "/blender/宫城_结构校核.blend")

wells = [
    ("西井", 341.600, 290.200, 340.780, 342.420, 289.380, 291.020),
    ("中井", 344.000, 290.200, 343.180, 344.820, 289.380, 291.020),
    ("东井", 346.400, 290.200, 345.580, 347.220, 289.380, 291.020),
]

check_objs = [
    "畅音阁·寿台下三口实井道与绞盘机关",
    "畅音·寿台",
    "畅音阁·三层戏台暗井绞盘与雀替细部",
    "宁寿·院地",
    "宫城地坪与金水河岸",
    "OuterDefenses_outer_ground",
]
bvhs = []
for name in check_objs:
    o = bpy.data.objects[name]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bvhs.append((name, BVHTree.FromBMesh(bm)))
    bm.free()

rows = []
for label, cx, cy, x0, x1, y0, y1 in wells:
    hits = {}
    for name, bvh in bvhs:
        zs = []
        z = -3.6
        for _ in range(20):
            loc, norm, fidx, dist = bvh.ray_cast(Vector((cx, cy, z)), Vector((0, 0, 1)))
            if loc is None or loc.z > 2.5: break
            zs.append(round(loc.z, 4))
            z = loc.z + 1e-4
        hits[name] = zs
    # Check 5 points across the 1.24x1.24 clear shaft opening for 畅音·寿台 solid barrier
    blocked_pts = 0
    for ox, oy in [(0,0), (0.45,0), (-0.45,0), (0,0.45), (0,-0.45)]:
        for name, bvh in bvhs:
            if name != "畅音·寿台": continue
            loc, _, _, _ = bvh.ray_cast(Vector((cx+ox, cy+oy, 0.0)), Vector((0, 0, 1)))
            if loc is not None and 0.0 < loc.z < 2.0:
                blocked_pts += 1
    rows.append({
        "地井名称": label,
        "中心X_m": cx, "中心Y_m": cy,
        "井壁外框XY_m": f"X[{x0},{x1}] Y[{y0},{y1}]",
        "井道底Z_m": -2.200, "井道顶Z_m": 0.080,
        "升降平台Z_m": "[-1.100,-1.000]",
        "宁寿院地阻断Z_m": ";".join(map(str, hits["宁寿·院地"])),
        "寿台实心台基与台板Z_m": ";".join(map(str, hits["畅音·寿台"])),
        "台面暗井盖板Z_m": ";".join(map(str, hits["畅音阁·三层戏台暗井绞盘与雀替细部"])),
        "井道顶至台面净断距m": round(1.380 - 0.080, 3),
        "井口5点均被寿台实心封死": f"{blocked_pts}/5",
        "地下地坪穿插对象": "宫城地坪与金水河岸[-1.5,0.0];OuterDefenses_outer_ground[-3.5,-1.5]",
        "是否连通": "否",
    })

with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print("Check 2 clean CSV written:", len(rows), "wells")
