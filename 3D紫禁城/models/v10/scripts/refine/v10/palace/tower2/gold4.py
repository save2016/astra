
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
g = meshes["gold"]
print("gold verts", len(g.vertices), "polys", len(g.polygons))
low = [v.co for v in g.vertices if v.co.z < 12.5]
print("below 12.5", len(low))
for p in sorted(low, key=lambda p: p.z)[:40]:
    print(tuple(round(c,2) for c in p))
# connected components? just z histogram
from collections import Counter
print(Counter(round(v.co.z,1) for v in g.vertices))
