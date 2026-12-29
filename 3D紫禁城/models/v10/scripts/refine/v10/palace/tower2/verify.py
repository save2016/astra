
import bpy
s=bpy.context.scene
print("cam", s.camera.name if s.camera else None, "res", s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.render.engine)
col=bpy.data.collections["V10_CornerTowers"]
print("objects", len(col.objects))
names=sorted(set(o.name.split("_")[2] for o in col.objects))
print("corners", names)
meshes=set()
tot=0
for o in col.objects:
    if o.name.startswith("V10_CornerTower_SW"):
        tot += len(o.data.polygons)
        print(o.name, o.data.users, len(o.data.polygons))
print("SW faces", tot)
