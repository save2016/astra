import bpy, bmesh, json
from mathutils import Vector

BASE = "/workspace/review-dahuang/3D紫禁城/Qing_Imperial_Palace"
bpy.ops.wm.open_mainfile(filepath=BASE + "/blender/宫城_结构校核.blend")

zones = {
    "D1_武英殿区": (-303.17, -206.82, -272.90, -151.82),
    "D2_慈宁宫正殿院": (-313.17, -222.82, 34.60, 170.18),
    "D3_寿康宫": (-313.17, -222.82, 199.60, 325.17),
}
ignore_global = {"OuterDefenses_outer_ground", "宫城地坪与金水河岸", "OuterDefenses_red_wall", "筒子河水体", "筒子河石砌驳岸"}
target_names = {"武英殿区·门殿廊庑与院地", "慈宁宫正殿院·门殿东西庑与院地", "寿康宫·门殿影壁廊庑与院地"}

# 1. Check nearby modules' exact world bboxes
print("=== NEIGHBORING MODULES BBOX ===")
for cname in ["B5_慈宁宫花园", "C3d_慈宁园细部", "B1_西六宫", "B6_建福宫花园", "22_养心殿", "D1_武英殿区", "D2_慈宁宫正殿院", "D3_寿康宫"]:
    col = bpy.data.collections.get(cname)
    if not col: continue
    xs, ys, zs = [], [], []
    for o in col.all_objects:
        if o.type != 'MESH' or not o.bound_box: continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            xs.append(p.x); ys.append(p.y); zs.append(p.z)
    if xs:
        print(f"  {cname}: x=[{min(xs):.2f},{max(xs):.2f}] y=[{min(ys):.2f},{max(ys):.2f}] z=[{min(zs):.2f},{max(zs):.2f}] objs={len(col.all_objects)}")

# 2. Scan EVERY face of EVERY non-target, non-global mesh object to see if ANY face centroid falls inside the 3 zones' XY footprints!
print("=== FACE-LEVEL SCAN INSIDE 3 ZONES XY FOOTPRINTS ===")
hits = {z: [] for z in zones}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name in target_names or o.name in ignore_global or not o.bound_box:
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    ox0, ox1 = min(p.x for p in pts), max(p.x for p in pts)
    oy0, oy1 = min(p.y for p in pts), max(p.y for p in pts)
    # Check which zones this object's bbox overlaps in XY
    cand_z = [zn for zn, (x0,x1,y0,y1) in zones.items() if ox1 >= x0 and ox0 <= x1 and oy1 >= y0 and oy0 <= y1]
    if not cand_z:
        continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    for zn in cand_z:
        x0, x1, y0, y1 = zones[zn]
        in_faces = []
        for f in bm.faces:
            c = f.calc_center_median()
            if x0 <= c.x <= x1 and y0 <= c.y <= y1:
                in_faces.append((c.x, c.y, c.z))
        if in_faces:
            xs = [p[0] for p in in_faces]; ys = [p[1] for p in in_faces]; zs = [p[2] for p in in_faces]
            hits[zn].append({
                "obj": o.name, "lib": o.library.name if o.library else "LOCAL",
                "cols": [c.name for c in o.users_collection],
                "in_faces": len(in_faces), "total_faces": len(bm.faces),
                "x": [round(min(xs),2), round(max(xs),2)],
                "y": [round(min(ys),2), round(max(ys),2)],
                "z": [round(min(zs),2), round(max(zs),2)],
            })
    bm.free()

for zn, lst in hits.items():
    print(f"Zone {zn}: {len(lst)} other objects have faces inside XY footprint")
    for h in lst:
        print("  ", h)

# 3. Also check if any FONT/EMPTY/etc. (like Plaques) are inside the 3 zones!
print("=== NON-MESH OBJECTS (PLAQUES/EMPTIES) INSIDE 3 ZONES ===")
for o in bpy.data.objects:
    if o.type == 'MESH': continue
    p = o.matrix_world.translation
    for zn, (x0,x1,y0,y1) in zones.items():
        if x0-10 <= p.x <= x1+10 and y0-10 <= p.y <= y1+10:
            print(f"  {zn}: {o.name} ({o.type}) cols={[c.name for c in o.users_collection]} pos=({p.x:.2f},{p.y:.2f},{p.z:.2f})")

# 4. Check internal duplicate faces inside each of the 3 target meshes
print("=== INTERNAL DUPLICATE FACES CHECK ===")
for name in sorted(target_names):
    o = bpy.data.objects[name]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    sigs = {}
    for f in bm.faces:
        c = f.calc_center_median()
        n = f.normal
        nv = (round(n.x,2), round(n.y,2), round(n.z,2))
        if nv < (0,0,0): nv = (-nv[0], -nv[1], -nv[2])
        k = (round(c.x,3), round(c.y,3), round(c.z,3), nv, round(f.calc_area(),3))
        sigs[k] = sigs.get(k, 0) + 1
    dups = sum(v-1 for v in sigs.values() if v > 1)
    print(f"  {name}: total_faces={len(bm.faces)}, internal_duplicate_faces={dups}")
    bm.free()

# 5. Also inspect what V6_FL_4 overlaps inside D2_慈宁宫正殿院!
o_d2 = bpy.data.objects["慈宁宫正殿院·门殿东西庑与院地"]
o_fl = bpy.data.objects["V6_FL_4"]
pts_fl = [o_fl.matrix_world @ Vector(c) for c in o_fl.bound_box]
print("V6_FL_4 bbox:", [round(min(p.x for p in pts_fl),2), round(max(p.x for p in pts_fl),2),
                       round(min(p.y for p in pts_fl),2), round(max(p.y for p in pts_fl),2),
                       round(min(p.z for p in pts_fl),2), round(max(p.z for p in pts_fl),2)])
