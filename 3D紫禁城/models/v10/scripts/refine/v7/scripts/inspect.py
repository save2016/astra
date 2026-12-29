
import bpy, math
from mathutils import Vector
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == "CAMERA":
        loc = o.matrix_world.translation
        fwd = o.matrix_world.to_3x3() @ Vector((0,0,-1))
        print(f"CAM {o.name}: loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) fwd=({fwd.x:.2f},{fwd.y:.2f},{fwd.z:.2f}) lens={o.data.lens:.1f} clip={o.data.clip_start} rot={tuple(round(math.degrees(r),1) for r in o.rotation_euler)}")
    elif o.type == "FONT":
        p = o.matrix_world.translation
        print(f"FONT {o.name}: '{o.data.body}' loc=({p.x:.1f},{p.y:.1f},{p.z:.1f}) rot={tuple(round(math.degrees(r),1) for r in o.rotation_euler)} size={o.data.size}")
print("COLLECTIONS", [(c.name, len(c.objects)) for c in bpy.data.collections])
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == "MESH" and o.data and not o.name.startswith(("V4_","V5_","V6_")):
        mw = o.matrix_world
        xs=[(mw@v.co).x for v in o.data.vertices]; ys=[(mw@v.co).y for v in o.data.vertices]; zs=[(mw@v.co).z for v in o.data.vertices]
        if xs:
            print(f"MESH {o.name}: n={len(xs)} x=[{min(xs):.0f},{max(xs):.0f}] y=[{min(ys):.0f},{max(ys):.0f}] z=[{min(zs):.1f},{max(zs):.1f}] mats={[m.name for m in o.data.materials if m]}")
# count vegetation
from collections import Counter
c = Counter()
for o in bpy.data.objects:
    if o.name.startswith(("V4_","V5_","V6_")):
        c[o.name.rsplit("_",1)[0]] += 1
print("VEG", dict(c))
