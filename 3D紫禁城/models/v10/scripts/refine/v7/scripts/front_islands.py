
import bpy, bmesh, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes
for nm in ["Qingyiyuan_yellow_tile","Qingyiyuan_red_wood","Qingyiyuan_marble","Qingyiyuan_dark_stone","Qingyiyuan_red_wall","Qingyiyuan_lawn"]:
    o = bpy.data.objects[nm]
    bm = bmesh.new(); bm.from_mesh(o.data)
    isls = v5_lakes._extract_islands(bm)
    rows=[]
    for iv in isls:
        pts=[o.matrix_world @ v.co for v in iv]
        xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
        if max(ys) > 60 and min(ys) < 420 and max(xs) > -600 and min(xs) < 600 and len(iv) >= 8:
            rows.append((min(ys), min(xs), max(xs), max(ys), min(zs), max(zs), len(iv)))
    print("==", nm, len(rows))
    for r in sorted(rows):
        print("  y=[%.0f,%.0f] x=[%.0f,%.0f] z=[%.1f,%.1f] n=%d" % (r[0], r[3], r[1], r[2], r[4], r[5], r[6]))
    bm.free()
