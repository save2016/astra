
import bpy, sys, bmesh
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
print("total", total, {k: len(m.polygons) for k,m in meshes.items()})
me = meshes["yellow_tile"]
bm = bmesh.new(); bm.from_mesh(me)
# boundary edges in upper region z>9
be = [e for e in bm.edges if e.is_boundary]
print("boundary edges", len(be), "of", len(bm.edges))
hi = [e for e in be if min(v.co.z for v in e.verts) > 8.5]
print("high boundary", len(hi))
for e in hi[:60]:
    print("  ", [tuple(round(c,2) for c in v.co) for v in e.verts])
# non manifold
nm = [e for e in bm.edges if not e.is_manifold and not e.is_boundary]
print("nonmanifold", len(nm))
