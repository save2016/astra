import bpy, bmesh, csv
from mathutils import Vector

BASE = "/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace"
bpy.ops.wm.open_mainfile(filepath=BASE + "/blender/宫城_结构校核.blend")

zones = {
    "D1_武英殿区": (-303.17, -206.82, -272.90, -151.82),
    "D2_慈宁宫正殿院": (-313.17, -222.82, 34.60, 170.18),
    "D3_寿康宫": (-313.17, -222.82, 199.60, 325.17),
}
ignore = {"OuterDefenses_outer_ground", "宫城地坪与金水河岸", "OuterDefenses_red_wall", "筒子河水体", "筒子河石砌驳岸",
          "武英殿区·门殿廊庑与院地", "慈宁宫正殿院·门殿东西庑与院地", "寿康宫·门殿影壁廊庑与院地"}

# Scan with 12m buffer in XY for all objects in old local collections
local_cols = {"01_OuterDefenses_Moat_Walls", "02_OuterCourt_ThreeGreatHalls", "03_InnerCourt_Palaces", "09_InnerGardens", "13_内廷与门厅", "V4_Vegetation", "V6_Vegetation"}

rows = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name in ignore or not o.bound_box: continue
    cols = [c.name for c in o.users_collection]
    if not any(c in local_cols for c in cols): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    for zn, (x0, x1, y0, y1) in zones.items():
        in_strict = []
        in_buf = []
        for f in bm.faces:
            c = f.calc_center_median()
            if x0 <= c.x <= x1 and y0 <= c.y <= y1:
                in_strict.append((f.index, round(c.x,2), round(c.y,2), round(c.z,2), round(f.calc_area(),2)))
            elif x0-12 <= c.x <= x1+12 and y0-12 <= c.y <= y1+12:
                in_buf.append((f.index, round(c.x,2), round(c.y,2), round(c.z,2), round(f.calc_area(),2)))
        if in_strict or in_buf:
            # Summarize bbox of strict and buf
            all_f = in_strict + in_buf
            xs = [p[1] for p in all_f]; ys = [p[2] for p in all_f]; zs = [p[3] for p in all_f]
            print(f"{zn} | {o.name} ({cols[0]}): strict={len(in_strict)}, buf12m={len(in_buf)}, x=[{min(xs)},{max(xs)}] y=[{min(ys)},{max(ys)}] z=[{min(zs)},{max(zs)}]")
            if len(in_strict) <= 10 and in_strict:
                print("   strict faces:", in_strict)
            if len(in_buf) <= 10 and in_buf:
                print("   buf faces:", in_buf)
            rows.append({
                "目标分区": zn, "旧集合": cols[0], "对象名": o.name,
                "严格落入分区内面数": len(in_strict), "周边12m缓冲带面数": len(in_buf),
                "对象总面数": len(bm.faces),
                "分布X": f"[{min(xs)},{max(xs)}]", "分布Y": f"[{min(ys)},{max(ys)}]", "分布Z": f"[{min(zs)},{max(zs)}]",
            })
    bm.free()

out_csv = "/workspace/review-dahuang/3D紫禁城/评审结果/独立复核_三分区残留旧面明细_大黄.csv"
with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["目标分区"])
    w.writeheader(); w.writerows(rows)
