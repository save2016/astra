
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend")
me=bpy.data.meshes["HutongCourtyard"]
from collections import Counter
print("orig", dict(Counter(p.material_index for p in me.polygons)))
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
for me in bpy.data.meshes:
    if not me.name.startswith("Hutong_"):
        continue
    n=0
    for p in me.polygons:
        zs=[me.vertices[i].co.z for i in p.vertices]
        # roof undersides start around 3.5, walls top below ~4 but walls are vertical.
        zmin=min(zs)
        if zmin >= 3.4:
            p.material_index = 1
            n += 1
        else:
            p.material_index = 0
    print(me.name, "roof faces", n, "of", len(me.polygons))
bpy.ops.wm.save_mainfile()
print("SAVED")
