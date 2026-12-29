
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
g = meshes["gold"]
pts = [v.co for v in g.vertices if abs(v.co.x) < 1.6 and abs(v.co.y) < 1.6]
print("center gold verts", len(pts))
zs = sorted(set(round(p.z,2) for p in pts))
print("zs", zs)
for z in zs:
    sel = [p for p in pts if abs(p.z - z) < 0.02]
    rs = sorted(set(round((p.x**2+p.y**2)**0.5,2) for p in sel))
    print(z, "n", len(sel), "r", rs[:8])
# objects in scene named gold near SW
for o in bpy.data.collections["V10_CornerTowers"].objects:
    print(o.name, o.data.name, len(o.data.polygons), tuple(round(c,2) for c in o.location))
