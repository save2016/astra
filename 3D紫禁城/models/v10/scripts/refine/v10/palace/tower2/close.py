
import bpy, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
OUT = tower2.OUT
# bounds
zs=[]; xs=[]
for k,m in meshes.items():
    for v in m.vertices:
        zs.append(v.co.z); xs.append(v.co.x); 
print("[Tower2] z range", round(min(zs),2), round(max(zs),2), "x range", round(min(xs),2), round(max(xs),2))
for k in ("yellow_tile","gold"):
    zz=[v.co.z for v in meshes[k].vertices]
    print(k, round(min(zz),2), round(max(zz),2))
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
tower2.render_cam(c1, f"{OUT}/close_diag.png")
c2 = tower2.make_temp_cam("Tmp_Close_Front", (-376.5, -476.5-24, 24.0), (-376.5, -476.5, 21.0), lens=50.0)
tower2.render_cam(c2, f"{OUT}/close_front.png")
c3 = tower2.make_temp_cam("Tmp_Close_High", (-376.5-14, -476.5-14, 40.0), (-376.5, -476.5, 20.0), lens=50.0)
tower2.render_cam(c3, f"{OUT}/close_high.png")
