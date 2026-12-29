
import bpy, sys, bmesh
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
me = meshes["yellow_tile"]
bm = bmesh.new(); bm.from_mesh(me)
bm.faces.ensure_lookup_table()
for fi in (1141, 1024, 1142, 1025, 1176):
    f = bm.faces[fi]
    print("face", fi, "n", tuple(round(c,2) for c in f.normal), "c", tuple(round(c,2) for c in f.calc_center_median()))
    for v in f.verts:
        print("   ", tuple(round(c,2) for c in v.co))
