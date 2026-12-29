
import bpy, bmesh, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes
def islands(name):
    o = bpy.data.objects.get(name)
    if not o: print("missing", name); return []
    bm = bmesh.new(); bm.from_mesh(o.data)
    isls = v5_lakes._extract_islands(bm)
    out = []
    for iv in isls:
        mw = o.matrix_world
        pts = [mw @ v.co for v in iv]
        xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
        out.append((len(iv), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    bm.free()
    return out
for nm in ["Qingyiyuan_lawn", "Qingyiyuan_dark_stone", "Qingyiyuan_water", "Qingyiyuan_gold", "Qingyiyuan_yellow_tile"]:
    isl = islands(nm)
    print("==", nm, len(isl))
    for t in sorted(isl, key=lambda t: t[1]):
        if t[2] > 380 and t[3] < 150 and t[4] > -900:
            print("  n=%d x=[%.0f,%.0f] y=[%.0f,%.0f] z=[%.2f,%.2f]" % t)
# lawn full list near east
print("== lawn islands near dyke")
for t in islands("Qingyiyuan_lawn"):
    cx = (t[1]+t[2])/2
    if cx > 550:
        print("  n=%d x=[%.1f,%.1f] y=[%.1f,%.1f] z=[%.2f,%.2f]" % t)
